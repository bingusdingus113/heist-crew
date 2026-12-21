"""Exact solids and booleans: shapes built straight from their geometry (prisms, turned shapes,
rounded boxes) and then joined, cut and intersected with manifold3d.

Each solid carries its surface normals through the booleans, so cut edges stay crisp and curved
faces stay smooth. Build every operand already in place (positions and normals in the model's
frame): the booleans themselves don't move anything.

    wedge = Solid.of(extrude_mesh(outline, -0.5, 0.5))
    holes = Solid.union_all([Solid.of(sphere_mesh(c, 0.2)) for c in spots])
    s.mesh("Cheese", CHEESE, (wedge - holes).mesh())
"""

from __future__ import annotations

import math

import manifold3d as m3
import numpy as np

from mesher import Mesh, lathe_mesh, lathe_segments, merge
from sdf import F


class Solid:
    def __init__(self, man: m3.Manifold):
        self.m = man

    @staticmethod
    def of(mesh: Mesh) -> "Solid":
        """A solid from a closed mesh (seams and poles may repeat vertices: they're welded)."""
        props = np.ascontiguousarray(np.hstack([mesh.verts, mesh.normals]).astype(np.float32))
        tris = np.ascontiguousarray(mesh.faces.astype(np.uint32))
        mm = m3.Mesh(vert_properties=props, tri_verts=tris).merge()
        return Solid(m3.Manifold(mm))

    @staticmethod
    def union_all(solids) -> "Solid":
        solids = list(solids)
        if not solids:
            return Solid(m3.Manifold())
        return Solid(m3.Manifold.batch_boolean([s.m for s in solids], m3.OpType.Add))

    def __add__(self, other: "Solid") -> "Solid":
        return Solid(self.m + other.m)

    def __sub__(self, other: "Solid") -> "Solid":
        return Solid(self.m - other.m)

    def __and__(self, other: "Solid") -> "Solid":
        return Solid(self.m ^ other.m)

    def empty(self) -> bool:
        return self.m.is_empty()

    def mesh(self) -> Mesh:
        out = self.m.to_mesh()
        vp = np.asarray(out.vert_properties, dtype=np.float64)
        faces = np.asarray(out.tri_verts, dtype=np.int64).reshape(-1, 3)
        verts = vp[:, :3]
        normals = vp[:, 3:6].copy()
        # Faces taken from a cut-away solid come out turned inside out, still carrying that
        # solid's outward normals: flip any normal that disagrees with the faces around it.
        fn = np.cross(verts[faces[:, 1]] - verts[faces[:, 0]], verts[faces[:, 2]] - verts[faces[:, 0]])
        acc = np.zeros_like(verts)
        for k in range(3):
            np.add.at(acc, faces[:, k], fn)
        flip = np.einsum("ij,ij->i", acc, normals) < 0
        normals[flip] *= -1
        ln = np.linalg.norm(normals, axis=1, keepdims=True)
        normals = np.where(ln > 1e-9, normals / np.maximum(ln, 1e-12), 0)
        return Mesh(verts.astype(F), faces, normals.astype(F))


def _place(man: m3.Manifold, R=None, t=(0, 0, 0)) -> m3.Manifold:
    """Turns and moves a solid whose normals were recorded by calculate_normals."""
    Rm = np.eye(3) if R is None else np.asarray(R, dtype=np.float64)
    M = np.hstack([Rm, np.asarray(t, dtype=np.float64).reshape(3, 1)]).astype(np.float32)
    return man.transform(np.ascontiguousarray(M))


def rounded_prism(outline, z0: float, z1: float, r: float, holes=(), R=None, t=(0, 0, 0), segments: int = 16, sharp_deg: float = 40.0) -> Solid:
    """A prism (as extrude_mesh) with every edge rounded by r, the same overall size."""
    from shapely.geometry import Polygon

    poly = Polygon(outline, [list(h) for h in holes]).buffer(-r, join_style="mitre", mitre_limit=10.0)
    if poly.geom_type != "Polygon":
        poly = max(poly.geoms, key=lambda g: g.area)
    core_outline = list(poly.exterior.coords)[:-1]
    core_holes = [list(i.coords)[:-1] for i in poly.interiors]
    core = Solid.of(extrude_mesh(core_outline, z0 + r, z1 - r, core_holes))
    grown = core.m.minkowski_sum(m3.Manifold.sphere(r, segments)).calculate_normals(sharp_deg)
    return Solid(_place(grown, R, t))


