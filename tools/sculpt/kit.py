"""Shared helpers for sculpting characters and props: surface probes, hands, stars, tubes."""

from __future__ import annotations

import math

import numpy as np

from sdf import (
    F,
    Shape,
    blend,
    capsule,
    frame,
    normalize,
    place,
    round_box,
    round_cone,
    vec,
)


def surface_hit(shape: Shape, origin, direction, max_dist: float = 4.0, step: float = 0.01) -> np.ndarray:
    """Walks from `origin` along `direction` and returns the first point on the shape's surface."""
    o, d = vec(origin), normalize(direction)
    ts = np.arange(0.0, max_dist, step, dtype=F)
    pts = o + ts[:, None] * d
    vals = shape.f(pts)
    inside = np.nonzero(vals <= 0)[0]
    if len(inside) == 0:
        raise ValueError(f"no surface from {origin} along {direction}")
    i = int(inside[0])
    lo, hi = float(ts[max(i - 1, 0)]), float(ts[i])
    for _ in range(30):
        mid = (lo + hi) / 2
        if float(shape.f((o + mid * d)[None, :])[0]) > 0:
            lo = mid
        else:
            hi = mid
    return (o + hi * d).astype(F)


def exit_point(shape: Shape, origin, direction, max_dist: float = 2.0, step: float = 0.002) -> np.ndarray:
    """From a point inside the shape, walks along `direction` to where it leaves the surface."""
    o, d = vec(origin), normalize(direction)
    ts = np.arange(0.0, max_dist, step, dtype=F)
    vals = shape.f(o + ts[:, None] * d)
    out = np.nonzero(vals > 0)[0]
    if len(out) == 0:
        raise ValueError(f"never left the shape from {origin} along {direction}")
    i = int(out[0])
    lo, hi = float(ts[max(i - 1, 0)]), float(ts[i])
    for _ in range(30):
        mid = (lo + hi) / 2
        if float(shape.f((o + mid * d)[None, :])[0]) > 0:
            hi = mid
        else:
            lo = mid
    return (o + lo * d).astype(F)


def front_z(shape: Shape, x: float, y: float) -> float:
    """z of the shape's front surface (facing -Z) at (x, y)."""
    return float(surface_hit(shape, (x, y, -4.0), (0, 0, 1), 8.0)[2])


def back_z(shape: Shape, x: float, y: float) -> float:
    return float(surface_hit(shape, (x, y, 4.0), (0, 0, -1), 8.0)[2])


def surface_normal(shape: Shape, p, eps: float = 0.005) -> np.ndarray:
    p = vec(p)
    g = np.zeros(3, dtype=F)
    for a in range(3):
        d = np.zeros(3, dtype=F)
        d[a] = eps
        g[a] = float(shape.f((p + d)[None, :])[0] - shape.f((p - d)[None, :])[0])
    return normalize(g)


def axis_to(d) -> np.ndarray:
    """A rotation that turns local +Y onto direction d."""
    d = normalize(d)
    helper = vec(1, 0, 0) if abs(float(d[0])) < 0.9 else vec(0, 0, 1)
    x = np.cross(d, helper)
    x = x / np.linalg.norm(x)
    z = np.cross(x, d)
    return np.stack([x, d, z], axis=1).astype(F)


def flip_x(a: Shape) -> Shape:
    """Mirror image of a shape across the YZ plane."""
    m = vec(-1, 1, 1)

    def f(p):
        return a.f(p * m)

    lo = vec(-a.hi[0], a.lo[1], a.lo[2])
    hi = vec(-a.lo[0], a.hi[1], a.hi[2])
    return Shape(f, lo, hi)


# ---------------------------------------------------------------- hands


def _bend(d, axis, deg):
    """Rotates vector d about `axis` by deg (Rodrigues)."""
    d, k = vec(d), normalize(axis)
    a = math.radians(deg)
    return (d * math.cos(a) + np.cross(k, d) * math.sin(a) + k * float(k @ d) * (1 - math.cos(a))).astype(F)


