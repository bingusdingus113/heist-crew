"""The roadworks closing the street at both ends (barriers with flashing lamps, temporary fence
panels on concrete feet, banners, a burst fondue main and a giant runaway cheese wheel), the
wooden fences round the museum's grounds, and the stone-and-iron railing along the plaza."""

from __future__ import annotations

import math

import numpy as np
from shapely.affinity import scale
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from csg import Solid, cylinder_mesh, extrude_mesh, rounded_prism, rounded_rect, sphere_mesh
from mesher import Mesh, box_mesh, lathe_mesh, merge
from model import Sculpt
from palette import BLACK, BRASS, CHARCOAL, CHEESE, CHEESE_LIGHT, RIND, STEEL, STRIPE, WHITE
from props_security import _stripes
from props_staff import _rod
from sdf import blend, ellipsoid, place, rot_x, rot_y, rot_z, round_box, round_cone

BARRIER_RED = (210, 44, 44)
AMBER = (255, 160, 40)
CONCRETE = (172, 172, 168)
FENCE_STEEL = (176, 182, 190)
BURLAP = (196, 172, 120)
SAND = (214, 186, 120)
ASPHALT_DARK = (34, 34, 40)
WOOD_FENCE = [(150, 108, 70), (138, 98, 62), (160, 118, 78)]
FENCE_RAIL = (118, 84, 54)
STONE = (226, 214, 190)
STONE_DARK = (196, 184, 160)
IRON = (34, 36, 42)


# ------------------------------------------------------------------ the roadworks


def road_barrier() -> Sculpt:
    """A roadworks barrier (its feet on the ground at the origin, facing -Z): a red-and-white
    striped board 6.4 long on two splayed steel A-frame legs with rubber feet, and an amber
    flashing lamp (part Lamp) on top of its left leg."""
    s = Sculpt()
    s.box("Board", WHITE, (0, 2.6, 0), (3.2, 0.45, 0.06), 0.03, tol=0.01)
    for poly in _stripes(3.12, 0.39, 0.45, 0.45, 1.0, 0.0, 2.6):
        m = extrude_mesh(poly, -0.07, -0.062)
        s.mesh("Stripes", BARRIER_RED, m)
        s.mesh("Stripes", BARRIER_RED, _flip_z(m))
    for sx in (-3.0, 3.0):
        for sz in (-1, 1):
            s.mesh("Legs", FENCE_STEEL, _rod((sx, 3.05, 0.0), (sx, 0.08, sz * 0.8), 0.06, 8))
            s.box("Feet", BLACK, (sx, 0.05, sz * 0.82), (0.18, 0.05, 0.26), 0.02, tol=0.01)
        s.mesh("Legs", FENCE_STEEL, _rod((sx, 1.0, -0.53), (sx, 1.0, 0.53), 0.04, 6))
        s.box("Legs", FENCE_STEEL, (sx, 2.6, 0.0), (0.09, 0.52, 0.09), 0.02, tol=0.01)
    s.lathe("LampBase", BLACK, [(0, 0), (0.22, 0), (0.22, 0.12), (0.18, 0.16), (0, 0.16)], at=(-3.0, 3.05, 0), segments=12)
    s.lathe("Lamp", AMBER, [(0, 0), (0.17, 0), (0.18, 0.12), (0.16, 0.26), (0.12, 0.35), (0.06, 0.405), (0, 0.42)], at=(-3.0, 3.21, 0), segments=18)
    s.style("Lamp", material="Neon", transparency=0.1)
    s.anchor("Lamp", (-3.0, 3.42, 0))
    return s


def _flip_z(m: Mesh) -> Mesh:
    """Mirrors a mesh through the plane z = 0 (keeping its faces outward)."""
    v = m.verts.copy()
    v[:, 2] = -v[:, 2]
    n = m.normals.copy()
    n[:, 2] = -n[:, 2]
    return Mesh(v, m.faces[:, ::-1].copy(), n)


