"""Signed distance shapes for sculpting models in code.

Every shape is a function from points (an N x 3 float32 array) to signed distances (negative
inside), plus an axis-aligned box that holds it. Shapes are combined with plain and smooth
unions, cuts and blends, then turned into triangle meshes by mesher.py.

Coordinates follow Roblox: Y is up and a model faces -Z, so its own right hand is on +X.
Most formulas are Inigo Quilez's (https://iquilezles.org/articles/distfunctions/).
"""

from __future__ import annotations

import math

import numpy as np

F = np.float32


def vec(*xs) -> np.ndarray:
    if len(xs) == 1:
        return np.asarray(xs[0], dtype=F)
    return np.asarray(xs, dtype=F)


def length(v: np.ndarray) -> np.ndarray:
    return np.sqrt(np.einsum("...i,...i->...", v, v))


def normalize(v) -> np.ndarray:
    v = np.asarray(v, dtype=F)
    return v / max(float(np.linalg.norm(v)), 1e-9)


class Shape:
    """A signed distance function with a bounding box (lo, hi)."""

    __slots__ = ("f", "lo", "hi")

    def __init__(self, f, lo, hi):
        self.f = f
        self.lo = vec(lo)
        self.hi = vec(hi)

    def __call__(self, p: np.ndarray) -> np.ndarray:
        return self.f(p)

    # a | b is a hard union, a - b a hard cut, a & b a hard intersection
    def __or__(self, other: "Shape") -> "Shape":
        return union(self, other)

    def __sub__(self, other: "Shape") -> "Shape":
        return cut(self, other)

    def __and__(self, other: "Shape") -> "Shape":
        return intersect(self, other)


# ---------------------------------------------------------------- rotations


