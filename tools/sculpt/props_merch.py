"""Gift shop merchandise and the shelves it is stocked on, sculpted.

Each product is its own small model; the game places copies along the shelves and tints some
parts for variety. Every model stands on y = 0 and faces -Z (the shopper's side). Exact solids
(csg.py) give the crisp cheese holes and rounded edges; cloth and ribbons are thin sheets.
"""

from __future__ import annotations

import math

import numpy as np

from csg import (
    Solid,
    arc_points,
    band_mesh,
    circle,
    cylinder_mesh,
    extrude_mesh,
    rounded_prism,
    rounded_rect,
    sheet_mesh,
    sphere_mesh,
)
from model import Sculpt
from palette import (
    BLACK,
    BRASS,
    CHEESE,
    CREAM,
    GLASS,
    PINK,
    RED,
    RED_DARK,
    RIND,
    SKY,
    TEAL,
    TEAL_DARK,
    WAX,
    WHITE,
    WOOD,
    WOOD_DARK,
    WOOD_LIGHT,
)
from sdf import blend, capsule, ellipsoid, fillet, rot_x, rot_y, rot_z, sphere, union

SPREAD = (255, 216, 120)
CRACKER = (226, 170, 92)
FUR = (168, 168, 178)
FUR_PINK = (244, 160, 172)
SALAMI = (150, 58, 52)
TWINE = (236, 222, 190)
PAPER = (250, 240, 214)
SNOW = (246, 250, 255)

# Steps round a small turned product. Dozens of copies stand on the shelves, so they stay light.
SEG = 12


# ------------------------------------------------------------------ cheese wedges


def wedge_parts(radius: float, height: float, angle: float = 44.0, rind: float = 0.06, round_r: float = 0.03, seed: int = 0, holes: int = 6, at=(0.0, 0.0, 0.0), yaw: float = 0.0):
    """A wedge cut from a wheel, lying flat with its point toward +X and its rind toward -X,
    standing on y = 0 and centred on x = 0 (then turned by yaw degrees and moved to `at`).
    Holes are bitten into the cut faces and the top. Returns the (cheese, rind) meshes."""
    half = angle / 2
    apex = radius * 0.5
    outline = [(apex, 0.0)] + arc_points(apex, 0.0, radius, 180 - half, 180 + half, 20)
    R = rot_x(-90)  # outline (x, y) -> world (x, -z); the prism's depth runs up world y
    wedge = rounded_prism(outline, 0.0, height, round_r, R=R, segments=8 if radius > 0.4 else 6)
    inner = Solid.of(cylinder_mesh((apex, -1.0, 0.0), (apex, height + 1.0, 0.0), radius - rind, segments=max(20, int(radius * 70))))

    rng = np.random.default_rng(seed)
    spheres = []
    # where the holes go: on the two cut faces and on the top, kept away from the edges
    for k in range(holes):
        r = radius * rng.uniform(0.09, 0.15)
        d = radius * rng.uniform(0.3, 0.82)
        where = k % 3
        if where == 2:  # a crater in the top
            a = math.radians(180 + rng.uniform(-half * 0.55, half * 0.55))
            x, z = apex + d * math.cos(a), -d * math.sin(a)
            spheres.append(((x, height + r * 0.35, z), r))
            continue
        a = math.radians(180 - half if where == 0 else 180 + half)
        px, pz = apex + d * math.cos(a), -d * math.sin(a)
        # push the centre out through the face, so the sphere bites a round crater
        n = np.array([math.sin(a), 0.0, math.cos(a)])
        inside = np.array([apex - radius * 0.5, 0.0, 0.0])
        if float(n @ (inside - np.array([px, 0.0, pz]))) > 0:
            n = -n
        y = height * rng.uniform(0.3, 0.7)
        c = np.array([px, y, pz]) + n * r * 0.35
        spheres.append((tuple(c), r))
    hole = Solid.union_all([Solid.of(sphere_mesh(c, r, tol=max(0.002, 0.008 * radius))) for c, r in spheres])
    cheese = ((wedge & inner) - hole).mesh()
    rind_m = ((wedge - inner) - hole).mesh()
    out = []
    Ry = rot_y(yaw)
    for m in (cheese, rind_m):
        m.verts[:] = (m.verts.astype(np.float64) @ Ry.T + np.asarray(at)).astype(m.verts.dtype)
        m.normals[:] = (m.normals.astype(np.float64) @ Ry.T).astype(m.normals.dtype)
        out.append(m)
    return out[0], out[1]