def hand_local(curl: float = 20.0, thumb: float = 20.0, spread: float = 6.0, chub: float = 1.0) -> Shape:
    """A right hand at the origin: wrist at 0, fingers along -Z, back of the hand facing +Y, thumb on -X.

    curl bends every finger joint toward the palm (degrees); thumb swings the thumb across the palm.
    """
    pieces = [
        round_box((0, 0, -0.17), (0.155 * chub, 0.072 * chub, 0.165), 0.068 * chub),
        capsule((0, -0.005, 0.07), (0, -0.005, -0.08), 0.118 * chub),
    ]
    fingers = [(-0.108, 0.235, -4), (-0.036, 0.262, -1.5), (0.036, 0.25, 1.5), (0.105, 0.205, 4)]
    for fx, flen, fan in fingers:
        base = vec(fx * chub, 0.005, -0.3)
        d = _bend(vec(0, 0, -1), vec(0, 1, 0), fan * spread / 6)
        r0 = 0.054 * chub
        pts = [base]
        lens = [flen * 0.46, flen * 0.32, flen * 0.26]
        cur = d
        for seg in lens:
            cur = _bend(cur, vec(1, 0, 0), curl)
            pts.append(pts[-1] + cur * seg)
        for i in range(3):
            pieces.append(round_cone(pts[i], pts[i + 1], r0 * (1 - 0.06 * i), r0 * (1 - 0.06 * (i + 1))))
    # thumb: from the heel of the palm, out to the side and forward, swinging over the palm as `thumb` grows
    tb = vec(-0.12 * chub, -0.03, -0.09)
    td = normalize(vec(-0.62, -0.28, -0.73))
    td = _bend(td, vec(0, 0, -1), -thumb * 0.6)
    td = _bend(td, vec(0, 1, 0), -thumb * 0.5)
    t1 = tb + td * 0.15
    td2 = _bend(td, vec(0, 1, 0), -thumb * 0.5)
    t2 = t1 + td2 * 0.12
    pieces += [
        round_cone(tb, t1, 0.072 * chub, 0.062 * chub),
        round_cone(t1, t2, 0.062 * chub, 0.055 * chub),
    ]
    return blend(pieces, 0.035)


def hand(wrist, forward, back, side: str, **kw) -> Shape:
    """A hand whose fingers point along `forward` with the back of the hand facing `back`.

    side is "R" or "L"; a left hand is the mirror image of a right one.
    """
    R = frame(forward, back)
    local = hand_local(**kw)
    if side == "L":
        # mirror the hand, then place it with the same frame mirrored back so forward/back still hold
        local = flip_x(local)
    return place(local, R, wrist)


def hand_point(wrist, forward, back, local) -> np.ndarray:
    """Where a point given in the hand's own frame ends up."""
    R = frame(forward, back)
    return (vec(wrist) + R @ vec(local)).astype(F)


# ---------------------------------------------------------------- flat shapes


def star2d(px, py, r: float, inner: float) -> np.ndarray:
    """Signed distance to a five-pointed star in 2D (point up), radius r, inner radius ratio."""
    # Inigo Quilez's sdStar with m = 2 + inner * (n - 2): 0 is spiky, 1 a pentagon
    n = 5
    an = math.pi / n
    m = 2.0 + inner * (n - 2.0)
    en = math.pi / m
    acs = (math.cos(an), math.sin(an))
    ecs = (math.cos(en), math.sin(en))
    ang = np.arctan2(px, py)  # angle from +Y so a point is straight up
    bn = np.mod(ang, 2 * an) - an
    rad = np.sqrt(px * px + py * py)
    qx = rad * np.cos(bn)
    qy = rad * np.abs(np.sin(bn))
    qx = qx - r * acs[0]
    qy = qy - r * acs[1]
    t = np.clip(-(qx * ecs[0] + qy * ecs[1]), 0.0, r * acs[1] / ecs[1])
    qx = qx + ecs[0] * t
    qy = qy + ecs[1] * t
    return np.sqrt(qx * qx + qy * qy) * np.sign(qx)


def star(c, normal, up, r: float, inner: float, thickness: float, round_r: float = 0.012) -> Shape:
    """A puffy five-pointed star facing along `normal`."""
    R = frame(-normalize(normal), up)  # local -Z is -normal, so local +Z faces out
    c = vec(c)
    half = thickness / 2

    def f(p):
        q = (p - c) @ R
        d2 = star2d(q[:, 0], q[:, 1], r - round_r, inner) - round_r
        dz = np.abs(q[:, 2]) - half
        return np.minimum(np.maximum(d2, dz), 0) + np.sqrt(np.maximum(d2, 0) ** 2 + np.maximum(dz, 0) ** 2)

    ext = np.abs(R) @ vec(r, r, half)
    return Shape(f, c - ext, c + ext)


def on_surface(base: Shape, region, depth_out: float, depth_in: float = 0.02, k: float = 0.012) -> Shape:
    """A patch that hugs base's surface, `depth_out` thick, limited to region (a 2D-ish Shape).

    Used for pockets, ties, badges and the like: they follow the body's curves exactly.
    """
    lo_in = -depth_in

    def f(p):
        d = base.f(p)
        layer = np.maximum(d - depth_out, lo_in - d)
        return smax(layer, region.f(p), k)

    lo = np.maximum(base.lo - depth_out, region.lo)
    hi = np.minimum(base.hi + depth_out, region.hi)
    return Shape(f, lo, hi)


def smax(a, b, k):
    h = np.clip(0.5 - 0.5 * (b - a) / k, 0.0, 1.0)
    return b * (1 - h) + a * h + k * h * (1 - h)


def prism_xy(x0: float, x1: float, y0: float, y1: float, z0: float = -9.0, z1: float = 9.0, r: float = 0.02) -> Shape:
    """A rounded rectangle in X/Y running through Z: a cookie cutter for front details."""
    c = vec((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
    return round_box(c, ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), r)


def region(fn, lo, hi) -> Shape:
    return Shape(fn, lo, hi)