def band_mesh(points, width: float, thickness: float, up=(0, 1, 0), samples: int = 6) -> Mesh:
    """A flat ribbon along a smooth curve through `points`: `width` across (at right angles to
    `up` and the curve), `thickness` along `up`. `up` may be one vector or one per point."""
    from sdf import catmull_rom

    pts_in = np.asarray(points, dtype=np.float64)
    pts = np.asarray(catmull_rom(pts_in, samples) if len(pts_in) > 2 else pts_in, dtype=np.float64)
    m = len(pts)
    ups = np.asarray(up, dtype=np.float64)
    if ups.ndim == 1:
        ups = np.tile(ups, (m, 1))
    else:
        ups = np.stack([np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(ups)), ups[:, k]) for k in range(3)], axis=1)
    tang = np.gradient(pts, axis=0)
    tang /= np.maximum(np.linalg.norm(tang, axis=1, keepdims=True), 1e-12)
    side = np.cross(ups, tang)
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-12)
    nrm = np.cross(tang, side)
    hw, ht = width / 2, thickness / 2
    # four faces round the ribbon, each with its own flat normal (crisp edges)
    faces_def = ((nrm, side, hw, ht), (side, -nrm, ht, hw), (-nrm, -side, hw, ht), (-side, nrm, ht, hw))
    V, N, Fc = [], [], []
    for fnrm, fdir, half_along, off in faces_def:
        base = len(V)
        for i in range(m):
            for sgn in (-1.0, 1.0):
                V.append(pts[i] + fnrm[i] * off + fdir[i] * half_along * sgn)
                N.append(fnrm[i])
        for i in range(m - 1):
            a, b, c, d = base + 2 * i, base + 2 * i + 1, base + 2 * i + 2, base + 2 * i + 3
            Fc.append((a, c, d))
            Fc.append((a, d, b))
    for end, sgn in ((0, -1.0), (m - 1, 1.0)):
        base = len(V)
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            V.append(pts[end] + side[end] * hw * a + nrm[end] * ht * b)
            N.append(tang[end] * sgn)
        Fc.append((base, base + 1, base + 2))
        Fc.append((base, base + 2, base + 3))
    V, N = np.asarray(V), np.asarray(N)
    Fc = np.asarray(Fc, dtype=np.int64)
    fn = np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]])
    bad = np.einsum("ij,ij->i", fn, N[Fc].sum(axis=1)) < 0
    Fc[bad] = Fc[bad][:, ::-1]
    return Mesh(V.astype(F), Fc, N.astype(F))


def _grid_normals(P: np.ndarray, closed_u: bool) -> np.ndarray:
    rows = P.shape[0]
    if closed_u:
        du = np.roll(P, -1, axis=1) - np.roll(P, 1, axis=1)
    else:
        du = np.gradient(P, axis=1)
    dv = np.gradient(P, axis=0)
    n = np.cross(du, dv)
    ln = np.linalg.norm(n, axis=2, keepdims=True)
    n = n / np.maximum(ln, 1e-12)
    # a row squeezed to a point (a pole) takes the average of the row next to it
    for j in range(rows):
        if np.all(ln[j] < 1e-9):
            k = j + 1 if j + 1 < rows else j - 1
            avg = n[k].mean(axis=0)
            n[j] = avg / max(float(np.linalg.norm(avg)), 1e-12)
    return n


def _grid_faces(rows: int, cols: int, closed_u: bool, offset: int = 0):
    Fc = []
    span = cols if closed_u else cols - 1
    for j in range(rows - 1):
        for i in range(span):
            a = offset + j * cols + i
            b = offset + j * cols + (i + 1) % cols
            c, d = a + cols, b + cols
            Fc.append((a, b, d))
            Fc.append((a, d, c))
    return Fc


