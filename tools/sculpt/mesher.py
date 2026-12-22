"""Turns signed distance shapes into compact triangle meshes for Roblox.

A model is a list of Parts. Each Part becomes one MeshPart in the game, with one colour and
one material, and is made of Pieces: separate shapes that are meshed on their own grid (so a
hand and a head don't share one huge grid) and then merged.

The meshes are packed as 16-bit positions, 8-bit normals and 16-bit triangle indices, squeezed
with zstd and written as base64 text, which the game reads back with EncodingService.
"""

from __future__ import annotations

import base64
import math
import struct
from dataclasses import dataclass, field

import fast_simplification
import numpy as np
import zstandard
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes

from sdf import F, Shape

# EditableMesh holds at most 20,000 triangles and 60,000 vertices.
MAX_TRIS = 20000
MAX_VERTS = 60000


@dataclass
class Piece:
    shape: Shape
    h: float = 0.03  # grid step in studs: smaller catches finer detail
    tris: int | None = None  # triangle budget after simplifying (None: from its area)
    density: float = 220.0  # triangles per square stud when tris is None
    # The frame the piece is gridded in, as (R, t). Flat faces that line up with the grid
    # simplify far better, so a tilted box is best gridded in its own frame.
    frame: tuple | None = None
    # When set, the piece is simplified as far as it can go while staying within tol studs of
    # the true surface (tris, if also set, caps it). Flat faces then cost almost nothing.
    tol: float | None = None
    # A ready-made mesh (a turned shape built exactly): used as it is, shape is ignored.
    mesh: "Mesh | None" = None


@dataclass
class Part:
    name: str
    color: tuple  # 0-255 RGB
    material: str = "SmoothPlastic"
    pieces: list = field(default_factory=list)
    reflectance: float = 0.0
    transparency: float = 0.0


@dataclass
class Mesh:
    verts: np.ndarray  # V x 3
    faces: np.ndarray  # T x 3
    normals: np.ndarray  # V x 3


def _eval(shape: Shape, pts: np.ndarray, chunk: int = 1_500_000) -> np.ndarray:
    out = np.empty(len(pts), dtype=F)
    for i in range(0, len(pts), chunk):
        out[i : i + chunk] = shape.f(pts[i : i + chunk].astype(F))
    return out


def _grid_points(lo, step, dims, idx=None):
    if idx is None:
        axes = [lo[a] + step * np.arange(dims[a], dtype=F) for a in range(3)]
        g = np.meshgrid(*axes, indexing="ij")
        return np.stack([x.ravel() for x in g], axis=1)
    return (lo + step * np.stack(idx, axis=1)).astype(F)


def sample(shape: Shape, h: float, pad: float = 0.0):
    """Samples a shape on a grid of step h around its box, only finely near the surface."""
    lo = shape.lo - pad - 3 * h
    hi = shape.hi + pad + 3 * h
    dims = np.ceil((hi - lo) / h).astype(int) + 1
    s = 4  # coarse step, in fine steps
    cdims = (dims - 1) // s + 2
    coarse = _eval(shape, _grid_points(lo, h * s, cdims)).reshape(cdims)
    near = np.abs(coarse) < h * s * 1.9
    near = ndimage.binary_dilation(near, iterations=1)
    up = lambda a: np.repeat(np.repeat(np.repeat(a, s, 0), s, 1), s, 2)[: dims[0], : dims[1], : dims[2]]
    # the coarse value fills the grid far from the surface, where only its sign matters
    vol = up(np.sign(coarse).astype(F) * h * s)
    # a fine point lies in the coarse cell of its lower corner; the dilation above covers the rest
    mask = up(near)
    idx = np.nonzero(mask)
    vol[idx] = _eval(shape, _grid_points(lo, h, dims, idx))
    return vol, lo


def gradient(shape: Shape, pts: np.ndarray, eps: float) -> np.ndarray:
    g = np.zeros_like(pts, dtype=F)
    for a in range(3):
        d = np.zeros(3, dtype=F)
        d[a] = eps
        g[:, a] = (_eval(shape, pts + d) - _eval(shape, pts - d)) / (2 * eps)
    return g


def _face_normals(v, f):
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    return n


def _components(faces: np.ndarray, n: int):
    e = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]]])
    m = coo_matrix((np.ones(len(e), dtype=np.int8), (e[:, 0], e[:, 1])), shape=(n, n))
    k, labels = connected_components(m, directed=False)
    return k, labels


