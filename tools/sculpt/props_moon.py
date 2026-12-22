"""The Moon Cheese Planetarium: a grumpy moon with a rocket in its eye hanging under a dome of
stars, the rocket Gouda 11 at its launch tower, the Edam lander on a patch of real moon with an
astronaut mouse and a rover, the star projector, mission control, planets, and things on the walls.

Coordinates as everywhere in tools/sculpt: y up, the model faces -Z, studs. Things that hang on a
wall have their back at z = 0; things that hang from above say where their origin is.
"""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, band_mesh, cylinder_mesh, extrude_mesh, rounded_prism, rounded_rect, sheet_mesh, sphere_mesh
from kit import exit_point, hand, on_surface
from mesher import Mesh, Piece, lathe_mesh, merge, mesh_piece, split_mesh, sweep_mesh
from model import Sculpt
from palette import CHEESE, WAX
from sdf import (
    Shape,
    blend,
    bumps,
    cut,
    displace,
    ellipsoid,
    fillet,
    half_space,
    intersect,
    place,
    rot_x,
    rot_y,
    rot_z,
    round_box,
    round_cone,
    shell,
    sphere,
    vec,
)

MOON = (246, 224, 140)
MOON_DARK = (222, 188, 98)
MOON_DUST = (226, 212, 170)
MOON_SHADE = (196, 176, 130)
NIGHT = (18, 20, 52)
NIGHT_LIGHT = (40, 48, 104)
WHITE = (242, 242, 238)
SILVER = (188, 196, 208)
SILVER_DARK = (112, 118, 134)
GRAPHITE = (52, 56, 70)
GOLD = (226, 180, 74)
FOIL = (232, 184, 84)
BRASS = (202, 160, 84)
RED = (214, 58, 48)
ORANGE = (240, 128, 44)
CYAN = (96, 226, 244)
STAR = (255, 246, 206)
FUR = (176, 150, 132)
FUR_LIGHT = (240, 222, 200)
PINK = (238, 164, 158)
INK = (24, 22, 28)
OAK_DARK = (88, 56, 36)
SHINE = 0.2

PLAN = rot_x(-90)
UP = vec(0, 1, 0)


def _solid(shape, h: float, tol: float, tris: int | None = None) -> Mesh:
    return mesh_piece(Piece(shape, h, tris, 220.0, None, tol))


def _at(r: float, deg: float, y: float = 0.0):
    a = math.radians(deg)
    return vec(r * math.cos(a), y, -r * math.sin(a))