def sheet_mesh(P, thickness: float = 0.0, closed_u: bool = True, flip: bool = False) -> Mesh:
    """A surface through a grid of points P (rows x columns x 3; columns wrap round when
    closed_u). With a thickness it becomes a thin closed sheet, its back offset behind the
    front and the open edges sealed, so it looks right from both sides."""
    P = np.asarray(P, dtype=np.float64)
    rows, cols = P.shape[0], P.shape[1]
    n = _grid_normals(P, closed_u) * (-1.0 if flip else 1.0)
    V = [P.reshape(-1, 3)]
    N = [n.reshape(-1, 3)]
    Fc = _grid_faces(rows, cols, closed_u)
    if thickness > 0:
        back = P - n * thickness
        V.append(back.reshape(-1, 3))
        N.append(-n.reshape(-1, 3))
        Fc += [(a, c, b) for a, b, c in _grid_faces(rows, cols, closed_u, rows * cols)]
        # seal the open edges: the first and last rows (unless squeezed to a point), and the
        # first and last columns when the sheet doesn't wrap
        edges = []
        for j in (0, rows - 1):
            if np.ptp(P[j], axis=0).max() > 1e-9:
                edges.append([(j, i) for i in range(cols)] + ([(j, 0)] if closed_u else []))
        if not closed_u:
            edges.append([(j, 0) for j in range(rows)])
            edges.append([(j, cols - 1) for j in range(rows)])
        for edge in edges:
            base = sum(len(v) for v in V)
            front = np.array([P[j, i] for j, i in edge])
            backs = np.array([back[j, i] for j, i in edge])
            # the seal's normal points away from the sheet, along the surface
            mid = P.reshape(-1, 3).mean(axis=0)
            V.append(np.concatenate([front, backs]))
            k = len(edge)
            out = np.zeros((2 * k, 3))
            for q in range(k):
                j, i = edge[q]
                t = front[min(q + 1, k - 1)] - front[max(q - 1, 0)]
                o = np.cross(t, n[j, i])
                if o @ (front[q] - mid) < 0:
                    o = -o
                o /= max(float(np.linalg.norm(o)), 1e-12)
                out[q] = out[q + k] = o
            N.append(out)
            for q in range(k - 1):
                a, b, c, d = base + q, base + q + 1, base + k + q, base + k + q + 1
                Fc.append((a, c, d))
                Fc.append((a, d, b))
    V = np.concatenate(V)
    N = np.concatenate(N)
    Fc = np.asarray(Fc, dtype=np.int64)
    fn = np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]])
    bad = np.einsum("ij,ij->i", fn, N[Fc].sum(axis=1)) < 0
    Fc[bad] = Fc[bad][:, ::-1]
    return Mesh(V.astype(F), Fc, N.astype(F))


def frame_mesh(hx: float, hy: float, profile, crease_deg: float = 35.0) -> Mesh:
    """A picture frame round a hx-by-hy (half size) opening in the XY plane: the moulding
    `profile`, a list of (outward offset from the opening's edge, z) points from the inner edge
    to the outer edge, is carried round all four sides and mitred at the corners. Negative z is
    toward the viewer (the frame hangs on a wall at z = 0)."""
    prof = np.asarray(profile, dtype=np.float64)
    d = np.diff(prof, axis=0)
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-12)
    # the profile's normal in (outward, z): toward the viewer along the face, outward on the
    # outer edge, inward on the inner lip
    en = np.stack([d[:, 1], -d[:, 0]], axis=1)
    cos_c = math.cos(math.radians(crease_deg))
    rows = []  # (offset, z, n_out, n_z)
    n = len(prof)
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
    V, N, Fc = [], [], []
    # each side: its outward direction and the two corners it runs between (counterclockwise)
    sides = (
        (np.array([0.0, -1.0, 0.0]), (-1, -1), (1, -1)),
        (np.array([1.0, 0.0, 0.0]), (1, -1), (1, 1)),
        (np.array([0.0, 1.0, 0.0]), (1, 1), (-1, 1)),
        (np.array([-1.0, 0.0, 0.0]), (-1, 1), (-1, -1)),
    )
    for out, (ax, ay), (bx, by) in sides:
        base = len(V)
        for (off, z), nn in rows:
            for cx, cy in ((ax, ay), (bx, by)):
                V.append((cx * (hx + off), cy * (hy + off), z))
                N.append(out * nn[0] + np.array([0.0, 0.0, nn[1]]))
        for k in range(len(rows) - 1):
            if np.allclose(rows[k][0], rows[k + 1][0]):
                continue
            a, b = base + 2 * k, base + 2 * k + 1
            c, e = a + 2, b + 2
            Fc.append((a, c, e))
            Fc.append((a, e, b))
    V, N = np.asarray(V), np.asarray(N)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    Fc = np.asarray(Fc, dtype=np.int64)
    fn = np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]])
    bad = np.einsum("ij,ij->i", fn, N[Fc].sum(axis=1)) < 0
    Fc[bad] = Fc[bad][:, ::-1]
    return Mesh(V.astype(F), Fc, N.astype(F))


def _orient(points, ccw: bool):
    p = np.asarray(points, dtype=np.float64)
    area = 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))
    if (area > 0) != ccw:
        p = p[::-1].copy()
    return p