def _simplify(verts, faces, target):
    """Simplifies each connected bit on its own, sharing the budget by area, so a flat bit that
    resists can't make the simplifier eat a curved one whole."""
    if len(faces) <= target * 1.08:
        return verts, faces
    k, labels = _components(faces, len(verts))
    area = np.linalg.norm(_face_normals(verts, faces), axis=1) / 2
    flab = labels[faces[:, 0]]
    total = float(area.sum())
    out_v, out_f, off = [], [], 0
    for c in range(k):
        sel = flab == c
        if not sel.any():
            continue
        f = faces[sel]
        used, inv = np.unique(f, return_inverse=True)
        v = verts[used]
        f = inv.reshape(-1, 3)
        goal = max(40, int(round(target * float(area[sel].sum()) / total)))
        for agg in (6, 8):
            if len(f) <= goal * 1.08:
                break
            v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_reduction=1 - goal / len(f), agg=agg)
        out_v.append(np.asarray(v, dtype=F))
        out_f.append(np.asarray(f, dtype=np.int64) + off)
        off += len(v)
    return np.concatenate(out_v), np.concatenate(out_f)


def _project(shape: Shape, verts: np.ndarray, h: float, steps: int = 2) -> np.ndarray:
    """Moves vertices back onto the shape's surface along its gradient."""
    verts = np.asarray(verts, dtype=F)
    for _ in range(steps):
        d = _eval(shape, verts)
        g = gradient(shape, verts, h * 0.25)
        g2 = np.maximum(np.einsum("ij,ij->i", g, g), 1e-8)
        step = np.clip(d / g2, -h, h)
        verts = (verts - g * step[:, None]).astype(F)
    return verts


def _deviation(shape: Shape, verts: np.ndarray, faces: np.ndarray) -> np.ndarray:
    """How far each face's middle and edge midpoints stray from the true surface."""
    v = verts[faces]
    pts = np.concatenate([v.mean(axis=1), (v[:, 0] + v[:, 1]) / 2, (v[:, 1] + v[:, 2]) / 2, (v[:, 2] + v[:, 0]) / 2])
    return np.abs(_eval(shape, pts.astype(F)))


def _corner_normals(shape: Shape, verts: np.ndarray, faces: np.ndarray, h: float) -> np.ndarray:
    """The normal at each corner of each face (T x 3 x 3). Where the surface bends sharply
    within a face (a tight edge), the corner takes the normal from inside the face instead of at
    the vertex, so the edge shades crisp instead of smearing into creases and stars."""
    eps = h * 0.35
    vn = gradient(shape, verts, eps)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9)
    tri = verts[faces]
    inside = tri * 0.72 + tri.mean(axis=1, keepdims=True) * 0.28
    # onto the surface first: inside a solid, past its middle, the gradient points the wrong way
    inside = _project(shape, inside.reshape(-1, 3).astype(F), h)
    inn = gradient(shape, inside, eps).reshape(-1, 3, 3)
    inn /= np.maximum(np.linalg.norm(inn, axis=2, keepdims=True), 1e-9)
    vc = vn[faces]
    crease = np.einsum("tkc,tkc->tk", vc, inn) < CREASE_COS
    return np.where(crease[..., None], inn, vc).astype(F), crease


def _shading_error(shape: Shape, verts: np.ndarray, faces: np.ndarray, h: float):
    """Per face: how far (in degrees) the normal the renderer blends from the corners strays
    from the true normal in the face's middle, and whether the face is folded over."""
    cn, _ = _corner_normals(shape, verts, faces, h)
    blended = cn.sum(axis=1)
    blended /= np.maximum(np.linalg.norm(blended, axis=1, keepdims=True), 1e-9)
    true = gradient(shape, _project(shape, verts[faces].mean(axis=1).astype(F), h), h * 0.35)
    true /= np.maximum(np.linalg.norm(true, axis=1, keepdims=True), 1e-9)
    angle = np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", blended, true), -1, 1)))
    fn = _face_normals(verts, faces)
    folded = np.einsum("ij,ij->i", fn, true) < 0
    return angle, folded