def cheese_wedge() -> Sculpt:
    """A shop wedge of cheese with bitten-in holes and an orange rind."""
    s = Sculpt()
    cheese, rind = wedge_parts(0.72, 0.46, seed=4, holes=6)
    s.mesh("Cheese", CHEESE, cheese)
    s.mesh("Rind", RIND, rind)
    return s


# ------------------------------------------------------------------ spreads


def _cloth_cover(lid_r: float, top: float, pinch_y: float, hem_y: float, hem_r: float, folds: int = 7, cols: int = 30):
    """A cloth disc draped over a jar lid and tied under it, its hem flaring out in soft folds.
    Returns the grid of points for sheet_mesh."""
    prof = np.array(
        [
            (0.0, top),
            (lid_r * 0.6, top),
            (lid_r * 0.93, top - 0.01),
            (lid_r + 0.012, top - 0.045),
            (lid_r + 0.012, pinch_y + 0.05),
            (lid_r - 0.02, pinch_y),
            ((lid_r + hem_r) / 2, (pinch_y + hem_y) / 2 + 0.01),
            (hem_r, hem_y),
        ]
    )
    # resample the profile evenly, with a little more care round the turns
    seg = np.linalg.norm(np.diff(prof, axis=0), axis=1)
    t = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
    tv = np.linspace(0, 1, 7)
    r_of = np.interp(tv, t, prof[:, 0])
    y_of = np.interp(tv, t, prof[:, 1])
    pinch_t = t[5]
    th = np.linspace(0, 2 * math.pi, cols, endpoint=False)
    P = np.zeros((len(tv), cols, 3))
    for j, v in enumerate(tv):
        a = max(0.0, (v - pinch_t) / (1 - pinch_t)) if v > pinch_t else 0.0
        wave = np.sin(folds * th + 0.4)
        r = r_of[j] + 0.028 * a * wave
        y = y_of[j] + 0.03 * a * np.cos(folds * th + 0.4)
        P[j, :, 0] = r * np.cos(th)
        P[j, :, 1] = y
        P[j, :, 2] = r * np.sin(th)
    return P


def spread_jar() -> Sculpt:
    """A jar of cheese spread with a cloth cover tied on with string and a white label."""
    s = Sculpt()
    body = fillet(
        [(0, 0), (0.32, 0), (0.34, 0.05), (0.34, 0.6), (0.3, 0.69), (0.28, 0.72), (0.28, 0.8), (0, 0.8)],
        [0, 0.035, 0.02, 0.04, 0.03, 0.01, 0.01, 0],
        2,
    )
    s.lathe("Spread", SPREAD, body, segments=SEG)
    s.lathe("Label", WHITE, [(0.336, 0.17), (0.348, 0.17), (0.348, 0.5), (0.336, 0.5)], segments=SEG)
    # a little cheese on the label's front
    tri = [(-0.1, -0.06), (0.1, -0.06), (0.02, 0.07)]
    s.mesh("Emblem", RIND, extrude_mesh(tri, -0.006, 0.006, R=rot_y(0), t=(0, 0.33, -0.352)))
    # the lid under the cloth (just its edge shows) and the cloth itself
    s.lathe("Cloth", RED, [(0, 0.78), (0.3, 0.78), (0.3, 0.94), (0, 0.94)], segments=SEG)
    s.mesh("Cloth", RED, sheet_mesh(_cloth_cover(0.3, 0.955, 0.75, 0.62, 0.37, cols=14), thickness=0.012))
    s.ring("String", TWINE, (0, 0.752, 0), 0.284, 0.013, tol=0.02)
    return s


