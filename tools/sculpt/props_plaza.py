"""The front plaza and the green bits of town, sculpted: the fountain with its golden cheese,
pigeons, the ticket booth, the notice board, planters, trees and bushes, the cheese in the
portico's pediment, and the ginger cat asleep in the back alley.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise.
"""

from __future__ import annotations

import math

import numpy as np

from csg import arc_points, extrude_mesh, rounded_rect
from kit import axis_to, surface_hit, surface_normal
from mesher import Mesh, lathe_mesh, loft_mesh
from model import Sculpt
from palette import (
    BARK,
    BLACK,
    BRASS,
    CHARCOAL,
    CHEESE,
    CREAM,
    LEAF,
    LEAF_DARK,
    LEAF_LIGHT,
    NAVY,
    PINK,
    RED,
    RED_DARK,
    RIND,
    STEEL,
    TEAL,
    TEAL_DARK,
    WHITE,
    WOOD_DARK,
    WOOD_LIGHT,
    WARM_LIGHT,
)
from props_gallery import GOLD
from props_street import GLASS_DARK, SIDE, cartoon_wedge
from shapely.affinity import scale, translate
from shapely.geometry import Point
from shapely.geometry import box as sbox
from shapely.ops import unary_union
from sdf import (
    blend,
    bumps,
    cut,
    displace,
    ellipsoid,
    fillet,
    half_space,
    inflate,
    intersect,
    rot_x,
    rot_y,
    rot_z,
    round_cone,
    slab,
    sphere,
    tube,
    union,
)

STONE = (226, 214, 190)
STONE_DARK = (196, 184, 160)
WATER = (110, 180, 220)
SPRAY = (200, 230, 255)
BASIN = (56, 92, 112)
SOIL = (96, 66, 46)
PIGEON = (128, 132, 146)
PIGEON_DARK = (92, 96, 110)
PIGEON_NECK = (90, 128, 118)
PIGEON_FEET = (214, 110, 110)
FUR = (226, 140, 62)
FUR_DARK = (190, 104, 44)
FLOWERS = ((240, 120, 160), (255, 214, 80), (222, 60, 60), (250, 250, 250))


def _ccw(points):
    """The points, turned counterclockwise if they run clockwise (for lathe profiles)."""
    p = np.asarray(points, dtype=np.float64)
    area = 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))
    return [tuple(q) for q in (p if area > 0 else p[::-1])]


def _turned(mesh: Mesh, R, t) -> Mesh:
    R = np.asarray(R, dtype=np.float64)
    return Mesh((mesh.verts @ R.T + np.asarray(t)).astype(mesh.verts.dtype), mesh.faces, (mesh.normals @ R.T).astype(mesh.normals.dtype))


# ------------------------------------------------------------------ the fountain