def _split_creases(verts: np.ndarray, faces: np.ndarray, cn: np.ndarray, crease: np.ndarray):
    """Gives each vertex one normal per smoothing group: corners on a tight edge are grouped by
    which way their faces point, so the vertex is copied once per side of the edge."""
    T = len(faces)
    corner_normal = cn.reshape(-1, 3).copy()
    corner_vertex = faces.reshape(-1)
    is_crease = crease.reshape(-1)
    group = np.zeros(T * 3, dtype=np.int64)  # 0: the vertex's own smooth normal
    idx = np.nonzero(is_crease)[0]
    if len(idx):
        order = idx[np.argsort(corner_vertex[idx], kind="stable")]
        verts_sorted = corner_vertex[order]
        starts = np.flatnonzero(np.r_[True, verts_sorted[1:] != verts_sorted[:-1]])
        ends = np.r_[starts[1:], len(order)]
        for a, b in zip(starts, ends):
            members = order[a:b]
            ns = corner_normal[members]
            left = np.ones(len(members), dtype=bool)
            g = 1
            while left.any():
                seed = np.flatnonzero(left)[0]
                close = left & (ns @ ns[seed] > GROUP_COS)
                close[seed] = True  # a zero normal matches nothing, not even itself
                avg = ns[close].sum(axis=0)
                avg /= max(float(np.linalg.norm(avg)), 1e-9)
                corner_normal[members[close]] = avg
                group[members[close]] = g
                left &= ~close
                g += 1
    keys = np.stack([corner_vertex, group], axis=1)
    uniq, first, inv = np.unique(keys, axis=0, return_index=True, return_inverse=True)
    new_verts = verts[uniq[:, 0]]
    new_normals = corner_normal[first]
    return new_verts.astype(F), inv.reshape(-1, 3).astype(np.int64), new_normals.astype(F)


# The most (in degrees) the shading may stray from the true surface on most faces. Long thin
# triangles across a curve blend their corner normals badly and show up as creases and stars.
MAX_SHADING_ERROR = 12.0
# A corner whose face bends more than this away from its vertex's normal sits on a tight edge.
CREASE_COS = math.cos(math.radians(24))
# Corners on one side of a tight edge share a normal when they face within this of each other.
GROUP_COS = math.cos(math.radians(30))

# how hard to try, coarsest first: the share of triangles to keep
_TOL_STEPS = tuple(1 / 1024 * 1.42**k for k in range(20) if 1 / 1024 * 1.42**k < 0.5)