def rot_x(deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return vec([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return vec([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(deg: float) -> np.ndarray:
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return vec([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def rot(*mats) -> np.ndarray:
    """Composes rotations: rot(A, B) applies B first, then A."""
    out = np.eye(3, dtype=F)
    for m in mats:
        out = out @ m
    return out.astype(F)


def frame(forward, up) -> np.ndarray:
    """A rotation whose local -Z points along `forward` and local +Y is as close to `up` as it can be."""
    back = -normalize(forward)
    right = np.cross(normalize(up), back)
    right = right / max(float(np.linalg.norm(right)), 1e-9)
    up2 = np.cross(back, right)
    return np.stack([right, up2, back], axis=1).astype(F)


def _box_of_points(pts: np.ndarray):
    return pts.min(axis=0), pts.max(axis=0)


def _corners(lo, hi) -> np.ndarray:
    lo, hi = vec(lo), vec(hi)
    return vec([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])


def place(shape: Shape, R=None, t=(0, 0, 0)) -> Shape:
    """Moves a shape built around the origin: rotate by R (local to world), then move to t."""
    t = vec(t)
    if R is None:
        R = np.eye(3, dtype=F)
    R = vec(R)

    def f(p):
        return shape.f((p - t) @ R)

    lo, hi = _box_of_points(_corners(shape.lo, shape.hi) @ R.T + t)
    return Shape(f, lo, hi)


# ---------------------------------------------------------------- primitives


def sphere(c, r: float) -> Shape:
    c = vec(c)
    return Shape(lambda p: length(p - c) - r, c - r, c + r)


def ellipsoid(c, radii, R=None) -> Shape:
    """An ellipsoid with radii along its own axes, turned by R (local to world)."""
    c, r = vec(c), vec(radii)
    rr = r * r
    if R is None:
        Rm = None
        half = r
    else:
        Rm = vec(R)
        half = np.sqrt(((Rm * r) ** 2).sum(axis=1))

    def f(p):
        q = p - c
        if Rm is not None:
            q = q @ Rm
        k0 = length(q / r)
        k1 = length(q / rr)
        return k0 * (k0 - 1.0) / np.maximum(k1, 1e-6)

    return Shape(f, c - half, c + half)


def round_cone(a, b, ra: float, rb: float) -> Shape:
    """A capsule from a (radius ra) to b (radius rb)."""
    a, b = vec(a), vec(b)
    ba = b - a
    l2 = float(ba @ ba)
    rr = ra - rb
    a2 = l2 - rr * rr
    il2 = 1.0 / l2
    sgn_rr = math.copysign(1.0, rr) if rr != 0 else 0.0

    def f(p):
        pa = p - a
        y = pa @ ba
        z = y - l2
        w = pa * l2 - y[:, None] * ba
        x2 = np.einsum("ij,ij->i", w, w)
        y2 = y * y * l2
        z2 = z * z * l2
        k = sgn_rr * rr * rr * x2
        d_b = np.sqrt(x2 + z2) * il2 - rb
        d_a = np.sqrt(x2 + y2) * il2 - ra
        d_m = (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - ra
        return np.where(np.sign(z) * a2 * z2 > k, d_b, np.where(np.sign(y) * a2 * y2 < k, d_a, d_m))

    m = max(ra, rb)
    return Shape(f, np.minimum(a, b) - m, np.maximum(a, b) + m)


def capsule(a, b, r: float) -> Shape:
    return round_cone(a, b, r, r)


def round_box(c, half, r: float = 0.0, R=None) -> Shape:
    """A box with rounded edges: `half` is half its size, r the edge radius."""
    c, half = vec(c), vec(half)
    inner = half - r
    Rm = None if R is None else vec(R)

    def f(p):
        q = p - c
        if Rm is not None:
            q = q @ Rm
        q = np.abs(q) - inner
        outside = length(np.maximum(q, 0))
        inside = np.minimum(np.max(q, axis=1), 0)
        return outside + inside - r

    if Rm is None:
        return Shape(f, c - half, c + half)
    ext = np.abs(Rm) @ half
    return Shape(f, c - ext, c + ext)


def cylinder(c, radius: float, half_height: float, r: float = 0.0, R=None) -> Shape:
    """An upright cylinder (along its own Y) with rounded rims of radius r."""
    c = vec(c)
    Rm = None if R is None else vec(R)

    def f(p):
        q = p - c
        if Rm is not None:
            q = q @ Rm
        dx = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2) - radius + r
        dy = np.abs(q[:, 1]) - half_height + r
        return np.minimum(np.maximum(dx, dy), 0) + np.sqrt(np.maximum(dx, 0) ** 2 + np.maximum(dy, 0) ** 2) - r

    half = vec(radius, half_height, radius)
    if Rm is None:
        return Shape(f, c - half, c + half)
    ext = np.abs(Rm) @ half
    return Shape(f, c - ext, c + ext)


def cone_frustum(c, half_height: float, r_bottom: float, r_top: float, r: float = 0.0, R=None) -> Shape:
    """A cut cone standing on its own Y axis, radius r_bottom at the bottom and r_top at the top."""
    c = vec(c)
    Rm = None if R is None else vec(R)
    h, r1, r2 = half_height - r, r_bottom - r, r_top - r
    k1 = np.array([r2, h], dtype=F)
    k2 = np.array([r2 - r1, 2.0 * h], dtype=F)
    k2d = float(k2 @ k2)

    def f(p):
        q = p - c
        if Rm is not None:
            q = q @ Rm
        qx = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2)
        qy = q[:, 1]
        cax = qx - np.minimum(qx, np.where(qy < 0, r1, r2))
        cay = np.abs(qy) - h
        t = np.clip(((k1[0] - qx) * k2[0] + (k1[1] - qy) * k2[1]) / k2d, 0, 1)
        cbx = qx - k1[0] + k2[0] * t
        cby = qy - k1[1] + k2[1] * t
        s = np.where((cbx < 0) & (cay < 0), -1.0, 1.0)
        return s * np.sqrt(np.minimum(cax * cax + cay * cay, cbx * cbx + cby * cby)) - r

    m = max(r_bottom, r_top)
    half = vec(m, half_height, m)
    if Rm is None:
        return Shape(f, c - half, c + half)
    ext = np.abs(Rm) @ half
    return Shape(f, c - ext, c + ext)


def torus(c, major: float, minor: float, R=None) -> Shape:
    """A ring lying in its own XZ plane."""
    c = vec(c)
    Rm = None if R is None else vec(R)

    def f(p):
        q = p - c
        if Rm is not None:
            q = q @ Rm
        qx = np.sqrt(q[:, 0] ** 2 + q[:, 2] ** 2) - major
        return np.sqrt(qx * qx + q[:, 1] ** 2) - minor

    half = vec(major + minor, minor, major + minor)
    if Rm is None:
        return Shape(f, c - half, c + half)
    ext = np.abs(Rm) @ half
    return Shape(f, c - ext, c + ext)


def half_space(point, normal) -> Shape:
    """Everything on the side of the plane that `normal` points away from (inside is behind it)."""
    point, n = vec(point), normalize(normal)
    big = 1e4
    return Shape(lambda p: (p - point) @ n, (-big, -big, -big), (big, big, big))


def slab(axis: int, lo: float, hi: float) -> Shape:
    """Everything between two levels along one axis."""
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    big = 1e4
    blo, bhi = [-big] * 3, [big] * 3
    blo[axis], bhi[axis] = lo, hi
    return Shape(lambda p: np.abs(p[:, axis] - mid) - half, blo, bhi)


# ---------------------------------------------------------------- curves


def catmull_rom(points, samples: int = 8) -> np.ndarray:
    """A smooth curve through the given points."""
    pts = [vec(p) for p in points]
    pts = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(samples):
            t = s / samples
            t2, t3 = t * t, t * t * t
            out.append(
                0.5
                * (
                    (2 * p1)
                    + (-p0 + p2) * t
                    + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2
                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t3
                )
            )
    out.append(pts[-2])
    return vec(out)


def tube(points, radii, samples: int = 6, k: float = 0.0) -> Shape:
    """A smooth tube through `points`; radii is one radius or one per point."""
    pts = catmull_rom(points, samples) if len(points) > 2 else vec(points)
    if np.isscalar(radii):
        rs = np.full(len(pts), float(radii), dtype=F)
    else:
        src = np.linspace(0, 1, len(radii))
        rs = np.interp(np.linspace(0, 1, len(pts)), src, np.asarray(radii, dtype=F)).astype(F)
    pieces = [round_cone(pts[i], pts[i + 1], rs[i], rs[i + 1]) for i in range(len(pts) - 1)]
    return blend(pieces, k) if k > 0 else union(*pieces)


# ---------------------------------------------------------------- combining


def union(*shapes: Shape) -> Shape:
    shapes = [s for s in shapes if s is not None]
    if len(shapes) == 1:
        return shapes[0]

    def f(p):
        d = shapes[0].f(p)
        for s in shapes[1:]:
            d = np.minimum(d, s.f(p))
        return d

    lo = np.min([s.lo for s in shapes], axis=0)
    hi = np.max([s.hi for s in shapes], axis=0)
    return Shape(f, lo, hi)


def _smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h - k * h * (1 - h)


def _smax(a, b, k):
    return -_smin(-a, -b, k)


def blend(shapes, k: float) -> Shape:
    """A smooth union: k is how wide (in studs) the fillets between shapes are."""
    shapes = [s for s in shapes if s is not None]
    if len(shapes) == 1:
        return shapes[0]

    def f(p):
        d = shapes[0].f(p)
        for s in shapes[1:]:
            d = _smin(d, s.f(p), k)
        return d

    lo = np.min([s.lo for s in shapes], axis=0) - k
    hi = np.max([s.hi for s in shapes], axis=0) + k
    return Shape(f, lo, hi)


def blend2(a: Shape, b: Shape, k: float) -> Shape:
    return blend([a, b], k)


def cut(a: Shape, b: Shape, k: float = 0.0) -> Shape:
    """a with b carved out of it (smoothly when k > 0)."""
    if k > 0:
        return Shape(lambda p: _smax(a.f(p), -b.f(p), k), a.lo, a.hi)
    return Shape(lambda p: np.maximum(a.f(p), -b.f(p)), a.lo, a.hi)


def intersect(a: Shape, b: Shape, k: float = 0.0) -> Shape:
    lo, hi = np.maximum(a.lo, b.lo), np.minimum(a.hi, b.hi)
    if k > 0:
        return Shape(lambda p: _smax(a.f(p), b.f(p), k), lo, hi)
    return Shape(lambda p: np.maximum(a.f(p), b.f(p)), lo, hi)


def inflate(a: Shape, r: float) -> Shape:
    """Grows (r > 0) or shrinks (r < 0) a shape evenly."""
    return Shape(lambda p: a.f(p) - r, a.lo - max(r, 0), a.hi + max(r, 0))


def shell(a: Shape, thickness: float) -> Shape:
    """A hollow skin of the given thickness around a's surface."""
    t = thickness / 2
    return Shape(lambda p: np.abs(a.f(p)) - t, a.lo - t, a.hi + t)


def mirror_x(a: Shape) -> Shape:
    """Copies a shape built on the +X side to the -X side too."""

    def f(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        return a.f(q)

    lo = a.lo.copy()
    hi = a.hi.copy()
    m = max(abs(float(lo[0])), abs(float(hi[0])))
    lo[0], hi[0] = -m, m
    return Shape(f, lo, hi)


def displace(a: Shape, fn, amount: float) -> Shape:
    """Adds a bumpy offset fn(p) (in -1..1) times amount to a's distance."""
    return Shape(lambda p: a.f(p) + amount * fn(p), a.lo - abs(amount), a.hi + abs(amount))


def bumps(freq: float, seed: int = 0):
    """A smooth, cheap pseudo-noise in -1..1 made of a few crossed sine waves."""
    rng = np.random.default_rng(seed)
    dirs = rng.normal(size=(5, 3)).astype(F)
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    phases = rng.uniform(0, 2 * math.pi, size=5).astype(F)
    scales = (freq * rng.uniform(0.7, 1.3, size=5)).astype(F)

    def fn(p):
        s = np.zeros(len(p), dtype=F)
        for d, ph, sc in zip(dirs, phases, scales):
            s += np.sin((p @ d) * sc + ph)
        return s / 5 * 1.6

    return fn