def fountain() -> Sculpt:
    """The plaza fountain, 13.4 across: a moulded stone pool with a blue-tiled floor and coins
    in it, a column carrying a bowl that overflows in a thin curtain, four little jets arcing
    into the pool, and a golden cheese on a stem in the bowl. Its middle is the origin."""
    s = Sculpt()
    wall = fillet(
        [(0, 0), (6.65, 0), (6.65, 0.28), (6.48, 0.36), (6.48, 1.2), (6.72, 1.3), (6.72, 1.55), (6.6, 1.7), (5.9, 1.7), (5.78, 1.58), (5.78, 0.32), (0, 0.32)],
        [0, 0.02, 0.03, 0.03, 0.03, 0.03, 0.04, 0.06, 0.06, 0.03, 0.03, 0], 3)
    s.lathe("Stone", STONE, wall, segments=52)
    s.lathe("Basin", BASIN, [(0, 0.3), (5.79, 0.3), (5.79, 0.34), (0, 0.34)], segments=48)
    s.lathe("Water", WATER, [(0, 1.08), (5.8, 1.08), (5.8, 1.14), (0, 1.14)], segments=48)
    s.style("Water", transparency=0.35, reflectance=0.25, material="Glass")
    rng = np.random.default_rng(3)
    for _ in range(16):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(1.8, 5.4)
        s.lathe("Coins", GOLD, [(0, 0.34), (0.13, 0.34), (0.13, 0.37), (0, 0.37)], at=(r * math.cos(a), 0, r * math.sin(a)), segments=10, reflectance=0.3)
    # the column and its bowl
    column = fillet([(0, 0.3), (1.5, 0.3), (1.5, 0.55), (1.25, 0.7), (0.85, 1.0), (0.7, 1.6), (0.62, 3.0), (0.8, 3.2), (0.8, 3.35), (0.6, 3.5), (0, 3.5)],
                    [0, 0.03, 0.04, 0.1, 0.12, 0.08, 0.06, 0.03, 0.04, 0.02, 0], 3)
    s.lathe("Stone", STONE, column, segments=32)
    bowl = fillet([(0, 3.45), (0.65, 3.5), (1.5, 3.75), (2.2, 4.25), (2.45, 4.75), (2.45, 4.95), (2.35, 5.05), (2.22, 5.0), (2.12, 4.6), (0, 4.5)],
                  [0, 0.05, 0.12, 0.15, 0.08, 0.04, 0.04, 0.03, 0.06, 0], 3)
    s.lathe("StoneDark", STONE_DARK, bowl, segments=40)
    s.lathe("Water", WATER, [(0, 4.8), (2.17, 4.8), (2.17, 4.85), (0, 4.85)], segments=32)
    # the overflow: a thin curtain of water from the bowl's lip to the pool
    curve = [(2.47, 4.98), (2.6, 4.6), (2.78, 3.8), (2.92, 2.7), (3.0, 1.12)]
    inner = [(r - 0.035, y) for r, y in curve]
    s.lathe("Spray", SPRAY, _ccw(curve + inner[::-1]), segments=40, crease=80.0)
    s.style("Spray", transparency=0.6, reflectance=0.2)
    # foam where the curtain curls over the lip and where it lands
    s.ring("Foam", WHITE, (0, 4.97, 0), 2.47, 0.05, tol=0.03)
    s.ring("Foam", WHITE, (0, 1.1, 0), 3.02, 0.06, tol=0.03)
    s.style("Foam", transparency=0.25)
    # eight jets arcing out of brass spouts in the pool wall, landing just outside the curtain
    for k in range(8):
        a = math.radians(22.5 + 45 * k)
        d = np.array([math.cos(a), 0.0, math.sin(a)])
        root = d * 5.72 + np.array([0, 1.48, 0])
        s.cyl("Brass", BRASS, tuple(d * 5.95 + np.array([0, 1.48, 0])), tuple(root), 0.1, r=0.03, tol=0.02, reflectance=0.25)
        s.ring("Brass", BRASS, tuple(root), 0.1, 0.035, R=axis_to(d), tol=0.02)
        pts = []
        for i in range(9):
            t = i / 8
            pts.append(tuple(root - d * 2.3 * t + np.array([0, 6.36 * t - 6.74 * t * t, 0])))
        s.rope("Spray", SPRAY, pts, [0.075, 0.065, 0.055], sides=6, samples=3)
    # the golden cheese on its stem
    s.lathe("StoneDark", STONE_DARK, fillet([(0, 4.5), (0.45, 4.5), (0.34, 5.0), (0.3, 5.45), (0.58, 5.65), (0.58, 5.8), (0, 5.8)], [0, 0.04, 0.05, 0.05, 0.03, 0.02, 0], 3), segments=20)
    cheese, rind = cartoon_wedge(2.5, 1.8, 1.3, seed=21, holes=7)
    R = rot_y(30)
    s.mesh("Gold", GOLD, _turned(cheese, R, (0, 5.8, 0)))
    s.mesh("Gold", GOLD, _turned(rind, R, (0, 5.8, 0)))
    s.style("Gold", material="Foil", reflectance=0.3)
    return s


# ------------------------------------------------------------------ animals


def pigeon(peck: bool):
    """A plump town pigeon, 1 tall, with a green sheen on its neck and dark bars on its wings;
    pecking at the ground when `peck`."""

    def build() -> Sculpt:
        s = Sculpt()
        lean = rot_x(14) if peck else rot_x(-8)
        if peck:
            neck_c, head_c, look = np.array([0, 0.5, -0.42]), np.array([0, 0.32, -0.6]), np.array([0, -0.7, -0.7])
        else:
            neck_c, head_c, look = np.array([0, 0.72, -0.26]), np.array([0, 0.92, -0.34]), np.array([0, -0.15, -1.0])
        look = look / np.linalg.norm(look)
        body = ellipsoid((0, 0.47, 0.06), (0.33, 0.3, 0.5), R=lean)
        breast = ellipsoid((0, 0.5, -0.17), (0.3, 0.3, 0.3))
        neck = ellipsoid(tuple(neck_c), (0.18, 0.22, 0.18))
        head = sphere(tuple(head_c), 0.16)
        tail = ellipsoid((0, 0.5 if not peck else 0.64, 0.58), (0.22, 0.06, 0.32), R=rot_x(-22 if peck else -12))
        shape = blend([body, breast, neck, head, tail], 0.1)
        s.add("Body", PIGEON, shape, h=0.012, tris=1400)
        s.add("Neck", PIGEON_NECK, intersect(inflate(shape, 0.008), ellipsoid(tuple(neck_c + np.array([0, -0.03, 0])), (0.24, 0.17, 0.23))), h=0.01, tris=400)
        tip = intersect(inflate(shape, 0.008), slab(2, 0.75, 2.0))
        s.add("Dark", PIGEON_DARK, tip, h=0.01, tris=200)
        for sx in (-1, 1):
            wing = ellipsoid((sx * 0.24, 0.53 if not peck else 0.56, 0.14), (0.11, 0.2, 0.4), R=lean @ rot_y(sx * 6))
            s.add("Wings", PIGEON_DARK, wing, h=0.012, tris=350)
            for z0 in (0.12, 0.3):
                bar = intersect(intersect(inflate(wing, 0.006), slab(2, z0, z0 + 0.07)), half_space((sx * 0.25, 0, 0), (-sx, 0, 0)))
                s.add("Dark", (60, 62, 72), bar, h=0.008, tris=120)
            eye = head_c + np.array([sx * 0.11, 0.04, -0.06]) + look * 0.02
            s.add("Eyes", (240, 140, 40), sphere(tuple(eye), 0.035), h=0.006, tris=60)
            s.add("Pupils", BLACK, sphere(tuple(eye + np.array([sx * 0.02, 0, 0]) + look * 0.015), 0.02), h=0.005, tris=40)
            hip = np.array([sx * 0.09, 0.24, 0.0])
            foot = np.array([sx * 0.1, 0.03, -0.02])
            s.add("Feet", PIGEON_FEET, round_cone(tuple(hip), tuple(foot), 0.035, 0.025), h=0.008, tris=100)
            for toe in (-0.35, 0.0, 0.35):
                d = rot_y(math.degrees(toe)) @ np.array([0, 0, -0.15])
                s.add("Feet", PIGEON_FEET, round_cone(tuple(foot), tuple(foot + d + np.array([0, -0.005, 0])), 0.02, 0.012), h=0.006, tris=60)
        beak0 = head_c + look * 0.13 + np.array([0, 0.0, 0])
        s.add("Beak", CHARCOAL, round_cone(tuple(beak0), tuple(beak0 + look * 0.14), 0.045, 0.014), h=0.006, tris=120)
        s.add("Cere", WHITE, sphere(tuple(beak0 + np.array([0, 0.035, 0]) + look * 0.01), 0.03), h=0.006, tris=50)
        return s

    return build