def fence_panel() -> Sculpt:
    """A temporary steel mesh fence panel 9.6 wide (post to post, along x) with its origin on the
    road under its middle: a tube frame from 0.5 to 7.6 up, a see-through mesh (part Mesh) with
    a coarse wire grid, and couplers clamping it to its neighbours."""
    s = Sculpt()
    hx, y0, y1 = 4.68, 0.5, 7.6
    r = 0.25
    path = [(-hx, y0, 0.0), (-hx, y1 - r, 0.0)]
    path += [(-hx + r - r * math.cos(a), y1 - r + r * math.sin(a), 0.0) for a in np.linspace(0.3, 1.27, 3)]
    path += [(hx - r, y1, 0.0)]
    path += [(hx - r + r * math.sin(a), y1 - r + r * math.cos(a), 0.0) for a in np.linspace(0.3, 1.27, 3)]
    path += [(hx, y1 - r, 0.0), (hx, y0, 0.0)]
    s.rope("Frame", FENCE_STEEL, path, 0.09, sides=8, samples=3)
    s.mesh("Frame", FENCE_STEEL, _rod((-hx, 1.05, 0.0), (hx, 1.05, 0.0), 0.07, 8))
    s.box("Mesh", (196, 202, 210), (0, 4.3, 0), (hx - 0.05, 3.22, 0.01), 0.0)
    s.style("Mesh", transparency=0.6)
    wires = []
    x = -hx + 0.4
    while x < hx - 0.2:
        wires.append(box_mesh((x, 4.3, 0.0), (0.018, 3.22, 0.018), 0.0))
        x += 0.4
    y = 1.45
    while y < y1 - 0.2:
        wires.append(box_mesh((0.0, y, 0.0), (hx - 0.05, 0.018, 0.018), 0.0))
        y += 0.4
    s.mesh("Wires", (150, 156, 166), merge(wires))
    for sx in (-1, 1):
        for y in (2.0, 6.8):
            s.box("Couplers", CHARCOAL, (sx * (hx + 0.12), y, 0.0), (0.22, 0.09, 0.14), 0.03, tol=0.01)
    return s


def fence_foot() -> Sculpt:
    """A temporary fence's concrete foot (its middle on the ground at the origin, long along x):
    a block with chamfered edges and two holes for the panels' legs."""
    s = Sculpt()
    body = Solid.of(rounded_prism(rounded_rect(1.2, 0.5, 0.12, 3), 0.0, 0.5, 0.08, R=rot_x(-90), segments=3).mesh())
    for x in (-0.12, 0.12):
        body = body - Solid.of(box_mesh((x, 0.5, 0.0), (0.08, 0.2, 0.08), 0.0))
    s.mesh("Concrete", CONCRETE, body.mesh())
    return s


def closure_sign(w: float, h: float, colour, border):
    def build() -> Sculpt:
        """A vinyl sign `w` by `h` (its middle at the origin, hung on a fence just behind it at
        z = 0.05) with a hem, brass eyelets in its corners and cable ties through them (anchor
        Text on its face)."""
        s = Sculpt()
        s.box("Sign", colour, (0, 0, 0), (w / 2, h / 2, 0.025), 0.02, tol=0.01)
        s.box("Hem", border, (0, 0, -0.026), (w / 2 - 0.05, h / 2 - 0.05, 0.003), 0.0)
        s.box("Sign", colour, (0, 0, -0.03), (w / 2 - 0.16, h / 2 - 0.16, 0.003), 0.0)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * (w / 2 - 0.14), sy * (h / 2 - 0.14)
                s.lathe("Eyelets", BRASS, [(0.04, -0.03), (0.08, -0.03), (0.08, 0.03), (0.04, 0.03)], at=(x, y, 0), R=rot_x(90), segments=8)
                s.rope("Ties", BLACK, [(x, y, -0.04), (x + sx * 0.03, y + sy * 0.1, -0.02), (x + sx * 0.05, y + sy * 0.18, 0.06), (x, y + sy * 0.05, 0.08)], 0.015, sides=4, samples=2)
        s.anchor("Text", (0, 0, -0.035), size=(w - 0.5, h - 0.5))
        return s

    return build