def _simplify_tol(shape: Shape, h: float, verts, faces, tol: float):
    """Simplifies each connected bit as far as it goes while staying within tol of the surface.

    The marching cubes mesh itself strays a little at sharp edges, so a bit is never held to a
    tighter bound than the mesh it starts from."""
    k, labels = _components(faces, len(verts))
    flab = labels[faces[:, 0]]
    out_v, out_f, off = [], [], 0
    for c in range(k):
        sel = flab == c
        if not sel.any():
            continue
        f = faces[sel]
        used, inv = np.unique(f, return_inverse=True)
        v = verts[used].astype(F)
        f = inv.reshape(-1, 3)
        n = len(f)
        base = _deviation(shape, v, f)
        limit_p = max(tol, float(np.percentile(base, 95)) * 1.25)
        limit_max = max(tol * 4.0, float(base.max()) * 2.0)
        base_angle, _ = _shading_error(shape, v, f, h)
        angle_p = max(MAX_SHADING_ERROR, float(np.percentile(base_angle, 95)) * 1.25)
        angle_top = max(MAX_SHADING_ERROR * 2.5, float(np.percentile(base_angle, 99.5)) * 1.25)
        best_v, best_f = v, f
        shape_ok = None  # the coarsest step that keeps the silhouette
        first_ok = fallback = None
        for frac in _TOL_STEPS:
            if n * frac < 12:
                continue
            if shape_ok is not None and frac > shape_ok * 4.01:
                break
            sv, sf = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_reduction=1 - frac, agg=7)
            if len(sf) == 0:
                continue
            sv = _project(shape, np.asarray(sv, dtype=F), h)
            sf = np.asarray(sf, dtype=np.int64)
            dev = _deviation(shape, sv, sf)
            if float(np.percentile(dev, 95)) > limit_p or float(dev.max()) > limit_max:
                continue
            angle, folded = _shading_error(shape, sv, sf, h)
            if folded.sum() > max(1, len(sf) // 500):
                continue
            if shape_ok is None:
                shape_ok = frac
                first_ok = (sv, sf)
            if fallback is None and frac >= shape_ok * 1.99:
                fallback = (sv, sf)
            if float(np.percentile(angle, 95)) > angle_p or float(np.percentile(angle, 99.5)) > angle_top:
                continue
            best_v, best_f = sv, sf
            break
        if best_f is f and shape_ok is not None:
            best_v, best_f = fallback if fallback is not None else first_ok
        out_v.append(np.asarray(best_v, dtype=F))
        out_f.append(np.asarray(best_f, dtype=np.int64) + off)
        off += len(best_v)
    return np.concatenate(out_v), np.concatenate(out_f)


def mesh_piece(piece: Piece) -> Mesh:
    if piece.mesh is not None:
        return piece.mesh
    if piece.frame is not None:
        # grid the piece in its own frame, then carry the result back out
        R, t = (np.asarray(x, dtype=F) for x in piece.frame)
        world = piece.shape
        corners = np.array([[x, y, z] for x in (world.lo[0], world.hi[0]) for y in (world.lo[1], world.hi[1]) for z in (world.lo[2], world.hi[2])], dtype=F)
        local_pts = (corners - t) @ R
        local = Shape(lambda q: world.f(q @ R.T + t), local_pts.min(axis=0), local_pts.max(axis=0))
        m = mesh_piece(Piece(local, piece.h, piece.tris, piece.density, None, piece.tol))
        return Mesh((m.verts @ R.T + t).astype(F), m.faces, (m.normals @ R.T).astype(F))
    shape, h = piece.shape, piece.h
    vol, lo = sample(shape, h)
    verts, faces, _, _ = marching_cubes(vol, level=0.0, spacing=(h, h, h), allow_degenerate=False)
    verts = (verts + lo).astype(F)
    faces = faces.astype(np.int64)
    # make faces wind counterclockwise seen from outside (Roblox and three.js both want that)
    fn = _face_normals(verts, faces)
    centroids = verts[faces].mean(axis=1).astype(F)
    g = gradient(shape, centroids, h * 0.5)
    if np.sum(np.einsum("ij,ij->i", fn, g) > 0) < len(faces) / 2:
        faces = faces[:, ::-1].copy()
    # simplify
    if piece.tol:
        verts, faces = _simplify_tol(shape, h, verts, faces, piece.tol)
        cap = min(piece.tris or MAX_TRIS, MAX_TRIS)
        if len(faces) > cap:
            verts, faces = _simplify(verts, faces, cap)
    else:
        area = float(np.linalg.norm(fn, axis=1).sum() / 2)
        target = piece.tris if piece.tris else int(area * piece.density)
        target = max(60, min(target, MAX_TRIS))
        verts, faces = _simplify(verts, faces, target)
    # settle the vertices back onto the true surface, then take normals from the shape itself
    verts = _project(shape, verts, h)
    # drop slivers simplification may leave behind
    fa = np.linalg.norm(_face_normals(verts, faces), axis=1)
    faces = faces[fa > 1e-10]
    cn, crease = _corner_normals(shape, verts, faces, h)
    verts, faces, normals = _split_creases(verts, faces, cn, crease)
    return Mesh(verts.astype(F), faces, normals.astype(F))


def _refine(V: np.ndarray, N: np.ndarray, faces: np.ndarray, too_long):
    """Halves every edge that too_long(V, a, b) picks out (and again, until it picks none),
    splitting the triangles round it so the mesh stays watertight. The surface keeps its shape:
    only the faces get smaller."""
    for _ in range(8):
        e = np.stack([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]], axis=1)  # T x 3 x 2
        long = too_long(V, e[:, :, 0], e[:, :, 1])
        if not long.any():
            break
        mids: dict = {}
        newV, newN = [V], [N]
        count = len(V)

        def mid(a: int, b: int) -> int:
            nonlocal count
            key = (a, b) if a < b else (b, a)
            k = mids.get(key)
            if k is None:
                nn = N[a] + N[b]
                newV.append(((V[a] + V[b]) / 2)[None])
                newN.append((nn / max(float(np.linalg.norm(nn)), 1e-12))[None])
                k = count
                count += 1
                mids[key] = k
            return k

        # an edge is split for every triangle on it, whichever of them found it long
        for t, k in zip(*np.nonzero(long)):
            mid(int(e[t, k, 0]), int(e[t, k, 1]))
        out = []
        for a, b, c in faces.tolist():
            tri = [a, b, c]
            marks = [((x, y) if x < y else (y, x)) in mids for x, y in ((a, b), (b, c), (c, a))]
            n = sum(marks)
            if n == 0:
                out.append((a, b, c))
                continue
            # turn the triangle so the edges to split come first (a-b, then b-c)
            for _turn in range(3):
                if (n == 1 and marks[0]) or (n == 2 and not marks[2]) or n == 3:
                    break
                tri = tri[1:] + tri[:1]
                marks = marks[1:] + marks[:1]
            a, b, c = tri
            m0 = mid(a, b)
            if n == 1:
                out += [(a, m0, c), (m0, b, c)]
            elif n == 2:
                m1 = mid(b, c)
                out += [(m0, b, m1), (a, m0, m1), (a, m1, c)]
            else:
                m1, m2 = mid(b, c), mid(c, a)
                out += [(a, m0, m2), (m0, b, m1), (m2, m1, c), (m0, m1, m2)]
        V, N = np.concatenate(newV), np.concatenate(newN)
        faces = np.asarray(out, dtype=np.int64)
    return V, N, faces