def sleeping_cat() -> Sculpt:
    """A ginger cat asleep in a loaf, 2.3 long, its tail curled round to its nose, darker
    stripes down its back and its eyes shut tight. Anchor Zzz floats above its head."""
    s = Sculpt()
    body = ellipsoid((0, 0.46, 0.15), (0.6, 0.45, 0.8))
    haunch = ellipsoid((0, 0.42, 0.6), (0.58, 0.42, 0.42))
    chest = ellipsoid((0, 0.4, -0.42), (0.5, 0.38, 0.42))
    head = ellipsoid((0.05, 0.55, -0.8), (0.4, 0.33, 0.35))
    muzzle = ellipsoid((0.05, 0.47, -1.08), (0.17, 0.11, 0.1))
    ears = [round_cone((0.05 + sx * 0.2, 0.75, -0.82), (0.05 + sx * 0.3, 1.0, -0.8), 0.13, 0.025) for sx in (-1, 1)]
    paws = [ellipsoid((0.05 + sx * 0.19, 0.1, -1.0), (0.14, 0.1, 0.2)) for sx in (-1, 1)]
    cat = blend([body, haunch, chest, head, muzzle] + ears + paws, 0.1)
    tail = tube([(0.35, 0.3, 0.85), (0.6, 0.16, 0.5), (0.66, 0.12, -0.1), (0.55, 0.1, -0.6), (0.3, 0.1, -0.95)], [0.12, 0.11, 0.1, 0.09, 0.08], samples=5)
    shape = union(cat, tail)
    s.add("Fur", FUR, shape, h=0.016, tris=3200)
    stripes = union(*[intersect(slab(2, z, z + 0.12), half_space((0, 0.62, 0), (0, -1, 0))) for z in (-0.35, -0.05, 0.25, 0.55)])
    tail_rings = union(*[sphere(c, 0.16) for c in ((0.62, 0.14, 0.2), (0.6, 0.12, -0.35))])
    # the tabby M on its forehead
    brow = union(*[intersect(slab(0, 0.05 + dx - 0.024, 0.05 + dx + 0.024), intersect(slab(2, -1.0, -0.72), half_space((0, 0.76, 0), (0, -1, 0)))) for dx in (-0.11, 0.0, 0.11)])
    s.add("Stripes", FUR_DARK, intersect(inflate(shape, 0.01), union(stripes, tail_rings, brow)), h=0.012, tris=1300)
    s.add("Ears", PINK, union(*[round_cone((0.05 + sx * 0.2, 0.78, -0.9), (0.05 + sx * 0.28, 0.95, -0.87), 0.07, 0.02) for sx in (-1, 1)]), h=0.008, tris=200)
    s.add("Nose", PINK, ellipsoid((0.05, 0.52, -1.18), (0.05, 0.035, 0.03)), h=0.005, tris=60)
    for sx in (-1, 1):
        x = 0.05 + sx * 0.16
        pts = []
        for k in range(5):
            dx = (k - 2) * 0.04
            y = 0.62 - 0.03 * (1 - (dx / 0.08) ** 2)
            hit = surface_hit(shape, (x + dx, y, -1.6), (0, 0, 1), 1.0)
            pts.append(tuple(hit + np.array([0, 0, -0.005])))
        s.add("Eyes", CHARCOAL, tube(pts, 0.014, samples=3), h=0.004, tris=120)
    s.anchor("Zzz", (0.35, 1.45, -0.7), look=(0, 0, -1), size=(1.0, 0.7))
    return s


# ------------------------------------------------------------------ green things


def _frame_along(n):
    """A rotation turning local +Z onto direction n."""
    n = np.asarray(n, dtype=np.float64)
    n = n / np.linalg.norm(n)
    a = np.array([0.0, 1.0, 0.0]) if abs(n[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    x = np.cross(a, n)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(n, x), n], axis=1)