def extrude_mesh(outline, z0: float, z1: float, holes=(), R=None, t=(0, 0, 0), crease_deg: float = 35.0) -> Mesh:
    """A prism: a 2D outline (x, y points, with optional holes) carried from z = z0 to z = z1,
    then turned by R and moved by t. Corners sharper than crease_deg shade crisp; gentler turns
    (a curve given as many points) shade smooth."""
    contours = [_orient(outline, True)] + [_orient(h, False) for h in holes]
    cos_crease = math.cos(math.radians(crease_deg))
    V, N, Fc = [], [], []
    for c in contours:
        n = len(c)
        edge = np.roll(c, -1, axis=0) - c  # edge i runs from point i to point i + 1
        en = np.stack([edge[:, 1], -edge[:, 0]], axis=1)
        en /= np.maximum(np.linalg.norm(en, axis=1, keepdims=True), 1e-12)
        for i in range(n):
            j = (i + 1) % n
            corners = []
            # the normal at each end of edge i: shared with the neighbouring edge where the
            # outline turns gently, the edge's own where it turns sharply
            for other in (en[(i - 1) % n], en[j]):
                nn = en[i] + other if float(en[i] @ other) > cos_crease else en[i]
                corners.append(nn / max(float(np.linalg.norm(nn)), 1e-12))
            base = len(V)
            for (px, py), nn in ((c[i], corners[0]), (c[j], corners[1])):
                V.append((px, py, z0))
                N.append((nn[0], nn[1], 0.0))
                V.append((px, py, z1))
                N.append((nn[0], nn[1], 0.0))
            Fc.append((base, base + 2, base + 3))
            Fc.append((base, base + 3, base + 1))
    pts = np.concatenate(contours)
    tri = np.asarray(m3.triangulate([c.astype(np.float64) for c in contours]), dtype=np.int64).reshape(-1, 3)
    for z, sign in ((z0, -1.0), (z1, 1.0)):
        base = len(V)
        for px, py in pts:
            V.append((px, py, z))
            N.append((0.0, 0.0, sign))
        cap = tri + base
        if sign < 0:
            cap = cap[:, ::-1]
        Fc.extend(map(tuple, cap))
    V = np.asarray(V, dtype=np.float64)
    N = np.asarray(N, dtype=np.float64)
    Fc = np.asarray(Fc, dtype=np.int64)
    # wind every face to agree with its normals
    fn = np.cross(V[Fc[:, 1]] - V[Fc[:, 0]], V[Fc[:, 2]] - V[Fc[:, 0]])
    bad = np.einsum("ij,ij->i", fn, N[Fc].sum(axis=1)) < 0
    Fc[bad] = Fc[bad][:, ::-1]
    Rm = np.eye(3) if R is None else np.asarray(R, dtype=np.float64)
    return Mesh((V @ Rm.T + np.asarray(t, dtype=np.float64)).astype(F), Fc, (N @ Rm.T).astype(F))


def sphere_mesh(c, r: float, tol: float = 0.004, R=None) -> Mesh:
    step = 2 * math.acos(max(-1.0, 1 - tol / max(r, tol)))
    rows = int(min(24, max(6, math.ceil(math.pi / max(step, 1e-3)))))
    prof = [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, rows + 1)]
    prof[0], prof[-1] = (0.0, -r), (0.0, r)
    return lathe_mesh(prof, lathe_segments(prof, tol), R, np.asarray(c, dtype=np.float64), 80.0)


def cylinder_mesh(a, b, radius: float, tol: float = 0.004, segments: int | None = None) -> Mesh:
    """A plain closed cylinder from point a to point b."""
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    L = float(np.linalg.norm(b - a))
    prof = [(0.0, 0.0), (radius, 0.0), (radius, L), (0.0, L)]
    y = (b - a) / L
    helper = np.array([1.0, 0, 0]) if abs(y[0]) < 0.9 else np.array([0, 0, 1.0])
    x = np.cross(y, helper)
    x /= np.linalg.norm(x)
    z = np.cross(x, y)
    Rm = np.stack([x, y, z], axis=1)
    return lathe_mesh(prof, segments or lathe_segments(prof, tol), Rm, a)


def arc_points(cx: float, cy: float, r: float, a0: float, a1: float, n: int):
    """Points along a circle arc, angles in degrees (a0 to a1, both ends included)."""
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def rounded_rect(hx: float, hy: float, r: float, n: int = 6, cx: float = 0.0, cy: float = 0.0):
    """A rectangle outline with rounded corners, counterclockwise."""
    pts = []
    for (sx, sy, a0) in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        pts += arc_points(cx + sx * (hx - r), cy + sy * (hy - r), r, a0, a0 + 90, n)
    return pts


def circle(cx: float, cy: float, r: float, n: int = 32):
    return arc_points(cx, cy, r, 0, 360, n + 1)[:-1]


__all__ = ["Solid", "extrude_mesh", "rounded_prism", "band_mesh", "sheet_mesh", "sphere_mesh", "cylinder_mesh", "arc_points", "rounded_rect", "circle", "merge"]