def split_mesh(m: Mesh, fn, along=None, step: float = 0.1) -> tuple[Mesh, Mesh]:
    """Cuts a mesh along the zero level of fn (a function of points, like a Shape's f) and returns
    the part where fn < 0 and the part where fn >= 0. Triangles that straddle the line are split
    there, so the two parts meet exactly, with no hidden faces between them: bands or patches of
    another colour painted on one smooth surface, such as a striped jumper.

    fn is only looked at on the corners, so a band narrower than a triangle could slip through
    one. For bands, pass along, the coordinate they are laid out on (height, say): triangles are
    first cut down until no edge spans more than `step` of it (under half the narrowest band).
    Edges running along a band are left long, and so are short ones where along jumps."""
    V = m.verts.astype(np.float64)
    N = m.normals.astype(np.float64)
    faces = m.faces
    if along is not None:

        def too_long(V, a, b):
            c = np.asarray(along(V.astype(F)), dtype=np.float64)
            return (np.abs(c[a] - c[b]) > step) & (np.linalg.norm(V[a] - V[b], axis=-1) > step / 3)

        V, N, faces = _refine(V, N, faces, too_long)
        m = Mesh(V.astype(F), faces, N.astype(F))
    d = np.asarray(fn(m.verts.astype(F)), dtype=np.float64)
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)  # nothing sits exactly on the line
    neg = d < 0
    extra_v, extra_n, cuts = [], [], {}

    def cut(a: int, b: int) -> int:
        key = (a, b) if a < b else (b, a)
        k = cuts.get(key)
        if k is None:
            t = d[a] / (d[a] - d[b])
            nn = N[a] + t * (N[b] - N[a])
            extra_v.append(V[a] + t * (V[b] - V[a]))
            extra_n.append(nn / max(float(np.linalg.norm(nn)), 1e-12))
            k = len(V) + len(extra_v) - 1
            cuts[key] = k
        return k

    out: tuple[list, list] = ([], [])
    for a, b, c in m.faces.tolist():
        sa, sb, sc = neg[a], neg[b], neg[c]
        if sa == sb == sc:
            out[0 if sa else 1].append((a, b, c))
            continue
        # turn the triangle (keeping its winding) so that a is the corner alone on its side
        if sa == sb:
            a, b, c = c, a, b
        elif sa == sc:
            a, b, c = b, c, a
        ab, ac = cut(a, b), cut(a, c)
        alone = 0 if neg[a] else 1
        out[alone].append((a, ab, ac))
        out[1 - alone].append((ab, b, c))
        out[1 - alone].append((ab, c, ac))
    allv = np.concatenate([V, np.asarray(extra_v).reshape(-1, 3)])
    alln = np.concatenate([N, np.asarray(extra_n).reshape(-1, 3)])

    def compact(faces) -> Mesh:
        f = np.asarray(faces, dtype=np.int64).reshape(-1, 3)
        used, inv = np.unique(f.ravel(), return_inverse=True)
        return Mesh(allv[used].astype(F), inv.reshape(-1, 3).astype(np.int64), alln[used].astype(F))

    return compact(out[0]), compact(out[1])


def merge(meshes) -> Mesh:
    vs, fs, ns = [], [], []
    off = 0
    for m in meshes:
        vs.append(m.verts)
        ns.append(m.normals)
        fs.append(m.faces + off)
        off += len(m.verts)
    return Mesh(np.concatenate(vs), np.concatenate(fs), np.concatenate(ns))


def build_part(part: Part) -> Mesh:
    m = merge([mesh_piece(p) for p in part.pieces])
    if len(m.faces) > MAX_TRIS or len(m.verts) > MAX_VERTS:
        raise ValueError(f"{part.name}: {len(m.faces)} triangles, {len(m.verts)} vertices is over the limit")
    return m


def pack(m: Mesh):
    """Packs a mesh around the centre of its box. Returns (centre, base64 text, raw byte count)."""
    lo, hi = m.verts.min(axis=0), m.verts.max(axis=0)
    centre = (lo + hi) / 2
    half = np.maximum((hi - lo) / 2, 1e-4)
    q = np.round((m.verts - centre) / half * 32767).clip(-32767, 32767).astype(np.int16)
    n = np.round(m.normals * 127).clip(-127, 127).astype(np.int8)
    header = b"HCM1" + struct.pack(
        "<II6f", len(m.verts), len(m.faces), *(float(x) for x in centre), *(float(x) for x in half)
    )
    body = q.tobytes() + n.tobytes() + m.faces.astype(np.uint16).tobytes()
    raw = header + body
    z = zstandard.ZstdCompressor(level=19).compress(raw)
    return centre, base64.b64encode(z).decode("ascii"), len(raw)