def cracker_box() -> Sculpt:
    """A box of crackers with a big cracker-and-cheese picture on the front."""
    s = Sculpt()
    s.box("Box", (70, 120, 200), (0, 0.575, 0), (0.42, 0.575, 0.16), 0.03, tol=0.012)
    s.box("Stripe", WHITE, (0, 1.0, -0.158), (0.39, 0.075, 0.006), 0.004)
    s.box("Stripe", WHITE, (0, 0.1, -0.158), (0.39, 0.04, 0.006), 0.004)
    # the cracker: a crimped disc with docking holes
    pts = []
    n = 16
    for k in range(n * 2):
        a = 2 * math.pi * k / (n * 2)
        rr = 0.26 + 0.012 * math.cos(n * a)
        pts.append((rr * math.cos(a), rr * math.sin(a)))
    disc = Solid.of(extrude_mesh(pts, -0.02, 0.02, t=(0, 0.52, -0.17)))
    docks = Solid.union_all(
        [Solid.of(sphere_mesh((0.13 * math.cos(a), 0.52 + 0.13 * math.sin(a), -0.198), 0.022, tol=0.009)) for a in np.linspace(0, 2 * math.pi, 4, endpoint=False)]
        + [Solid.of(sphere_mesh((0, 0.52, -0.198), 0.022, tol=0.009))]
    )
    s.mesh("Cracker", CRACKER, (disc - docks).mesh())
    # a slice of cheese draped on it, corner down
    sq = rounded_rect(0.13, 0.13, 0.025, 3)
    s.mesh("Slice", CHEESE, extrude_mesh(sq, -0.007, 0.007, R=rot_z(45 + 8), t=(0.08, 0.6, -0.198)))
    return s


def sauce_bottle() -> Sculpt:
    """A squeezy bottle of cheese sauce with a pointy cap."""
    s = Sculpt()
    body = fillet([(0, 0), (0.15, 0), (0.17, 0.04), (0.17, 0.48), (0.11, 0.6), (0.07, 0.64), (0, 0.64)], [0, 0.03, 0.02, 0.06, 0.04, 0.01, 0], 2)
    s.lathe("Sauce", (250, 176, 40), body, segments=SEG)
    s.lathe("Label", WHITE, [(0.166, 0.12), (0.178, 0.12), (0.178, 0.38), (0.166, 0.38)], segments=SEG)
    cap = fillet([(0, 0.6), (0.085, 0.6), (0.085, 0.7), (0.03, 0.86), (0.012, 0.9), (0, 0.9)], [0, 0.01, 0.02, 0.02, 0.008, 0], 2)
    s.lathe("Cap", RED, cap, segments=SEG)
    return s


# ------------------------------------------------------------------ gifts


def _bow(s: Sculpt, part: str, color, top, size: float = 1.0, yaw: float = 25.0):
    """A ribbon bow sitting on a box top at `top`: two loops, two tails and a knot."""
    top = np.asarray(top, dtype=np.float64)
    Ry = rot_y(yaw)
    w, th = 0.1 * size, 0.022 * size
    for side in (-1, 1):
        # a teardrop loop standing up and leaning out to one side
        loop2d = [(0.0, 0.02), (0.12, 0.13), (0.27, 0.15), (0.3, 0.07), (0.17, 0.01), (0.0, 0.02)]
        pts, ups = [], []
        cx, cy = 0.17, 0.08
        for a, b in loop2d:
            p = np.array([side * a * size, b * size + 0.01, 0.0])
            q = Ry @ p + top
            pts.append(q)
            ups.append(Ry @ np.array([side * (a - cx), b - cy, 0.0]))
        s.mesh(part, color, band_mesh(pts, w, th, ups, samples=3))
        # a tail lying on the lid
        tail = [np.array([0.0, 0.012, 0.0]), np.array([side * 0.1, 0.006, -0.12]), np.array([side * 0.16, 0.004, -0.26])]
        s.mesh(part, color, band_mesh([Ry @ (p * size) + top for p in tail], w * 0.9, th, (0, 1, 0), samples=1))
    s.box(part, color, top + np.array([0, 0.045 * size, 0]), (0.055 * size, 0.045 * size, 0.06 * size), 0.025 * size, R=Ry, tol=0.015)


