"""The Gouda & Gouder cheese works behind the back alley (Backdrop.luau): a bay of its sawtooth
roof (ribbed sheeting, a lit north light in steel glazing bars, brick gables with stone coping
and a round vent), its tapering brick chimney (corbelled top, iron straps, a cheese-yellow band,
a ladder, the firm's name down its front), its water tank painted like a cheese (holes and all)
on a braced steel stand, and the steelwork round its roof sign.

The factory's front faces -Z; its roof's flat top is y = 0 for the roof pieces."""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, extrude_mesh, frame_mesh, sphere_mesh
from mesher import lathe_mesh
from model import Sculpt
from props_staff import _rod
from props_townhall import _turned
from sdf import rot_x, rot_z

BRICK = (162, 84, 64)  # Backdrop's factory brick
CHIMNEY_BRICK = (150, 70, 56)
STONE = (226, 214, 190)
SHEET = (92, 98, 112)
STEEL_DARK = (50, 56, 66)
NORTH_LIGHT = (170, 214, 198)
CHEESE = (250, 196, 60)
RIND = (232, 150, 38)
CRATER = (206, 150, 34)
SOOT = (24, 24, 28)
MAROON = (100, 26, 32)
LAMP = (255, 230, 170)
FRONT = rot_x(-90)

BAY, RISE, DEPTH = 15.0, 7.0, 40.0  # one sawtooth bay: its run, its height and its length back
FIRST_BAY_X = -45.0  # the factory's west end, where its first bay's low edge is


def sawtooth(glazed: bool):
    def build() -> Sculpt:
        """One bay of the sawtooth roof (its front's middle at the origin, on the roof's flat top):
        a slope of ribbed sheeting rising from x = -7.5 to the bay's tall side at x = 7.5, which
        is a lit north light in steel glazing bars (or brick, for the bay against the next
        building), brick gables front and back, the front one with stone coping and a round vent,
        a valley gutter and a ridge capping."""
        s = Sculpt()
        ang = math.degrees(math.atan2(RISE, BAY))
        L = math.hypot(BAY, RISE)
        n = np.array([-math.sin(math.radians(ang)), math.cos(math.radians(ang)), 0.0])
        mid = np.array([0.0, RISE / 2, DEPTH / 2])
        s.box("Roof", SHEET, tuple(mid - 0.1 * n), (L / 2, 0.1, DEPTH / 2), 0.0, R=rot_z(ang))
        z = 0.45
        while z < DEPTH - 0.3:
            c = mid + 0.03 * n + np.array([0.0, 0.0, z - DEPTH / 2])
            s.box("Roof", SHEET, tuple(c), (L / 2, 0.05, 0.07), 0.0, R=rot_z(ang))
            z += 0.8
        hx = BAY / 2
        if glazed:
            s.box("Glass", NORTH_LIGHT, (hx, RISE / 2, DEPTH / 2), (0.04, RISE / 2 - 0.2, DEPTH / 2 - 0.2), 0.0, material="Neon")
            for k in range(17):
                zz = 0.25 + (DEPTH - 0.5) * k / 16
                s.box("Steel", STEEL_DARK, (hx + 0.08, RISE / 2, zz), (0.06, RISE / 2 - 0.12, 0.07), 0.0)
            for y in (0.25, RISE / 2, RISE - 0.25):
                s.box("Steel", STEEL_DARK, (hx + 0.08, y, DEPTH / 2), (0.07, 0.08, DEPTH / 2 - 0.15), 0.0)
        else:
            s.box("Brick", BRICK, (hx - 0.15, RISE / 2, DEPTH / 2), (0.15, RISE / 2, DEPTH / 2), 0.0)
        # gables: the front one stands a little proud of the roof, with coping and a vent
        front = [(-hx, 0.0), (hx, 0.0), (hx, RISE + 0.35), (-hx, 0.35)]
        s.mesh("Brick", BRICK, extrude_mesh(front, -0.35, 0.4))
        s.mesh("Brick", BRICK, extrude_mesh([(-hx, 0.0), (hx, 0.0), (hx, RISE)], DEPTH - 0.3, DEPTH))
        c = np.array([0.0, RISE / 2 + 0.35, 0.02]) + 0.09 * n
        s.box("Stone", STONE, tuple(c), (L / 2 + 0.05, 0.09, 0.46), 0.0, R=rot_z(ang))
        s.box("Stone", STONE, (hx - 0.05, RISE / 2 + 0.2, 0.02), (0.12, RISE / 2 + 0.2, 0.46), 0.0)
        vx, vy = 2.8, 2.7
        s.lathe("Stone", STONE, [(0.7, 0.0), (0.95, 0.0), (0.95, 0.12), (0.7, 0.12), (0.7, 0.0)], at=(vx, vy, -0.35), R=FRONT, segments=20, crease=10.0)
        s.lathe("Steel", STEEL_DARK, [(0.0, 0.0), (0.72, 0.0), (0.72, 0.02), (0.0, 0.03)], at=(vx, vy, -0.34), R=FRONT, segments=16)
        for dy in (-0.32, 0.0, 0.32):
            w = math.sqrt(max(0.0, 0.72**2 - dy**2)) - 0.04
            s.box("Stone", STONE, (vx, vy + dy, -0.4), (w, 0.05, 0.03), 0.0, R=rot_x(-30))
        s.box("Steel", STEEL_DARK, (-hx, 0.1, DEPTH / 2), (0.3, 0.1, DEPTH / 2), 0.0)
        s.box("Steel", STEEL_DARK, (hx - 0.08, RISE + 0.03, DEPTH / 2), (0.22, 0.07, DEPTH / 2), 0.0)
        return s

    return build