def unpack_preview(m: Mesh):
    """The same rounding the game will see, for previews."""
    lo, hi = m.verts.min(axis=0), m.verts.max(axis=0)
    centre = (lo + hi) / 2
    half = np.maximum((hi - lo) / 2, 1e-4)
    q = np.round((m.verts - centre) / half * 32767).clip(-32767, 32767) / 32767 * half + centre
    n = np.round(m.normals * 127).clip(-127, 127) / 127
    return q.astype(F), n.astype(F)


def stats(m: Mesh) -> str:
    return f"{len(m.verts)} verts, {len(m.faces)} tris"


def angle_deg(a, b) -> float:
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    c = a @ b / (np.linalg.norm(a) * np.linalg.norm(b))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def lathe_mesh(profile, segments: int, R=None, t=(0, 0, 0), crease_deg: float = 35.0, arc=None) -> Mesh:
    """A solid of revolution built exactly from its profile: (radius, y) points from the axis at
    the bottom, outwards and round, back to the axis at the top. The profile's sharp turns become
    crisp edges; everything else is smooth. arc=(start, end) in degrees turns only part way."""
    prof = np.asarray(profile, dtype=np.float64)
    # drop repeated points
    keep = np.r_[True, np.linalg.norm(np.diff(prof, axis=0), axis=1) > 1e-7]
    prof = prof[keep]
    n = len(prof)
    # edge normals (outward for a profile running counterclockwise in the (r, y) plane)
    d = np.diff(prof, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-12)
    en = np.stack([d[:, 1], -d[:, 0]], axis=1)
    # one or two (point, normal) rows per profile point: two where the profile turns sharply
    rows = []  # (r, y, nr, ny, edge_index_before, edge_index_after)
    cos_c = math.cos(math.radians(crease_deg))
    for i in range(n):
        before = en[i - 1] if i > 0 else None
        after = en[i] if i < n - 1 else None
        if before is None:
            rows.append((prof[i], after))
        elif after is None:
            rows.append((prof[i], before))
        elif float(before @ after) < cos_c:
            rows.append((prof[i], before))
            rows.append((prof[i], after))
        else:
            avg = before + after
            rows.append((prof[i], avg / max(float(np.linalg.norm(avg)), 1e-12)))
    if arc is None:
        thetas = np.linspace(0, 2 * math.pi, segments, endpoint=False)
        closed = True
    else:
        thetas = np.radians(np.linspace(arc[0], arc[1], segments + 1))
        closed = False
    m = len(thetas)
    ct, st = np.cos(thetas), np.sin(thetas)
    verts, norms = [], []
    for (p, nn) in rows:
        r, y = float(p[0]), float(p[1])
        verts.append(np.stack([r * ct, np.full(m, y), r * st], axis=1))
        norms.append(np.stack([nn[0] * ct, np.full(m, nn[1]), nn[0] * st], axis=1))
    V = np.concatenate(verts)
    N = np.concatenate(norms)
    faces = []
    for a in range(len(rows) - 1):
        pa, pb = rows[a][0], rows[a + 1][0]
        if np.allclose(pa, pb):
            continue  # the two sides of a crease
        for j in range(m if closed else m - 1):
            j2 = (j + 1) % m
            i00, i01 = a * m + j, a * m + j2
            i10, i11 = (a + 1) * m + j, (a + 1) * m + j2
            faces.append((i00, i10, i11))
            faces.append((i00, i11, i01))
    Fc = np.asarray(faces, dtype=np.int64)
    # drop the slivers at the poles
    area = np.linalg.norm(np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]]), axis=1)
    Fc = Fc[area > 1e-12]
    # make the winding face outwards
    fn = np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]])
    if np.einsum("ij,ij->i", fn, N[Fc].sum(axis=1)).sum() < 0:
        Fc = Fc[:, ::-1].copy()
    used, inv = np.unique(Fc, return_inverse=True)
    V, N, Fc = V[used], N[used], inv.reshape(-1, 3)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    Rm = np.eye(3) if R is None else np.asarray(R, dtype=np.float64)
    V = V @ Rm.T + np.asarray(t, dtype=np.float64)
    N = N @ Rm.T
    return Mesh(V.astype(F), Fc, N.astype(F))