def gift_box(hx: float = 0.42, hy: float = 0.4, hz: float = 0.42) -> Sculpt:
    """A wrapped present: a box with an overhanging lid, a ribbon both ways and a bow on top."""
    s = Sculpt()
    H = 2 * hy
    lid = min(0.1, hy * 0.3)
    s.box("Box", RED, (0, (H - lid * 0.6) / 2, 0), (hx, (H - lid * 0.6) / 2, hz), 0.03, tol=0.012)
    s.box("Box", RED, (0, H - lid / 2, 0), (hx + 0.025, lid / 2, hz + 0.025), 0.025, tol=0.012)
    w = 0.07
    body_h = (H - lid * 0.6) / 2
    s.box("Ribbon", CHEESE, (0, body_h, 0), (w, body_h, hz + 0.008), 0.0)
    s.box("Ribbon", CHEESE, (0, body_h, 0), (hx + 0.008, body_h, w), 0.0)
    s.box("Ribbon", CHEESE, (0, H - lid / 2, 0), (w, lid / 2 + 0.006, hz + 0.033), 0.0)
    s.box("Ribbon", CHEESE, (0, H - lid / 2, 0), (hx + 0.033, lid / 2 + 0.006, w), 0.0)
    _bow(s, "Ribbon", CHEESE, (0, H + 0.004, 0), size=min(hx, hz) / 0.42)
    return s