def _flower(centre, normal, size: float, spin: float):
    """A little five-petal flower lying on a surface: (petals, middle) meshes."""
    pts = []
    for i in range(20):
        a = spin + 2 * math.pi * i / 20
        r = size * (0.38, 0.9, 1.0, 0.9)[i % 4]
        pts.append((r * math.cos(a), r * math.sin(a)))
    R = _frame_along(normal)
    c = np.asarray(centre, dtype=np.float64)
    petals = extrude_mesh(pts, 0.0, size * 0.18, R=R, t=c)
    r = size * 0.32
    middle = lathe_mesh([(0, 0), (r, 0), (r * 0.75, r * 0.55), (0, r * 0.75)], 6, R=R @ rot_x(90), t=c + R[:, 2] * size * 0.12)
    return petals, middle


def _bead(c, r: float) -> Mesh:
    """A small low-poly ball (bulbs and the like)."""
    return lathe_mesh([(0, -r), (r * 0.7, -r * 0.7), (r, 0), (r * 0.7, r * 0.7), (0, r)], 8, t=np.asarray(c, dtype=np.float64), crease_deg=80.0)


def _bloom(s: Sculpt, shape, spots, size: float, rng, min_y: float = -1e9):
    """Flowers dotted over a leafy shape, each where a ray from a spot (origin, direction)
    first meets it; the colours cycle through FLOWERS."""
    k = 0
    for origin, direction in spots:
        try:
            p = surface_hit(shape, origin, direction, 6.0)
        except ValueError:
            continue
        if p[1] < min_y:
            continue
        n = surface_normal(shape, p)
        petals, middle = _flower(p - n * 0.02, n, size * rng.uniform(0.85, 1.15), rng.uniform(0, math.pi))
        s.mesh(f"Flowers{k % len(FLOWERS)}", FLOWERS[k % len(FLOWERS)], petals)
        s.mesh("FlowerMid", (255, 190, 50), middle)
        k += 1


def _leafy(clumps, k: float, seed: int, bump: float, lift: float = 0.04):
    """Leafy clumps (centre, radius) blended into one bumpy mass, and the sunlit cap on top of
    every clump."""
    mass = displace(blend([sphere(c, r) for c, r in clumps], k), bumps(2.4, seed), bump)
    caps = union(*[sphere((c[0], c[1] + r * 0.42, c[2]), r * 0.8) for c, r in clumps])
    return mass, intersect(inflate(mass, lift), caps)


def _lighter(colour):
    return tuple(int(min(255, c * 1.16 + 16)) for c in colour)


def tree(seed: int, leaves):
    """A round cartoon tree, about 11 tall: a gently bent trunk with root flares and branches
    reaching into a canopy of leafy clumps, each lit on top."""

    def build() -> Sculpt:
        s = Sculpt()
        rng = np.random.default_rng(seed)
        h = 5.0 + rng.uniform(-0.3, 0.5)
        bend = rng.uniform(-0.3, 0.3, size=2)
        spine = [(0, 0, 0), (bend[0] * 0.5, h * 0.35, bend[1] * 0.5), (bend[0], h * 0.7, bend[1]), (bend[0] * 0.6, h, bend[1] * 0.6)]
        pieces = [tube(spine, [0.6, 0.44, 0.36, 0.3], samples=4)]
        for k in range(5):
            a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
            pieces.append(round_cone((0, 0.75, 0), (1.2 * math.cos(a), 0.02, 1.2 * math.sin(a)), 0.3, 0.09))
        spread = 3.1 + rng.uniform(-0.2, 0.3)
        top = h + spread * 0.5
        clumps = [((0.0, top, 0.0), spread * 0.72)]
        for k in range(6):
            a = 2 * math.pi * k / 6 + rng.uniform(-0.25, 0.25)
            d = spread * rng.uniform(0.62, 0.74)
            clumps.append(((d * math.cos(a), top - spread * rng.uniform(0.05, 0.25), d * math.sin(a)), spread * rng.uniform(0.44, 0.52)))
            if k % 2 == 0:
                # a branch reaching out to every other clump, showing under the canopy
                pieces.append(round_cone(spine[2], (d * 0.8 * math.cos(a), top - spread * 0.45, d * 0.8 * math.sin(a)), 0.2, 0.08))
        for k in range(3):
            a = 2 * math.pi * k / 3 + rng.uniform(-0.4, 0.4) + 0.5
            d = spread * rng.uniform(0.3, 0.4)
            clumps.append(((d * math.cos(a), top + spread * rng.uniform(0.35, 0.45), d * math.sin(a)), spread * rng.uniform(0.42, 0.5)))
        clumps.append(((rng.uniform(-0.2, 0.2), top + spread * 0.74, rng.uniform(-0.2, 0.2)), spread * 0.38))
        s.add("Trunk", BARK, cut(blend(pieces, 0.22), half_space((0, 0, 0), (0, 1, 0))), h=0.04, tris=1000)
        mass, lit = _leafy(clumps, spread * 0.13, seed, spread * 0.035)
        s.add("Leaves", leaves, mass, h=0.07, tris=2600)
        s.add("LeavesLit", _lighter(leaves), lit, h=0.06, tris=1300)
        return s

    return build