def lathe_segments(profile, tol: float, lo: int = 12, hi: int = 128) -> int:
    """How many steps round a turned shape needs to stay within tol of a true circle."""
    rmax = max(float(r) for r, _ in profile)
    if rmax <= tol:
        return lo
    step = 2 * math.acos(max(-1.0, 1 - tol / rmax))
    return int(min(hi, max(lo, math.ceil(2 * math.pi / max(step, 1e-6)))))


def box_mesh(c, half, r: float, R=None, tol: float = 0.004) -> Mesh:
    """A box with rounded edges and corners of radius r, built exactly (r = 0: sharp)."""
    half = np.asarray(half, dtype=np.float64)
    r = float(min(r, *(half * 0.999)))
    a = half - r  # the inner box
    if r > 1e-6:
        step = 2 * math.acos(max(-1.0, 1 - tol / r))
        m = int(min(8, max(1, math.ceil((math.pi / 4) / max(step, 1e-6)))))
    else:
        m = 0

    def stations(ai):
        lo = [-ai - r * math.tan(math.pi / 4 * (m - k) / m) for k in range(m)] if m else []
        hi = [ai + r * math.tan(math.pi / 4 * k / m) for k in range(1, m + 1)] if m else []
        return lo + [-ai, ai] + hi

    verts, norms, faces = [], [], []
    for axis in range(3):
        for sign in (-1.0, 1.0):
            u_ax, v_ax = [(1, 2), (2, 0), (0, 1)][axis]
            us, vs = stations(a[u_ax]), stations(a[v_ax])
            base = len(verts)
            for u in us:
                for v in vs:
                    s = np.zeros(3)
                    s[axis] = sign * (a[axis] + r)
                    s[u_ax] = u
                    s[v_ax] = v
                    cl = np.clip(s, -a, a)
                    d = s - cl
                    dl = np.linalg.norm(d)
                    n = d / dl if dl > 1e-12 else np.eye(3)[axis] * sign
                    verts.append(cl + n * r if r > 1e-6 else s)
                    norms.append(n)
            nv = len(vs)
            for i in range(len(us) - 1):
                for j in range(nv - 1):
                    p00 = base + i * nv + j
                    p01, p10, p11 = p00 + 1, p00 + nv, p00 + nv + 1
                    faces.append((p00, p10, p11))
                    faces.append((p00, p11, p01))
    V = np.asarray(verts)
    N = np.asarray(norms)
    Fc = np.asarray(faces, dtype=np.int64)
    area = np.linalg.norm(np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]]), axis=1)
    Fc = Fc[area > 1e-14]
    # wind each face outwards
    fn = np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]])
    flip = np.einsum("ij,ij->i", fn, N[Fc].sum(axis=1)) < 0
    Fc[flip] = Fc[flip][:, ::-1]
    # weld the copies along the seams between faces (same place, same normal)
    key = np.round(np.concatenate([V, N], axis=1) * 1e5).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    V, N, Fc = V[first], N[first], inv.reshape(-1)[Fc]
    Rm = np.eye(3) if R is None else np.asarray(R, dtype=np.float64)
    V = V @ Rm.T + np.asarray(c, dtype=np.float64)
    N = N @ Rm.T
    return Mesh(V.astype(F), Fc.astype(np.int64), N.astype(F))