def giant_cheese_wheel() -> Sculpt:
    """The giant runaway cheese wheel, 15 across and 5.5 thick, its axis along z (the origin at
    its middle): bulging faces dotted with holes, a waxy rind band round its rim, a bite out of
    its top and a parking ticket (anchor Ticket) on its -Z face."""
    s = Sculpt()
    R = rot_x(90)  # the lathe's axis (y) along z
    prof = [(0.0, -2.78), (2.0, -2.76), (4.0, -2.7), (5.6, -2.6), (6.4, -2.4), (6.95, -2.05), (7.3, -1.5), (7.48, -0.8), (7.52, 0.0), (7.48, 0.8), (7.3, 1.5), (6.95, 2.05), (6.4, 2.4), (5.6, 2.6), (4.0, 2.7), (2.0, 2.76), (0.0, 2.78)]
    body = Solid.of(lathe_mesh(prof, 64, R, (0, 0, 0), 25.0))
    rng = np.random.default_rng(11)
    holes = []
    for face in (-1, 1):
        placed = 0
        while placed < 9:
            a, rr = rng.uniform(0, 2 * math.pi), rng.uniform(1.0, 6.0)
            rad = rng.uniform(0.45, 1.05)
            x, y = rr * math.cos(a), rr * math.sin(a)
            if face < 0 and math.hypot(x + 5.0, y - 0.6) < 1.3 + rad:
                continue  # keep the parking ticket's spot whole
            holes.append(((x, y, face * (2.72 + rad * 0.35)), rad))
            placed += 1
    for _ in range(8):
        a, z = rng.uniform(0, 2 * math.pi), rng.uniform(-1.6, 1.6)
        rad = rng.uniform(0.4, 0.8)
        holes.append((((7.5 + rad * 0.3) * math.cos(a), (7.5 + rad * 0.3) * math.sin(a), z), rad))
    # a cookie-style bite out of the rim (upper left as the players see it), right through
    th = math.radians(38)
    cx, cy = 7.45 * math.sin(th), 7.45 * math.cos(th)
    def bite(grow: float):
        out = [cylinder_mesh((cx, cy, -3.2), (cx, cy, 3.2), 1.05 + grow, segments=24)]
        for k in range(-3, 4):
            a = math.atan2(-cy, -cx) + k * 0.42
            bx, by = cx + 1.05 * math.cos(a), cy + 1.05 * math.sin(a)
            out.append(cylinder_mesh((bx, by, -3.2), (bx, by, 3.2), 0.42 + grow, segments=16))
        return [Solid.of(m) for m in out]

    cuts = [Solid.of(sphere_mesh(c, r)) for c, r in holes] + bite(0.0)
    cheese = body - Solid.union_all(cuts)
    s.mesh("Cheese", CHEESE, cheese.mesh())
    rim = [(r, y) for r, y in prof if abs(y) <= 2.06]
    band = [(r + 0.09, y) for r, y in rim] + [(r - 0.45, y) for r, y in reversed(rim)]
    # the rind's holes a touch wider, so the cheese shows inside them
    rind_cuts = [Solid.of(sphere_mesh(c, r + 0.06)) for c, r in holes] + bite(0.06)
    rind = Solid.of(lathe_mesh(band + [band[0]], 64, R, (0, 0, 0), 25.0)) - Solid.union_all(rind_cuts)
    s.mesh("Rind", RIND, rind.mesh())
    s.box("Ticket", (250, 250, 246), (-5.0, 0.6, -2.69), (0.45, 0.65, 0.01), 0.0, R=rot_z(-8))
    s.box("TicketBag", (200, 220, 240), (-5.0, 0.6, -2.705), (0.5, 0.7, 0.005), 0.0, R=rot_z(-8))
    s.style("TicketBag", transparency=0.6)
    Rt = rot_z(-8)
    s.anchor("Ticket", (-5.0, 0.6, -2.712), up=tuple(Rt @ np.array([0, 1.0, 0])), size=(0.8, 1.15))
    return s