def _arc(r: float, a0: float, a1: float, n: int, cx: float = 0.0, cy: float = 0.0):
    return [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def _disc(r: float, n: int = 24, cx: float = 0.0, cy: float = 0.0):
    return _arc(r, 0, 360, n + 1, cx, cy)[:-1]


def _plan(outline, y0: float, y1: float, holes=()) -> Mesh:
    return extrude_mesh(outline, y0, y1, holes, R=PLAN)


def _moved(m: Mesh, R, t) -> Mesh:
    R = np.asarray(R, dtype=np.float64)
    return Mesh((m.verts @ R.T + np.asarray(t)).astype(np.float32), m.faces, (m.normals @ R.T).astype(np.float32))


def _toward(d) -> np.ndarray:
    """A rotation carrying +Y onto d."""
    d = np.asarray(d, dtype=np.float64)
    d = d / np.linalg.norm(d)
    side = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
    side /= np.linalg.norm(side)
    return np.stack([side, d, np.cross(side, d)], axis=1)


def _star(r: float, points: int = 5, inner: float = 0.42):
    return [
        ((r if k % 2 == 0 else r * inner) * math.cos(math.pi / 2 + math.pi * k / points), (r if k % 2 == 0 else r * inner) * math.sin(math.pi / 2 + math.pi * k / points))
        for k in range(points * 2)
    ]


def _rod(a, b, r: float, sides: int = 8) -> Mesh:
    return sweep_mesh([a, b], r, sides, 1)


def _mouse_outline(k: float):
    """A mouse's head seen from the front, as three discs, k across."""
    return [_disc(0.32 * k, 22, 0, -0.08 * k), _disc(0.21 * k, 16, -0.31 * k, 0.24 * k), _disc(0.21 * k, 16, 0.31 * k, 0.24 * k)]


def _crest(k: float, z0: float, z1: float) -> Mesh:
    return Solid.union_all([Solid.of(extrude_mesh(o, z0, z1)) for o in _mouse_outline(k)]).mesh()


# ------------------------------------------------------------------ the moon

MOON_R = 9.0


def moon() -> Sculpt:
    """The moon, 18 across, its middle at the origin. It is made of cheese, it has a face, and
    somebody has parked a rocket in its eye. Its cables run up to the dome."""
    s = Sculpt()
    R = MOON_R
    rng = np.random.default_rng(11)
    eyes = {-1: vec(-3.1, 1.9, -7.9), 1: vec(3.1, 1.9, -7.9)}
    # craters, kept off the middle of the face
    craters: list[tuple[np.ndarray, float]] = []
    for d, size in (((0.18, 0.86, -0.48), 1.0), ((-0.42, 0.72, -0.55), 0.7), ((0.72, 0.55, -0.43), 0.85), ((-0.86, 0.3, -0.42), 0.95), ((0.9, -0.05, -0.42), 0.75), ((-0.04, 0.68, -0.73), 0.5), ((-0.8, -0.42, -0.42), 0.6), ((0.62, -0.62, -0.48), 0.8), ((-0.48, -0.66, -0.57), 0.5)):
        craters.append((np.array(d) / np.linalg.norm(d), size))
    tries = 0
    while len(craters) < 44 and tries < 4000:
        tries += 1
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        size = float(rng.choice([0.55, 0.75, 1.0, 1.4, 1.9], p=[0.3, 0.27, 0.2, 0.14, 0.09]))
        if d[2] < -0.55 and -0.72 < d[1] < 0.58 and abs(d[0]) < 0.74:
            continue
        if any(math.acos(max(-1.0, min(1.0, float(d @ e)))) * R < size + r + 0.35 for e, r in craters):
            continue
        craters.append((d, size))

    lumps = bumps(0.75, 5)
    dirs = np.array([d for d, _ in craters])
    sizes = np.array([r for _, r in craters])

    def rim(p):
        """How far p is outside the nearest crater's rim, measured round the moon."""
        u = p / np.maximum(np.linalg.norm(p, axis=1, keepdims=True), 1e-6)
        away = np.arccos(np.clip(u @ dirs.T, -1, 1)) * R - sizes
        return away.min(axis=1)

    def ground(p):
        r = np.linalg.norm(p, axis=1)
        u = p / np.maximum(r[:, None], 1e-6)
        away = np.arccos(np.clip(u @ dirs.T, -1, 1)) * R
        t = away / sizes
        bowl = np.where(t < 1, -(1 - t**2) * sizes * 0.42, 0.0).min(axis=1)
        lip = (np.exp(-(((t - 1.12) / 0.26) ** 2)) * sizes * 0.12).max(axis=1)
        return (r - R - bowl - lip - 0.1 * lumps(p)) * 0.85

    ball = Shape(ground, vec(-R - 0.6, -R - 0.6, -R - 0.6), vec(R + 0.6, R + 0.6, R + 0.6))
    # the face: cheeks, a nose like a potato, heavy brows, a howl of a mouth
    nose = blend([ellipsoid((0, -0.6, -9.3), (1.25, 1.35, 1.35)), ellipsoid((0, 0.9, -8.9), (0.7, 1.5, 0.8))], 0.6)
    cheeks = [ellipsoid((sx * 4.3, -1.7, -7.35), (1.9, 1.5, 1.3), rot_z(sx * 18)) for sx in (-1, 1)]
    chin = ellipsoid((0, -6.6, -6.5), (2.2, 1.3, 1.5))
    brows = [
        round_cone((-5.1, 4.0, -7.2), (-1.15, 3.25, -9.0), 0.55, 0.75),
        round_cone((5.0, 4.6, -6.9), (1.3, 4.6, -8.3), 0.5, 0.7),
    ]
    lips = ellipsoid((0.1, -4.35, -7.7), (2.75, 1.65, 1.35), rot_x(-26))
    face = blend([ball, nose, *cheeks, chin, *brows, lips], 0.55)
    mouth = ellipsoid((0.1, -4.45, -8.7), (2.05, 1.05, 2.4), rot_x(-26))
    face = cut(face, mouth, 0.42)
    for sx in (-1, 1):
        face = cut(face, ellipsoid(eyes[sx] + vec(0, 0, -0.35), (1.75, 1.3, 1.25)), 0.42)
    whole = _solid(face, 0.155, 0.02, 30000)
    front, back = split_mesh(whole, lambda p: p[:, 2] + 0.02)
    for name, half in (("MoonFace", front), ("MoonBack", back)):
        pits, land = split_mesh(half, lambda p: rim(p) + 0.12)
        s.mesh(name, MOON, land)
        s.mesh(name + "Pits", MOON_DARK, pits)
    # inside the mouth: dark, a tongue, two rows of teeth like a mouse trap
    s.add("Dark", (120, 54, 40), cut(ellipsoid((0.1, -4.4, -7.35), (2.4, 1.5, 1.55), rot_x(-26)), half_space((0, 0, -7.9), (0, 0, 1)), 0.0), h=0.14, tol=0.03, tris=600)
    s.add("Tongue", (232, 116, 104), ellipsoid((0.1, -5.05, -7.75), (1.25, 0.42, 0.95), rot_x(-10)), h=0.1, tol=0.02, tris=500)
    for k in range(6):
        x = -1.2 + 0.52 * k
        lift = 0.18 * (abs(x - 0.1) ** 1.6)
        s.box("Teeth", (252, 248, 232), (x, -3.72 - lift, -8.3 + 0.12 * abs(x)), (0.23, 0.32, 0.12), 0.09, rot_x(-20), tol=0.02)
    # the good eye, glaring at the bad one
    e = eyes[-1]
    s.mesh("EyeWhite", (252, 250, 242), sphere_mesh(e + vec(0, 0, 0.42), 1.42, tol=0.012))
    look = vec(0.42, 0.02, -1.0) / np.linalg.norm(vec(0.42, 0.02, -1.0))
    c = e + vec(0, 0, 0.42)
    s.add("Iris", (86, 132, 74), intersect(sphere(c, 1.455), sphere(c + look * 1.42, 0.66)), h=0.07, tol=0.01, tris=500)
    s.add("Pupil", INK, intersect(sphere(c, 1.475), sphere(c + look * 1.44, 0.36)), h=0.05, tol=0.01, tris=300)
    s.mesh("Glint", (255, 255, 255), sphere_mesh(c + look * 1.44 + vec(-0.2, 0.26, 0), 0.12, tol=0.015))
    lid = cut(sphere(c, 1.6), half_space(c + vec(0, 0.52, 0), (0.24, 1, 0.12)), 0.08)
    s.add("MoonFace", MOON, lid, h=0.075, tol=0.012, tris=1100)
    # the bad eye: a rocket up to its fins, and melted moon running out round it
    e = eyes[1]
    way = vec(0.46, 0.3, -1.0)
    way = way / np.linalg.norm(way)
    T = _toward(way)  # local +Y points out of the eye, along the rocket to its tail
    foot = e + vec(0, 0, 0.5)
    goo = blend(
        [
            place(ellipsoid((0, 0.75, 0), (1.65, 0.8, 1.5)), T, foot),
            round_cone(e + vec(-0.5, -0.5, -0.4), e + vec(-0.75, -2.2, -0.75), 0.42, 0.3),
            round_cone(e + vec(0.35, -0.6, -0.4), e + vec(0.45, -3.3, -0.15), 0.45, 0.34),
            round_cone(e + vec(1.05, -0.4, -0.2), e + vec(1.3, -1.8, 0.1), 0.38, 0.28),
        ],
        0.4,
    )
    s.add("Goo", (250, 196, 66), goo, h=0.1, tol=0.016, tris=2200, reflectance=0.08)

    def out(profile, part, colour, seg=26, shine=0.0):
        s.mesh(part, colour, lathe_mesh(profile, seg, T, foot, 32.0), reflectance=shine)

    out([(1.02, 0.6), (1.1, 1.6), (1.1, 2.4)], "RocketWhite", WHITE)
    out([(1.1, 2.4), (1.09, 2.9)], "RocketRed", RED)
    out([(1.09, 2.9), (1.0, 3.9), (0.84, 4.5)], "RocketWhite", WHITE)
    out([(0.84, 4.5), (0.9, 4.55), (0.86, 4.75), (0.55, 4.8)], "Silver", SILVER, shine=SHINE)
    out([(0.36, 4.75), (0.62, 5.35), (0.54, 5.35), (0.3, 4.8)], "Silver", SILVER_DARK, 20, SHINE)
    for k in range(4):
        fin = rounded_prism([(0.85, 2.7), (1.75, 3.9), (1.85, 5.1), (1.55, 5.1), (0.75, 4.3)], -0.1, 0.1, 0.05)
        s.mesh("RocketRed", RED, _moved(fin.mesh(), T @ rot_y(45 + 90 * k), foot))
    port = T @ rot_y(-60)
    s.mesh("Silver", SILVER, _moved(lathe_mesh([(0.28, 0), (0.44, 0), (0.44, 0.12), (0.28, 0.12)], 18, rot_x(-90), (0, 1.95, -1.04)), port, foot), reflectance=SHINE)
    s.mesh("Port", CYAN, _moved(lathe_mesh([(0, 0.06), (0.3, 0.06)][::-1], 14, rot_x(-90), (0, 1.95, -1.04)), port, foot), material="Neon")
    # cables up to the dome
    for k in range(4):
        d = _at(1, 45 + 90 * k)
        a, b = d * 4.2 + vec(0, 7.75, 0), d * 9.0 + vec(0, 21.6, 0)
        s.mesh("Cable", GRAPHITE, _rod(a, b, 0.07, 6))
        s.lathe("Silver", SILVER, [(0, -0.3), (0.5, -0.3), (0.5, 0.05), (0.2, 0.3), (0, 0.3)], at=a, R=_toward(b - a), segments=14, reflectance=SHINE)
    s.anchor("Rocket", foot + way * 5.4, look=way, size=(1, 1))
    return s


# ------------------------------------------------------------------ the dome


DOME = 19.0
DOME_Y, DOME_RISE = 2.2, 15.5


def _dome_at(a: float, deg: float, inset: float = 0.0):
    """A spot on the inside of the dome, a = height angle, and the way out of its surface into the room."""
    n = -(_at(1, deg) * math.cos(a) + vec(0, math.sin(a), 0))
    return _at(DOME * math.cos(a), deg, DOME_Y + DOME_RISE * math.sin(a)) + n * inset, n


def _on_dome(m2: list, a: float, deg: float, size: float, thick: float, inset: float = 0.03) -> Mesh:
    p, n = _dome_at(a, deg, inset)
    up = vec(0, math.cos(a), 0) - _at(1, deg) * math.sin(a)
    right = np.cross(up, n)
    return extrude_mesh([(x * size, y * size) for x, y in m2], 0.0, thick, R=np.stack([right, up, n], axis=1), t=p)


# star pictures: stars at (across, up), and which are joined
PICTURES = {
    "mouse": (
        [(-3.4, 1.9), (-2.6, 3.0), (-1.4, 2.6), (-1.2, 1.4), (0, 1.8), (1.2, 1.4), (1.4, 2.6), (2.6, 3.0), (3.4, 1.9), (2.4, 0.8), (1.7, -1.2), (0, -2.4), (-1.7, -1.2), (-2.4, 0.8)],
        [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 0)],
        [(-0.9, 0.1), (0.9, 0.1), (0, -1.2)],
    ),
    "wedge": (
        [(-3.6, -1.6), (3.2, -1.8), (3.3, 0.6), (-3.5, 0.0), (1.6, 2.4)],
        [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (4, 2)],
        [(-1.4, -0.9), (0.6, -0.7), (2.0, -0.9)],
    ),
    "cat": (
        [(-4.2, -1.4), (-3.2, 0.9), (-1.0, 1.2), (1.0, 1.0), (1.7, 2.9), (2.4, 2.0), (3.3, 2.0), (4.0, 2.9), (4.3, 1.0), (3.2, -0.2), (1.8, -0.4), (1.5, -2.3), (-2.0, -0.4), (-2.4, -2.3), (-5.0, 0.6)],
        [(14, 0), (0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (10, 12), (12, 13), (12, 1)],
        [(2.5, 1.1), (3.5, 1.1)],
    ),
}


def dome_inside() -> Sculpt:
    """Looking up: a silver ring, a strip of blue light, then a night sky with the Milk Way
    across it and three star pictures. The room's ceiling is at y = 0."""
    s = Sculpt()
    q = DOME + 0.42
    square = [(-q, -q), (q, -q), (q, q), (-q, q)]
    s.mesh("Panel", NIGHT_LIGHT, _plan(square, 0.0, 0.92, [_disc(DOME + 0.1, 96)]))
    ring = fillet([(DOME + 1.3, -0.02), (DOME + 1.3, -0.5), (DOME + 0.4, -0.85), (DOME - 0.4, -0.85), (DOME - 0.5, 0.1), (DOME, 0.15), (DOME, 1.3)], [0, 0.12, 0.2, 0.12, 0.1, 0.05, 0], 3)
    s.lathe("Silver", SILVER, ring[::-1], segments=96, reflectance=SHINE)
    s.lathe("Strip", CYAN, [(DOME + 0.02, 1.3), (DOME - 0.12, 1.36), (DOME - 0.12, 1.62), (DOME + 0.02, 1.7)][::-1], segments=96, material="Neon")
    s.lathe("Silver", SILVER, [(DOME, 1.7), (DOME - 0.3, 1.8), (DOME - 0.3, 2.1), (DOME, 2.25)][::-1], segments=96, reflectance=SHINE)
    for k in range(24):
        s.box("SilverDark", SILVER_DARK, _at(DOME - 0.04, 15 * k + 7.5, 0.62), (0.5, 0.3, 0.09), 0.03, rot_y(15 * k + 97.5), tol=0.02)
    prof = [(DOME * math.cos(a), DOME_Y + DOME_RISE * math.sin(a)) for a in np.linspace(0, math.pi / 2, 22)]
    s.lathe("Sky", NIGHT, prof[::-1], segments=72, crease=80)
    # the Milk Way: overlapping soft patches along a great arch
    rng = np.random.default_rng(8)
    for k in range(46):
        t = (k + 0.5) / 46
        a = math.radians(14 + 150 * t)
        deg = 62.0 if a < math.pi / 2 else 242.0
        a = min(a, math.pi - a)
        size = rng.uniform(0.8, 2.0)
        blob = [(math.cos(q) * rng.uniform(0.75, 1.1), math.sin(q) * rng.uniform(0.6, 1.0)) for q in np.linspace(0, 2 * math.pi, 11, endpoint=False)]
        s.mesh("MilkWay" if k % 2 else "MilkWayDim", (74, 78, 146) if k % 2 else (54, 56, 118), _on_dome(blob, a, deg + rng.normal(0, 5) / max(math.cos(a), 0.25), size, 0.05, 0.04 + 0.03 * (k % 3)))
    # stars, more of them along the Milk Way
    count = 0
    while count < 330:
        a = math.asin(rng.uniform(0.05, 0.98))
        deg = rng.uniform(0, 360)
        if count % 3 == 0:
            deg = float(rng.choice([62.0, 242.0])) + rng.normal(0, 9) / max(math.cos(a), 0.25)
        size = float(rng.choice([0.08, 0.12, 0.17], p=[0.55, 0.32, 0.13]))
        s.mesh("Stars", STAR, _on_dome([(0, 1), (-0.32, 0.32), (-1, 0), (-0.32, -0.32), (0, -1), (0.32, -0.32), (1, 0), (0.32, 0.32)] if size > 0.1 else [(0, 1), (-1, 0), (0, -1), (1, 0)], a, deg, size, 0.05, 0.12), material="Neon")
        count += 1
    # the star pictures
    for name, deg, height, k in (("mouse", 118, 36, 1.05), ("wedge", 0, 34, 1.0), ("cat", 300, 33, 0.95)):
        stars, joined, extra = PICTURES[name]
        F_p, F_n = _dome_at(math.radians(height), deg)
        up = vec(0, math.cos(math.radians(height)), 0) - _at(1, deg) * math.sin(math.radians(height))
        right = np.cross(up, F_n)

        def on(x, y):
            """Straight out from the dome's middle onto its surface, through the flat drawing."""
            p = F_p + right * x * k + up * y * k
            o = vec(0, DOME_Y, 0)
            d = p - o
            g = math.sqrt((d[0] ** 2 + d[2] ** 2) / (DOME - 0.2) ** 2 + (d[1] / (DOME_RISE - 0.2)) ** 2)
            return o + d / g

        for i, j in joined:
            s.mesh("Lines", (120, 190, 240), _rod(on(*stars[i]), on(*stars[j]), 0.045, 4), material="Neon")
        for x, y in stars + extra:
            p = on(x, y)
            n = vec(0, DOME_Y + 4, 0) - p
            n = n / np.linalg.norm(n)
            fr = np.stack([np.cross(UP, n) / np.linalg.norm(np.cross(UP, n)), np.cross(n, np.cross(UP, n) / np.linalg.norm(np.cross(UP, n))), n], axis=1)
            s.mesh("Stars", STAR, extrude_mesh(_star(0.42), 0.0, 0.08, R=fr, t=p), material="Neon")
    s.lathe("Silver", SILVER, [(0, DOME_Y + DOME_RISE - 0.35), (1.1, DOME_Y + DOME_RISE - 0.3), (1.3, DOME_Y + DOME_RISE)][::-1], segments=28, reflectance=SHINE)
    return s


def dome_outside() -> Sculpt:
    """The observatory on the roof: a white drum with round windows, a silver dome in panels, open
    down one side (-Z) with a telescope looking out. The roof's surface is at y = 0.9."""
    s = Sculpt()
    R = DOME + 1.8
    s.lathe("White", WHITE, fillet([(R + 0.8, 0.8), (R + 0.8, 1.7), (R + 0.2, 1.95), (R, 2.1), (R, 5.4), (R + 0.5, 5.7), (R + 0.9, 5.9), (R + 0.9, 6.5), (R + 0.2, 6.7), (R - 0.4, 6.8)], [0, 0.1, 0.1, 0, 0, 0.1, 0.05, 0.1, 0.05, 0], 3), segments=88)
    s.lathe("Strip", CYAN, [(R + 0.86, 6.05), (R + 0.98, 6.1), (R + 0.98, 6.3), (R + 0.86, 6.35)], segments=88, material="Neon")
    for k in range(20):
        a = 18 * (k + 0.5)
        G = rot_y(a - 90)
        p = _at(R + 0.02, a, 3.8)
        s.mesh("Glow", (255, 226, 150), _moved(lathe_mesh([(0, 0.05), (0.8, 0.05)][::-1], 20, rot_x(-90)), G, p), material="Neon")
        s.mesh("Silver", SILVER, _moved(lathe_mesh([(0.76, 0), (1.12, 0), (1.12, 0.18), (0.98, 0.3), (0.76, 0.24)], 22, rot_x(-90)), G, p), reflectance=SHINE)
        s.box("White", WHITE, _at(R + 0.1, 18 * k, 3.8), (0.4, 1.7, 0.28), 0.06, rot_y(18 * k - 90), tol=0.02)
    # the dome, with a slit 5 wide up one side and over the top
    y0, rise = 6.8, 19.0
    half = 2.7

    def spot(a, deg, out=0.0):
        return _at((R - 0.1 + out) * math.cos(a), deg, y0 + (rise + out) * math.sin(a))

    shellm = lathe_mesh([((R - 0.1) * math.cos(a), y0 + rise * math.sin(a)) for a in np.linspace(0, math.pi / 2, 26)], 88, None, (0, 0, 0), 80.0)
    # (kept: everything but |x| < half on the -Z side up to just past the top)
    _, kept = split_mesh(shellm, lambda p: np.maximum(np.abs(p[:, 0]) - half, p[:, 2] - 2.2))
    s.mesh("Dome", (206, 212, 222), kept, reflectance=0.16)
    s.mesh("DomeInside", (70, 76, 100), Mesh(kept.verts * 0.985, kept.faces[:, ::-1].copy(), -kept.normals))
    for k in range(20):
        deg = 18 * k + 9
        if abs(_at(R, deg)[0]) < 5 and _at(R, deg)[2] < 0:
            continue
        angs = np.linspace(0.0, 1.38, 9)
        s.mesh("Seam", SILVER_DARK, band_mesh([spot(a, deg, 0.05) for a in angs], 0.36, 0.24, [_at(1, deg) * math.cos(a) + UP * math.sin(a) for a in angs], samples=3), reflectance=SHINE)
    for f in (0.3, 0.62, 0.95):
        r = (R - 0.05) * math.cos(f)
        gap = math.degrees(math.asin(min(1.0, (half + 0.4) / r)))
        s.ring("Seam", SILVER_DARK, (0, y0 + rise * math.sin(f), 0), r, 0.14, tol=0.03, reflectance=SHINE, arc=(-90 + gap, 270 - gap))
    # the slit's raised lips, and its two shutters slid aside
    for sx in (-1, 1):
        x = sx * (half + 0.05)
        angs = np.linspace(0.0, 1.62, 16)
        rr = math.sqrt((R - 0.1) ** 2 - half**2)
        line = [vec(x, y0 + rise * math.sin(a) * rr / (R - 0.1), -rr * math.cos(a)) for a in angs]
        ups = [vec(0, math.sin(a), -math.cos(a)) for a in angs]
        s.mesh("White", WHITE, band_mesh(line, 0.5, 1.3, ups, samples=2))
        cover = [p + vec(sx * 1.75, -0.12, 0) + u * 0.42 for p, u in zip(line[1:], ups[1:])]
        s.mesh("White", WHITE, band_mesh(cover, 2.7, 0.22, ups[1:], samples=2))
    s.box("White", WHITE, (0, y0 + rise - 0.1, 2.2), (half + 0.4, 0.5, 0.4), 0.08, tol=0.02)
    # the telescope
    tilt = rot_x(-52)  # its +Y tips over toward -Z

    def tube(profile, part, colour, shine=0.0, seg=30):
        s.mesh(part, colour, lathe_mesh(profile, seg, tilt, (0, y0 + 2.0, 0.5), 32.0), reflectance=shine)

    tube([(1.9, 6.0), (1.9, 17.5)], "Tube", WHITE)
    tube([(1.9, 17.5), (2.3, 17.5), (2.35, 17.8), (2.35, 20.8), (2.2, 21.0), (1.95, 21.0), (1.95, 19.8)], "Tube", WHITE)
    tube([(1.96, 19.8), (0, 20.2)][::-1], "Lens", (110, 170, 220), 0.3)
    for y in (9.0, 13.2, 17.2):
        tube([(1.9, y - 0.3), (2.12, y - 0.25), (2.12, y + 0.25), (1.9, y + 0.3)], "Brass", BRASS, SHINE)
    tube([(2.34, 18.6), (2.42, 18.65), (2.42, 19.5), (2.34, 19.55)], "Red", RED)
    F2 = tilt
    s.mesh("Brass", BRASS, _rod(F2 @ vec(0, 9, 2.6) + vec(0, y0 + 2, 0.5), F2 @ vec(0, 16.5, 2.6) + vec(0, y0 + 2, 0.5), 0.42, 14), reflectance=SHINE)
    s.anchor("Slit", (0, y0 + 8, -8), size=(2, 2))
    return s


# ------------------------------------------------------------------ Gouda 11


def rocket() -> Sculpt:
    """Gouda 11 on its launch pad, 24 tall: a white hull with a chequered belt, red fins and a
    nose cone cut from a wheel of cheese; portholes, one with the pilot waving."""
    s = Sculpt()
    # the pad
    s.lathe("Pad", SILVER_DARK, fillet([(0, 0), (4.6, 0), (4.6, 0.5), (4.2, 0.8), (0, 0.8)], [0, 0, 0.1, 0.1, 0], 3), segments=48)
    for k in range(24):
        s.mesh("Yellow" if k % 2 == 0 else "Ink", (250, 206, 60) if k % 2 == 0 else INK, _plan(_arc(4.1, 15 * k, 15 * k + 15, 4) + _arc(3.55, 15 * k + 15, 15 * k, 4), 0.78, 0.84))
    s.lathe("Ink", INK, [(0, 0.8), (2.2, 0.8), (2.2, 0.83), (0, 0.83)], segments=32)
    y = 3.3

    def hull(prof, part, colour, shine=0.0, seg=44, crease=30.0):
        s.mesh(part, colour, lathe_mesh([(r, y + h) for r, h in prof], seg, None, (0, 0, 0), crease), reflectance=shine)

    # engine bells
    for dx, dz, k in ((0, 0, 1.0), (1.05, 1.05, 0.55), (-1.05, 1.05, 0.55), (1.05, -1.05, 0.55), (-1.05, -1.05, 0.55)):
        bell = [(0.42, 0.3), (0.5, 0.0), (0.72, -0.6), (1.0, -1.5), (0.93, -1.5), (0.62, -0.6), (0.36, 0.0)]
        s.lathe("Bell", SILVER_DARK, [(r * k, y + h * k) for r, h in bell][::-1], at=(dx, 0, dz), segments=24, reflectance=SHINE)
        for h in (-0.45, -0.95):
            r = float(np.interp(h, [-1.5, -0.6, 0], [1.0, 0.72, 0.5]))
            s.ring("Silver", SILVER, (dx, y + h * k, dz), r * k + 0.02, 0.05 * k + 0.015, tol=0.03, reflectance=SHINE)
    # hull: tail, belt, body, cheese nose
    body = [(1.7, 0.1), (1.85, 0.2), (2.05, 1.4), (2.2, 3.2), (2.26, 5.0), (2.26, 8.0), (2.18, 10.0), (2.0, 12.0), (1.76, 13.6)]

    def rad(h):
        return float(np.interp(h, [b[1] for b in body], [b[0] for b in body]))

    def stretch(h0, h1):
        return [(rad(h0), h0), *[b for b in body if h0 < b[1] < h1], (rad(h1), h1)]

    hull([(0, 0.1), *stretch(0.1, 2.2)], "Red", RED)
    hull(stretch(2.2, 13.6), "White", WHITE)
    for h, w in ((2.2, 0.14), (6.1, 0.1), (10.7, 0.1), (13.6, 0.16)):
        r = rad(h)
        hull([(r - 0.02, h - w), (r + 0.09, h - w * 0.7), (r + 0.09, h + w * 0.7), (r - 0.02, h + w)], "Silver", SILVER, SHINE)
    for row in range(2):
        for k in range(20):
            if (k + row) % 2:
                continue
            h0, h1 = 6.35 + 0.62 * row, 6.97 + 0.62 * row
            s.mesh("Ink", INK, lathe_mesh([(rad(h0) + 0.015, y + h0), (rad(h1) + 0.015, y + h1)], 3, None, (0, 0, 0), 30.0, arc=(18 * k, 18 * k + 18)))
    hull([(rad(7.6) + 0.02, 7.62), (rad(7.8) + 0.02, 7.92)], "Red", RED)
    nose = [(0, 13.7), (1.72, 13.7), (1.62, 14.6), (1.34, 15.7), (0.95, 16.7), (0.5, 17.5), (0.2, 17.85), (0, 17.92)]
    cone = Solid.of(lathe_mesh([(r, y + h) for r, h in fillet(nose, [0, 0.12, 0.4, 0.6, 0.6, 0.3, 0.1, 0], 3)], 40))
    for h, deg, r in ((14.5, 250, 0.42), (15.3, 300, 0.3), (14.4, 320, 0.26), (15.9, 235, 0.24), (14.7, 200, 0.34), (15.6, 160, 0.32), (14.5, 120, 0.4), (16.6, 290, 0.18), (15.2, 80, 0.36), (14.6, 30, 0.3), (16.2, 20, 0.26)):
        cone = cone - Solid.of(sphere_mesh(_at(float(np.interp(h, [13.7, 14.6, 15.7, 16.7, 17.5], [1.72, 1.62, 1.34, 0.95, 0.5])) + r * 0.25, deg, y + h), r, tol=0.02))
    s.mesh("Cheese", CHEESE, cone.mesh())
    s.cyl("Silver", SILVER, (0, y + 17.8, 0), (0, y + 19.6, 0), 0.05, 0.0, tol=0.02, reflectance=SHINE)
    s.mesh("Beacon", RED, sphere_mesh((0, y + 19.7, 0), 0.17, tol=0.02), material="Neon")
    # fins standing on the pad
    fin = [(1.7, 4.3), (2.5, 3.6), (3.35, 1.9), (3.7, 0.0), (3.8, -2.2), (3.4, -2.45), (3.05, -2.2), (2.7, -0.3), (1.6, 0.6)]
    for k in range(4):
        F = rot_y(45 + 90 * k)
        s.mesh("Red", RED, _moved(rounded_prism(fillet(fin, [0, 0.8, 0.8, 0.8, 0.2, 0.2, 0.4, 0.8, 0], 4), -0.17, 0.17, 0.09).mesh(), F, (0, y, 0)))
        s.mesh("White", WHITE, _moved(rounded_prism([(2.6, 2.6), (3.25, 1.2), (3.4, 0.2), (2.75, 0.5), (2.35, 1.6)], -0.2, 0.2, 0.05).mesh(), F, (0, y, 0)))
        s.lathe("Silver", SILVER, [(0, -2.5), (0.42, -2.5), (0.42, -2.36), (0.2, -2.2), (0, -2.2)], at=F @ vec(3.42, 0, 0) + vec(0, y, 0), segments=16, reflectance=SHINE)
    # portholes on the front, a hatch below them
    for h, big in ((11.5, 0.62), (9.1, 0.78)):
        tip = math.degrees(math.atan2(rad(h - 0.5) - rad(h + 0.5), 1.0))
        F = rot_x(tip) @ rot_x(-90)
        c = vec(0, y + h, -rad(h) - 0.02)
        s.mesh("Silver", SILVER, lathe_mesh([(big, -0.12), (big + 0.24, -0.1), (big + 0.24, 0.12), (big + 0.12, 0.2), (big, 0.16)], 26, F, c), reflectance=SHINE)
        s.mesh("Port", (30, 46, 84), lathe_mesh([(0, 0.0), (big + 0.02, 0.0)][::-1], 22, F, c))
        for k in range(8):
            a = math.radians(45 * k + 22.5)
            s.mesh("SilverDark", SILVER_DARK, sphere_mesh(F @ vec((big + 0.13) * math.cos(a), 0.17, (big + 0.13) * math.sin(a)) + c, 0.05, tol=0.02))
    c = vec(0, y + 9.0, -rad(9.1) - 0.1)  # the pilot, in goggles
    s.add("Fur", FUR, blend([ellipsoid(c + vec(0, -0.05, 0.1), (0.44, 0.44, 0.3)), ellipsoid(c + vec(0, -0.2, -0.14), (0.22, 0.17, 0.22))], 0.1), h=0.045, tol=0.01, tris=700)
    for sx in (-1, 1):
        s.mesh("Fur", FUR, _moved(lathe_mesh([(0, -0.05), (0.22, -0.05), (0.22, 0.05), (0, 0.05)], 16, rot_x(90)), rot_y(0), c + vec(sx * 0.38, 0.4, 0.05)))
        s.mesh("Brass", BRASS, lathe_mesh([(0.09, 0), (0.17, 0), (0.17, 0.1), (0.09, 0.1)], 16, rot_x(-90), c + vec(sx * 0.18, 0.08, -0.17)), reflectance=SHINE)
        s.mesh("Ink", INK, lathe_mesh([(0, 0.05), (0.1, 0.05)][::-1], 12, rot_x(-90), c + vec(sx * 0.18, 0.08, -0.17)))
    s.mesh("Pink", PINK, sphere_mesh(c + vec(0, -0.14, -0.36), 0.07, tol=0.01))
    door = rounded_rect(0.85, 1.35, 0.4, 5)
    for grow, part, colour, z in ((0.14, "Silver", SILVER, 0.06), (0.0, "White", WHITE, 0.12)):
        arch = []
        for x, h in [(a * (1 + grow / 0.85), b * (1 + grow / 1.35)) for a, b in door]:
            arch.append((x, h))
        block = Solid.of(extrude_mesh(arch, -2.6, 0.0, t=(0, y + 4.3, 0)))
        ring = Solid.of(lathe_mesh([(0, y + 2.4), (rad(2.4) + z, y + 2.4), (rad(4.3) + z, y + 4.3), (rad(6.05) + z, y + 6.05), (0, y + 6.05)], 44))
        s.mesh(part, colour, (block & ring).mesh(), reflectance=SHINE if part == "Silver" else 0.0)
    s.ring("SilverDark", SILVER_DARK, (0.0, y + 4.3, -rad(4.3) - 0.2), 0.24, 0.045, R=rot_x(90), tol=0.02, reflectance=SHINE)
    # the name plate
    s.anchor("Glow", (0, 1.0, 0), look=(0, 1, 0), up=(0, 0, 1), size=(1, 1))
    return s


def gantry() -> Sculpt:
    """The launch tower that stands behind Gouda 11, 26 tall: a red lattice with three decks, a
    boarding arm reaching out -Z, fuel hoses and a flashing light. The rocket's middle is 6 in
    front of the tower's."""
    s = Sculpt()
    H, w = 24.5, 1.9
    s.box("Base", SILVER_DARK, (0, 0.4, 0), (2.7, 0.4, 2.7), 0.06, tol=0.02)
    corners = [vec(sx * w, 0, sz * w) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for c in corners:
        s.box("Red", (206, 60, 48), c + vec(0, H / 2 + 0.6, 0), (0.17, H / 2, 0.17), 0.0)
    levels = [0.8 + 3.95 * k for k in range(7)]
    for i, y in enumerate(levels):
        for k in range(4):
            a, b = corners[k], corners[(k + 1) % 4]
            m, d = (a + b) / 2, (b - a)
            R = rot_y(0) if abs(d[0]) > 0.1 else rot_y(90)
            s.box("Red", (206, 60, 48), m + vec(0, y, 0), (w, 0.13, 0.13), 0.0, R)
            if i < 6:
                y2 = levels[i + 1]
                p, q = (a, b) if (i + k) % 2 == 0 else (b, a)
                s.mesh("RedDark", (166, 44, 38), _rod(p + vec(0, y, 0), q + vec(0, y2, 0), 0.085, 5))
    for i in (2, 4, 6):
        y = levels[i]
        s.box("Deck", SILVER, (0, y + 0.16, 0), (w + 0.45, 0.07, w + 0.45), 0.02, tol=0.03)
        for k in range(4):
            a = rot_y(90 * k) @ vec(w + 0.4, 0, w + 0.4)
            b = rot_y(90 * k) @ vec(w + 0.4, 0, -w - 0.4)
            s.mesh("Yellow", (250, 206, 60), _rod(a + vec(0, y + 0.2, 0), a + vec(0, y + 1.5, 0), 0.06, 6))
            if k == 1 and i != 6:
                continue
            for h in (0.85, 1.5):
                s.mesh("Yellow", (250, 206, 60), _rod(a + vec(0, y + h, 0), b + vec(0, y + h, 0), 0.05, 6))
    # a ladder up the back
    for sx in (-1, 1):
        s.mesh("Silver", SILVER, _rod((sx * 0.45, 0.8, w + 0.35), (sx * 0.45, H, w + 0.35), 0.06, 6), reflectance=SHINE)
    for k in range(34):
        s.mesh("Silver", SILVER, _rod((-0.45, 1.2 + 0.69 * k, w + 0.35), (0.45, 1.2 + 0.69 * k, w + 0.35), 0.045, 5), reflectance=SHINE)
    # boarding arm at the hatch's height, to the rocket's skin
    y = levels[4] + 0.16
    s.box("Deck", SILVER, (0, y, -2.75), (0.85, 0.08, 1.15), 0.02, tol=0.03)
    for sx in (-1, 1):
        for h in (0.75, 1.4):
            s.mesh("Yellow", (250, 206, 60), _rod((sx * 0.8, y + h, -1.7), (sx * 0.8, y + h, -3.8), 0.05, 6))
        s.mesh("Yellow", (250, 206, 60), _rod((sx * 0.8, y, -3.8), (sx * 0.8, y + 1.4, -3.8), 0.06, 6))
        s.mesh("RedDark", (166, 44, 38), _rod((sx * 0.8, y - 1.6, -1.9), (sx * 0.8, y - 0.05, -3.6), 0.09, 6))
    # fuel hoses sagging across
    for x, y0, y1, c in ((-0.9, 6.5, 5.6, INK), (-0.55, 6.6, 5.2, (238, 196, 84)), (1.0, 15.0, 13.3, INK)):
        s.mesh("Hose" if c is INK else "CheeseHose", c, sweep_mesh([(x, y0, -w), (x, y0 - 1.0, -w - 0.9), (x * 0.9, y1 - 0.6, -w - 1.7), (x * 0.7, y1, -w - 2.3)], 0.15, 8, 4))
    # the light on top
    s.lathe("Silver", SILVER, [(0, H + 0.6), (0.5, H + 0.6), (0.5, H + 0.85), (0, H + 0.85)], segments=16, reflectance=SHINE)
    s.lathe("Beacon", RED, [(0, H + 0.85), (0.36, H + 0.85), (0.36, H + 1.3), (0.2, H + 1.55), (0, H + 1.6)], segments=16, material="Neon")
    # the board with its name
    s.box("Board", GRAPHITE, (0, 9.6, w + 0.62), (2.1, 0.7, 0.1), 0.05, tol=0.02)
    s.anchor("Beacon", (0, H + 1.1, 0), size=(1, 1))
    return s


# ------------------------------------------------------------------ the landing


GROUND_X, GROUND_Z = 14.0, 8.0


def _moon_ground():
    """The patch of moon's height at (x, z)."""
    rng = np.random.default_rng(21)
    pits = [(-9.6, -3.6, 2.5), (4.6, -5.4, 1.5), (11.2, 4.6, 2.2), (-2.6, 5.7, 1.6), (9.6, -3.9, 1.0), (-12.2, 4.4, 1.3), (1.0, 0.6, 0.0), (3.6, 6.4, 0.8), (-6.2, 1.2, 0.9)]
    for _ in range(22):
        pits.append((rng.uniform(-13, 13), rng.uniform(-7.2, 7.2), rng.uniform(0.25, 0.55)))
    swell = bumps(0.45, 3)
    grit = bumps(2.3, 6)

    def height(x, z):
        p = np.stack([x, np.zeros_like(x), z], axis=1).astype(np.float32)
        h = 0.62 + 0.16 * swell(p) + 0.035 * grit(p)
        for cx, cz, r in pits:
            if r <= 0:
                continue
            t = np.hypot(x - cx, z - cz) / r
            h = h + np.where(t < 1, -(1 - t**2) * min(0.5, r * 0.32), 0) + np.exp(-(((t - 1.08) / 0.2) ** 2)) * min(0.3, r * 0.16)
        return h

    return height, pits


def moon_patch() -> Sculpt:
    """A piece of the moon, 28 by 16, in a steel tray with a strip of light round it: craters,
    boulders, and pawprints from the lander's foot to a flag that is already there."""
    s = Sculpt()
    height, pits = _moon_ground()
    nx, nz = 113, 65
    xs, zs = np.linspace(-GROUND_X, GROUND_X, nx), np.linspace(-GROUND_Z, GROUND_Z, nz)
    X, Z = np.meshgrid(xs, zs)
    Y = height(X.ravel(), Z.ravel()).reshape(X.shape)
    edge = np.minimum(GROUND_X - np.abs(X), GROUND_Z - np.abs(Z))
    Y = np.where(edge < 0.5, 0.52 + (Y - 0.52) * np.clip(edge / 0.5, 0, 1), Y)
    top = sheet_mesh(np.stack([X, Y, Z], axis=2), 0.0, closed_u=False, flip=False)
    if float(top.normals[:, 1].mean()) < 0:
        top = sheet_mesh(np.stack([X, Y, Z], axis=2), 0.0, closed_u=False, flip=True)
    big = [p for p in pits if p[2] > 0.7]

    def inside(p):
        return np.min([np.hypot(p[:, 0] - x, p[:, 2] - z) - r * 0.93 for x, z, r in big], axis=0)

    low, land = split_mesh(top, inside)
    s.mesh("Dust", MOON_DUST, land)
    s.mesh("Crater", MOON_SHADE, low)
    # the tray
    out = rounded_rect(GROUND_X + 0.3, GROUND_Z + 0.3, 0.3, 4)
    s.mesh("Tray", SILVER, _plan(out, 0.0, 0.6, [rounded_rect(GROUND_X, GROUND_Z, 0.05, 2)]), reflectance=SHINE)
    s.mesh("Strip", CYAN, _plan(rounded_rect(GROUND_X + 0.34, GROUND_Z + 0.34, 0.32, 4), 0.2, 0.32, [rounded_rect(GROUND_X + 0.1, GROUND_Z + 0.1, 0.1, 2)]), material="Neon")
    # boulders with holes, being cheese
    rng = np.random.default_rng(5)
    for k, (x, z, r) in enumerate(((-12.4, -6.2, 1.0), (-11.2, -6.6, 0.6), (12.3, -6.0, 1.15), (10.9, -6.8, 0.55), (6.8, 5.9, 0.6), (-7.3, 6.4, 0.75))):
        y = float(height(np.array([x]), np.array([z]))[0])
        c = vec(x, y + r * 0.35, z)
        rock = displace(ellipsoid(c, (r, r * 0.8, r * 0.9), rot_y(40 * k)), bumps(1.6 / r, k + 2), 0.16 * r)
        for _ in range(5):
            d = rng.normal(size=3)
            d[1] = abs(d[1])
            d /= np.linalg.norm(d)
            rock = cut(rock, sphere(c + vec(*d) * r * 0.95, r * rng.uniform(0.2, 0.36)), 0.03)
        s.add("Boulder", MOON_DARK, rock, h=0.09 * max(r, 0.6), tol=0.02, tris=800)
    # pawprints
    path = np.array([(-0.2, 1.6), (-0.6, 3.6), (0.6, 4.6), (2.6, 4.4), (4.6, 3.0), (6.4, 2.4)])
    from sdf import catmull_rom

    line = catmull_rom([(x, 0, z) for x, z in path], 12)
    dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    n = int(dist[-1] / 0.62)
    for k in range(n):
        d = 0.62 * (k + 0.4)
        p = np.array([np.interp(d, dist, line[:, i]) for i in (0, 2)])
        q = np.array([np.interp(d + 0.1, dist, line[:, i]) for i in (0, 2)])
        t = (q - p) / np.linalg.norm(q - p)
        side = np.array([-t[1], t[0]]) * (0.27 if k % 2 else -0.27)
        c = p + side
        for along, off, r in ((0.0, 0.0, 0.17), (0.24, -0.15, 0.075), (0.29, 0.0, 0.08), (0.24, 0.15, 0.075)):
            w = c + t * along + np.array([-t[1], t[0]]) * off
            y = float(height(np.array([w[0]]), np.array([w[1]]))[0])
            s.mesh("Print", (150, 132, 96), _plan(_disc(r, 10), y - 0.03, y + 0.025) if r > 0.1 else _plan(_disc(r, 7), y - 0.03, y + 0.025))
            m = s.parts["Print"].pieces[-1].mesh
            m.verts[:, 0] += w[0]
            m.verts[:, 2] += w[1]
    for name, x, z in (("Lander", -3.4, -2.2), ("Flag", 7.0, 1.6), ("Rover", -9.0, 4.3)):
        s.anchor(name, (x, float(height(np.array([x]), np.array([z]))[0]), z), size=(1, 1))
    return s


def lander() -> Sculpt:
    """The Edam (it has landed): a red wax cheese on a gold-foil stage with four long legs, 11
    tall and 11 across its feet. The wax is peeled back round the hatch, a ladder runs down the
    front leg, and its aerials are a pair of ears."""
    s = Sculpt()
    c = vec(0, 6.6, 0)
    r = 3.0
    wheel = blend([ellipsoid(c, (r, r * 0.88, r))], 0.05)
    peel = blend([ellipsoid(c + vec(0, -0.1, -2.6), (1.75, 1.9, 1.6)), ellipsoid(c + vec(0.9, 1.0, -2.3), (0.9, 0.9, 1.0))], 0.4)
    s.add("Wax", WAX, cut(wheel, peel, 0.06), h=0.13, tol=0.012, tris=6500, reflectance=0.1)
    cheese = ellipsoid(c, (r * 0.95, r * 0.835, r * 0.95))
    cheese = cut(cheese, round_box(c + vec(0, -0.25, -3.2), (0.8, 1.05, 1.4), 0.4), 0.04)
    for x, y, k in ((1.25, 0.6, 0.3), (-1.2, 0.9, 0.24), (1.3, -0.7, 0.2), (-1.3, -0.35, 0.33), (0.55, 1.35, 0.25), (-0.45, 1.5, 0.16)):
        z = -math.sqrt(max(0.1, 1 - (x / 2.85) ** 2 - (y / 2.5) ** 2)) * 2.85
        cheese = cut(cheese, sphere(c + vec(x, y, z), k), 0.03)
    s.add("Cheese", CHEESE, intersect(cheese, ellipsoid(c + vec(0, 0, -2.4), (2.6, 2.6, 2.2))), h=0.11, tol=0.014, tris=3600)
    s.box("Dark", (60, 40, 44), c + vec(0, -0.25, -1.55), (0.85, 1.1, 0.1), 0.0)
    # rolled lip of peeled wax
    curl = [c + vec(1.65, -0.6, -2.15), c + vec(2.3, -1.4, -2.6), c + vec(2.2, -2.0, -3.3), c + vec(1.6, -1.8, -3.5)]
    s.mesh("Wax", WAX, band_mesh(curl, 1.0, 0.12, [vec(0.6, 0.3, -0.7), vec(0.8, 0.5, -0.4), vec(0.4, -0.9, -0.2), vec(-0.7, -0.6, 0.1)], samples=6), reflectance=0.1)
    # the pull tab with its stripe
    s.lathe("Label", WHITE, [(r * 1.012 * math.cos(a), r * 0.9 * math.sin(a)) for a in np.linspace(-0.12, 0.12, 5)], at=c, segments=36, arc=(-42, 222), crease=60)
    for k in range(3):
        s.lathe("LabelRed", RED, [(r * 1.018 * math.cos(a), r * 0.9 * math.sin(a)) for a in (-0.095 + 0.08 * k, -0.065 + 0.08 * k)], at=c, segments=36, arc=(-42, 222), crease=60)
    # the foil stage, crinkled
    rng = np.random.default_rng(2)
    rows = []
    n = 24
    for y, rr in ((2.5, 2.2), (2.8, 2.9), (3.4, 3.05), (4.0, 3.0), (4.5, 2.6), (4.75, 2.0)):
        rows.append([((rr + rng.uniform(-0.1, 0.1)) / max(math.cos((q % (math.pi / 4)) - math.pi / 8), 0.5) * 0.96 * math.cos(q), y + rng.uniform(-0.07, 0.07), (rr + rng.uniform(-0.1, 0.1)) / max(math.cos((q % (math.pi / 4)) - math.pi / 8), 0.5) * 0.96 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    skin = sheet_mesh(np.array(rows), 0.0, closed_u=True)
    outward = np.einsum("ij,ij->i", skin.normals[:, [0, 2]], skin.verts[:, [0, 2]]).mean()
    if outward < 0:
        skin = sheet_mesh(np.array(rows), 0.0, closed_u=True, flip=True)
    tri = skin.verts[skin.faces]  # flat facets, like crumpled foil
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9)
    s.mesh("Foil", FOIL, Mesh(tri.reshape(-1, 3).astype(np.float32), np.arange(len(tri) * 3).reshape(-1, 3), np.repeat(fn, 3, axis=0).astype(np.float32)), material="Metal", reflectance=0.25)
    s.lathe("Graphite", GRAPHITE, [(0, 2.4), (2.25, 2.4), (2.25, 2.56), (0, 2.56)], segments=24)
    s.lathe("Silver", SILVER, [(0.4, 2.5), (0.6, 2.2), (1.15, 1.2), (1.06, 1.2), (0.5, 2.2), (0.3, 2.5)][::-1], segments=26, reflectance=SHINE)
    s.lathe("Silver", SILVER, [(2.1, 4.6), (2.35, 4.7), (2.35, 4.95), (2.0, 5.1)], segments=32, reflectance=SHINE)
    # legs
    for k in range(4):
        d = _at(1, 90 * k + 90)  # one points -Z
        side = np.cross(UP, d)
        foot = d * 5.2 + vec(0, 0.28, 0)
        s.mesh("Foil2", FOIL, _rod(d * 2.7 + vec(0, 4.1, 0), foot + vec(0, 0.2, 0) - d * 0.05, 0.17, 10), material="Metal", reflectance=0.25)
        for sx in (-1, 1):
            s.mesh("SilverDark", SILVER_DARK, _rod(d * 2.4 + side * sx * 1.3 + vec(0, 2.8, 0), d * 4.3 + vec(0, 1.75, 0), 0.09, 7), reflectance=SHINE)
        s.lathe("Foil2", FOIL, [(0, -0.28), (0.75, -0.28), (0.95, 0.0), (0.88, 0.04), (0.3, -0.05), (0, 0.1)], at=foot, segments=22, material="Metal", reflectance=0.25)
    # ladder on the front leg
    a0, a1 = vec(0, 4.6, -3.35), vec(0, 0.75, -5.05)
    for sx in (-1, 1):
        s.mesh("Silver", SILVER, _rod(a0 + vec(sx * 0.48, 0.3, 0), a1 + vec(sx * 0.48, 0, 0), 0.06, 7), reflectance=SHINE)
    for k in range(8):
        p = a0 + (a1 - a0) * (k + 0.3) / 8
        s.mesh("Silver", SILVER, _rod(p - vec(0.48, 0, 0), p + vec(0.48, 0, 0), 0.05, 6), reflectance=SHINE)
    s.box("Silver", SILVER, (0, 4.95, -3.15), (0.9, 0.07, 0.6), 0.03, tol=0.02, reflectance=SHINE)
    # ears for aerials, and a dish
    top = c + vec(0, r * 0.88, 0)
    s.lathe("Silver", SILVER, [(0, -0.12), (1.0, -0.12), (0.9, 0.12), (0, 0.16)], at=top, segments=24, reflectance=SHINE)
    for sx in (-1, 1):
        base = top + vec(sx * 0.55, 0.1, 0)
        s.mesh("Silver", SILVER, _rod(base, base + vec(sx * 0.35, 0.8, 0), 0.06, 7), reflectance=SHINE)
        s.ring("Silver", SILVER, base + vec(sx * 0.58, 1.35, 0), 0.62, 0.07, R=rot_x(90), tol=0.02, reflectance=SHINE)
        s.mesh("Pink", PINK, lathe_mesh([(0, -0.03), (0.56, -0.03), (0.56, 0.03), (0, 0.03)], 22, rot_x(90), base + vec(sx * 0.58, 1.35, 0)))
    s.mesh("SilverDark", SILVER_DARK, _rod(c + vec(-2.2, 1.6, 0.9), c + vec(-3.0, 2.5, 0.9), 0.07, 7))
    s.mesh("White", WHITE, lathe_mesh([(0, 0), (0.5, 0.12), (0.85, 0.42), (0.8, 0.46), (0.46, 0.2), (0, 0.08)], 24, _toward((-0.7, 0.5, -0.5)), c + vec(-3.0, 2.5, 0.9)))
    s.anchor("Hatch", c + vec(0, -0.2, -1.8), look=(0, 0, -1), size=(1.4, 1.8))
    return s


def _mouse_head(s: Sculpt, c, k: float = 1.0):
    """A cheerful mouse's head in a helmet, k = 1 being about 1.7 across. Faces -Z."""
    c = vec(c)
    skull = blend([ellipsoid(c, (0.82 * k, 0.8 * k, 0.78 * k)), ellipsoid(c + vec(0, -0.22 * k, -0.5 * k), (0.42 * k, 0.32 * k, 0.5 * k))], 0.24 * k)
    s.add("Fur", FUR, skull, h=0.055 * k, tol=0.01, tris=2200)
    s.add("FurLight", FUR_LIGHT, on_surface(skull, blend([ellipsoid(c + vec(0, -0.42 * k, -0.7 * k), (0.5 * k, 0.34 * k, 0.5 * k))], 0.1), 0.02, 0.05, 0.04), h=0.05 * k, tol=0.01, tris=600)
    s.mesh("Pink", PINK, sphere_mesh(c + vec(0, -0.12 * k, -1.0 * k), 0.13 * k, tol=0.01))
    for sx in (-1, 1):
        e = exit_point(skull, c + vec(sx * 0.3 * k, 0.16 * k, 0), (sx * 0.12, 0.02, -1), 2.0 * k)
        s.add("White", WHITE, ellipsoid(vec(*e) + vec(0, 0, 0.03 * k), (0.19 * k, 0.25 * k, 0.1 * k)), h=0.03 * k, tol=0.008, tris=260)
        s.add("Ink", INK, ellipsoid(vec(*e) + vec(-sx * 0.03 * k, -0.02 * k, -0.05 * k), (0.11 * k, 0.15 * k, 0.06 * k)), h=0.02 * k, tol=0.006, tris=200)
        s.mesh("Glint", (255, 255, 255), sphere_mesh(vec(*e) + vec(-sx * 0.03 * k - 0.04 * k, 0.06 * k, -0.11 * k), 0.035 * k, tol=0.012))
        for f in (-1, 0, 1):
            a = c + vec(sx * 0.24 * k, (-0.2 + 0.04 * f) * k, -0.86 * k)
            s.mesh("Ink", INK, sweep_mesh([a, a + vec(sx * 0.3, 0.08 * f + 0.02, -0.02) * k, a + vec(sx * 0.55, 0.16 * f, 0.06) * k], 0.012 * k, 4, 2))
    s.mesh("Teeth", (252, 248, 232), merge([extrude_mesh([(x - 0.055, -0.1), (x + 0.055, -0.1), (x + 0.055, 0.1), (x - 0.055, 0.1)], -0.03, 0.03, t=c + vec(0, -0.52 * k, -0.78 * k)) for x in (-0.06, 0.06)]))


def astronaut() -> Sculpt:
    """Neil Armstrongcheese, 8 tall, saluting beside a flag that is a slice of Emmental."""
    s = Sculpt()
    folds = lambda p: np.sin(p[:, 1] * 9.0 + 0.8 * np.sin(p[:, 0] * 3)) * 0.6  # noqa: E731
    suit = blend(
        [
            ellipsoid((0, 3.55, 0.05), (1.25, 1.35, 0.98)),
            ellipsoid((0, 2.7, 0.05), (1.12, 0.8, 0.95)),
            round_cone((-0.58, 2.5, 0), (-0.78, 0.95, -0.02), 0.72, 0.6),
            round_cone((0.58, 2.5, 0), (0.82, 0.95, 0.1), 0.72, 0.6),
        ],
        0.22,
    )
    arms = blend(
        [
            # saluting
            round_cone((-1.0, 4.35, 0), (-2.15, 4.35, -0.35), 0.52, 0.47),
            round_cone((-2.15, 4.35, -0.35), (-1.75, 5.35, -1.15), 0.46, 0.4),
            # holding the pole
            round_cone((1.0, 4.35, 0), (1.95, 3.55, -0.25), 0.52, 0.47),
            round_cone((1.95, 3.55, -0.25), (2.35, 3.75, -1.15), 0.46, 0.4),
        ],
        0.12,
    )
    s.add("Suit", WHITE, displace(blend([suit, arms], 0.22), folds, 0.028), h=0.075, tol=0.012, tris=9000)
    for sx, z in ((-1, -0.02), (1, 0.1)):
        s.lathe("Red", RED, [(0.6, 0), (0.67, 0.04), (0.67, 0.2), (0.6, 0.24)], at=(sx * 0.79, 1.12, z), segments=22)
        x = sx * 0.82
        s.add("Boot", SILVER, blend([ellipsoid((x, 0.62, z), (0.66, 0.5, 0.62)), ellipsoid((x + sx * 0.05, 0.42, z - 0.5), (0.62, 0.36, 0.72))], 0.2), h=0.06, tol=0.012, tris=700)
        s.mesh("Graphite", GRAPHITE, extrude_mesh(rounded_rect(0.66, 1.0, 0.55, 5), 0, 0.2, R=PLAN, t=(x + sx * 0.04, 0, z - 0.32)))
    # gloves
    s.add("Glove", ORANGE, hand((-1.72, 5.42, -1.2), (0.72, 0.72, -0.1), (-0.6, 0.62, -0.5), "R", curl=6, thumb=10, chub=2.4), h=0.045, tol=0.01, tris=900)
    s.add("Glove", ORANGE, hand((2.33, 3.75, -1.12), (0.05, 0.05, -1), (1, 0.1, 0), "L", curl=62, thumb=40, chub=2.4), h=0.045, tol=0.01, tris=900)
    for a, b in (((-1.9, 5.0, -0.87), (-1.72, 5.42, -1.2)), ((2.17, 3.67, -0.75), (2.33, 3.75, -1.12))):
        s.lathe("Red", RED, [(0.42, 0.1), (0.52, 0.12), (0.52, 0.3), (0.42, 0.32)], at=a, R=_toward(vec(*b) - vec(*a)), segments=20)
    # neck ring, helmet, ears in their own domes
    s.lathe("Silver", SILVER, fillet([(0.7, 4.6), (1.12, 4.62), (1.2, 4.8), (1.12, 5.0), (0.9, 5.02)], [0, 0.05, 0.08, 0.05, 0], 3), segments=32, reflectance=SHINE)
    c = vec(0, 6.0, -0.02)
    _mouse_head(s, c + vec(0, -0.1, 0.05), 1.08)
    s.mesh("Visor", (190, 226, 250), sphere_mesh(c, 1.38, tol=0.01), material="Glass", reflectance=0.1)
    s.style("Visor", transparency=0.78)
    n = vec(0, 0.06, -1) / np.linalg.norm(vec(0, 0.06, -1))
    hood = intersect(shell(sphere(c, 1.44), 0.09), half_space(c + n * 0.8, n), 0.0)
    s.ring("Silver", SILVER, c + n * 0.8, 1.19, 0.085, R=_toward(n), tol=0.012, reflectance=SHINE)
    for sx in (-1, 1):
        hood = cut(hood, sphere(c + vec(sx * 1.05, 1.15, 0), 0.52), 0.02)
    s.add("Suit", WHITE, hood, h=0.065, tol=0.01, tris=3200)
    for sx in (-1, 1):
        e = c + vec(sx * 1.12, 1.3, 0)
        s.mesh("Fur", FUR, lathe_mesh([(0, -0.08), (0.58, -0.08), (0.62, 0.0), (0.58, 0.08), (0, 0.08)], 22, rot_x(90), e))
        s.mesh("Pink", PINK, lathe_mesh([(0, 0.0), (0.42, 0.0), (0.42, 0.11), (0, 0.11)], 20, rot_x(-90), e))
        s.add("EarGlass", (190, 226, 250), ellipsoid(e, (0.78, 0.78, 0.4)), h=0.09, tol=0.012, tris=420, material="Glass")
        s.mesh("Red", RED, lathe_mesh([(0.44, -0.08), (0.6, -0.08), (0.6, 0.1), (0.44, 0.1)], 20, rot_z(-sx * 40), c + vec(sx * 0.88, 1.02, 0)))
    s.style("EarGlass", transparency=0.7)
    # chest pack, dials, a cheese patch, hoses
    s.box("Pack", SILVER, (0, 3.75, -1.02), (0.62, 0.45, 0.2), 0.08, tol=0.012)
    for k, colour in enumerate((RED, (250, 206, 60), (88, 190, 96))):
        s.cyl(f"Button{k}", colour, (-0.36 + 0.24 * k, 3.95, -1.2), (-0.36 + 0.24 * k, 3.95, -1.28), 0.08, 0.02, tol=0.012)
    s.cyl("Ink", INK, (0.36, 3.68, -1.2), (0.36, 3.68, -1.25), 0.16, 0.01, tol=0.012)
    s.box("Silver", SILVER_DARK, (-0.18, 3.6, -1.22), (0.28, 0.12, 0.03), 0.01)
    for sx in (-1, 1):
        s.mesh("Hose", SILVER_DARK, sweep_mesh([(sx * 0.5, 3.5, -1.0), (sx * 1.0, 3.1, -1.1), (sx * 1.42, 3.4, -0.3), (sx * 0.95, 3.7, 1.0)], 0.09, 8, 6))
    s.add("Backpack", SILVER, blend([round_box((0, 3.95, 1.3), (1.05, 1.2, 0.48), 0.2), round_box((0, 5.0, 1.3), (0.8, 0.45, 0.4), 0.16)], 0.08), h=0.09, tol=0.012, tris=900)
    for k in range(3):
        s.box("Graphite", GRAPHITE, (0, 3.4 + 0.42 * k, 1.8), (0.7, 0.09, 0.05), 0.02)
    s.mesh("Silver", SILVER, _rod((0.75, 5.2, 1.3), (0.9, 7.5, 1.4), 0.03, 6), reflectance=SHINE)
    s.mesh("Beacon", RED, sphere_mesh((0.9, 7.55, 1.4), 0.09, tol=0.015), material="Neon")
    # a tail in its own sleeve
    tail = [(0, 2.3, 0.85), (0.1, 1.5, 1.8), (-0.5, 0.9, 2.5), (-1.4, 1.1, 2.7), (-1.9, 1.9, 2.6)]
    s.mesh("Suit", WHITE, sweep_mesh(tail, [0.26, 0.24, 0.2, 0.17, 0.12], 12, 6))
    from sdf import catmull_rom

    tl = catmull_rom(tail, 6)
    for k in range(3, len(tl) - 1, 3):
        d = tl[k + 1] - tl[k - 1]
        r = float(np.interp(k / len(tl), [0, 1], [0.27, 0.15]))
        s.lathe("Red", RED, [(r, -0.05), (r + 0.05, -0.03), (r + 0.05, 0.03), (r, 0.05)], at=tl[k], R=_toward(d), segments=14)
    # the flag
    x, z = 2.42, -1.55
    s.cyl("Silver", SILVER, (x, 0, z), (x, 8.6, z), 0.075, 0.0, tol=0.012, reflectance=SHINE)
    s.mesh("Gold", GOLD, sphere_mesh((x, 8.72, z), 0.17, tol=0.012), reflectance=SHINE)
    s.mesh("Silver", SILVER, _rod((x, 8.42, z), (x + 3.7, 8.42, z), 0.05, 7), reflectance=SHINE)
    slice_ = Solid.of(extrude_mesh([(0.05, 0), (3.6, 0), (3.6, 2.4), (0.05, 2.4)], -0.07, 0.07))
    for hx, hy, hr in ((0.62, 1.86, 0.27), (0.55, 0.62, 0.19), (3.08, 0.5, 0.3), (3.16, 1.78, 0.2), (2.5, 2.24, 0.18), (1.1, 0.1, 0.16)):
        slice_ = slice_ - Solid.of(extrude_mesh(_disc(hr, 18, hx, hy), -0.2, 0.2))
    s.mesh("Cheese", CHEESE, _moved(slice_.mesh(), np.eye(3), (x, 5.95, z)))
    for zz in ((-0.1, -0.06), (0.06, 0.1)):
        s.mesh("Red", RED, _moved(_crest(1.35, *zz), np.eye(3), (x + 1.8, 7.15, z)))
    return s


def rover() -> Sculpt:
    """The Crumb Buggy: 9 long, four mesh wheels, two seats, a dish, headlamps and a basket of
    moon rocks. Drives -Z."""
    s = Sculpt()
    for sx in (-1, 1):
        for z in (-2.9, 2.9):
            c = vec(sx * 2.5, 1.15, z)
            F = rot_z(90)
            tyre = fillet([(0.86, -0.46), (1.06, -0.46), (1.15, -0.3), (1.15, 0.3), (1.06, 0.46), (0.86, 0.46), (0.86, -0.46)], [0, 0.06, 0.08, 0.08, 0.06, 0, 0], 3)
            s.mesh("Tyre", GRAPHITE, lathe_mesh(tyre, 32, F, c, 40.0))
            for k in range(18):
                a = 2 * math.pi * k / 18
                for side in (-1, 1):
                    R = np.stack([vec(0, math.cos(a), math.sin(a)), vec(1, 0, 0), np.cross(vec(0, math.cos(a), math.sin(a)), vec(1, 0, 0))], axis=1)
                    s.box("Tread", SILVER_DARK, c + R @ vec(1.15, side * 0.2, side * 0.0), (0.05, 0.23, 0.055), 0.0, R @ rot_x(side * 28))
            hub = [(0, -0.2), (0.86, -0.12), (0.86, 0.12), (0, 0.2)]
            wheel = Solid.of(lathe_mesh(hub, 28, F, c))
            for k in range(6):
                a = math.pi / 3 * k
                wheel = wheel - Solid.of(cylinder_mesh(c + vec(-1, 0.52 * math.cos(a), 0.52 * math.sin(a)), c + vec(1, 0.52 * math.cos(a), 0.52 * math.sin(a)), 0.19, tol=0.02))
            s.mesh("Cheese", CHEESE, wheel.mesh())
            s.mesh("Silver", SILVER, _rod(c - vec(sx * 0.25, 0, 0), vec(sx * 1.2, 1.55, z * 0.9), 0.13, 9), reflectance=SHINE)
            s.lathe("Silver", SILVER, [(0, 0), (0.2, 0), (0.2, 0.3), (0.12, 0.36), (0, 0.36)], at=c, R=rot_z(-sx * 90), segments=14, reflectance=SHINE)
            # mudguard
            angs = np.linspace(math.radians(18), math.radians(162), 9)
            s.mesh("Orange", ORANGE, band_mesh([c + vec(0, 1.42 * math.sin(a), -1.42 * math.cos(a)) for a in angs], 1.15, 0.08, [vec(0, math.sin(a), -math.cos(a)) for a in angs], samples=3))
            s.mesh("Silver", SILVER, _rod(c + vec(0, 1.4, 0), vec(sx * 1.3, 1.75, z * 0.9), 0.06, 6), reflectance=SHINE)
    # chassis
    s.mesh("White", WHITE, rounded_prism(fillet([(-1.5, -4.0), (1.5, -4.0), (1.5, 4.0), (-1.5, 4.0)], [0.4] * 4, 4), 1.45, 1.75, 0.08, R=PLAN).mesh())
    for sx in (-1, 1):
        s.mesh("Silver", SILVER, _rod((sx * 1.3, 1.4, -3.9), (sx * 1.3, 1.4, 3.9), 0.12, 9), reflectance=SHINE)
    s.mesh("Orange", ORANGE, rounded_prism(fillet([(-1.45, -4.05), (1.45, -4.05), (1.25, -2.4), (-1.25, -2.4)][::-1], [0.35] * 4, 4), 1.7, 2.25, 0.12, R=PLAN @ rot_z(0)).mesh())
    # seats
    for sx in (-1, 1):
        x = sx * 0.72
        s.box("Seat", (52, 74, 140), (x, 2.05, 0.4), (0.6, 0.16, 0.62), 0.1, tol=0.02)
        s.box("Seat", (52, 74, 140), (x, 2.95, 1.12), (0.6, 0.85, 0.14), 0.1, rot_x(12), tol=0.02)
        s.mesh("Silver", SILVER, sweep_mesh([(x - 0.62, 1.7, 0.95), (x - 0.62, 3.9, 1.45), (x + 0.62, 3.9, 1.45), (x + 0.62, 1.7, 0.95)], 0.06, 7, 5), reflectance=SHINE)
    # dash, tiller, screen
    s.mesh("Silver", SILVER, _rod((0, 1.7, -1.6), (0, 2.8, -1.2), 0.1, 9), reflectance=SHINE)
    s.box("Graphite", GRAPHITE, (0, 3.0, -1.2), (0.75, 0.36, 0.12), 0.06, rot_x(22), tol=0.02)
    s.box("Screen", CYAN, (-0.2, 3.02, -1.065), (0.4, 0.22, 0.02), 0.0, rot_x(22), material="Neon")
    s.mesh("Red", RED, sphere_mesh((0.48, 3.08, -1.06), 0.1, tol=0.015))
    s.mesh("Graphite", GRAPHITE, sweep_mesh([(-0.35, 2.55, -0.55), (0, 2.6, -0.5), (0.35, 2.55, -0.55)], 0.08, 7, 3))
    s.mesh("Silver", SILVER, _rod((0, 1.75, -0.7), (0, 2.6, -0.5), 0.06, 7), reflectance=SHINE)
    # headlamps
    for sx in (-1, 1):
        s.mesh("Silver", SILVER, lathe_mesh([(0, 0), (0.24, 0.05), (0.34, 0.3), (0.34, 0.4), (0.28, 0.4)], 18, rot_x(-90), (sx * 0.95, 2.35, -3.75)), reflectance=SHINE)
        s.mesh("Lamp", (255, 244, 200), lathe_mesh([(0, 0.42), (0.29, 0.38)][::-1], 16, rot_x(-90), (sx * 0.95, 2.35, -3.75)), material="Neon")
    # dish and aerial
    s.mesh("Silver", SILVER, _rod((0.0, 2.2, -3.0), (0.0, 4.6, -3.0), 0.07, 7), reflectance=SHINE)
    D = _toward((0.35, 0.8, -0.5))
    dish = [(0, 0), (0.7, 0.14), (1.3, 0.55), (1.26, 0.62), (0.66, 0.24), (0, 0.1)]
    s.mesh("Gold", GOLD, lathe_mesh(dish, 30, D, (0, 4.6, -3.0)), reflectance=SHINE)
    s.mesh("Silver", SILVER, _rod((0, 4.6, -3.0), D @ vec(0, 0.95, 0) + vec(0, 4.6, -3.0), 0.04, 6), reflectance=SHINE)
    s.mesh("Red", RED, sphere_mesh(D @ vec(0, 0.98, 0) + vec(0, 4.6, -3.0), 0.1, tol=0.015))
    # basket of samples
    for y in (1.8, 2.3, 2.8):
        loop = [(-1.35, y, 2.0), (1.35, y, 2.0), (1.35, y, 3.8), (-1.35, y, 3.8)]
        for k in range(4):
            s.mesh("Silver", SILVER, _rod(loop[k], loop[(k + 1) % 4], 0.05, 6), reflectance=SHINE)
    for k in range(10):
        x = -1.35 + 0.675 * (k % 5)
        z = 2.0 if k < 5 else 3.8
        s.mesh("Silver", SILVER, _rod((x, 1.75, z), (x, 2.8, z), 0.04, 5), reflectance=SHINE)
    rng = np.random.default_rng(9)
    for k, (x, y, z, r) in enumerate(((-0.75, 2.3, 2.6, 0.55), (0.25, 2.35, 3.2, 0.62), (0.85, 2.3, 2.5, 0.5), (-0.6, 2.35, 3.35, 0.45), (0.1, 2.85, 2.7, 0.42))):
        rock = displace(sphere((x, y, z), r), bumps(3.0, k), 0.07)
        for _ in range(4):
            d = rng.normal(size=3)
            d /= np.linalg.norm(d)
            rock = cut(rock, sphere(vec(x, y, z) + vec(*d) * r, r * 0.3), 0.02)
        s.add("Moonrock", MOON, rock, h=0.07, tol=0.015, tris=420)
    # number plate
    s.box("Plate", WHITE, (0, 1.95, 3.92), (0.75, 0.24, 0.05), 0.03, tol=0.02)
    s.anchor("Plate", (0, 1.95, 3.985), look=(0, 0, 1), size=(1.4, 0.42))
    s.anchor("Lamp", (0, 2.35, -4.3), look=(0, -0.05, -1), size=(1, 1))
    return s


# ------------------------------------------------------------------ the star projector


def projector() -> Sculpt:
    """The planetarium's star projector, 9 tall on a round stage 11 across: two black globes full of
    lenses on a cage, tipped back in a brass cradle. It has ears. The stage is 0.8 high."""
    s = Sculpt()
    s.lathe("Stage", NIGHT_LIGHT, fillet([(0, 0), (5.5, 0), (5.5, 0.4), (5.0, 0.4), (5.0, 0.8), (0, 0.8)], [0, 0, 0.06, 0, 0.06, 0], 3), segments=56)
    s.lathe("Strip", CYAN, [(5.44, 0.2), (5.54, 0.2), (5.54, 0.3), (5.44, 0.3)], segments=56, material="Neon")
    s.lathe("Strip", CYAN, [(4.94, 0.58), (5.04, 0.58), (5.04, 0.68), (4.94, 0.68)], segments=56, material="Neon")
    # brass inlay: twelve cheeses for the months, wheels and wedges by turns
    s.lathe("Brass", BRASS, [(4.0, 0.79), (4.0, 0.83), (4.12, 0.83), (4.12, 0.79)][::-1], segments=56, reflectance=SHINE)
    for k in range(12):
        F = rot_y(30 * k)
        s.mesh("Brass", BRASS, _moved(_plan([(-0.32, 4.35), (0.32, 4.35), (0.32, 4.62)] if k % 2 else _disc(0.2, 14, 0, 4.5), 0.79, 0.835), F, (0, 0, 0)), reflectance=SHINE)
    # cradle: a turntable, two arms
    s.lathe("Graphite", GRAPHITE, fillet([(0, 0.8), (2.6, 0.8), (2.6, 1.15), (2.1, 1.5), (1.2, 1.6), (0, 1.6)], [0, 0, 0.1, 0.1, 0.1, 0], 3), segments=40)
    for k in range(16):
        s.mesh("Brass", BRASS, sphere_mesh(_at(2.35, 22.5 * k, 1.32), 0.09, tol=0.02), reflectance=SHINE)
    mid = vec(0, 5.3, 0)
    for sx in (-1, 1):
        arm = fillet([(-0.9, 1.4), (0.9, 1.4), (0.55, 3.0), (0.45, 5.0), (0.75, 5.3), (0.45, 5.95), (-0.45, 5.95), (-0.75, 5.3), (-0.45, 5.0), (-0.55, 3.0)], [0, 0, 0.8, 0.3, 0.3, 0.4, 0.4, 0.3, 0.3, 0.8], 4)
        s.mesh("Graphite", GRAPHITE, rounded_prism(arm, sx * 2.0 - 0.18, sx * 2.0 + 0.18, 0.08, R=rot_y(90)).mesh())
        s.lathe("Brass", BRASS, [(0, 0), (0.62, 0), (0.62, 0.14), (0.4, 0.3), (0, 0.34)], at=mid + vec(sx * 2.16, 0, 0), R=rot_z(-sx * 90), segments=24, reflectance=SHINE)
    s.mesh("Silver", SILVER, _rod(mid - vec(2, 0, 0), mid + vec(2, 0, 0), 0.24, 12), reflectance=SHINE)
    # the dumb-bell
    T = rot_x(-32)

    def put(m: Mesh) -> Mesh:
        return _moved(m, T, mid)

    s.mesh("Graphite", GRAPHITE, put(lathe_mesh([(0, -1.05), (0.85, -1.05), (0.85, -0.6), (1.1, -0.5), (1.1, 0.5), (0.85, 0.6), (0.85, 1.05), (0, 1.05)], 28)))
    for end in (-1, 1):
        for k in range(10):
            a = 36 * k
            p, q = _at(1.0, a, end * 0.5), _at(1.15, a + 18, end * 1.75)
            s.mesh("Brass", BRASS, put(_rod(p, q, 0.05, 6)), reflectance=SHINE)
            s.mesh("Brass", BRASS, put(_rod(_at(1.0, a, end * 0.5), _at(1.15, a - 18, end * 1.75), 0.05, 6)), reflectance=SHINE)
        s.mesh("Brass", BRASS, put(lathe_mesh([(1.05, -0.12), (1.3, -0.1), (1.3, 0.1), (1.05, 0.12), (1.05, -0.12)], 32, None, (0, end * 1.8, 0))), reflectance=SHINE)
        ball = vec(0, end * 3.2, 0)
        s.mesh("Globe", (30, 32, 44), put(sphere_mesh(ball, 1.6, tol=0.01)), reflectance=0.12)
        s.mesh("Brass", BRASS, put(lathe_mesh([(1.58, -0.1), (1.7, -0.08), (1.7, 0.08), (1.58, 0.1)], 40, None, ball)), reflectance=SHINE)
        for lat, count in ((-48, 6), (-22, 9), (22, 9), (48, 6)):
            for k in range(count):
                deg = 360 / count * (k + (0.5 if lat > 0 else 0))
                d = _at(math.cos(math.radians(lat)), deg, math.sin(math.radians(lat)))
                r = 0.17 if abs(lat) < 30 else 0.13
                s.mesh("Silver", SILVER, put(lathe_mesh([(r, -0.05), (r + 0.07, -0.05), (r + 0.05, 0.12), (r, 0.12)], 12, _toward(d), ball + d * 1.58)), reflectance=SHINE)
                s.mesh("Lens", STAR, put(lathe_mesh([(0, 0.08), (r + 0.01, 0.05)][::-1], 10, _toward(d), ball + d * 1.58)), material="Neon")
        s.mesh("Silver", SILVER, put(lathe_mesh([(0.0, 1.55), (0.5, 1.5), (0.55, 1.7), (0.3, 1.85), (0, 1.9)], 20, None if end > 0 else rot_x(180), ball)), reflectance=SHINE)
    for sx in (-1, 1):  # ears on the upper globe
        e = vec(sx * 1.45, 4.55, 0)
        s.mesh("Globe", (30, 32, 44), put(lathe_mesh([(0, -0.1), (0.75, -0.1), (0.85, 0), (0.75, 0.1), (0, 0.1)], 26, rot_x(90), e)), reflectance=0.12)
        s.mesh("Brass", BRASS, put(lathe_mesh([(0.52, 0.09), (0.6, 0.12), (0.68, 0.09)][::-1], 24, rot_x(-90), e)), reflectance=SHINE)
    # its control cable
    s.mesh("Ink", INK, sweep_mesh([(1.5, 1.4, 1.5), (2.8, 0.9, 2.6), (3.6, 0.86, 2.4), (4.6, 0.86, 3.0)], 0.09, 7, 6))
    s.anchor("Light", T @ vec(0, 5.4, 0) + mid, look=T @ vec(0, 1, 0), up=(0, 0, 1), size=(1, 1))
    return s


# ------------------------------------------------------------------ mission control


def console() -> Sculpt:
    """A mission control desk, 7 wide: two round-cornered screens, rows of buttons, levers, a red
    button nobody may press and a mug. You sit on its -Z side, looking +Z."""
    s = Sculpt()
    side = fillet([(-1.4, 0), (1.3, 0), (1.3, 4.9), (0.75, 5.15), (0.35, 5.05), (0.2, 3.1), (-1.5, 2.6), (-1.55, 2.3), (-1.0, 2.1), (-1.0, 0.3)], [0, 0, 0.1, 0.1, 0.15, 0.25, 0.1, 0.1, 0.3, 0.1], 4)
    # (outline in (z, y); turned so that it runs along x)
    S = np.stack([vec(0, 0, 1), vec(0, 1, 0), vec(-1, 0, 0)], axis=1)
    s.mesh("Body", (228, 230, 234), extrude_mesh(side, -3.35, 3.35, R=S))
    for sx in (-1, 1):
        s.mesh("Trim", NIGHT_LIGHT, rounded_prism(side, sx * 3.42 - 0.12, sx * 3.42 + 0.12, 0.05, R=S).mesh())
    s.box("Kick", GRAPHITE, (0, 0.2, 0.15), (3.3, 0.2, 1.16), 0.0)
    # screens set in the upright
    tip = rot_x(-4.4)
    for sx in (-1, 1):
        c = vec(sx * 1.55, 4.05, 0.2)
        s.mesh("Trim", NIGHT_LIGHT, _moved(rounded_prism(rounded_rect(1.32, 0.82, 0.25, 5), -0.12, 0.1, 0.05, holes=[rounded_rect(1.12, 0.63, 0.2, 5)[::-1]]).mesh(), tip, c))
        s.mesh("Screen", (20, 60, 74), _moved(extrude_mesh(rounded_rect(1.13, 0.64, 0.2, 5), -0.04, 0.0), tip, c))
    # screen 1: the way to the moon; screen 2: a cheese-shaped graph
    def draw(points, centre, r=0.022, part="Trace", colour=(120, 250, 210)):
        s.mesh(part, colour, sweep_mesh([tip @ vec(-x, y, -0.06) + vec(*centre) for x, y in points], r, 4, 2), material="Neon")

    left, right = (-1.55, 4.05, 0.2), (1.55, 4.05, 0.2)
    draw([(0.28 * math.cos(a) - 0.6, 0.28 * math.sin(a) - 0.15) for a in np.linspace(0, 2 * math.pi, 14)], right)
    draw([(0.15 * math.cos(a) + 0.7, 0.15 * math.sin(a) + 0.25) for a in np.linspace(0, 2 * math.pi, 10)], right, colour=(120, 250, 210))
    draw([(-0.25, -0.1), (0.1, -0.35), (0.65, -0.2), (0.95, 0.25), (0.7, 0.52), (0.42, 0.25), (0.1, 0.2), (-0.4, 0.3), (-0.95, 0.1), (-0.9, -0.35)], right, 0.016, "Trace2", (255, 206, 90))
    draw([(-0.95, -0.45), (0.95, -0.45)], left, 0.014)
    draw([(-0.95, -0.45), (-0.95, 0.5)], left, 0.014)
    for k, h in enumerate((0.2, 0.42, 0.33, 0.62, 0.8, 0.55, 0.9)):
        s.box("Trace2", (255, 206, 90), tip @ vec(0.72 - 0.24 * k, -0.43 + h / 2, -0.055) + vec(*left), (0.075, h / 2, 0.01), 0.0, tip, material="Neon")
    # the sloping desk: buttons in rows, sliders, a big red one under a cover
    slope = rot_x(math.degrees(math.atan2(0.5, 1.7)))

    def desk(x, u, h=0.0):
        """A spot on the desk: x along it, u from its front edge (0) to its back (1)."""
        return vec(x, 2.6 + 0.5 * u, -1.5 + 1.7 * u) + slope @ vec(0, h, 0)

    colours = [("BtnA", (232, 76, 60)), ("BtnB", (250, 206, 70)), ("BtnC", (96, 196, 110)), ("BtnD", (94, 180, 232)), ("BtnE", (244, 244, 240))]
    rng = np.random.default_rng(4)
    for row in range(3):
        for k in range(9):
            part, colour = colours[int(rng.integers(0, 5))]
            s.box(part, colour, desk(-2.95 + 0.27 * k, 0.32 + 0.19 * row, 0.05), (0.09, 0.06, 0.09), 0.03, slope, tol=0.03)
    for k in range(4):
        x = 0.05 + 0.34 * k
        s.box("Kick", GRAPHITE, desk(x, 0.52, 0.01), (0.035, 0.02, 0.5), 0.0, slope)
        s.box("BtnE", colours[4][1], desk(x, 0.3 + 0.14 * ((k * 2) % 4), 0.08), (0.12, 0.08, 0.07), 0.03, slope, tol=0.03)
    c = desk(2.3, 0.5)
    s.mesh("Hazard", (250, 206, 60), _moved(rounded_prism(rounded_rect(0.62, 0.62, 0.12, 4), 0.0, 0.08, 0.03, R=PLAN).mesh(), slope, c))
    s.lathe("Silver", SILVER, [(0, 0.05), (0.42, 0.05), (0.42, 0.2), (0.34, 0.26), (0, 0.26)], at=c, R=slope, segments=22, reflectance=SHINE)
    s.lathe("BtnA", colours[0][1], fillet([(0, 0.2), (0.3, 0.2), (0.3, 0.42), (0, 0.5)], [0, 0, 0.1, 0], 4), at=c, R=slope, segments=20)
    # lever, mug, headset
    a = desk(1.55, 0.5)
    s.mesh("Silver", SILVER, _rod(a, a + vec(0, 0.62, 0.2), 0.045, 7), reflectance=SHINE)
    s.mesh("BtnA", colours[0][1], sphere_mesh(a + vec(0, 0.68, 0.22), 0.13, tol=0.015))
    s.lathe("Mug", CHEESE, [(0, 0), (0.22, 0), (0.24, 0.05), (0.24, 0.52), (0.19, 0.52), (0.19, 0.12), (0, 0.12)], at=(-2.7, 5.12, 0.85), segments=20)
    s.ring("Mug", CHEESE, (-2.42, 5.4, 0.85), 0.14, 0.035, R=rot_x(90), tol=0.015)
    s.mesh("Coffee", (84, 52, 36), lathe_mesh([(0, 0.44), (0.2, 0.44)][::-1], 14, None, (-2.7, 5.12, 0.85)))
    # a little lamp strip along the top
    s.box("Strip", CYAN, (0, 5.02, 0.36), (3.2, 0.05, 0.04), 0.0, material="Neon")
    s.anchor("Label", (0, 1.4, -1.02), look=(0, 0, -1), size=(4.6, 0.8))
    s.anchor("Glow", (0, 4.2, -0.8), size=(1, 1))
    return s


def flight_chair() -> Sculpt:
    """A swivel chair with ears on its headrest. Faces -Z."""
    s = Sculpt()
    for k in range(5):
        d = _at(1, 72 * k + 18)
        s.mesh("Silver", SILVER, sweep_mesh([d * 0.1 + vec(0, 0.5, 0), d * 0.7 + vec(0, 0.42, 0), d * 1.15 + vec(0, 0.28, 0)], [0.13, 0.11, 0.08], 8, 3), reflectance=SHINE)
        s.lathe("Ink", INK, [(0, -0.08), (0.15, -0.08), (0.15, 0.08), (0, 0.08)], at=d * 1.15 + vec(0, 0.15, 0), R=rot_y(72 * k + 18) @ rot_x(90), segments=12)
    s.cyl("Silver", SILVER, (0, 0.4, 0), (0, 1.75, 0), 0.13, 0.0, tol=0.015, reflectance=SHINE)
    s.box("Cushion", (52, 74, 140), (0, 1.95, 0), (0.95, 0.2, 0.9), 0.16, tol=0.015)
    s.box("Shell", WHITE, (0, 1.75, 0.05), (0.98, 0.1, 0.95), 0.08, tol=0.015)
    s.add("Shell", WHITE, round_box((0, 3.25, 1.02), (0.95, 1.05, 0.12), 0.11, rot_x(9)), h=0.07, tol=0.012, tris=700)
    s.add("Cushion", (52, 74, 140), round_box((0, 3.25, 0.88), (0.8, 0.9, 0.12), 0.11, rot_x(9)), h=0.07, tol=0.012, tris=600)
    s.mesh("Silver", SILVER, sweep_mesh([(0, 1.75, 0.7), (0, 1.9, 1.15), (0, 2.6, 1.08)], 0.09, 8, 4), reflectance=SHINE)
    for sx in (-1, 1):
        s.mesh("Shell", WHITE, _moved(lathe_mesh([(0, -0.09), (0.36, -0.09), (0.42, 0), (0.36, 0.09), (0, 0.09)], 20, rot_x(90)), rot_x(9), (sx * 0.68, 4.5, 1.2)))
        s.mesh("Cushion", (52, 74, 140), _moved(lathe_mesh([(0, 0.08), (0.25, 0.08), (0.25, 0.12), (0, 0.12)], 16, rot_x(-90)), rot_x(9), (sx * 0.68, 4.5, 1.2)))
        s.box("Shell", WHITE, (sx * 1.1, 2.75, 0.1), (0.13, 0.07, 0.6), 0.06, tol=0.015)
        s.mesh("Silver", SILVER, _rod((sx * 0.95, 1.8, 0.3), (sx * 1.1, 2.7, 0.3), 0.06, 7), reflectance=SHINE)
    return s


def big_screen() -> Sculpt:
    """Mission control's wall screen, 16 by 8.6: the flight path from home to the moon and back."""
    s = Sculpt()
    out = rounded_rect(8.0, 4.3, 0.5, 6)
    s.mesh("Frame", SILVER, _moved(rounded_prism(out, -0.5, 0.0, 0.12, holes=[rounded_rect(7.5, 3.8, 0.3, 6)[::-1]]).mesh(), np.eye(3), (0, 0, 0)), reflectance=SHINE)
    s.mesh("Screen", (14, 26, 62), extrude_mesh(rounded_rect(7.55, 3.85, 0.3, 6), -0.2, 0.0))
    for k in range(1, 12):
        x = -7.5 + 1.25 * k
        s.box("Grid", (34, 62, 118), (x, 0, -0.21), (0.02, 3.8, 0.01), 0.0)
    for k in range(1, 6):
        s.box("Grid", (34, 62, 118), (0, -3.8 + 1.267 * k, -0.21), (7.5, 0.02, 0.01), 0.0)
    # home: a blue world with cheesy continents (screen left is +x)
    c = vec(4.9, -1.0, -0.22)
    s.mesh("Sea", (52, 132, 214), extrude_mesh(_disc(1.75, 40), -0.06, 0.02, t=c), material="Neon")
    rng = np.random.default_rng(12)
    disc = Solid.of(extrude_mesh(_disc(1.72, 40), -0.1, 0.0, t=c))
    for x, y, r in ((-0.7, 0.7, 0.8), (0.75, 0.2, 0.62), (0.1, -1.05, 0.6), (-1.2, -0.5, 0.42)):
        blob = [(x + r * rng.uniform(0.6, 1.1) * math.cos(a), y + r * rng.uniform(0.6, 1.1) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13, endpoint=False)]
        s.mesh("Land", (250, 206, 84), (Solid.of(extrude_mesh(blob, -0.1, 0.0, t=c)) & disc).mesh(), material="Neon")
    # the moon with two bites out of it
    m = vec(-5.2, 1.4, -0.22)
    moon_ = Solid.of(extrude_mesh(_disc(1.15, 36), -0.08, 0.02, t=m))
    for x, y in ((-0.95, 0.75), (-1.2, 0.2), (-0.55, 1.15)):
        moon_ = moon_ - Solid.of(extrude_mesh(_disc(0.42, 16, x, y), -0.3, 0.2, t=m))
    s.mesh("MoonDisc", (255, 238, 170), moon_.mesh(), material="Neon")
    for x, y, r in ((0.35, 0.3, 0.22), (-0.2, -0.45, 0.28), (0.5, -0.5, 0.14)):
        s.mesh("MoonPit", (214, 176, 92), extrude_mesh(_disc(r, 16), -0.1, -0.05, t=m + vec(x, y, 0)))
    # the flight path, dashed, with a rocket on it
    def path(points, part, colour):
        from sdf import catmull_rom

        line = catmull_rom([(x, y, -0.3) for x, y in points], 16)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
        n = int(d[-1] / 0.5)
        for k in range(n):
            a = [np.interp(0.5 * k, d, line[:, i]) for i in range(3)]
            b = [np.interp(0.5 * k + 0.3, d, line[:, i]) for i in range(3)]
            s.mesh(part, colour, _rod(a, b, 0.055, 5), material="Neon")

    path([(3.2, 0.2), (1.5, 2.4), (-1.5, 3.0), (-4.0, 2.9), (-6.6, 2.2), (-6.7, 0.6), (-5.2, -0.1)], "Out", (120, 250, 210))
    path([(-4.2, -0.1), (-2.0, -1.0), (0.6, -2.4), (3.1, -2.3)], "Back", (255, 130, 90))
    F = rot_z(80)
    p = vec(-0.6, 2.98, -0.34)
    s.mesh("RocketIcon", (255, 255, 255), extrude_mesh([(-0.2, -0.45), (0.2, -0.45), (0.24, 0.1), (0, 0.6), (-0.24, 0.1)], -0.03, 0.03, R=F, t=p), material="Neon")
    s.mesh("RocketFin", (255, 90, 70), extrude_mesh([(-0.42, -0.62), (0.42, -0.62), (0.2, -0.1), (-0.2, -0.1)], -0.02, 0.05, R=F, t=p), material="Neon")
    for sx in (-1, 1):
        s.box("Bracket", GRAPHITE, (sx * 6.4, -4.55, -0.25), (0.4, 0.3, 0.2), 0.05, tol=0.03)
    s.anchor("Title", (4.7, 3.05, -0.36), look=(0, 0, -1), size=(4.6, 0.7))
    s.anchor("Status", (1.0, -3.3, -0.36), look=(0, 0, -1), size=(8.6, 0.6))
    s.anchor("Glow", (0, 0, -2), size=(1, 1))
    return s


# ------------------------------------------------------------------ hanging things


def saturn() -> Sculpt:
    """Crackerturn: a biscuit-coloured world inside a ring of crackers, 5 across the ring."""
    s = Sculpt()
    T = rot_z(20) @ rot_x(14)
    ball = sphere_mesh((0, 0, 0), 2.1, tol=0.01, R=T)
    axis = T @ vec(0, 1, 0)
    rest = ball
    names = ["BandA", "BandB", "BandC", "BandB", "BandA", "BandC", "BandB", "BandA"]
    cols = {"BandA": (240, 206, 140), "BandB": (226, 178, 106), "BandC": (250, 226, 176)}
    for k, edge in enumerate((-1.5, -1.05, -0.55, -0.1, 0.45, 0.95, 1.5)):
        low, rest = split_mesh(rest, lambda p, edge=edge: p @ axis.astype(np.float32) - edge)
        s.mesh(names[k], cols[names[k]], low)
    s.mesh(names[7], cols[names[7]], rest)
    # the ring: twenty crackers with holes in them, and a thin one inside
    for k in range(18):
        F = T @ rot_y(20 * k)
        cracker = Solid.of(extrude_mesh(fillet([(2.95, -0.5), (4.5, -0.74), (4.5, 0.74), (2.95, 0.5)], [0.1] * 4, 3), -0.09, 0.09, R=PLAN))
        for u, v in ((3.25, 0.0), (3.7, -0.26), (3.7, 0.26), (4.15, 0.0), (4.2, 0.42), (4.2, -0.42)):
            cracker = cracker - Solid.of(extrude_mesh(_disc(0.07, 7, u, v), -0.3, 0.3, R=PLAN))
        s.mesh("Cracker", (226, 170, 96), _moved(cracker.mesh(), F @ rot_x(4 if k % 2 else -4), (0, 0, 0)))
    s.mesh("RingInner", (250, 226, 176), lathe_mesh([(2.5, -0.05), (2.8, -0.05), (2.8, 0.05), (2.5, 0.05), (2.5, -0.05)], 56, T))
    s.anchor("Top", (0, 2.1, 0), look=(0, 1, 0), up=(0, 0, 1), size=(1, 1))
    return s


def jupiter() -> Sculpt:
    """Jupi-cheddar: 6 across, in wavy bands of orange and cream, with a great red spot of wax."""
    s = Sculpt()
    R = 3.0
    wave = lambda p: p[:, 1] + 0.12 * np.sin(np.arctan2(p[:, 2], p[:, 0]) * 7 + p[:, 1] * 2.0)  # noqa: E731
    rest = sphere_mesh((0, 0, 0), R, tol=0.006)
    cols = {"BandA": (246, 168, 74), "BandB": (252, 222, 160), "BandC": (222, 128, 58), "BandD": (250, 198, 112)}
    order = ["BandC", "BandB", "BandA", "BandD", "BandC", "BandB", "BandA", "BandB", "BandC", "BandD"]
    for k, edge in enumerate((-2.45, -1.95, -1.5, -0.95, -0.45, 0.2, 0.75, 1.45, 2.2)):
        low, rest = split_mesh(rest, lambda p, edge=edge: wave(p) - edge)
        s.mesh(order[k], cols[order[k]], low)
    s.mesh(order[9], cols[order[9]], rest)
    for k, (part, colour, rx, ry) in enumerate((("SpotRim", (252, 222, 160), 0.95, 0.62), ("Spot", WAX, 0.72, 0.44))):
        d = vec(-0.35, -0.25, -0.9) / np.linalg.norm(vec(-0.35, -0.25, -0.9))
        s.add(part, colour, intersect(sphere((0, 0, 0), R + 0.05 + 0.03 * k), ellipsoid(d * R, (rx, ry, 0.6), rot_y(-21))), h=0.07, tol=0.012, tris=500)
    s.anchor("Top", (0, R, 0), look=(0, 1, 0), up=(0, 0, 1), size=(1, 1))
    return s


def mars() -> Sculpt:
    """Marsdam: a little wax-red world, 3.4 across, with a slice cut out to show the cheese."""
    s = Sculpt()
    R = 1.7
    skin = displace(sphere((0, 0, 0), R), bumps(2.2, 3), 0.03)
    wedge = intersect(half_space((0, 0, 0), rot_y(-34) @ vec(1, 0, 0)), half_space((0, 0, 0), rot_y(30) @ vec(-1, 0, 0)))
    wedge = intersect(wedge, half_space((0, -0.25, 0), (0, -1, 0)))
    s.add("Wax", WAX, cut(shell(skin, 0.16), wedge, 0.02), h=0.09, tol=0.012, tris=2600, reflectance=0.1)
    core = cut(sphere((0, 0, 0), R - 0.13), wedge, 0.01)
    for p, r in (((0.3, 0.45, -0.45), 0.2), ((-0.5, 0.3, -0.85), 0.2), ((0.62, -0.25, -0.95), 0.2), ((-0.2, 0.95, -0.35), 0.17), ((-0.1, -0.25, -0.9), 0.22)):
        core = cut(core, sphere(p, r), 0.02)
    s.add("Cheese", CHEESE, core, h=0.09, tol=0.014, tris=1500)
    s.anchor("Top", (0, R, 0), look=(0, 1, 0), up=(0, 0, 1), size=(1, 1))
    return s


def neptune() -> Sculpt:
    """Blue Stilton: 3.8 across, a pale world marbled with blue veins."""
    s = Sculpt()
    R = 1.9
    n1, n2 = bumps(1.7, 2), bumps(3.1, 7)
    ball = _solid(displace(sphere((0, 0, 0), R), bumps(1.8, 5), 0.04), 0.08, 0.0008, 9000)
    vein, pale = split_mesh(ball, lambda p: np.abs(n1(p) + 0.45 * n2(p)) - 0.17)
    s.mesh("Pale", (214, 230, 240), pale)
    s.mesh("Vein", (62, 98, 168), vein)
    for k in range(3):
        T = rot_z(70 + 4 * k) @ rot_x(10)
        s.mesh("Ring", (120, 160, 210), lathe_mesh([(2.4 + 0.24 * k, -0.02), (2.52 + 0.24 * k, -0.02), (2.52 + 0.24 * k, 0.02), (2.4 + 0.24 * k, 0.02), (2.4 + 0.24 * k, -0.02)], 48, T))
    s.anchor("Top", (0, R, 0), look=(0, 1, 0), up=(0, 0, 1), size=(1, 1))
    return s


def earth() -> Sculpt:
    """Home, 4.4 across: blue sea, and continents that happen to be a mouse, a wedge and a cat's paw."""
    s = Sculpt()
    R = 2.2
    s.mesh("Sea", (56, 124, 200), sphere_mesh((0, 0, 0), R, tol=0.008), reflectance=0.08)

    def stamp(solid_outlines, yaw_, pitch_, part, colour, lift=0.07):
        F = rot_y(yaw_) @ rot_x(pitch_)
        ball = Solid.of(sphere_mesh((0, 0, 0), R + lift, tol=0.01))
        core = Solid.of(sphere_mesh((0, 0, 0), R - 0.05, tol=0.01))
        post = Solid.union_all([Solid.of(extrude_mesh(o, -R - 1, -0.6, R=F)) for o in solid_outlines])
        s.mesh(part, colour, ((post & ball) - core).mesh())

    green = (112, 176, 86)
    stamp(_mouse_outline(2.9), 20, 12, "Land", green)
    stamp([fillet([(-1.2, -0.6), (1.2, -0.6), (1.0, 0.8)], [0.25] * 3, 4)], 145, -5, "Land", green)
    stamp([_disc(0.6, 20, 0, -0.3), *[_disc(0.26, 12, 0.72 * math.cos(math.radians(a)), 0.55 * math.sin(math.radians(a)) + 0.1) for a in (20, 65, 115, 160)]], 255, 8, "Land", green)
    for a, b in ((0, 86), (90, 88), (200, 84)):
        stamp([_disc(0.75, 18)], a, b, "Ice", (240, 246, 250), 0.09)
        stamp([_disc(0.55, 18)], a, -b, "Ice", (240, 246, 250), 0.09)
    rng = np.random.default_rng(6)
    for _ in range(9):
        d = rng.normal(size=3)
        d /= np.linalg.norm(d)
        side = np.cross(d, (0.1, 1, 0.2))
        side /= np.linalg.norm(side)
        c = vec(*d) * (R + 0.22)
        s.add("Cloud", WHITE, blend([ellipsoid(c + vec(*side) * 0.32 * k, (0.24 - 0.05 * abs(k), 0.15, 0.22 - 0.04 * abs(k))) for k in (-1, 0, 1)], 0.12), h=0.07, tol=0.016, tris=220)
    s.anchor("Top", (0, R, 0), look=(0, 1, 0), up=(0, 0, 1), size=(1, 1))
    return s


def comet() -> Sculpt:
    """A shooting star with a tail of melted cheese, 9 long, flying -Z and a little up."""
    s = Sculpt()
    head = displace(sphere((0, 0, 0), 1.0), bumps(2.4, 8), 0.12)
    for d in ((0.5, 0.5, -0.7), (-0.6, 0.2, -0.75), (0.1, -0.6, -0.8), (0.9, -0.2, -0.2), (-0.8, -0.4, 0.2)):
        head = cut(head, sphere(vec(*d) / np.linalg.norm(vec(*d)) * 1.02, 0.28), 0.03)
    s.add("Cheese", CHEESE, head, h=0.075, tol=0.014, tris=1500)
    rng = np.random.default_rng(3)
    for k in range(11):
        a = 2 * math.pi * k / 11
        r0, r1 = 0.72, rng.uniform(0.5, 1.3)
        L = rng.uniform(3.6, 7.6)
        part, colour = (("TailA", (255, 214, 110)), ("TailB", (255, 170, 70)), ("TailC", (255, 240, 190)))[k % 3]
        pts = [(r0 * math.cos(a), r0 * math.sin(a), 0.3), (r1 * 0.9 * math.cos(a + 0.15), r1 * 0.9 * math.sin(a + 0.15) - 0.1, L * 0.45), (r1 * 1.1 * math.cos(a + 0.35), r1 * 1.1 * math.sin(a + 0.35) - 0.5, L)]
        s.mesh(part, colour, sweep_mesh(pts, [0.3, 0.22, 0.02], 8, 5), material="Neon")
    s.anchor("Top", (0, 1.0, 0), look=(0, 1, 0), up=(0, 0, 1), size=(1, 1))
    return s


def satellite() -> Sculpt:
    """Sputnibble: a shiny ball with ears, four long whiskers and a bite out of it, 3 across."""
    s = Sculpt()
    ball = Solid.of(sphere_mesh((0, 0, 0), 1.3, tol=0.006))
    for x, y in ((0.95, -0.75), (1.25, -0.25), (0.45, -1.15)):
        ball = ball - Solid.of(sphere_mesh((x, y, -0.55), 0.42, tol=0.01))
    s.mesh("Chrome", (208, 214, 224), ball.mesh(), reflectance=0.4)
    s.lathe("Band", GOLD, [(1.29, -0.09), (1.37, -0.07), (1.37, 0.07), (1.29, 0.09)], segments=44, R=rot_z(24), reflectance=SHINE)
    for sx in (-1, 1):
        s.mesh("Chrome", (208, 214, 224), lathe_mesh([(0, -0.08), (0.6, -0.08), (0.68, 0), (0.6, 0.08), (0, 0.08)], 24, rot_y(-sx * 12) @ rot_x(90), (sx * 1.0, 1.35, 0)), reflectance=0.4)
        s.mesh("Pink", PINK, lathe_mesh([(0, 0.07), (0.4, 0.07), (0.4, 0.11), (0, 0.11)], 20, rot_y(-sx * 12) @ rot_x(-90), (sx * 1.0, 1.35, 0)))
        for f in (-1, 1):
            a = vec(sx * 0.6, 0.25 * f, 1.05)
            b = vec(sx * 1.9, 0.9 * f, 5.0)
            s.mesh("Whisker", SILVER, _rod(a, b, 0.045, 6), reflectance=0.3)
    s.anchor("Top", (0, 1.3, 0), look=(0, 1, 0), up=(0, 0, 1), size=(1, 1))
    return s


# ------------------------------------------------------------------ smaller things


def moon_rock() -> Sculpt:
    """A moon rock under a glass bell on a turned stand, 4.6 tall: it has been nibbled. Stands on
    a pedestal."""
    s = Sculpt()
    s.lathe("Wood", OAK_DARK, fillet([(0, 0), (1.55, 0), (1.55, 0.18), (1.35, 0.3), (1.35, 0.5), (1.2, 0.6), (0, 0.6)], [0, 0.03, 0.03, 0.05, 0.05, 0.03, 0], 3), segments=40)
    s.lathe("Brass", BRASS, [(1.24, 0.58), (1.3, 0.6), (1.3, 0.72), (1.2, 0.74)], segments=40, reflectance=SHINE)
    rock = displace(ellipsoid((0, 1.9, 0), (0.92, 0.8, 0.85)), bumps(2.1, 4), 0.13)
    for p, r in (((0.5, 2.3, -0.7), 0.26), ((-0.6, 1.9, -0.65), 0.32), ((0.1, 1.5, -0.85), 0.22), ((0.85, 1.7, -0.2), 0.24), ((-0.2, 2.65, -0.2), 0.28), ((-0.8, 1.6, 0.3), 0.26), ((0.4, 2.0, 0.8), 0.3)):
        rock = cut(rock, sphere(p, r), 0.03)
    for k in range(3):  # tooth marks
        rock = cut(rock, sphere((0.92 - 0.1 * k, 2.42 - 0.02 * k, -0.35 + 0.3 * k), 0.24), 0.01)
    s.add("Moonrock", MOON, rock, h=0.05, tol=0.01, tris=3600)
    for k in range(3):
        d = _at(1, 120 * k + 30)
        s.mesh("Brass", BRASS, sweep_mesh([d * 0.75 + vec(0, 0.6, 0), d * 0.85 + vec(0, 1.0, 0), d * 0.62 + vec(0, 1.35, 0)], 0.045, 7, 4), reflectance=SHINE)
    bell = [(1.18, 0.62), (1.18, 2.7), (1.1, 3.2), (0.85, 3.65), (0.45, 3.92), (0, 4.0)]
    s.lathe("Bell", (206, 232, 250), fillet(bell, [0, 0.3, 0.3, 0.3, 0.3, 0], 3), segments=40, crease=70, material="Glass")
    s.style("Bell", transparency=0.8)
    s.mesh("Brass", BRASS, sphere_mesh((0, 4.12, 0), 0.16, tol=0.015), reflectance=SHINE)
    s.anchor("Rock", (0, 1.9, 0), size=(1, 1))
    return s


def telescope() -> Sculpt:
    """A brass telescope on a wooden tripod with a step for shorter astronomers, 8 tall, looking
    up toward -Z."""
    s = Sculpt()
    hub = vec(0, 4.6, 0)
    for k in range(3):
        d = _at(1, 120 * k + 30)
        foot = d * 2.5
        for sx in (-1, 1):
            side = np.cross(UP, d) * 0.16 * sx
            s.mesh("Wood", (134, 86, 52), _rod(hub + d * 0.2 + side - vec(0, 0.2, 0), foot * 0.7 + side * 0.5 + vec(0, 1.45, 0), 0.075, 7))
        s.mesh("Wood", (134, 86, 52), _rod(hub * 0.55 + d * 1.0, foot + vec(0, 0.1, 0), 0.1, 8))
        s.lathe("Brass", BRASS, [(0.1, -0.12), (0.19, -0.1), (0.19, 0.1), (0.1, 0.12)], at=foot * 0.7 + vec(0, 1.45, 0), R=_toward(foot - hub), segments=12, reflectance=SHINE)
        s.lathe("Brass", BRASS, [(0, 0), (0.12, 0), (0.1, 0.25), (0, 0.25)], at=foot, segments=10, reflectance=SHINE)
        s.mesh("Brass", BRASS, _rod((0, 2.1, 0), foot * 0.62 + vec(0, 1.85, 0), 0.035, 5), reflectance=SHINE)
    s.lathe("Brass", BRASS, fillet([(0, 4.2), (0.42, 4.25), (0.46, 4.6), (0.3, 4.85), (0.2, 5.3), (0, 5.3)], [0, 0.05, 0.1, 0.1, 0.05, 0], 3), segments=24, reflectance=SHINE)
    T = rot_x(-52)
    c = vec(0, 5.55, 0)

    def tube(prof, part, colour, shine=SHINE):
        s.mesh(part, colour, lathe_mesh(prof, 26, T, c, 32.0), reflectance=shine)

    tube([(0.42, -2.2), (0.42, 2.0)], "Red", (150, 36, 40), 0.05)
    tube([(0.0, -2.9), (0.3, -2.9), (0.3, -2.2), (0.47, -2.2), (0.47, -1.95), (0.42, -1.95)], "Brass", BRASS)
    tube([(0.14, -3.5), (0.24, -3.5), (0.24, -3.3), (0.16, -3.1), (0.16, -2.9)], "Brass", BRASS)
    tube([(0, -3.42), (0.16, -3.42)], "Ink", INK, 0.0)
    tube([(0.42, 1.8), (0.5, 1.85), (0.5, 2.05), (0.47, 2.1), (0.6, 3.4), (0.66, 3.45), (0.66, 3.65), (0.55, 3.65), (0.53, 3.4)], "Brass", BRASS)
    tube([(0.54, 3.45), (0, 3.52)], "Lens", (120, 180, 224), 0.3)
    for y in (-0.55, 0.55):
        tube([(0.42, y - 0.13), (0.52, y - 0.1), (0.52, y + 0.1), (0.42, y + 0.13)], "Brass", BRASS)
    for sx in (-1, 1):
        s.lathe("Brass", BRASS, [(0, 0), (0.24, 0), (0.24, 0.07), (0.1, 0.12), (0, 0.14)], at=c + vec(sx * 0.48, 0, 0), R=rot_z(-sx * 90), segments=16, reflectance=SHINE)
    s.mesh("Brass", BRASS, _rod(T @ vec(0, -1.6, 0.62) + c, T @ vec(0, 0.6, 0.62) + c, 0.1, 9), reflectance=SHINE)
    # the step, up to the eyepiece
    for y in (0.55, 1.15):
        s.box("Wood", (134, 86, 52), (0, y, 3.35 - (y - 0.55) * 0.55), (0.8, 0.07, 0.34), 0.03, tol=0.02)
    for sx in (-1, 1):
        s.mesh("Wood", (134, 86, 52), rounded_prism([(3.72, 0), (3.72, 0.5), (3.38, 1.1), (2.66, 1.1), (2.5, 0)][::-1], sx * 0.7 - 0.06, sx * 0.7 + 0.06, 0.02, R=np.stack([vec(0, 0, 1), vec(0, 1, 0), vec(-1, 0, 0)], axis=1)).mesh())
    return s


def moon_phases() -> Sculpt:
    """The phases of the moon, 17 by 3.6: seven cheeses, from whole to a last crumb of rind, going
    down a bite at a time."""
    s = Sculpt()
    s.mesh("Board", NIGHT_LIGHT, rounded_prism(rounded_rect(8.5, 1.8, 0.4, 6), -0.24, 0.0, 0.08).mesh())
    s.mesh("Rim", SILVER, rounded_prism(rounded_rect(8.6, 1.9, 0.5, 6), -0.34, 0.0, 0.08, holes=[rounded_rect(8.35, 1.65, 0.3, 6)[::-1]]).mesh(), reflectance=SHINE)
    for k in range(7):
        x = 6.9 - 2.3 * k  # left to right as you look at it
        c = vec(x, 0.32, 0)
        disc = Solid.of(lathe_mesh(fillet([(0, 0.2), (0.96, 0.2), (0.96, 0.52), (0, 0.6)], [0, 0, 0.12, 0], 4), 36, rot_x(-90), c))
        for hx, hy, r in ((0.35, 0.4, 0.17), (-0.3, 0.15, 0.22), (0.15, -0.4, 0.2), (0.6, -0.15, 0.12), (-0.5, -0.35, 0.13), (-0.2, 0.62, 0.12)):
            disc = disc - Solid.of(sphere_mesh(c + vec(hx, hy, -0.6), r, tol=0.015))
        if k:
            # bites march in from one side (+x) in an arc of toothmarks
            reach = 1.15 - 0.36 * k
            r0 = 1.25
            mx = reach + r0
            bite = [Solid.of(extrude_mesh(_disc(r0, 30, mx, 0.1), -0.9, 0.0, t=c))]
            for a in np.linspace(118, 242, 6):
                bite.append(Solid.of(extrude_mesh(_disc(0.24, 14, mx + r0 * math.cos(math.radians(a)), 0.1 + r0 * math.sin(math.radians(a))), -0.9, 0.0, t=c)))
            disc = disc - Solid.union_all(bite)
        if not disc.empty():
            s.mesh("Cheese", MOON, disc.mesh())
        s.mesh("Shadow", (62, 72, 138), extrude_mesh(_disc(1.02, 30), -0.27, -0.2, t=c))
        for j in range(k):  # crumbs below
            s.mesh("Cheese", MOON, sphere_mesh(c + vec(0.85 - 0.22 * j, -0.98 - 0.05 * (j % 2), -0.32), 0.07, tol=0.02))
    s.anchor("Label", (0, -1.28, -0.26), look=(0, 0, -1), size=(12, 0.55))
    return s


def _constellation(name: str) -> Sculpt:
    """A star picture on the wall, about 9 by 6: glowing stars joined with light over the ghost of
    the creature they make."""
    s = Sculpt()
    stars, joined, extra = PICTURES[name]
    ghost = (44, 52, 108)
    z = (-0.1, 0.0)
    if name == "mouse":
        head = [Solid.of(extrude_mesh(o, *z)) for o in (_disc(2.0, 40, 0, -0.35), _disc(1.35, 30, -2.35, 1.75), _disc(1.35, 30, 2.35, 1.75))]
        s.mesh("Ghost", ghost, Solid.union_all(head).mesh())
    elif name == "wedge":
        body = Solid.of(extrude_mesh([(-3.6, -1.6), (3.2, -1.8), (3.3, 0.6), (1.6, 2.4), (-3.5, 0.0)], *z))
        for x, y, r in ((-1.4, -0.9, 0.36), (0.6, -0.7, 0.5), (2.2, -0.9, 0.36), (1.4, 1.2, 0.4)):
            body = body - Solid.of(extrude_mesh(_disc(r, 20, x, y), -1, 1))
        s.mesh("Ghost", ghost, body.mesh())
    else:
        outline = [(-4.2, -1.4), (-5.0, 0.6), (-4.7, 0.75), (-3.9, -0.9), (-3.2, 0.9), (-1.0, 1.25), (1.0, 1.1), (1.7, 2.9), (2.4, 2.1), (3.3, 2.1), (4.0, 2.9), (4.35, 1.0), (3.3, -0.35), (2.3, -0.6), (2.1, -2.4), (1.2, -2.4), (1.1, -0.7), (-1.3, -0.6), (-1.7, -2.4), (-2.7, -2.4), (-2.5, -0.7), (-3.4, -0.9)]
        s.mesh("Ghost", ghost, extrude_mesh(outline, *z))
    for i, j in joined:
        (x0, y0), (x1, y1) = stars[i], stars[j]
        s.mesh("Lines", (120, 190, 240), _rod((x0, y0, -0.2), (x1, y1, -0.2), 0.045, 5), material="Neon")
    for k, (x, y) in enumerate(stars + extra):
        s.mesh("Stars", STAR, extrude_mesh(_star(0.34 if k % 3 else 0.46), -0.34, -0.12, t=(x, y, 0)), material="Neon")
    s.anchor("Label", (0, -3.3, -0.05), look=(0, 0, -1), size=(8, 0.8))
    return s


def wall_stars() -> Sculpt:
    """A scatter of glowing stars for a wall, 24 by 12, its middle at the origin."""
    s = Sculpt()
    rng = np.random.default_rng(17)
    spots: list[tuple[float, float]] = []
    while len(spots) < 58:
        x, y = rng.uniform(-11.8, 11.8), rng.uniform(-5.8, 5.8)
        if all(math.hypot(x - a, y - b) > 1.1 for a, b in spots):
            spots.append((x, y))
    for k, (x, y) in enumerate(spots):
        if k % 9 == 0:
            s.mesh("Stars", STAR, extrude_mesh(_star(0.26, 4, 0.3), -0.07, 0.0, t=(x, y, 0)), material="Neon")
        else:
            s.mesh("Stars", STAR, extrude_mesh(_disc(float(rng.choice([0.05, 0.07, 0.1])), 6), -0.05, 0.0, t=(x, y, 0)), material="Neon")
    return s


MODELS = {
    "WallStars": wall_stars,
    "Moon": moon,
    "MoonDomeInside": dome_inside,
    "MoonDomeRoof": dome_outside,
    "RocketGouda": rocket,
    "LaunchTower": gantry,
    "MoonPatch": moon_patch,
    "EdamLander": lander,
    "AstroMouse": astronaut,
    "CrumbBuggy": rover,
    "StarProjector": projector,
    "MissionDesk": console,
    "FlightChair": flight_chair,
    "MissionScreen": big_screen,
    "PlanetCrackerturn": saturn,
    "PlanetJupicheddar": jupiter,
    "PlanetMarsdam": mars,
    "PlanetStilton": neptune,
    "PlanetHome": earth,
    "CheeseComet": comet,
    "Sputnibble": satellite,
    "MoonRock": moon_rock,
    "Telescope": telescope,
    "MoonPhases": moon_phases,
    "StarsMouse": lambda: _constellation("mouse"),
    "StarsWedge": lambda: _constellation("wedge"),
    "StarsCat": lambda: _constellation("cat"),
}