def loft_mesh(section, rows, R=None, t=(0, 0, 0), cap_bottom=True, cap_top=True) -> Mesh:
    """A closed 2D cross-section (x, z points, counterclockwise seen from above) carried up
    through rows of (y, scale): a straight or tapering prism, like a fluted column shaft. Side
    normals come from the section; the ends get flat caps."""
    sec = np.asarray(section, dtype=np.float64)
    n = len(sec)
    # outward normal at each section point, from its neighbours
    tang = np.roll(sec, -1, axis=0) - np.roll(sec, 1, axis=0)
    nrm = np.stack([tang[:, 1], -tang[:, 0]], axis=1)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    # make the normals point away from the middle
    mid = sec.mean(axis=0)
    if float(((sec - mid) * nrm).sum()) < 0:
        nrm = -nrm
    V, N, Fc = [], [], []
    for k, (y, sc) in enumerate(rows):
        for i in range(n):
            V.append((sec[i, 0] * sc, y, sec[i, 1] * sc))
            # a taper tips the side normal up or down a little
            dy = 0.0
            if len(rows) > 1:
                k0, k1 = max(k - 1, 0), min(k + 1, len(rows) - 1)
                (y0, s0), (y1, s1) = rows[k0], rows[k1]
                dy = -(s1 - s0) / max(y1 - y0, 1e-9) * float(sec[i] @ nrm[i])
            nn = np.array([nrm[i, 0], dy, nrm[i, 1]])
            N.append(nn / np.linalg.norm(nn))
    for k in range(len(rows) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            c, d = a + n, b + n
            Fc.append((a, c, d))
            Fc.append((a, d, b))
    V = np.asarray(V)
    N = np.asarray(N)
    Fc = np.asarray(Fc, dtype=np.int64)
    fn = np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]])
    if np.einsum("ij,ij->i", fn, N[Fc].sum(axis=1)).sum() < 0:
        Fc = Fc[:, ::-1].copy()
    parts = [Mesh(V.astype(F), Fc, N.astype(F))]
    for which, flag, sign in ((0, cap_bottom, -1.0), (len(rows) - 1, cap_top, 1.0)):
        if not flag:
            continue
        y, sc = rows[which]
        ring = np.stack([sec[:, 0] * sc, np.full(n, y), sec[:, 1] * sc], axis=1)
        centre = np.array([[mid[0] * sc, y, mid[1] * sc]])
        cv = np.concatenate([centre, ring])
        cn = np.tile([0.0, sign, 0.0], (n + 1, 1))
        cf = np.array([(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], dtype=np.int64)
        fn = np.cross(cv[cf[:, 1]] - cv[cf[:, 0]], cv[cf[:, 2]] - cv[cf[:, 0]])
        if (fn[:, 1] * sign).sum() < 0:
            cf = cf[:, ::-1].copy()
        parts.append(Mesh(cv.astype(F), cf, cn.astype(F)))
    m = merge(parts)
    Rm = np.eye(3) if R is None else np.asarray(R, dtype=np.float64)
    return Mesh((m.verts @ Rm.T + np.asarray(t)).astype(F), m.faces, (m.normals @ Rm.T).astype(F))


def sweep_mesh(points, radius, sides: int = 12, samples: int = 6, caps: bool = True) -> Mesh:
    """A round tube along a smooth curve through `points` (radius: one value or one per point),
    with rounded ends."""
    from sdf import catmull_rom

    pts = catmull_rom(points, samples) if len(points) > 2 else np.asarray(points, dtype=F)
    pts = np.asarray(pts, dtype=np.float64)
    m = len(pts)
    if np.isscalar(radius):
        rs = np.full(m, float(radius))
    else:
        rs = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(radius)), np.asarray(radius, dtype=np.float64))
    tang = np.gradient(pts, axis=0)
    tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-12)
    # parallel transport frames
    ref = np.array([0.0, 1.0, 0.0]) if abs(tang[0, 1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(tang[0], ref)
    u /= np.linalg.norm(u)
    us = [u]
    for i in range(1, m):
        u = u - tang[i] * float(u @ tang[i])
        u /= max(float(np.linalg.norm(u)), 1e-12)
        us.append(u)
    us = np.asarray(us)
    vs = np.cross(tang, us)
    ang = np.linspace(0, 2 * math.pi, sides, endpoint=False)
    V, N = [], []
    for i in range(m):
        for a in ang:
            d = us[i] * math.cos(a) + vs[i] * math.sin(a)
            V.append(pts[i] + d * rs[i])
            N.append(d)
    Fc = []
    for i in range(m - 1):
        for j in range(sides):
            a, b = i * sides + j, i * sides + (j + 1) % sides
            c, d = a + sides, b + sides
            Fc.append((a, c, d))
            Fc.append((a, d, b))
    V, N = np.asarray(V), np.asarray(N)
    Fc = np.asarray(Fc, dtype=np.int64)
    fn = np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]])
    if np.einsum("ij,ij->i", fn, N[Fc].sum(axis=1)).sum() < 0:
        Fc = Fc[:, ::-1].copy()
    parts = [Mesh(V.astype(F), Fc, N.astype(F))]
    if caps:
        for end, sign in ((0, -1.0), (m - 1, 1.0)):
            prof = []
            for k in range(7):
                th = math.pi / 2 * k / 6
                prof.append((rs[end] * math.cos(th), rs[end] * math.sin(th)))
            prof = [(0.0, 0.0)] + prof[:-1] + [(0.0, rs[end])]
            Rm = np.stack([us[end], tang[end] * sign, np.cross(us[end], tang[end] * sign)], axis=1)
            parts.append(lathe_mesh(prof, sides, Rm, pts[end]))
    return merge(parts)
