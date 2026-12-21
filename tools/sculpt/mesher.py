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


def mesh_piece(piece: Piece) -> Mesh:
    if piece.frame is not None:
        # grid the piece in its own frame, then carry the result back out
        R, t = (np.asarray(x, dtype=F) for x in piece.frame)
        world = piece.shape
        corners = np.array([[x, y, z] for x in (world.lo[0], world.hi[0]) for y in (world.lo[1], world.hi[1]) for z in (world.lo[2], world.hi[2])], dtype=F)
        local_pts = (corners - t) @ R
        local = Shape(lambda q: world.f(q @ R.T + t), local_pts.min(axis=0), local_pts.max(axis=0))
        m = mesh_piece(Piece(local, piece.h, piece.tris, piece.density))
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
    area = float(np.linalg.norm(fn, axis=1).sum() / 2)
    target = piece.tris if piece.tris else int(area * piece.density)
    target = max(60, min(target, MAX_TRIS))
    verts, faces = _simplify(verts, faces, target)
    # settle the vertices back onto the true surface, then take normals from the shape itself
    for _ in range(2):
        d = _eval(shape, verts)
        g = gradient(shape, verts, h * 0.25)
        g2 = np.maximum(np.einsum("ij,ij->i", g, g), 1e-8)
        step = np.clip(d / g2, -h, h)
        verts = verts - g * step[:, None]
    g = gradient(shape, verts, h * 0.35)
    normals = g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-8)
    # drop slivers simplification may leave behind
    fa = np.linalg.norm(_face_normals(verts, faces), axis=1)
    faces = faces[fa > 1e-10]
    return Mesh(verts.astype(F), faces, normals.astype(F))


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