def bush(seed: int, flowers: bool):
    """A low rounded bush, 5 long and about 2.6 tall, of leafy clumps along x, each lit on top;
    with little flowers dotted over it when `flowers`."""

    def build() -> Sculpt:
        s = Sculpt()
        rng = np.random.default_rng(seed)
        clumps = []
        for i in range(3):
            r = rng.uniform(1.15, 1.4) if i != 1 else rng.uniform(1.5, 1.7)
            clumps.append((((i - 1) * 1.65, r * 0.75, rng.uniform(-0.2, 0.2)), r))
        for i in range(4):
            r = rng.uniform(0.7, 0.95)
            z = (1 if i % 2 else -1) * rng.uniform(0.55, 0.85)
            clumps.append(((rng.uniform(-2.1, 2.1), r * 0.9 + rng.uniform(0.0, 0.5), z), r))
        mass, lit = _leafy(clumps, 0.32, seed, 0.06)
        mass = cut(mass, half_space((0, 0.02, 0), (0, 1, 0)))
        s.add("Leaves", LEAF, mass, h=0.045, tris=1900)
        s.add("LeavesLit", LEAF_LIGHT, lit, h=0.04, tris=800)
        if flowers:
            pick = np.random.default_rng(seed + 7)
            spots = []
            for _ in range(22):
                x, z = pick.uniform(-2.5, 2.5), pick.uniform(-1.3, 1.3)
                spots.append(((x, 5.0, z), (0, -1, 0)))
            for _ in range(10):
                x, y = pick.uniform(-2.3, 2.3), pick.uniform(1.0, 2.0)
                side = 1 if pick.uniform() < 0.5 else -1
                spots.append(((x, y, side * 4.0), (0, 0, -side)))
            _bloom(s, mass, spots, 0.17, pick, min_y=0.7)
        return s

    return build


def planter(length: float, seed: int):
    """A stone planter `length` long, 2.6 deep and 1.8 tall: a plinth, raised panels round its
    sides, a capping stone, soil and a clipped box hedge in flower."""

    def build() -> Sculpt:
        s = Sculpt()
        L = length
        s.box("Stone", STONE_DARK, (0, 0.85, 0), (L / 2, 0.75, 1.3), 0.06, tol=0.01)
        s.box("Trim", STONE, (0, 0.1, 0), (L / 2 + 0.1, 0.1, 1.4), 0.04, tol=0.01)
        s.box("Trim", STONE, (0, 1.7, 0), (L / 2 + 0.14, 0.1, 1.44), 0.05, tol=0.01)
        n = max(2, round(L / 3.5))
        w = (L - 0.4) / n
        for i in range(n):
            xc = -L / 2 + 0.2 + w * (i + 0.5)
            ring = rounded_rect(w / 2 - 0.25, 0.46, 0.12, 3, xc, 0.88)
            hole = rounded_rect(w / 2 - 0.39, 0.32, 0.06, 2, xc, 0.88)
            for z0, z1 in ((-1.36, -1.28), (1.28, 1.36)):
                s.mesh("Trim", STONE, extrude_mesh(ring, z0, z1, holes=[hole]))
        for sx in (-1, 1):
            ring = rounded_rect(0.95, 0.46, 0.12, 3, 0.0, 0.88)
            hole = rounded_rect(0.81, 0.32, 0.06, 2, 0.0, 0.88)
            x0, x1 = (L / 2 - 0.02, L / 2 + 0.06) if sx > 0 else (-L / 2 - 0.06, -L / 2 + 0.02)
            s.mesh("Trim", STONE, extrude_mesh(ring, -x1, -x0, holes=[hole], R=SIDE))
        s.box("Soil", SOIL, (0, 1.81, 0), (L / 2 - 0.15, 0.02, 1.15), 0.0)
        rng = np.random.default_rng(seed)
        clumps = []
        x = -L / 2 + 1.0
        while x < L / 2 - 0.9:
            for z in (-0.4, 0.4):
                r = rng.uniform(0.62, 0.78)
                clumps.append(((x + rng.uniform(-0.2, 0.2), 2.05 + r * 0.35, z + rng.uniform(-0.1, 0.1)), r))
            if rng.uniform() < 0.7:
                r = rng.uniform(0.55, 0.7)
                clumps.append(((x + rng.uniform(-0.3, 0.3), 2.55 + r * 0.3, rng.uniform(-0.2, 0.2)), r))
            x += rng.uniform(0.95, 1.2)
        hedge, lit = _leafy(clumps, 0.25, seed, 0.05)
        hedge = cut(hedge, half_space((0, 1.82, 0), (0, 1, 0)))
        s.add("Leaves", LEAF_DARK, hedge, h=0.045, tris=int(230 * L))
        s.add("LeavesLit", LEAF, lit, h=0.04, tris=int(110 * L))
        spots = []
        for _ in range(int(L * 1.2)):
            spots.append(((rng.uniform(-L / 2 + 0.7, L / 2 - 0.7), 5.0, rng.uniform(-0.75, 0.75)), (0, -1, 0)))
        for _ in range(int(L * 0.5)):
            side = 1 if rng.uniform() < 0.5 else -1
            spots.append(((rng.uniform(-L / 2 + 0.8, L / 2 - 0.8), rng.uniform(2.2, 2.8), side * 3.0), (0, 0, -side)))
        _bloom(s, hedge, spots, 0.17, rng)
        return s

    return build


# ------------------------------------------------------------------ the ticket booth and notice board