def _shaft_r(y: float) -> float:
    return 3.4 + (2.7 - 3.4) * (y - 18.0) / (62.0 - 18.0)


def factory_chimney() -> Sculpt:
    """The works chimney (the middle of its foot at the origin; only the part above y 18 is
    built, rising out of the roof): a tapering round brick shaft with a corbelled top and a sooty
    mouth, iron straps, a cheese-yellow band, a ladder up its east side with stays, a lightning
    rod, and anchor Name for the firm's name in white brick down its front."""
    s = Sculpt()
    prof = [
        (0.0, 18.0), (3.4, 18.0), (2.7, 62.0), (2.9, 62.2), (2.9, 62.8), (3.12, 63.0), (3.12, 63.7),
        (3.3, 63.9), (3.3, 65.4), (3.05, 65.6), (3.05, 66.0), (2.4, 66.0), (2.4, 65.3), (0.0, 65.3),
    ]
    s.lathe("Brick", CHIMNEY_BRICK, prof, segments=28, crease=20.0)
    s.lathe("Soot", SOOT, [(0.0, 65.31), (2.42, 65.31), (2.42, 65.33), (0.0, 65.35)], segments=20)
    y0, y1 = 55.0, 57.4
    band = [(_shaft_r(y0) - 0.2, y0), (_shaft_r(y0) + 0.08, y0), (_shaft_r(y1) + 0.08, y1), (_shaft_r(y1) - 0.2, y1), (_shaft_r(y0) - 0.2, y0)]
    s.lathe("Band", CHEESE, band, segments=28, crease=20.0)
    for y in (28.0, 34.0, 40.0, 46.0, 52.0, 59.5):
        r = _shaft_r(y)
        s.lathe("Iron", STEEL_DARK, [(r - 0.1, y), (r + 0.06, y), (r + 0.06, y + 0.22), (r - 0.1, y + 0.22), (r - 0.1, y)], segments=28, crease=20.0)
    s.anchor("Name", (0.0, 42.5, -(_shaft_r(42.5) + 0.05)), size=(2.0, 15.0))
    # the ladder up the east side (+X), stopping under the corbelling, with stays to the shaft
    lo, hi = 23.0, 61.8
    for z in (-0.4, 0.4):
        s.mesh("Iron", STEEL_DARK, _rod((_shaft_r(lo) + 0.45, lo, z), (_shaft_r(hi) + 0.45, hi, z), 0.06, 6))
    y = lo + 0.5
    while y < hi:
        x = _shaft_r(y) + 0.45
        s.mesh("Iron", STEEL_DARK, _rod((x, y, -0.4), (x, y, 0.4), 0.04, 5))
        y += 0.9
    for y in np.arange(lo + 1.0, hi, 6.0):
        for z in (-0.4, 0.4):
            s.mesh("Iron", STEEL_DARK, _rod((_shaft_r(y) - 0.05, y, z), (_shaft_r(y) + 0.45, y, z), 0.05, 5))
    s.mesh("Iron", STEEL_DARK, _rod((2.75, 65.9, 0.0), (2.75, 69.0, 0.0), 0.06, 6))
    s.lathe("Iron", STEEL_DARK, [(0.0, 0.0), (0.12, 0.0), (0.0, 0.4)], at=(2.75, 69.0, 0.0), segments=8)
    return s