def fondue_scene() -> Sculpt:
    """What closes the west end of the street: a hole in the road where a fondue main burst
    (its origin on the road in the hole's middle, the players toward -Z): broken asphalt round
    the hole, the brass main snapped in two and still gushing, a glossy stream of fondue with
    bubbles running toward the fence, sandbags, and a sand pile with a shovel stuck in it."""
    s = Sculpt()
    rng = np.random.default_rng(5)
    hole = [(3.4 * math.cos(a) * (1 + 0.08 * math.sin(5 * a)), 2.4 * math.sin(a) * (1 + 0.1 * math.cos(3 * a))) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    s.mesh("Hole", ASPHALT_DARK, extrude_mesh(hole, 0.0, 0.02, R=rot_x(-90)))
    # chunks of broken asphalt round the edge, some tipped up
    for k in range(16):
        a = 2 * math.pi * k / 16 + rng.uniform(-0.1, 0.1)
        x, z = 3.7 * math.cos(a), -2.7 * math.sin(a)
        if z < -1.5 and abs(x) < 2.2:
            continue  # where the fondue runs out of the hole
        R = rot_y(math.degrees(-a)) @ rot_z(rng.uniform(-14, 14)) @ rot_x(rng.uniform(-10, 18))
        s.mesh("Chunks", (70, 72, 80), box_mesh((x, 0.08, z), (rng.uniform(0.3, 0.6), 0.1, rng.uniform(0.25, 0.5)), 0.0, R=R))
    # the snapped main, half sunk in the road
    for sx in (-1, 1):
        a, b = (sx * 3.9, -0.05, 0.6), (sx * 0.5, -0.05, 0.6)
        s.mesh("Pipe", BRASS, _rod(a, b, 0.6, 16))
        s.lathe("Pipe", (190, 140, 50), [(0.56, -0.12), (0.72, -0.12), (0.72, 0.12), (0.56, 0.12)], at=(sx * 2.6, -0.05, 0.6), R=rot_z(90), segments=16)
    # fondue: pool in the hole, gush from the break, a stream toward the fence
    pool = [scale(Point(0.0, 0.0).buffer(1.0, 16), 2.6, 1.75)]
    path = [(0.4, -1.5), (0.8, -3.0), (0.4, -4.6), (-0.6, -6.0), (-1.6, -7.2), (-2.4, -8.2)]
    for i, (x, z) in enumerate(path):
        pool.append(Point(x, -z).buffer(1.7 - 0.17 * i, 12))
    outline = unary_union(pool).buffer(0.5, 12).buffer(-0.5, 12).simplify(0.04)
    puddle = rounded_prism(list(outline.exterior.coords)[:-1], -0.08, 0.16, 0.1, R=rot_x(-90), segments=8)
    s.mesh("Fondue", CHEESE, puddle.mesh(), reflectance=0.12)
    # a geyser of fondue out of the break: a column, a splashing crown and drips
    gush = [
        round_cone((0.0, 0.3, 0.6), (0.12, 2.3, 0.55), 0.42, 0.26),
        ellipsoid((0.12, 2.5, 0.55), (0.75, 0.32, 0.65)),
        ellipsoid((0.0, 0.35, 0.6), (0.95, 0.28, 0.75)),
    ]
    for k in range(6):
        a = 2 * math.pi * k / 6 + 0.3
        gush.append(round_cone((0.12 + 0.55 * math.cos(a), 2.45, 0.55 + 0.5 * math.sin(a)), (0.12 + 0.95 * math.cos(a), 1.7 + 0.25 * (k % 2), 0.55 + 0.85 * math.sin(a)), 0.16, 0.11))
    s.add("Gush", CHEESE_LIGHT, blend(gush, 0.18), h=0.035, tol=0.008, reflectance=0.15)
    for k, (x, y, z) in enumerate(((1.3, 1.2, 0.9), (-1.1, 1.5, 0.3), (0.6, 0.9, -0.4), (-0.7, 0.8, 1.3))):
        s.lathe("Bubbles", CHEESE_LIGHT, [(0, 0), (0.1, 0.04), (0.11, 0.12), (0.05, 0.26), (0, 0.3)], at=(x, y, z), segments=8, reflectance=0.2)
    for x, z, r in ((-1.2, 0.8, 0.35), (1.4, -0.6, 0.28), (-0.4, -1.4, 0.22), (0.9, -3.6, 0.2), (-1.0, -6.3, 0.18), (1.9, 0.9, 0.24)):
        s.lathe("Bubbles", CHEESE_LIGHT, [(0, 0), (r, 0), (r * 0.92, r * 0.4), (r * 0.62, r * 0.72), (0, r * 0.82)], at=(x, 0.12, z), segments=12, reflectance=0.2)
    # sandbags stacked on the near side, a sand pile and shovel on the far side
    for i, (x, y, z, turn) in enumerate(((-5.0, 0.36, -1.2, 6), (-4.9, 0.36, -0.05, -4), (-4.8, 1.02, -0.6, 10), (-5.2, 0.36, 1.1, 2))):
        bag = round_box((0, 0, 0), (0.95, 0.3, 0.5), 0.26)
        bag = blend([bag, ellipsoid((0, 0.08, 0), (0.85, 0.32, 0.46))], 0.15)
        s.add("Sandbags", BURLAP, place(bag, rot_y(turn), (x, y, z)), h=0.035, tol=0.008)
    s.lathe("Sand", SAND, [(0.0, 0.0), (2.6, 0.0), (2.2, 0.35), (1.4, 0.95), (0.6, 1.3), (0.0, 1.38)], at=(4.8, -0.02, 1.6), segments=20, crease=40.0)
    tip = np.array([4.5, 0.85, 1.3])
    top = tip + np.array([0.25, 2.9, 0.75])
    s.mesh("Shovel", (150, 108, 64), _rod(tuple(tip), tuple(top), 0.06, 8))
    s.rope("Shovel", BLACK, [tuple(top + np.array([-0.18, 0.0, 0.0])), tuple(top + np.array([-0.16, 0.3, 0.05])), tuple(top + np.array([0.16, 0.3, 0.05])), tuple(top + np.array([0.18, 0.0, 0.0]))], 0.035, sides=6, samples=3)
    s.mesh("Shovel", STEEL, box_mesh(tuple(tip + np.array([0.0, -0.35, 0.0])), (0.3, 0.4, 0.02), 0.01, R=rot_x(14)))
    return s


def road_cracks() -> Sculpt:
    """Where the giant cheese wheel landed (the origin on the road under the wheel): jagged
    cracks running out across the road and tipped-up slabs of asphalt round the dent."""
    s = Sculpt()
    rng = np.random.default_rng(23)
    for k in range(9):
        a = 2 * math.pi * k / 9 + rng.uniform(-0.2, 0.2)
        length = rng.uniform(5.0, 9.0)
        pts = []
        r = 3.2
        while r < length:
            j = rng.uniform(-0.25, 0.25)
            pts.append((r, j))
            r += rng.uniform(0.6, 1.2)
        pts.append((length, 0.0))
        left, right = [], []
        for i, (r, j) in enumerate(pts):
            w = 0.22 * (1 - i / len(pts)) + 0.03
            ca, sa = math.cos(a), math.sin(a)
            x, z = r * ca - j * sa, r * sa + j * ca
            left.append((x - sa * w, -(z + ca * w)))
            right.append((x + sa * w, -(z - ca * w)))
        outline = right + left[::-1]
        poly = Polygon(outline)
        if not poly.is_valid or poly.area < 0.05:
            continue
        if poly.exterior.is_ccw is False:
            outline = outline[::-1]
        s.mesh("Cracks", (26, 26, 30), extrude_mesh(outline, 0.0, 0.03, R=rot_x(-90)))
    for k in range(12):
        a = 2 * math.pi * k / 12 + rng.uniform(-0.15, 0.15)
        x, z = 3.4 * math.cos(a), 3.4 * math.sin(a)
        R = rot_y(math.degrees(-a)) @ rot_z(rng.uniform(-10, 10)) @ rot_x(rng.uniform(8, 24))
        s.mesh("Chunks", (70, 72, 80), box_mesh((x, 0.12, z), (rng.uniform(0.35, 0.7), 0.12, rng.uniform(0.3, 0.6)), 0.0, R=R))
    return s


def work_light() -> Sculpt:
    """A roadworks floodlight tower (standing on the ground at the origin, its lamps facing -Z):
    a tripod, a two-stage telescopic mast with a clamp, a T-bar with two finned floodlights tipped
    down (part Lens glows) and a cable down the mast (anchor Lamp between the lamps)."""
    s = Sculpt()
    hub = np.array([0.0, 1.8, 0.0])
    for k in range(3):
        a = math.radians(90 + 120 * k)
        foot = np.array([1.5 * math.cos(a), 0.05, 1.5 * math.sin(a)])
        s.mesh("Frame", STRIPE, _rod(tuple(hub), tuple(foot), 0.06, 8))
        s.lathe("Feet", BLACK, [(0, 0), (0.16, 0), (0.14, 0.08), (0, 0.08)], at=tuple(foot - np.array([0, 0.05, 0])), segments=10)
        mid = hub + (foot - hub) * 0.55
        s.mesh("Frame", STRIPE, _rod(tuple(mid), (0.0, 0.95, 0.0), 0.035, 6))
    s.lathe("Frame", STRIPE, [(0, 0), (0.2, 0), (0.2, 0.3), (0, 0.3)], at=(0, 1.65, 0), segments=12)
    s.mesh("Mast", STRIPE, _rod((0, 0.9, 0), (0, 5.2, 0), 0.12, 12))
    s.mesh("Mast", STEEL, _rod((0, 5.0, 0), (0, 8.05, 0), 0.085, 12))
    s.lathe("Clamp", BLACK, [(0, 0), (0.18, 0), (0.18, 0.22), (0, 0.22)], at=(0, 5.05, 0), segments=12)
    s.mesh("Clamp", BLACK, _rod((0.16, 5.16, 0), (0.42, 5.16, 0), 0.03, 6))
    s.box("Clamp", BLACK, (0.44, 5.16, 0), (0.04, 0.09, 0.05), 0.01, tol=0.01)
    s.box("Frame", STRIPE, (0, 8.1, 0), (1.15, 0.06, 0.06), 0.02, tol=0.01)
    tilt = rot_x(18)
    for sx in (-0.62, 0.62):
        c = np.array([sx, 8.0, -0.12])
        for ex in (-0.36, 0.36):
            s.box("Frame", STRIPE, (sx + ex, 8.05, -0.06), (0.025, 0.13, 0.05), 0.01, tol=0.01)
        s.box("Housing", CHARCOAL, tuple(c), (0.33, 0.27, 0.16), 0.04, R=tilt, tol=0.01)
        s.box("Housing", CHARCOAL, tuple(c + tilt @ np.array([0, 0, -0.17])), (0.35, 0.29, 0.025), 0.015, R=tilt, tol=0.01)
        s.box("Lens", (255, 244, 214), tuple(c + tilt @ np.array([0, 0, -0.19])), (0.27, 0.21, 0.01), 0.0, R=tilt)
        for k in range(5):
            s.box("Housing", CHARCOAL, tuple(c + tilt @ np.array([-0.24 + 0.12 * k, 0, 0.2])), (0.015, 0.22, 0.05), 0.0, R=tilt)
    s.style("Lens", material="Neon")
    cable = [(0.1, 8.0, 0.1), (0.13, 7.0, 0.1), (0.15, 5.8, 0.06), (0.2, 4.2, 0.17), (0.16, 2.6, 0.15), (0.22, 1.2, 0.2), (0.5, 0.15, 0.6), (1.2, 0.06, 1.3), (2.4, 0.06, 1.9)]
    s.rope("Cable", BLACK, cable, 0.035, sides=6, samples=3)
    s.anchor("Lamp", (0, 7.9, -0.45))
    return s


# ------------------------------------------------------------------ fences and railings


def fence_boards(length: float = 8.0, height: float = 7.0):
    def build() -> Sculpt:
        """A run of wooden fence boards `length` long along z (centred on the origin, standing on
        the ground), `height` tall: dog-eared planks in three weathered tones with small gaps
        and the odd one leaning, nailed to two rails on their +X side."""
        s = Sculpt()
        rng = np.random.default_rng(int(length * 10))
        n = int(round(length / 0.62))
        w = length / n
        for i in range(n):
            z = -length / 2 + (i + 0.5) * w
            top = height + rng.uniform(-0.1, 0.06)
            hw = w / 2 - 0.03
            outline = [(-hw, 0.15), (hw, 0.15), (hw, top - 0.14), (hw - 0.14, top), (-hw + 0.14, top), (-hw, top - 0.14)]
            m = extrude_mesh(outline, -0.06, 0.06)
            # turn the plank (drawn facing z) to face -X, lean it a touch
            R = rot_y(-90) @ rot_z(rng.uniform(-0.8, 0.8))
            v = m.verts @ R.T + np.array([-0.06, 0.0, z])
            nrm = m.normals @ R.T
            k = int(rng.integers(0, 3))
            s.mesh(f"Board{k}", WOOD_FENCE[k], Mesh(v.astype(m.verts.dtype), m.faces, nrm.astype(m.normals.dtype)))
        for y in (1.2, height - 0.7):
            s.box("Rails", FENCE_RAIL, (0.14, y, 0.0), (0.08, 0.16, length / 2), 0.02, tol=0.01)
        return s

    return build


def fence_post(height: float = 7.0):
    def build() -> Sculpt:
        """A square wooden fence post (standing on the ground at the origin), `height` + 0.4 tall
        with a pointed cap."""
        s = Sculpt()
        s.box("Post", FENCE_RAIL, (0.14, (height + 0.2) / 2, 0), (0.24, (height + 0.2) / 2, 0.24), 0.03, tol=0.01)
        cap = [(-0.3, 0.0), (0.3, 0.0), (0.3, 0.08), (0.0, 0.3), (-0.3, 0.08)]
        m = extrude_mesh(cap, -0.3, 0.3, t=(0.14, height + 0.2, 0))
        s.mesh("Cap", (104, 74, 48), m)
        return s

    return build


def railing_wall(clear: float = 10.0):
    def build() -> Sculpt:
        """One bay of the plaza's railing between two piers, `clear` long along z (its middle at
        the origin, on the ground): a low stone wall with a moulded coping, and iron railings on
        it: round bars with spear tips, rails top and bottom and rings between the bars at the
        top. The game stretches it along z to fit."""
        s = Sculpt()
        hz = clear / 2
        wall = [(-0.6, 0.0), (0.6, 0.0), (0.6, 1.45), (0.75, 1.55), (0.75, 1.75), (0.55, 1.9), (-0.55, 1.9), (-0.75, 1.75), (-0.75, 1.55), (-0.6, 1.45)]
        s.mesh("Stone", STONE, extrude_mesh(wall, -hz, hz, crease_deg=30.0))
        s.mesh("Iron", IRON, _rod((0, 2.15, -hz), (0, 2.15, hz), 0.07, 8))
        s.mesh("Iron", IRON, _rod((0, 4.45, -hz), (0, 4.45, hz), 0.08, 8))
        n = int(round(clear / 0.42))
        bars = []
        for i in range(n):
            z = -hz + (i + 0.5) * clear / n
            bars.append(_rod((0, 1.9, z), (0, 4.75, z), 0.045, 6))
            tip = [(0, 0), (0.09, 0.0), (0.035, 0.28), (0, 0.32)]
            bars.append(lathe_mesh(tip, 6, None, np.array([0.0, 4.75, z]), 40.0))
            if i < n - 1:
                zr = z + clear / n / 2
                ring = [(0.13 + 0.025 * math.cos(t), 0.025 * math.sin(t)) for t in np.linspace(-math.pi, math.pi, 5)]
                bars.append(lathe_mesh(ring, 10, rot_y(90) @ rot_x(90), np.array([0.0, 4.2, zr]), 80.0))
        s.mesh("Iron", IRON, merge(bars))
        return s

    return build


def railing_pier() -> Sculpt:
    """A stone pier of the plaza's railing, 1.8 square and 5.2 tall (its middle on the ground at
    the origin): a base moulding, sunk-looking panels, a moulded cap and a ball finial."""
    s = Sculpt()
    s.box("Stone", STONE, (0, 2.6, 0), (0.9, 2.6, 0.9), 0.03, tol=0.01)
    s.box("Stone", STONE, (0, 0.25, 0), (1.0, 0.25, 1.0), 0.04, tol=0.01)
    s.box("Stone", STONE, (0, 4.95, 0), (0.98, 0.1, 0.98), 0.03, tol=0.01)
    s.box("Cap", STONE_DARK, (0, 5.3, 0), (1.1, 0.2, 1.1), 0.05, tol=0.01)
    for R in (rot_y(0), rot_y(90), rot_y(180), rot_y(270)):
        s.mesh("Panel", STONE_DARK, box_mesh((0, 2.75, -0.91), (0.55, 1.6, 0.02), 0.0, R=R))
    s.lathe("Cap", STONE_DARK, [(0, 0), (0.32, 0), (0.32, 0.08), (0.2, 0.14), (0.16, 0.22), (0, 0.22)], at=(0, 5.5, 0), segments=14)
    s.lathe("Cap", STONE_DARK, [(0, 0), (0.12, 0.0)] + [(0.5 * math.sin(t), 0.5 - 0.5 * math.cos(t)) for t in np.linspace(0.25, math.pi, 10)], at=(0, 5.68, 0), segments=16)
    return s


MODELS = {
    "RoadBarrier": road_barrier,
    "FencePanel": fence_panel,
    "FenceFoot": fence_foot,
    "ClosureBanner": closure_sign(12.0, 2.6, BARRIER_RED, (150, 28, 28)),
    "ClosureNotice": closure_sign(4.6, 3.2, (252, 214, 60), BLACK),
    "GiantCheeseWheel": giant_cheese_wheel,
    "FondueScene": fondue_scene,
    "WorkLight": work_light,
    "RoadCracks": road_cracks,
    "FenceBoards": fence_boards(),
    "FencePost": fence_post(),
    "RailingWall": railing_wall(),
    "RailingPier": railing_pier,
}