def _side_frame(x: float, zc: float, yc: float, hz: float, hy: float):
    """A raised moulding round a panel on a side wall at x (z, y half sizes hz, hy)."""
    ring = rounded_rect(hz, hy, 0.15, 3, zc, yc)
    hole = rounded_rect(hz - 0.14, hy - 0.14, 0.06, 2, zc, yc)
    x0, x1 = (x - 0.02, x + 0.06) if x > 0 else (x - 0.06, x + 0.02)
    return extrude_mesh(ring, -x1, -x0, holes=[hole], R=SIDE)


def _scallops(x0: float, x1: float, top: float, depth: float, r: float):
    """A valance outline from x0 to x1 hanging from y = top: a band `depth` tall with a row of
    round scallops under it."""
    n = max(1, int(round((x1 - x0) / (2 * r))))
    w = (x1 - x0) / n
    shapes = [sbox(x0, top - depth, x1, top)] + [Point(x0 + w * (i + 0.5), top - depth).buffer(w / 2, quad_segs=3) for i in range(n)]
    poly = unary_union(shapes).intersection(sbox(x0, top - depth - w, x1, top))
    return [tuple(q) for q in list(poly.exterior.coords)[:-1]]


def ticket_booth() -> Sculpt:
    """The plaza's ticket booth, 7.5 wide and 9.6 tall: a teal kiosk with cream corner pilasters,
    portholes in its sides, a roller shutter padlocked over its window with a CLOSED card hung
    on it, a wooden counter on cove brackets with a service bell, a chalkboard of prices, a
    scalloped valance, a curved hipped roof with gold ridges and a brass finial, and an arched
    marquee with bulbs round it. Anchors: Sign (the marquee), Closed, Prices."""
    s = Sculpt()
    s.box("Base", TEAL_DARK, (0, 0.16, 0), (3.3, 0.16, 2.8), 0.05, tol=0.01)
    s.box("Body", TEAL, (0, 3.36, 0), (3.0, 3.04, 2.5), 0.1, tol=0.01)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 2.92, sz * 2.42
            s.box("Pilaster", CREAM, (x, 3.36, z), (0.3, 3.04, 0.3), 0.08, tol=0.01)
            s.box("Pilaster", CREAM, (x, 0.5, z), (0.38, 0.18, 0.38), 0.05, tol=0.01)
            s.box("Pilaster", CREAM, (x, 6.22, z), (0.38, 0.16, 0.38), 0.05, tol=0.01)
    # the sides: a moulded panel and a brass porthole each
    for sx in (-1, 1):
        s.mesh("Trim", TEAL_DARK, _side_frame(sx * 3.0, 0.0, 2.0, 1.7, 1.25))
        s.ring("Brass", BRASS, (sx * 3.03, 4.75, 0.0), 0.72, 0.09, R=axis_to((sx, 0, 0)), tol=0.012, reflectance=0.25)
        s.cyl("Glass", GLASS_DARK, (sx * 2.98, 4.75, 0.0), (sx * 3.03, 4.75, 0.0), 0.7, r=0.0, tol=0.01)
    # the window: a cream moulding, the shutter's slats, its housing and bottom bar
    s.mesh("Pilaster", CREAM, extrude_mesh(rounded_rect(2.4, 1.45, 0.12, 3, 0.0, 4.7), -2.62, -2.48, holes=[rounded_rect(2.2, 1.3, 0.06, 2, 0.0, 4.7)]))
    for i in range(12):
        s.box("Shutter", STEEL, (0, 3.55 + 0.2 * i, -2.5), (2.18, 0.088, 0.035), 0.03, tol=0.01)
    s.box("ShutterDark", (110, 116, 128), (0, 5.9, -2.53), (2.2, 0.1, 0.07), 0.03, tol=0.01)
    s.box("ShutterDark", (110, 116, 128), (0, 3.44, -2.55), (2.2, 0.05, 0.06), 0.02, tol=0.01)
    # a padlock through the bottom bar
    s.box("ShutterDark", (110, 116, 128), (1.95, 3.86, -2.57), (0.1, 0.07, 0.02), 0.02, tol=0.01)
    s.box("Lock", BRASS, (1.95, 3.6, -2.64), (0.15, 0.13, 0.06), 0.04, tol=0.006, reflectance=0.25)
    s.ring("Steel", STEEL, (1.95, 3.73, -2.64), 0.09, 0.025, R=rot_x(90), arc=(180, 360), tol=0.004)
    # the CLOSED card on its string
    s.box("Notice", WHITE, (0, 4.55, -2.58), (1.15, 0.42, 0.02), 0.03, tol=0.02)
    for sx in (-1, 1):
        s.rope("String", CHARCOAL, [(sx * 0.95, 4.96, -2.6), (sx * 0.5, 5.2, -2.6), (0, 5.44, -2.6)], 0.018, sides=4, samples=2)
    s.lathe("Brass", BRASS, [(0, 5.4), (0.05, 5.4), (0.05, 5.48), (0, 5.48)], at=(0, 0, -2.6), segments=8)
    s.anchor("Closed", (0, 4.55, -2.61), size=(2.1, 0.75))
    # the counter on two cove brackets, with a service bell
    s.box("Counter", WOOD_LIGHT, (0, 3.32, -2.85), (2.5, 0.08, 0.45), 0.04, tol=0.01)
    cove = [(-2.5, 3.24), (-3.2, 3.24)] + arc_points(-3.2, 2.55, 0.65, 90, 0, 8) + [(-2.5, 2.55)]
    for xc in (-1.9, 1.9):
        s.mesh("Counter", WOOD_LIGHT, extrude_mesh(cove, -(xc + 0.05), -(xc - 0.05), R=SIDE))
    s.lathe("Brass", BRASS, fillet([(0, 3.4), (0.16, 3.4), (0.16, 3.44), (0.13, 3.47), (0.12, 3.58), (0.07, 3.65), (0.03, 3.67), (0.03, 3.73), (0, 3.75)], [0, 0.01, 0.01, 0.02, 0.04, 0.03, 0, 0.01, 0], 2), at=(-1.3, 0, -2.95), segments=16, reflectance=0.3)
    # a moulded panel on the left, the chalkboard of prices on the right
    s.mesh("Trim", TEAL_DARK, extrude_mesh(rounded_rect(1.0, 0.8, 0.15, 3, -1.3, 1.65), -2.56, -2.48, holes=[rounded_rect(0.86, 0.66, 0.06, 2, -1.3, 1.65)]))
    s.mesh("Counter", WOOD_DARK, extrude_mesh(rounded_rect(1.0, 0.8, 0.08, 3, 1.3, 1.65), -2.6, -2.48, holes=[rounded_rect(0.88, 0.68, 0.03, 2, 1.3, 1.65)]))
    s.box("Chalk", (44, 58, 52), (1.3, 1.65, -2.52), (0.9, 0.7, 0.02), 0.0)
    s.anchor("Prices", (1.3, 1.65, -2.55), size=(1.6, 1.3))
    # the back: a door with two panels and a knob, and a moulded panel
    s.mesh("Pilaster", CREAM, extrude_mesh(rounded_rect(0.98, 2.42, 0.08, 3, 1.0, 2.72), 2.48, 2.58, holes=[rounded_rect(0.86, 2.36, 0.04, 2, 1.0, 2.66)]))
    s.box("Door", WOOD_DARK, (1.0, 2.66, 2.52), (0.86, 2.34, 0.03), 0.02, tol=0.01)
    for yc in (1.55, 3.75):
        s.mesh("Door", WOOD_DARK, extrude_mesh(rounded_rect(0.6, 0.85, 0.08, 3, 1.0, yc), 2.54, 2.6, holes=[rounded_rect(0.5, 0.75, 0.04, 2, 1.0, yc)]))
    s.lathe("Brass", BRASS, [(0, 0), (0.08, 0), (0.1, 0.06), (0.06, 0.1), (0.03, 0.16), (0.1, 0.22), (0.1, 0.27), (0, 0.29)], at=(0.35, 2.7, 2.55), R=rot_x(90), segments=12, reflectance=0.3)
    s.mesh("Trim", TEAL_DARK, extrude_mesh(rounded_rect(0.85, 1.9, 0.15, 3, -1.45, 2.7), 2.48, 2.56, holes=[rounded_rect(0.71, 1.76, 0.06, 2, -1.45, 2.7)]))
    # fascia, cornice and a scalloped valance all round
    s.box("Fascia", TEAL_DARK, (0, 6.62, 0), (3.5, 0.22, 3.0), 0.06, tol=0.01)
    s.box("Pilaster", CREAM, (0, 6.88, 0), (3.6, 0.05, 3.1), 0.03, tol=0.01)
    front = _scallops(-3.5, 3.5, 6.42, 0.22, 0.25)
    side = _scallops(-3.0, 3.0, 6.42, 0.22, 0.25)
    s.mesh("Valance", CHEESE, extrude_mesh(front, -3.05, -2.99))
    s.mesh("Valance", CHEESE, extrude_mesh(front, 2.99, 3.05))
    s.mesh("Valance", CHEESE, extrude_mesh(side, -3.55, -3.49, R=SIDE))
    s.mesh("Valance", CHEESE, extrude_mesh(side, 3.49, 3.55, R=SIDE))
    # the roof: a curved hip with gold ridges, and a finial
    rows = [(6.93, 1.0), (7.08, 1.0), (7.5, 0.8), (7.95, 0.55), (8.35, 0.32), (8.6, 0.16), (8.72, 0.06)]
    s.mesh("Roof", (196, 64, 60), loft_mesh(rounded_rect(3.75, 3.25, 0.25, 4), rows))
    for sx in (-1, 1):
        for sz in (-1, 1):
            pts = [(sx * 3.68 * sc, y + 0.02, sz * 3.18 * sc) for y, sc in rows[1:-1]]
            s.rope("Ridge", CHEESE, pts, 0.07, sides=6, samples=3)
    s.lathe("Brass", BRASS, fillet([(0, 8.65), (0.16, 8.65), (0.24, 8.85), (0.2, 9.05), (0.08, 9.2), (0, 9.42)], [0, 0.02, 0.05, 0.04, 0.02, 0], 2), segments=12, reflectance=0.25)
    # the marquee: an arched board with a red border and bulbs round it
    arch = scale(Point(0, 0).buffer(1.0, quad_segs=12), 2.6, 0.62, origin=(0, 0))
    board = unary_union([sbox(-2.6, 6.95, 2.6, 7.8), translate(arch, 0, 7.8).intersection(sbox(-2.6, 7.8, 2.6, 9.0))])
    inner = board.buffer(-0.14, join_style=2)
    s.mesh("Marquee", CHEESE, extrude_mesh([tuple(q) for q in list(inner.exterior.coords)[:-1]], -3.2, -3.1))
    s.mesh("MarqueeRim", RED_DARK, extrude_mesh([tuple(q) for q in list(board.exterior.coords)[:-1]], -3.24, -3.08, holes=[[tuple(q) for q in list(inner.exterior.coords)[:-1]]]))
    rim = board.buffer(-0.07, join_style=2).exterior
    for i in range(20):
        q = rim.interpolate(i / 20, normalized=True)
        s.mesh("Bulbs", WARM_LIGHT, _bead((q.x, q.y, -3.27), 0.08))
    s.style("Bulbs", material="Neon")
    s.anchor("Sign", (0, 7.62, -3.21), size=(4.4, 1.0))
    return s