def cheese_tank() -> Sculpt:
    """The works' water tank, painted as a cheese (its stand's feet on the roof round the
    origin): a braced steel stand and deck, a round tank with real holes (darker inside) between
    two rind bands, a rind-coloured conical roof with a ball on top, and ladders up the stand
    and the tank on its west side (-X)."""
    s = Sculpt()

    def leg(cx: int, cz: int, y: float):
        r = 4.0 + (3.5 - 4.0) * y / 13.0
        return (cx * r, y, cz * r)

    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for cx, cz in corners:
        s.mesh("Steel", STEEL_DARK, _rod(leg(cx, cz, 0.0), leg(cx, cz, 13.05), 0.26, 8))
        s.box("Steel", STEEL_DARK, (cx * 4.0, 0.06, cz * 4.0), (0.45, 0.06, 0.45), 0.0)
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        for y0, y1 in ((0.8, 6.6), (6.6, 12.4)):
            s.mesh("Steel", STEEL_DARK, _rod(leg(*a, y0), leg(*b, y1), 0.07, 5))
            s.mesh("Steel", STEEL_DARK, _rod(leg(*b, y0), leg(*a, y1), 0.07, 5))
        s.mesh("Steel", STEEL_DARK, _rod(leg(*a, 6.6), leg(*b, 6.6), 0.1, 6))
    s.box("Steel", STEEL_DARK, (0.0, 13.2, 0.0), (4.4, 0.2, 4.4), 0.02)
    # the tank and its holes
    tank = Solid.of(lathe_mesh([(0.0, 13.4), (5.0, 13.4), (5.0, 21.4), (0.0, 21.4)], 48, crease_deg=20.0))
    spots = [
        (-35, 16.0, 1.3), (5, 18.6, 1.1), (38, 15.6, 0.9), (-12, 20.0, 0.6), (24, 19.7, 0.75), (-60, 19.0, 0.8),
        (62, 18.0, 1.2), (-8, 15.0, 0.7), (100, 16.5, 1.1), (150, 19.0, 1.0), (200, 15.6, 1.3), (250, 18.5, 0.9),
        (300, 16.2, 1.0),
    ]
    holes = []
    for deg, y, r in spots:
        a = math.radians(deg)
        d = np.array([math.sin(a), 0.0, -math.cos(a)])
        holes.append((d * (5.0 + 0.25 * r) + np.array([0.0, y, 0.0]), r))
    cut = Solid.union_all([Solid.of(sphere_mesh(c, r, tol=0.03)) for c, r in holes])
    s.mesh("Cheese", CHEESE, (tank - cut).mesh())
    bowls = Solid.union_all([Solid.of(sphere_mesh(c, r, tol=0.03)) - Solid.of(sphere_mesh(c, r - 0.05, tol=0.03)) for c, r in holes])
    s.mesh("Crater", CRATER, (bowls & tank).mesh())
    for ya, yb in ((13.4, 13.85), (20.95, 21.45)):
        s.lathe("Rind", RIND, [(4.95, ya), (5.09, ya), (5.09, yb), (4.95, yb), (4.95, ya)], segments=48, crease=10.0)
    s.lathe("Rind", RIND, [(0.0, 21.4), (5.35, 21.4), (5.35, 21.6), (0.4, 24.2), (0.0, 24.25)], segments=40, crease=20.0)
    s.lathe("Steel", STEEL_DARK, [(0.0, 24.1), (0.16, 24.15), (0.28, 24.4), (0.22, 24.62), (0.0, 24.7)], segments=10)
    # ladders on the west side: up the stand to the deck, then up the tank to the roof's edge
    for z in (-0.35, 0.35):
        s.mesh("Steel", STEEL_DARK, _rod((-4.62, 0.0, z), (-4.52, 13.4, z), 0.05, 5))
        s.mesh("Steel", STEEL_DARK, _rod((-5.3, 13.4, z), (-5.3, 21.7, z), 0.05, 5))
    for k in range(16):
        y = 0.6 + 0.8 * k
        x = -4.62 + 0.1 * y / 13.4
        s.mesh("Steel", STEEL_DARK, _rod((x, y, -0.35), (x, y, 0.35), 0.035, 5))
    for k in range(10):
        y = 13.9 + 0.8 * k
        s.mesh("Steel", STEEL_DARK, _rod((-5.3, y, -0.35), (-5.3, y, 0.35), 0.035, 5))
    for y in (14.5, 18.0, 21.2):
        for z in (-0.35, 0.35):
            s.mesh("Steel", STEEL_DARK, _rod((-5.3, y, z), (-5.0, y, z), 0.04, 5))
    return s