def gift_basket() -> Sculpt:
    """A wicker gift basket with a handle and a bow, packed with a cheese wedge, two waxed mini
    wheels, a salami and a jar of spread on crinkly paper."""
    s = Sculpt()
    rx, rz = 0.78, 0.5
    sec = [(rx * math.cos(a), rz * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
    rows = []
    for k in range(13):
        y = 0.02 + 0.04 * k
        flare = 0.86 + 0.14 * (k / 12)
        rows.append((y, flare * (1.0 if k % 2 == 0 else 0.982)))
    s.loft("Wicker", WOOD_LIGHT, sec, rows)
    s.loft("Wicker", WOOD_LIGHT, sec, [(0.0, 0.84), (0.03, 0.86)])
    rim = [(rx * 1.005 * math.cos(a), 0.51, rz * 1.005 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40)]
    s.rope("Wicker", WOOD_LIGHT, rim, 0.04, sides=8, samples=1)
    # upright stakes woven through the bands
    for a in np.linspace(0, 2 * math.pi, 22, endpoint=False):
        pts = []
        for y in (0.03, 0.49):
            sc = 0.86 + 0.14 * ((y - 0.02) / 0.48) + 0.012
            pts.append((rx * sc * math.cos(a), y, rz * sc * math.sin(a)))
        s.cyl("Cane", WOOD, pts[0], pts[1], 0.017, r=0.0, tol=0.006, cap_a=False, cap_b=False)
    # the handle: an arch from side to side, wrapped round with darker cane
    arch = [(-0.66, 0.48, 0.0), (-0.6, 0.82, 0.0), (-0.32, 1.1, 0.0), (0.0, 1.17, 0.0), (0.32, 1.1, 0.0), (0.6, 0.82, 0.0), (0.66, 0.48, 0.0)]
    ups = [np.array(p) - np.array([0, 0.5, 0]) for p in arch]
    s.mesh("Wicker", WOOD_LIGHT, band_mesh(arch, 0.1, 0.045, ups, samples=5))
    # crinkly paper filling
    s.loft("Paper", PAPER, [(rx * 0.97 * math.cos(a) * (1 + 0.03 * math.sin(9 * a)), rz * 0.97 * math.sin(a) * (1 + 0.03 * math.sin(9 * a))) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], [(0.45, 1.0), (0.56, 0.95), (0.6, 0.7)])

    # what's in it
    cheese, rind = wedge_parts(0.55, 0.34, seed=11, holes=4, at=(-0.18, 0.52, -0.1), yaw=-20)
    # tip the wedge up so it leans on the handle
    for m in (cheese, rind):
        piv = np.array([-0.18, 0.52, -0.1])
        Rt = rot_z(-18) @ rot_x(-12)
        m.verts[:] = ((m.verts.astype(np.float64) - piv) @ Rt.T + piv).astype(m.verts.dtype)
        m.normals[:] = (m.normals.astype(np.float64) @ Rt.T).astype(m.normals.dtype)
    s.mesh("Cheese", CHEESE, cheese)
    s.mesh("Rind", RIND, rind)
    wheel = fillet([(0, 0), (0.24, 0), (0.24, 0.2), (0, 0.2)], [0, 0.06, 0.06, 0], 5)
    label = [(0, 0.195), (0.12, 0.195), (0.12, 0.212), (0, 0.212)]
    for part, col, at, R in (
        ("WaxRed", WAX, (0.22, 0.62, 0.2), rot_y(-20) @ rot_x(-68)),
        ("WaxBlack", (44, 44, 50), (0.46, 0.55, 0.0), rot_y(30) @ rot_x(-60)),
    ):
        s.lathe(part, col, wheel, at=at, R=R, tol=0.014)
        s.lathe("Labels", CREAM, label, at=at, R=R, tol=0.014)
    # a salami with a string tie
    s.tube("Salami", SALAMI, (-0.48, 0.66, 0.22), (0.12, 0.74, 0.26), 0.1)
    s.ring("Twine", TWINE, (0.17, 0.745, 0.262), 0.06, 0.012, R=rot_z(90 - 8))
    s.rope("Twine", TWINE, [(0.24, 0.75, 0.262), (0.3, 0.72, 0.27), (0.34, 0.66, 0.3)], 0.012, sides=6)
    # a small jar of spread at the back
    jar = fillet([(0, 0), (0.16, 0), (0.17, 0.03), (0.17, 0.3), (0.14, 0.36), (0.14, 0.4), (0, 0.4)], [0, 0.02, 0.01, 0.03, 0.01, 0.005, 0], 3)
    s.lathe("Spread", SPREAD, jar, at=(-0.05, 0.5, 0.26))
    s.lathe("Lid", RED, fillet([(0, 0.38), (0.155, 0.38), (0.155, 0.47), (0, 0.47)], [0, 0.01, 0.015, 0], 3), at=(-0.05, 0.5, 0.26))
    _bow(s, "Bow", RED, (0.0, 1.19, 0.0), size=1.0, yaw=0)
    return s


# ------------------------------------------------------------------ mini wheels


def mini_wheel() -> Sculpt:
    """A little waxed cheese wheel with a paper label on top."""
    s = Sculpt()
    s.lathe("Wax", WAX, fillet([(0, 0), (0.4, 0), (0.4, 0.34), (0, 0.34)], [0, 0.09, 0.09, 0], 3), segments=SEG)
    s.lathe("Label", CREAM, [(0, 0.33), (0.2, 0.33), (0.2, 0.348), (0, 0.348)], segments=SEG)
    return s


# ------------------------------------------------------------------ souvenirs


def cheese_mug() -> Sculpt:
    """A cheese-yellow mug with orange holes printed round it and a chunky handle."""
    s = Sculpt()
    prof = fillet(
        [(0, 0), (0.25, 0), (0.27, 0.06), (0.275, 0.55), (0.225, 0.55), (0.215, 0.09), (0, 0.09)],
        [0, 0.03, 0.02, 0.018, 0.018, 0.03, 0],
        3,
    )
    from mesher import lathe_mesh, lathe_segments

    mug = Solid.of(lathe_mesh(prof, lathe_segments(prof, 0.013), None, np.zeros(3)))
    rng = np.random.default_rng(5)
    spots = []
    for k in range(8):
        a = 2 * math.pi * k / 8 + rng.uniform(-0.15, 0.15)
        y = 0.15 + 0.32 * ((k * 3) % 8) / 8 + rng.uniform(-0.02, 0.02)
        if math.cos(a) > 0.8:  # keep the handle side clear
            continue
        r = rng.uniform(0.06, 0.085)
        spots.append(Solid.of(sphere_mesh((0.3 * math.cos(a), y, 0.3 * math.sin(a)), r, tol=0.01)))
    paint = Solid.union_all(spots)
    s.mesh("Mug", CHEESE, (mug - paint).mesh())
    s.mesh("Spots", RIND, (mug & paint).mesh())
    s.ring("Mug", CHEESE, (0.3, 0.3, 0), 0.13, 0.036, R=rot_x(90), tol=0.014)
    return s


def snow_globe() -> Sculpt:
    """A snow globe: a wooden base with a brass band, and a glass dome over a tiny cheese
    wedge standing in the snow."""
    s = Sculpt()
    base = fillet([(0, 0), (0.3, 0), (0.3, 0.07), (0.26, 0.12), (0.23, 0.21), (0, 0.21)], [0, 0.02, 0.02, 0.03, 0.01, 0], 4)
    s.lathe("Base", WOOD_DARK, base, segments=SEG)
    s.lathe("Band", BRASS, [(0.3, 0.075), (0.31, 0.08), (0.31, 0.105), (0.29, 0.11)], segments=SEG, reflectance=0.2)
    s.lathe("Snow", SNOW, fillet([(0, 0.2), (0.22, 0.2), (0.2, 0.24), (0, 0.27)], [0, 0.01, 0.03, 0], 3), segments=SEG)
    tri = [(0.09, 0.0), (-0.07, -0.055), (-0.07, 0.055)]
    s.mesh("Cheese", CHEESE, extrude_mesh(tri, 0.0, 0.09, R=rot_x(-90) @ rot_z(0), t=(0.0, 0.25, 0.0)))
    rng = np.random.default_rng(1)
    for _ in range(6):
        a, h, d = rng.uniform(0, 2 * math.pi), rng.uniform(0.3, 0.62), rng.uniform(0.05, 0.18)
        s.lathe("Snow", SNOW, [(0, -0.018), (0.018, 0), (0, 0.018)], at=(d * math.cos(a), h, d * math.sin(a)), segments=5)
    glass = [(0.26 * math.cos(a), 0.44 + 0.26 * math.sin(a)) for a in np.linspace(-math.pi / 2 + 0.75, math.pi / 2, 11)]
    glass[-1] = (0.0, 0.7)
    s.lathe("Glass", GLASS, [(0.0, 0.25)] + glass, segments=SEG)
    s.style("Glass", transparency=0.65, reflectance=0.25)
    return s


def plush_mouse() -> Sculpt:
    """A soft toy mouse sitting up, with big round ears, a pink nose and a tail curled round."""
    s = Sculpt()
    body = ellipsoid((0, 0.29, 0.02), (0.25, 0.29, 0.23))
    head = sphere((0, 0.66, -0.02), 0.2)
    snout = ellipsoid((0, 0.62, -0.19), (0.1, 0.085, 0.11))
    feet = [ellipsoid((x, 0.05, -0.15), (0.075, 0.05, 0.1)) for x in (-0.12, 0.12)]
    arms = [capsule((x, 0.42, -0.1), (x * 0.45, 0.3, -0.21), 0.055) for x in (-0.19, 0.19)]
    fur = blend([body, head, snout] + feet + arms, 0.05)
    s.add("Fur", FUR, fur, h=0.012, tris=1000)
    for x in (-0.16, 0.16):
        ear = ellipsoid((x, 0.86, 0.0), (0.13, 0.13, 0.035), R=rot_z(-x * 120))
        s.add("Fur", FUR, ear, h=0.01, tris=110)
        inner = ellipsoid((x * 0.99, 0.855, -0.03), (0.09, 0.09, 0.012), R=rot_z(-x * 120))
        s.add("Pink", FUR_PINK, inner, h=0.008, tris=70)
    s.add("Pink", FUR_PINK, sphere((0, 0.64, -0.3), 0.042), h=0.008, tris=50)
    s.add("Pink", FUR_PINK, ellipsoid((0, 0.3, -0.19), (0.15, 0.17, 0.05)), h=0.01, tris=140)
    for x in (-0.075, 0.075):
        s.add("Eyes", BLACK, sphere((x, 0.73, -0.165), 0.033), h=0.006, tris=40)
    s.rope("Pink", FUR_PINK, [(0.0, 0.08, 0.22), (0.18, 0.05, 0.3), (0.32, 0.08, 0.18), (0.3, 0.14, 0.04)], [0.03, 0.025, 0.02, 0.015], sides=6, samples=4)
    return s


def shirt_stack() -> Sculpt:
    """Three folded T-shirts, the top one with a cheese printed on it."""
    s = Sculpt()
    colors = ((240, 120, 160), (90, 170, 230), (250, 250, 250))
    for k, col in enumerate(colors):
        y = 0.05 + 0.1 * k
        R = rot_y((k - 1) * 3)
        s.box(f"Shirt{k + 1}", col, (0.01 * (k - 1), y, 0), (0.45, 0.048, 0.36), 0.04, R=R, tol=0.012)
        # the folded-in sleeves show as a soft ridge down each side
        for x in (-0.3, 0.3):
            s.box(f"Shirt{k + 1}", col, (x + 0.01 * (k - 1), y + 0.04, 0.02), (0.08, 0.016, 0.3), 0.0, R=R)
    s.ring("Shirt3", colors[2], (0.0, 0.285, 0.2), 0.09, 0.016, arc=(20, 160))
    tri = [(-0.16, -0.08), (0.16, -0.08), (0.04, 0.12)]
    s.mesh("Print", CHEESE, extrude_mesh(tri, -0.006, 0.006, R=rot_x(-90), t=(0, 0.302, -0.04)))
    return s


# ------------------------------------------------------------------ the shelf


def gift_shelf() -> Sculpt:
    """A double-sided teal shop shelf: a plinth, four shelves a side, end panels with Swiss
    cheese holes, a cornice and a cheese-yellow header sign on brass posts. 11.8 long,
    3.2 deep; the deck and shelf tops are at y = 0.75, 2.25, 3.75 and 5.25."""
    s = Sculpt()
    s.box("Kick", BLACK, (0, 0.13, 0), (5.5, 0.13, 1.38), 0.03, tol=0.012)
    s.box("Frame", TEAL_DARK, (0, 0.45, 0), (5.62, 0.22, 1.5), 0.06, tol=0.012)
    s.box("Board", CREAM, (0, 0.71, 0), (5.62, 0.04, 1.55), 0.03, tol=0.012)
    # the middle divider, with a moulded frame on each face
    s.box("Frame", TEAL, (0, 3.5, 0), (5.62, 2.8, 0.1), 0.03, tol=0.012)
    for z in (-0.12, 0.12):
        for y in (1.5, 3.0, 4.5):
            s.box("Trim", TEAL_DARK, (0, y - 0.04, z), (5.6, 0.03, 0.025), 0.0)
    for y in (2.25, 3.75, 5.25):
        s.box("Board", CREAM, (0, y - 0.09, 0), (5.62, 0.09, 1.55), 0.05, tol=0.012)
        for z in (-1.565, 1.565):
            s.box("Rail", WHITE, (0, y - 0.13, z), (5.6, 0.1, 0.02), 0.0)
            for x in (-4.2, -1.4, 1.4, 4.2):
                s.box("Tags", CHEESE, (x, y - 0.13, z + math.copysign(0.025, z)), (0.22, 0.075, 0.008), 0.0)
    # end panels: an arched top and three Swiss holes right through
    prof = [(-1.62, 0.0), (1.62, 0.0), (1.62, 6.35)] + arc_points(0.0, 4.9, 2.17, 42, 138, 20)[1:-1] + [(-1.62, 6.35)]
    holes = [circle(0.62, 4.75, 0.36, 28), circle(-0.55, 3.15, 0.27, 24), circle(0.42, 1.55, 0.2, 20)]
    for x in (-5.77, 5.77):
        panel = rounded_prism(prof, -0.15, 0.15, 0.06, holes=holes, R=rot_y(90), t=(x, 0.0, 0.0), segments=8)
        s.mesh("End", TEAL, panel.mesh())
    # cornice along the top
    s.box("Frame", TEAL_DARK, (0, 6.38, 0), (5.62, 0.12, 1.42), 0.05, tol=0.012)
    s.box("Trim", CREAM, (0, 6.24, 0), (5.6, 0.035, 1.47), 0.02, tol=0.012)
    # header sign on two brass posts
    for x in (-2.1, 2.1):
        s.cyl("Posts", BRASS, (x, 6.48, 0), (x, 6.88, 0), 0.06, r=0.015, reflectance=0.2)
        s.lathe("Posts", BRASS, fillet([(0, 0), (0.15, 0), (0.15, 0.05), (0, 0.08)], [0, 0.02, 0.02, 0], 3), at=(x, 6.49, 0), reflectance=0.2)
    sign = rounded_rect(3.05, 0.72, 0.36, 8)
    s.mesh("Rim", RED_DARK, rounded_prism(sign, -0.17, 0.17, 0.06, R=None, t=(0, 7.55, 0)).mesh())
    inner = rounded_rect(2.85, 0.56, 0.24, 8)
    s.mesh("Sign", CHEESE, rounded_prism(inner, -0.2, 0.2, 0.04, t=(0, 7.55, 0)).mesh())
    for side in (-1, 1):
        for cx, cy, r in ((2.45, 7.85, 0.09), (2.62, 7.3, 0.06), (-2.5, 7.25, 0.08), (-2.62, 7.8, 0.05)):
            s.lathe("Dots", RIND, [(0, 0), (r, 0), (r, 0.006), (0, 0.006)], at=(cx, cy, side * 0.198), R=rot_x(-90 * side), segments=20)
    s.anchor("SignFront", (0, 7.55, -0.205), look=(0, 0, -1), size=(4.6, 0.95))
    s.anchor("SignBack", (0, 7.55, 0.205), look=(0, 0, 1), size=(4.6, 0.95))
    return s


MODELS = {
    "GiftShelf": gift_shelf,
    "CheeseWedge": cheese_wedge,
    "SpreadJar": spread_jar,
    "CrackerBox": cracker_box,
    "SauceBottle": sauce_bottle,
    "GiftBox": gift_box,
    "GiftBoxTall": lambda: gift_box(0.3, 0.62, 0.3),
    "GiftBoxFlat": lambda: gift_box(0.55, 0.22, 0.4),
    "GiftBasket": gift_basket,
    "MiniWheel": mini_wheel,
    "CheeseMug": cheese_mug,
    "SnowGlobe": snow_globe,
    "PlushMouse": plush_mouse,
    "ShirtStack": shirt_stack,
}