def notice_board() -> Sculpt:
    """A double-sided notice board on two iron posts with brass finials, its cork faces 6 by 4
    under a little arched cap, each with a navy poster pinned up (anchors Front and Back) and a
    couple of notes."""
    s = Sculpt()
    for x in (-3.42, 3.42):
        s.lathe("Iron", CHARCOAL, fillet([(0, 0), (0.34, 0), (0.34, 0.16), (0.22, 0.32), (0.17, 0.45), (0.15, 9.0), (0, 9.0)], [0, 0.02, 0.03, 0.04, 0.02, 0, 0], 2), at=(x, 0, 0), segments=12)
        s.lathe("Brass", BRASS, [(0, 8.95), (0.2, 9.0), (0.26, 9.22), (0.17, 9.42), (0, 9.6)], at=(x, 0, 0), segments=10, reflectance=0.25)
    s.mesh("Iron", CHARCOAL, extrude_mesh(rounded_rect(3.3, 2.3, 0.1, 3, 0.0, 6.4), -0.16, 0.16, holes=[rounded_rect(3.05, 2.05, 0.04, 2, 0.0, 6.4)]))
    cap = unary_union([sbox(-3.3, 8.62, 3.3, 8.82), translate(scale(Point(0, 0).buffer(1.0, quad_segs=12), 3.3, 0.5, origin=(0, 0)), 0, 8.82).intersection(sbox(-3.3, 8.82, 3.3, 9.5))])
    s.mesh("Iron", CHARCOAL, extrude_mesh([tuple(q) for q in list(cap.exterior.coords)[:-1]], -0.22, 0.22))
    s.box("Cork", (196, 156, 108), (0, 6.4, 0), (3.06, 2.06, 0.09), 0.0)
    for side in (-1, 1):
        z = side * 0.1
        s.box("Poster", NAVY, (-0.45, 6.4, z), (2.2, 1.55, 0.012), 0.0, R=rot_z(side * 1.5))
        for px, py in ((-2.5, 7.8), (1.6, 7.8), (-2.5, 5.0), (1.6, 5.0)):
            s.lathe("Pins", RED, [(0, 0), (0.07, 0), (0.07, 0.04), (0, 0.06)], at=(px + 0.02, py, z + side * 0.012), R=rot_x(-90 * side), segments=8)
        s.box("Notes", CREAM, (2.35, 7.35, z), (0.42, 0.52, 0.012), 0.0, R=rot_z(side * -6))
        s.box("Flyer", PINK, (2.32, 5.5, z), (0.44, 0.58, 0.012), 0.0, R=rot_z(side * 5))
        for px, py in ((2.35, 7.82), (2.3, 6.03)):
            s.lathe("Pins", RED, [(0, 0), (0.06, 0), (0.06, 0.04), (0, 0.06)], at=(px, py, z + side * 0.012), R=rot_x(-90 * side), segments=8)
    s.anchor("Front", (-0.45, 6.4, -0.115), size=(4.2, 2.9))
    s.anchor("Back", (-0.45, 6.4, 0.115), look=(0, 0, 1), size=(4.2, 2.9))
    return s


def pediment_cheese() -> Sculpt:
    """The big cheese wedge set into the portico's pediment, 6 long and 3.6 tall, 0.8 thick,
    holes in both faces. Its faces look along x (turn it to face the plaza)."""
    s = Sculpt()
    cheese, rind = cartoon_wedge(6.0, 3.6, 0.8, seed=5, holes=10)
    s.mesh("Cheese", CHEESE, cheese)
    s.mesh("Rind", RIND, rind)
    s.style("Cheese", reflectance=0.1)
    return s


MODELS = {
    "Fountain": fountain,
    "Pigeon": pigeon(False),
    "PigeonPeck": pigeon(True),
    "SleepingCat": sleeping_cat,
    "TreeA": tree(3, LEAF),
    "TreeB": tree(8, LEAF_DARK),
    "TreeC": tree(15, (104, 176, 80)),
    "Bush": bush(4, False),
    "BushFlowers": bush(11, True),
    "Planter14": planter(14.0, 1),
    "Planter18": planter(18.0, 3),
    "TicketBooth": ticket_booth,
    "NoticeBoard": notice_board,
    "PedimentCheese": pediment_cheese,
}