def _roof_height(x: float) -> float:
    """The height of the sawtooth roof's slope at x (along the factory's width)."""
    f = (x - FIRST_BAY_X) / BAY
    return RISE * (f - math.floor(f))


def factory_sign_rig() -> Sculpt:
    """The steelwork round the works' roof sign (the origin on the roof's flat top below the
    middle of the board; the board itself, 48 by 5 from y 7 to 12 with its face at z = 1.35, is a
    plain part in Backdrop that carries the name): a moulded frame round the board, a loop of
    yellow neon inside it, four lattice masts with kickers standing on the sawtooth slopes, a
    catwalk with a railing along the front and gooseneck lamps over the top."""
    s = Sculpt()
    prof = [(-0.08, 0.0), (-0.08, -0.06), (0.0, -0.12), (0.2, -0.12), (0.26, -0.06), (0.26, 0.55), (0.0, 0.55)]
    s.mesh("Frame", MAROON, _turned(frame_mesh(24.0, 2.5, prof), np.eye(3), (0.0, 9.5, 1.35)))
    zt = 1.35 - 0.12
    ix, y_lo, y_hi = 23.6, 7.4, 11.6
    for a, b in (((-ix, y_lo), (ix, y_lo)), ((-ix, y_hi), (ix, y_hi)), ((-ix, y_lo), (-ix, y_hi)), ((ix, y_lo), (ix, y_hi))):
        s.cyl("Neon", CHEESE, (a[0], a[1], zt), (b[0], b[1], zt), 0.07, r=0.03, tol=0.01, material="Neon")
    for x in (-21.0, -7.0, 7.0, 21.0):
        foot = _roof_height(x) - 0.1
        for z in (2.0, 3.2):
            s.mesh("Steel", STEEL_DARK, _rod((x, foot, z), (x, 11.6, z), 0.11, 6))
        y = foot + 0.3
        k = 0
        while y + 1.2 < 11.6:
            za, zb = (2.0, 3.2) if k % 2 == 0 else (3.2, 2.0)
            s.mesh("Steel", STEEL_DARK, _rod((x, y, za), (x, y + 1.2, zb), 0.06, 5))
            y += 1.2
            k += 1
        s.mesh("Steel", STEEL_DARK, _rod((x, 6.0, 3.2), (x, _roof_height(x) - 0.05, 8.0), 0.08, 6))
        s.mesh("Steel", STEEL_DARK, _rod((x, 6.85, 0.55), (x, 5.4, 2.0), 0.06, 5))
    # the catwalk and its railing, clear of the gables in front
    s.box("Steel", STEEL_DARK, (0.0, 6.85, 0.93), (24.2, 0.05, 0.42), 0.0)
    for x in np.arange(-24.0, 24.01, 4.0):
        s.mesh("Steel", STEEL_DARK, _rod((x, 6.9, 0.55), (x, 7.95, 0.55), 0.04, 5))
    for y in (7.4, 7.95):
        s.mesh("Steel", STEEL_DARK, _rod((-24.0, y, 0.55), (24.0, y, 0.55), 0.04, 6))
    # gooseneck lamps leaning out over the top
    for x in np.linspace(-20.0, 20.0, 6):
        s.rope("Steel", STEEL_DARK, [(x, 12.0, 1.7), (x, 12.7, 1.5), (x, 12.95, 0.9), (x, 12.85, 0.4)], 0.05, sides=6, samples=3)
        s.lathe("Steel", STEEL_DARK, [(0.0, 0.0), (0.26, 0.0), (0.12, 0.22), (0.0, 0.26)], at=(x, 12.8, 0.35), R=rot_x(160), segments=10)
        s.lathe("Lamp", LAMP, [(0.0, 0.0), (0.22, 0.0), (0.22, 0.02), (0.0, 0.03)], at=(x, 12.79, 0.34), R=rot_x(160), segments=10, material="Neon")
    return s


MODELS = {
    "FactorySawtooth": sawtooth(True),
    "FactorySawtoothEnd": sawtooth(False),
    "FactoryChimney": factory_chimney,
    "CheeseTank": cheese_tank,
    "FactorySignRig": factory_sign_rig,
}
