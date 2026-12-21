"""The cellar under the Hall, sculpted: brick pillars, bare Edison bulbs, oak barrels in their
cradles, statues under dust sheets (one with a tail poking out), the old riveted boiler, a stack
of paintings leaning on the wall, the pipe runs and their valve, cobwebs (with a spider), a drain
and its puddle, and a mouse's front door.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise. Things fixed to a
wall have their back on the wall at z = 0 and stick out toward -Z. (Seen from the front, a
model's +X side is on the viewer's left.)
"""

from __future__ import annotations

import math

import numpy as np

from csg import arc_points, circle, extrude_mesh, frame_mesh, rounded_rect
from kit import exit_point
from mesher import Mesh, box_mesh, lathe_mesh
from model import Sculpt
from palette import BLACK, BRASS, CHARCOAL, CREAM, RED, STEEL, WOOD_DARK
from props_gallery import FRAME_PROFILE, GOLD, GOLD_DARK
from props_staff import CORK, FRONT, _ball, _pill, _rod, _towards, _turned
from props_staff2 import _ellipse
from props_stinky import _hoop
from sdf import Shape, blend, bumps, capsule, displace, ellipsoid, fillet, inflate, rot_x, rot_y, rot_z, round_cone, union

BRICK_TONES = ((150, 82, 64), (136, 72, 56), (166, 96, 74))
BRICK_DAMP = (110, 64, 52)
MORTAR = (118, 108, 96)
STONE = (140, 132, 118)
STONE_DARK = (116, 108, 96)
BAKELITE = (66, 48, 38)
FLEX = (52, 44, 40)
FILAMENT = (255, 170, 80)
BULB_GLOW = (255, 214, 150)
OAK = ((150, 102, 60), (136, 90, 52), (162, 114, 70))
OAK_DARK = (48, 32, 22)
HEAD = ((172, 124, 78), (156, 110, 66))
IRON = (66, 68, 68)
IRON_DARK = (46, 48, 50)
BOILER = (74, 96, 80)
FLAME = (255, 140, 50)
COAL = (40, 40, 44)
SHEET = (226, 222, 210)
PLINTH = (182, 176, 162)
PLINTH_DARK = (160, 154, 140)
BRONZE = (150, 104, 56)
WEB = (226, 226, 222)
COPPER = (196, 116, 70)
COPPER_DARK = (160, 90, 54)
WATER = (64, 84, 104)
MOUSE_DOOR = (196, 54, 48)

PILLAR_H = 12.95  # the cellar floor to the underside of the beams


def _block(c, half, R=None) -> Mesh:
    """A sharp-edged box: 12 triangles."""
    return box_mesh(np.asarray(c, dtype=np.float64), np.asarray(half, dtype=np.float64), 0.0, R)


def _rivet(s: Sculpt, part: str, color, at, out, r: float = 0.05):
    """A domed rivet head on a surface at `at`, bulging along `out`."""
    s.mesh(part, color, lathe_mesh([(0, 0), (r, 0), (r * 0.8, r * 0.6), (0, r * 0.9)], 6, _towards(out), np.asarray(at, dtype=np.float64), 80.0))


# ------------------------------------------------------------------ brick pillar


def brick_pillar() -> Sculpt:
    """A brick pillar from the cellar floor (y = 0) up to the beams (y = 12.95), 2.4 square:
    bricks laid in courses with the corners bonded (each course, one pair of faces runs out to
    the corners), mortar joints sunk in between, a moulded stone foot and cap, a few bricks
    missing and the lowest courses dark with damp."""
    s = Sculpt()
    rng = np.random.default_rng(11)
    H = PILLAR_H
    s.box("Stone", STONE, (0, 0.3, 0), (1.5, 0.3, 1.5), 0.05, tol=0.02)
    s.box("StoneDark", STONE_DARK, (0, 0.7, 0), (1.32, 0.1, 1.32), 0.03, tol=0.02)
    s.box("Stone", STONE, (0, H - 0.2, 0), (1.5, 0.2, 1.5), 0.05, tol=0.02)
    s.box("StoneDark", STONE_DARK, (0, H - 0.51, 0), (1.32, 0.11, 1.32), 0.03, tol=0.02)
    y0, y1 = 0.8, H - 0.62
    s.mesh("Mortar", MORTAR, _block((0, (y0 + y1) / 2, 0), (1.12, (y1 - y0) / 2, 1.12)))
    n = int((y1 - y0) / 0.36)
    course = (y1 - y0) / n
    half, depth, gap = 1.2, 0.3, 0.05
    for k in range(n):
        yc = y0 + (k + 0.5) * course
        hy = (course - 0.06) / 2
        for face in range(4):
            R = rot_y(face * 90.0)
            if (k + face) % 2 == 0:  # this face's bricks run out to the corners
                cuts = [-half, 0.0, half]
            else:
                split = 0.3 if (k // 2 + face) % 2 == 0 else -0.3
                cuts = [-half + depth, split, half - depth]
            for a, b in zip(cuts[:-1], cuts[1:]):
                if rng.random() < 0.018:
                    # a brick fallen out: a dark hole in the mortar
                    c = R @ np.array([(a + b) / 2, yc, 1.125])
                    s.mesh("BrickHole", (54, 40, 34), _block(c, ((b - a) / 2 - 0.03, hy, 0.004), R))
                    continue
                lo, hi = a + gap / 2, b - gap / 2
                if a <= -half + 1e-6:
                    lo = a
                if b >= half - 1e-6:
                    hi = b
                out = half + rng.uniform(-0.012, 0.012)
                c = R @ np.array([(lo + hi) / 2, yc + rng.uniform(-0.008, 0.008), out - depth / 2])
                if k < 6 and rng.random() < 0.75 - k * 0.13:
                    part, color = "BrickDamp", BRICK_DAMP
                else:
                    t = int(rng.integers(0, 3))
                    part, color = f"Brick{t}", BRICK_TONES[t]
                s.mesh(part, color, _block(c, ((hi - lo) / 2, hy, depth / 2), R))
    return s


# ------------------------------------------------------------------ bare bulb


def cellar_bulb() -> Sculpt:
    """A bare Edison bulb on a twisted cloth flex, hanging from a bakelite ceiling rose at
    y = 0 (the underside of the beams) down to y = -2.42: a brass lampholder with its switch
    key and a glowing glass envelope round a squirrel-cage filament. Anchor Bulb is the middle
    of the glass."""
    s = Sculpt()
    s.lathe("Bakelite", BAKELITE, fillet([(0, -0.2), (0.1, -0.2), (0.2, -0.15), (0.26, -0.05), (0.26, 0), (0, 0)], [0, 0.02, 0.04, 0.02, 0, 0], 3), segments=16)
    top, bottom = -0.18, -1.32
    for k in range(2):
        pts = []
        for i in range(25):
            t = i / 24
            a = k * math.pi + t * 2 * math.pi * 4.5
            pts.append((0.022 * math.cos(a), top + (bottom - top) * t, 0.022 * math.sin(a)))
        s.rope("Flex", FLEX, pts, 0.024, sides=5, samples=2)
    holder = fillet([(0, -1.68), (0.11, -1.68), (0.13, -1.64), (0.13, -1.5), (0.115, -1.47), (0.12, -1.42), (0.1, -1.36), (0.05, -1.3), (0, -1.29)], [0, 0.01, 0.01, 0, 0.01, 0.01, 0.02, 0.01, 0], 2)
    s.lathe("Brass", BRASS, holder, segments=14, reflectance=0.2)
    s.mesh("Brass", BRASS, _rod((0.12, -1.45, 0), (0.2, -1.45, 0), 0.025, 6))
    s.mesh("Brass", BRASS, _pill((0.2, -1.45, -0.06), (0.2, -1.45, 0.06), 0.03, 6))
    env = [(0, -2.42), (0.06, -2.41), (0.15, -2.35), (0.22, -2.24), (0.25, -2.1), (0.24, -1.96), (0.19, -1.84), (0.12, -1.74), (0.095, -1.68), (0, -1.68)]
    s.lathe("Glass", BULB_GLOW, env, segments=18)
    s.style("Glass", transparency=0.3, material="Neon")
    cage = []
    for i in range(13):
        a = math.radians(i * 30)
        y = -1.9 if i % 2 == 0 else -2.22
        cage.append((0.1 * math.cos(a), y, 0.1 * math.sin(a)))
    s.rope("Filament", FILAMENT, cage, 0.012, sides=3, samples=1)
    s.mesh("Filament", FILAMENT, _rod((0, -1.7, 0), (0, -2.22, 0), 0.018, 5))
    s.style("Filament", material="Neon")
    s.anchor("Bulb", (0, -2.05, 0))
    return s


# ------------------------------------------------------------------ barrel


def _barrel_r(y: float) -> float:
    """The barrel's radius at distance y along its axis from the middle (half length 1.9)."""
    u = y / 1.9
    return 1.52 + 0.28 * (1 - u * u)


def barrel(labelled: bool):
    def build() -> Sculpt:
        """An oak barrel lying on its side along X in a wooden cradle, its middle 2.05 up: 18
        staves in three tones with dark gaps between them, four iron hoops, a boarded head at
        each end set in from the staves' ends, a cork bung on top and a brass tap low on the
        -X head. BarrelLabelled has a paper label on that head (anchor Label)."""
        s = Sculpt()
        rng = np.random.default_rng(5)
        cy, L = 2.05, 1.9
        R = rot_z(90)  # the lathe's axis (+Y) runs along -X; angle 0 is straight up
        at = (0, cy, 0)
        ys = np.linspace(-L, L, 11)
        outer = [(_barrel_r(y), float(y)) for y in ys]
        inner = [(_barrel_r(y) - 0.12, float(y)) for y in ys[::-1]]
        stave = [inner[-1]] + outer + inner
        for k in range(18):
            c = k * 20.0
            t = int(rng.integers(0, 3))
            s.lathe(f"Stave{t}", OAK[t], stave, at=at, R=R, segments=2, arc=(c - 9.6, c + 9.6))
        core = [(0, -1.68)] + [(_barrel_r(y) - 0.04, float(y)) for y in np.linspace(-1.68, 1.68, 9)] + [(0, 1.68)]
        s.lathe("Gaps", OAK_DARK, core, at=at, R=R, segments=18)
        # the heads: five boards each, set 0.2 in from the staves' ends
        rh = _barrel_r(1.7) - 0.09
        edges = np.linspace(-rh + 0.01, rh - 0.01, 6)
        for side in (-1, 1):
            z0, z1 = (-1.7, -1.58) if side < 0 else (1.58, 1.7)
            for i in range(5):
                v0, v1 = edges[i] + 0.0125, edges[i + 1] - 0.0125
                vs = np.linspace(v0, v1, 5)
                outline = [(math.sqrt(max(rh * rh - v * v, 1e-4)), float(v)) for v in vs]
                outline += [(-math.sqrt(max(rh * rh - v * v, 1e-4)), float(v)) for v in vs[::-1]]
                s.mesh(f"Head{i % 2}", HEAD[i % 2], extrude_mesh(outline, z0, z1, R=rot_y(90), t=(0, cy, 0)))
        # iron hoops
        for y in (-1.62, -0.9, 0.9, 1.62):
            yb, yt = y - 0.1, y + 0.1
            r0, r1 = _barrel_r(yb), _barrel_r(yt)
            hoop = [(r0 - 0.03, yb), (r0 + 0.035, yb), (r1 + 0.035, yt), (r1 - 0.03, yt), (r0 - 0.03, yb)]
            s.lathe("Hoops", IRON, hoop, at=at, R=R, segments=30, reflectance=0.08)
        # the bung on top
        s.lathe("Cork", CORK, [(0, 0), (0.17, 0), (0.15, 0.12), (0, 0.13)], at=(0.3, cy + _barrel_r(0.3) - 0.03, 0), segments=10)
        # the tap, low on the -X head
        ty = cy - 0.85
        s.lathe("Brass", BRASS, [(0, 0), (0.16, 0), (0.16, 0.05), (0.1, 0.08), (0, 0.08)], at=(-1.7, ty, 0), R=R, segments=10, reflectance=0.25)
        s.mesh("Brass", BRASS, _pill((-1.76, ty, 0), (-2.0, ty, 0), 0.07, 8))
        s.mesh("Brass", BRASS, _ball((-2.05, ty, 0), 0.11))
        s.lathe("Brass", BRASS, [(0, 0), (0.07, 0), (0.05, 0.22), (0.045, 0.26), (0, 0.26)], at=(-2.05, ty, 0), R=rot_x(180), segments=8)
        s.mesh("Brass", BRASS, _rod((-2.05, ty + 0.08, 0), (-2.05, ty + 0.22, 0), 0.03, 6))
        s.mesh("Brass", BRASS, _pill((-2.05, ty + 0.24, -0.13), (-2.05, ty + 0.24, 0.13), 0.035, 6))
        if labelled:
            s.box("Paper", CREAM, (-1.712, cy + 0.42, 0.02), (0.006, 0.42, 0.74), 0.0)
            for z in (-0.6, 0.64):
                s.mesh("Nails", IRON_DARK, _rod((-1.71, cy + 0.74, z), (-1.73, cy + 0.74, z), 0.025, 6))
            s.anchor("Label", (-1.72, cy + 0.4, 0.02), look=(-1, 0, 0), size=(1.36, 0.7))
        # the cradle: two saddles on a pair of skids
        rc = _barrel_r(1.225) + 0.01
        hw = 1.45
        ytip = cy - math.sqrt(rc * rc - hw * hw)
        phi0 = math.degrees(math.asin(hw / rc))
        arc = [(rc * math.sin(math.radians(p)), cy - rc * math.cos(math.radians(p))) for p in np.linspace(phi0, -phi0, 17)]
        saddle = [(-hw, 0.25), (hw, 0.25), (hw, ytip)] + arc[1:-1] + [(-hw, ytip)]
        for x in (-1.225, 1.225):
            s.mesh("Cradle", WOOD_DARK, extrude_mesh(saddle, x - 0.17, x + 0.17, R=rot_y(90)))
        for z in (-1.05, 1.05):
            s.box("Cradle", WOOD_DARK, (0, 0.125, z), (1.75, 0.125, 0.16), 0.03, tol=0.02)
        return s

    return build


# ------------------------------------------------------------------ statues under dust sheets


def _skirt(ys: float, yp: float, top: tuple, bottom: float, folds, pool: float, cap: float) -> Shape:
    """A sheet falling from y = ys to y = yp round the Y axis: elliptical at the top (half
    widths top = (ax, az)) under a rounded cap `cap` high, round (radius bottom) at the hem,
    with folds that deepen as it falls and a little pooling where it meets the surface."""
    ax0, az0 = top

    def f(p):
        x, y, z = p[:, 0], p[:, 1], p[:, 2]
        rho = np.sqrt(x * x + z * z)
        th = np.arctan2(z, x)
        t = np.clip((ys - y) / (ys - yp), 0.0, 1.0)
        e = t ** 1.4
        ax = ax0 + (bottom - ax0) * e
        az = az0 + (bottom - az0) * e
        rr = ax * az / np.sqrt((az * np.cos(th)) ** 2 + (ax * np.sin(th)) ** 2)
        wave = np.zeros_like(rho)
        for k, ph, w in folds:
            wave += w * np.sin(k * th + ph + 0.5 * t)
        rr = rr + (0.02 + 0.11 * t) * wave + pool * np.clip((t - 0.82) / 0.18, 0.0, 1.0) ** 2
        q = np.clip((y - ys) / cap, 0.0, 1.0)
        rr = rr * np.sqrt(np.maximum(1.0 - q * q, 0.0))
        d = (rho - rr) * 0.7
        return np.maximum(d, np.maximum(y - ys - cap, yp - y)).astype(np.float32)

    w = bottom + pool + 0.4
    return Shape(f, (-w, yp, -w), (w, ys + cap, w))


def _plinth(s: Sculpt, top: float):
    """A stone pedestal, 3.6 square, its top at `top`."""
    s.box("Plinth", PLINTH, (0, 0.15, 0), (1.9, 0.15, 1.9), 0.04, tol=0.02)
    s.box("Plinth", PLINTH, (0, top / 2, 0), (1.7, top / 2 - 0.2, 1.7), 0.04, tol=0.02)
    s.box("PlinthTrim", PLINTH_DARK, (0, top - 0.16, 0), (1.86, 0.16, 1.86), 0.04, tol=0.02)
    s.box("PlinthTrim", PLINTH_DARK, (0, 0.36, 0), (1.78, 0.08, 1.78), 0.03, tol=0.02)


def covered_bust() -> Sculpt:
    """A bust under a dust sheet on a stone pedestal (top at 2.4): under the sheet, broad
    shoulders, a head and a top hat (it is a spare Sir Cheddington), the sheet falling in folds
    to pool on the pedestal. A paper tag is pinned to its chest (anchor Tag)."""
    s = Sculpt()
    yp = 2.4
    _plinth(s, yp)
    ys = yp + 2.7
    shoulders = ellipsoid((0, ys, 0), (1.25, 0.45, 0.85))
    neck = capsule((0, ys, 0), (0, ys + 0.75, -0.04), 0.42)
    head = ellipsoid((0, ys + 1.15, -0.05), (0.56, 0.62, 0.58))
    brim = ellipsoid((0, ys + 1.6, -0.05), (0.7, 0.1, 0.66))
    crown = capsule((0, ys + 1.66, -0.05), (0, ys + 2.08, -0.05), 0.4)
    statue = blend([blend([shoulders, neck, head], 0.25), brim, crown], 0.1)
    folds = [(5, 0.4, 1.0), (8, 1.9, 0.6), (13, 0.8, 0.35)]
    skirt = _skirt(ys, yp, (1.32, 0.92), 1.5, folds, 0.16, 0.35)
    sheet = blend([inflate(statue, 0.07), skirt], 0.3)
    sheet = displace(sheet, bumps(2.6, 3), 0.025)
    s.add("Sheet", SHEET, sheet, h=0.035, tol=0.008, tris=12000)
    # a paper tag pinned to its chest, tilted to lie on the sheet
    ty = ys - 0.6
    zt = min(float(exit_point(sheet, (x, ty + 0.24, 0), (0, 0, -1))[2]) for x in (-0.2, 0.2, 0.6)) - 0.025
    zb = min(float(exit_point(sheet, (x, ty - 0.24, 0), (0, 0, -1))[2]) for x in (-0.2, 0.2, 0.6)) - 0.025
    tilt = math.degrees(math.atan2(zt - zb, 0.48))
    Rt = rot_x(tilt) @ rot_z(-6)
    zc = (zt + zb) / 2
    s.box("Tag", CREAM, (0.2, ty, zc), (0.42, 0.26, 0.008), 0.0, R=Rt)
    pin = Rt @ np.array([0.0, 0.25, -0.012])
    s.mesh("Pin", STEEL, _rod(tuple(np.array([-0.12, ty, zc]) + pin), tuple(np.array([0.2, ty + 0.02, zc]) + pin), 0.012, 4))
    s.anchor("Tag", tuple(np.array([0.2, ty, zc]) + Rt @ np.array([0, 0, -0.012])), look=tuple(Rt @ np.array([0, 0, -1.0])), up=tuple(Rt @ np.array([0, 1.0, 0])), size=(0.76, 0.44))
    return s


def covered_mouse() -> Sculpt:
    """A statue of a sitting mouse under a dust sheet on a stone pedestal (top at 2.4): the
    pointed snout and the two oval ears show through the sheet, and a long bronze tail pokes
    out from under the hem, over the pedestal's front edge and curls on the floor in front."""
    s = Sculpt()
    yp = 2.4
    _plinth(s, yp)
    body = ellipsoid((0, yp + 1.0, 0.1), (0.95, 1.1, 0.85))
    head = ellipsoid((0, yp + 2.12, -0.32), (0.52, 0.48, 0.66), R=rot_x(12))
    snout = round_cone((0, yp + 2.04, -0.72), (0, yp + 1.88, -1.3), 0.3, 0.08)
    ears = [ellipsoid((sx * 0.42, yp + 2.6, -0.02), (0.27, 0.34, 0.09), R=rot_y(sx * 20) @ rot_z(-sx * 18)) for sx in (-1, 1)]
    statue = union(blend([body, head, snout], 0.3), *ears)
    ys = yp + 1.25
    folds = [(6, 1.1, 1.0), (9, 0.3, 0.55), (14, 2.2, 0.3)]
    skirt = _skirt(ys, yp, (1.02, 0.92), 1.32, folds, 0.14, 0.5)
    sheet = blend([inflate(statue, 0.07), skirt], 0.3)
    sheet = displace(sheet, bumps(2.6, 8), 0.025)
    s.add("Sheet", SHEET, sheet, h=0.035, tol=0.008, tris=12000)
    tail = [(0.62, yp + 0.1, -1.05), (0.95, yp + 0.08, -1.5), (1.15, yp + 0.05, -1.86), (1.22, yp - 0.25, -1.95), (1.26, yp - 1.0, -1.98), (1.3, yp - 1.85, -1.98), (1.4, 0.12, -2.25), (1.75, 0.08, -2.6), (2.15, 0.08, -2.55), (2.25, 0.09, -2.25), (2.0, 0.1, -2.1)]
    s.rope("Tail", BRONZE, tail, [0.1, 0.095, 0.09, 0.085, 0.08, 0.075, 0.07, 0.06, 0.05, 0.045, 0.035], sides=10, samples=4)
    s.style("Tail", reflectance=0.12)
    return s


# ------------------------------------------------------------------ the boiler


def boiler() -> Sculpt:
    """The old cellar boiler, 2.3 round and 8.1 tall, then its flue up to the beams at 12.95:
    a cast-iron base, a riveted green shell with three bands, a domed top with a safety valve
    and a brass whistle, an arched firebox door glowing through its slots (part Fire; anchor
    Fire inside), a pressure gauge on a pigtail, a sight glass, a red handwheel on the +X side,
    a maker's plate (anchor Plate) and a scuttle of coal with a shovel."""
    s = Sculpt()
    rng = np.random.default_rng(9)
    s.lathe("Iron", IRON, fillet([(0, 0), (2.55, 0), (2.55, 0.14), (2.45, 0.22), (2.45, 0.55), (2.38, 0.62), (2.3, 0.7), (0, 0.7)], [0, 0.03, 0.03, 0.03, 0.03, 0.03, 0, 0], 2), segments=40)
    shell = fillet([(0, 0.69), (2.3, 0.69), (2.3, 6.6), (2.24, 6.95), (2.08, 7.3), (1.78, 7.62), (1.34, 7.88), (0.8, 8.04), (0, 8.1)], [0, 0, 0.1, 0.1, 0.1, 0.1, 0.1, 0.05, 0], 3)
    s.lathe("Shell", BOILER, shell, segments=44)
    for y in (3.45, 5.0, 6.35):
        s.lathe("Iron", IRON, [(2.27, y - 0.13), (2.33, y - 0.13), (2.36, y - 0.09), (2.36, y + 0.09), (2.33, y + 0.13), (2.27, y + 0.13), (2.27, y - 0.13)], segments=44)
        for i in range(22):
            a = math.radians(i * (360 / 22) + 8)
            d = (math.cos(a), 0, math.sin(a))
            _rivet(s, "Iron", IRON, (2.355 * d[0], y, 2.355 * d[2]), d, 0.045)
    # the firebox door: an arched cast frame, the door with its air slots, the fire behind
    def arch(hw: float, y0: float, y1: float, n: int = 10):
        return [(-hw, y0), (hw, y0)] + arc_points(0, y1, hw, 0, 180, n)
    s.mesh("Iron", IRON, extrude_mesh(arch(1.0, 1.25, 2.15), -2.44, -2.0, holes=[arch(0.82, 1.43, 2.15)]))
    slots = [rounded_rect(0.42, 0.035, 0.03, 3, 0.0, 2.1 + i * 0.15) for i in range(4)]
    s.mesh("IronDark", IRON_DARK, extrude_mesh(arch(0.8, 1.45, 2.15), -2.48, -2.4, holes=slots))
    s.mesh("Fire", FLAME, extrude_mesh(arch(0.82, 1.43, 2.15), -2.36, -2.25))
    s.style("Fire", material="Neon")
    s.anchor("Fire", (0, 2.0, -2.0))
    for y in (1.7, 2.5):
        s.mesh("Iron", IRON, _rod((0.84, y, -2.47), (0.84, y + 0.3, -2.47), 0.06, 8))
    s.mesh("Iron", IRON, _pill((-0.6, 1.95, -2.55), (-0.6, 2.35, -2.55), 0.05, 8))
    for y in (1.95, 2.35):
        s.mesh("Iron", IRON, _rod((-0.6, y, -2.48), (-0.6, y, -2.56), 0.035, 6))
    # the ash-pit door under it
    s.box("IronDark", IRON_DARK, (0, 0.95, -2.3), (0.55, 0.2, 0.08), 0.03, tol=0.02)
    s.mesh("Iron", IRON, _pill((-0.25, 0.95, -2.42), (0.25, 0.95, -2.42), 0.04, 6))
    # the pressure gauge on its pigtail
    gx, gy = -1.15, 4.3
    gz = -math.sqrt(2.3 ** 2 - gx * gx)
    coil = [(gx, gy - 0.85, gz + 0.02)]
    for i in range(13):
        a = i / 12 * 2 * math.pi
        coil.append((gx + 0.12 * math.sin(a), gy - 0.55 + 0.12 * (1 - math.cos(a)) * 0.5 + i * 0.006, gz - 0.2 - 0.12 * math.cos(a) * 0.6))
    coil.append((gx, gy - 0.3, gz - 0.38))
    s.rope("Brass", BRASS, coil, 0.03, sides=6, samples=2)
    s.mesh("Brass", BRASS, _rod((gx, gy - 0.85, gz + 0.05), (gx, gy - 0.85, gz - 0.06), 0.05, 6))
    s.mesh("Brass", BRASS, _rod((gx, gy - 0.32, gz - 0.38), (gx, gy - 0.36, gz - 0.38), 0.05, 6))
    face = gz - 0.42
    s.lathe("Brass", BRASS, [(0, 0), (0.45, 0), (0.45, 0.12), (0.42, 0.16), (0.37, 0.16), (0.36, 0.1), (0, 0.1)], at=(gx, gy, face), R=FRONT, segments=20, reflectance=0.2)
    s.lathe("Dial", CREAM, [(0, 0), (0.36, 0), (0.36, 0.006), (0, 0.006)], at=(gx, gy, face - 0.1), R=FRONT, segments=20)
    # (seen from the front, local +X is on the left: the scale runs from 315 round to 225 degrees)
    red = arc_points(0, 0, 0.33, 175, 225, 8) + arc_points(0, 0, 0.27, 225, 175, 8)
    s.mesh("Red", RED, extrude_mesh([(gx + x, gy + y) for x, y in red], face - 0.112, face - 0.106))
    for i in range(9):
        a = math.radians(225 - i * 33.75)
        c, sn = math.cos(a), math.sin(a)
        s.mesh("Ink", BLACK, _rod((gx + 0.27 * c, gy + 0.27 * sn, face - 0.108), (gx + 0.33 * c, gy + 0.33 * sn, face - 0.108), 0.008, 3))
    na = math.radians(205)
    needle = [(gx + 0.3 * math.cos(na), gy + 0.3 * math.sin(na)), (gx - 0.025 * math.sin(na), gy + 0.025 * math.cos(na)), (gx - 0.06 * math.cos(na), gy - 0.06 * math.sin(na)), (gx + 0.025 * math.sin(na), gy - 0.025 * math.cos(na))]
    s.mesh("Ink", BLACK, extrude_mesh(needle, face - 0.12, face - 0.112))
    s.mesh("Brass", BRASS, _ball((gx, gy, face - 0.12), 0.03))
    # the sight glass on the right of the door
    sx = 1.25
    sz = -math.sqrt(2.3 ** 2 - sx * sx)
    for y in (3.75, 5.25):
        s.mesh("Brass", BRASS, _rod((sx, y, sz + 0.05), (sx, y, sz - 0.25), 0.05, 6))
        s.mesh("Brass", BRASS, _ball((sx, y, sz - 0.27), 0.09))
    s.mesh("SightGlass", (200, 225, 235), _rod((sx, 3.8, sz - 0.27), (sx, 5.2, sz - 0.27), 0.055, 8))
    s.style("SightGlass", transparency=0.55, material="Glass")
    s.mesh("Water", (70, 130, 190), _rod((sx, 3.82, sz - 0.27), (sx, 4.55, sz - 0.27), 0.04, 8))
    # the handwheel valve on the +X side
    s.mesh("Iron", IRON, _rod((2.25, 4.4, 0), (2.75, 4.4, 0), 0.14, 10))
    s.lathe("Iron", IRON, fillet([(0, -0.3), (0.2, -0.3), (0.26, 0), (0.2, 0.3), (0, 0.3)], [0, 0.04, 0.08, 0.04, 0], 2), at=(2.85, 4.4, 0), R=rot_z(90), segments=12)
    s.mesh("Iron", IRON, _rod((2.85, 4.4, 0), (3.2, 4.4, 0), 0.05, 6))
    _hoop(s, "Wheel", RED, (3.22, 4.4, 0), 0.5, 0.06, R=rot_z(90), segments=20, sides=6)
    for a in (0, 90):
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.mesh("Wheel", RED, _rod((3.22, 4.4 - 0.5 * c, -0.5 * sn), (3.22, 4.4 + 0.5 * c, 0.5 * sn), 0.04, 6))
    s.mesh("Wheel", RED, _ball((3.24, 4.4, 0), 0.1))
    # the dome's fittings: a safety valve with its lever and weight, a brass whistle
    s.lathe("Brass", BRASS, [(0, 0), (0.14, 0), (0.12, 0.35), (0.16, 0.42), (0, 0.45)], at=(0.95, 7.85, -0.6), segments=10)
    s.mesh("Iron", IRON, _rod((0.95, 8.28, -0.6), (1.85, 8.13, -0.6), 0.04, 6))
    s.mesh("Iron", IRON, _ball((1.9, 8.12, -0.6), 0.14))
    s.lathe("Brass", BRASS, fillet([(0, 0), (0.08, 0), (0.08, 0.25), (0.16, 0.32), (0.16, 0.72), (0.12, 0.78), (0, 0.78)], [0, 0, 0.03, 0.03, 0.03, 0.03, 0], 2), at=(-0.9, 7.68, 0.55), segments=12, reflectance=0.25)
    # the flue up to the beams
    s.lathe("Iron", IRON, [(0, 7.9), (0.7, 7.9), (0.7, 8.15), (0.55, 8.2), (0.55, PILLAR_H - 0.3), (0.75, PILLAR_H - 0.25), (0.75, PILLAR_H), (0, PILLAR_H)], segments=20)
    for y in (9.6, 11.2):
        s.lathe("IronDark", IRON_DARK, [(0.54, y - 0.08), (0.6, y - 0.08), (0.6, y + 0.08), (0.54, y + 0.08), (0.54, y - 0.08)], segments=20)
    s.mesh("IronDark", IRON_DARK, _rod((0.55, 9.0, 0), (0.85, 9.0, 0), 0.03, 6))
    s.mesh("IronDark", IRON_DARK, _pill((0.85, 9.0, -0.15), (0.85, 9.0, 0.15), 0.045, 6))
    # the maker's plate
    s.mesh("Brass", BRASS, extrude_mesh(_ellipse(0, 5.72, 0.78, 0.33, 28), -2.37, -2.1))
    s.anchor("Plate", (0, 5.72, -2.38), size=(1.24, 0.44))
    # a scuttle of coal and a shovel
    sc = np.array([-2.45, 0, -1.95])
    s.lathe("Scuttle", CHARCOAL, [(0, 0), (0.42, 0), (0.5, 0.55), (0.46, 0.58), (0.38, 0.06), (0, 0.06)], at=tuple(sc), segments=14)
    for _ in range(14):
        off = np.array([rng.uniform(-0.3, 0.3), 0.42 + rng.uniform(0, 0.16), rng.uniform(-0.3, 0.3)])
        s.mesh("Coal", COAL, lathe_mesh([(0, -0.09), (0.11, -0.02), (0.08, 0.07), (0, 0.09)], 5, rot_y(float(rng.uniform(0, 90))), sc + off, 80.0))
    for _ in range(6):
        off = np.array([rng.uniform(-0.5, 0.6), 0.06, rng.uniform(-0.7, 0.4)])
        s.mesh("Coal", COAL, lathe_mesh([(0, -0.06), (0.08, 0.0), (0.05, 0.05), (0, 0.06)], 5, None, sc + np.array([0.9, 0, -0.3]) + off, 80.0))
    a, b = np.array([-1.65, 0.05, -2.55]), np.array([-1.91, 3.0, -1.38])
    d = (b - a) / np.linalg.norm(b - a)
    s.mesh("Wood", WOOD_DARK, _rod(a + d * 0.6, b, 0.05, 8))
    s.mesh("Iron", IRON, _pill(b, b + d * 0.18, 0.06, 8))
    blade = [(-0.28, 0.0), (0.28, 0.0), (0.24, 0.62), (0, 0.7), (-0.24, 0.62)]
    s.mesh("Iron", IRON, _turned(extrude_mesh(blade, -0.015, 0.015), _towards(d), a))
    return s


# ------------------------------------------------------------------ paintings leaning on the wall


def _put(s: Sculpt, part: str, color, mesh: Mesh, R, t):
    s.mesh(part, color, _turned(mesh, R, t))


def leaning_paintings() -> Sculpt:
    """Four old paintings stacked against the wall (z = 0), leaning back, about 12 wide: a gilt
    landscape with a cheese moon over green hills, a dark-framed portrait of a mouse in a ruff,
    a still life with a hole torn in it, and one turned to face the wall, showing its stretcher
    and a label (anchor Label)."""
    s = Sculpt()
    gilt = [(o * 0.55, z * 0.55) for o, z in FRAME_PROFILE]
    plain = [(0.0, -0.1), (0.0, -0.2), (0.05, -0.25), (0.3, -0.25), (0.36, -0.19), (0.36, 0.0)]
    specs = [
        # x, width, height, tilt, stack depth
        (-3.4, 5.2, 3.7, 12.0, 0.0),
        (-0.9, 3.4, 4.3, 11.0, 0.42),
        (1.9, 4.0, 3.2, 13.0, 0.84),
        (4.3, 3.0, 2.6, 12.0, 1.6),
    ]
    for i, (x, w, h, tilt, stack) in enumerate(specs):
        R = rot_x(tilt)
        prof = gilt if i in (0, 2) else plain
        border = max(o for o, _ in prof)
        H = h + 2 * border
        t = np.array([x, 0.0, -0.03 - stack - H * math.sin(math.radians(tilt))])
        cy = H / 2  # the canvas's middle, up from the frame's foot
        if i == 3:
            # turned to the wall: we see the back of the canvas and its stretcher
            _put(s, "Linen", (200, 186, 150), _block((0, cy, -0.04), (w / 2 + 0.05, h / 2 + 0.05, 0.02)), R, t)
            for sx in (-1, 1):
                _put(s, "Stretcher", (176, 140, 96), _block((sx * (w / 2 - 0.12), cy, -0.12), (0.12, h / 2 - 0.02, 0.06)), R, t)
            for sy in (-1, 1):
                _put(s, "Stretcher", (176, 140, 96), _block((0, cy + sy * (h / 2 - 0.12), -0.12), (w / 2 - 0.02, 0.12, 0.06)), R, t)
            _put(s, "Stretcher", (160, 126, 86), _block((0, cy, -0.13), (w / 2 - 0.2, 0.08, 0.05)), R, t)
            _put(s, "Stretcher", (160, 126, 86), _block((0, cy, -0.135), (0.08, h / 2 - 0.2, 0.05)), R, t)
            _put(s, "Tag", CREAM, _block((-0.75, cy - 0.65, -0.065), (0.55, 0.32, 0.004)), R, t)
            p = R @ np.array([-0.75, cy - 0.65, -0.07]) + t
            n = R @ np.array([0, 0, -1.0])
            up = R @ np.array([0, 1.0, 0])
            s.anchor("Label", tuple(p), look=tuple(n), up=tuple(up), size=(1.0, 0.56))
            continue
        frame = frame_mesh(w / 2, h / 2, prof)
        _put(s, "Gilt" if prof is gilt else "FrameWood", GOLD if prof is gilt else (84, 56, 40), _turned(frame, np.eye(3), (0, cy, 0)), R, t)
        if prof is gilt:
            _put(s, "GiltDark", GOLD_DARK, _turned(frame_mesh(w / 2 - 0.07, h / 2 - 0.07, [(0.0, -0.12), (0.0, -0.15), (0.08, -0.15), (0.08, -0.12)]), np.eye(3), (0, cy, 0)), R, t)
        zc = prof[0][1]  # the canvas's face, flush with the frame's inner lip
        bg = [(176, 196, 204), (58, 48, 40), (96, 92, 60)][i]
        _put(s, f"Canvas{i}", bg, _block((0, cy, zc / 2), (w / 2 + 0.02, h / 2 + 0.02, -zc / 2)), R, t)

        def paint(part, color, outline, layer=0):
            z0 = zc - 0.004 - layer * 0.003
            _put(s, part, color, extrude_mesh([(px, py + cy) for px, py in outline], z0 - 0.003, z0), R, t)

        if i == 0:
            paint("Moon", (236, 206, 112), circle(-1.2, 0.75, 0.62, 24))
            for cx, cyy, r in ((-1.4, 0.95, 0.12), (-0.95, 0.6, 0.09), (-1.3, 0.45, 0.07)):
                paint("MoonHole", (204, 166, 80), circle(cx, cyy, r, 12), 1)
            xs = np.linspace(-w / 2, w / 2, 24)
            far = [(float(x_), float(-0.2 + 0.35 * math.sin(x_ * 1.3 + 0.5))) for x_ in xs]
            near = [(float(x_), float(-0.8 + 0.3 * math.sin(x_ * 0.9 + 2.0))) for x_ in xs]
            paint("HillFar", (110, 140, 86), [(-w / 2, -h / 2)] + far + [(w / 2, -h / 2)], 1)
            paint("HillNear", (78, 110, 64), [(-w / 2, -h / 2)] + near + [(w / 2, -h / 2)], 2)
            paint("HillNear", (78, 110, 64), [(1.3, -0.62), (1.45, -0.05), (1.6, -0.62)], 2)
        elif i == 1:
            paint("Robe", (34, 30, 34), [(-1.5, -h / 2), (1.5, -h / 2), (1.05, -0.75), (-1.05, -0.75)])
            ruff = []
            for k in range(36):
                a = k / 36 * 2 * math.pi
                r = 1.0 if k % 2 == 0 else 0.84
                ruff.append((r * 0.95 * math.cos(a), -0.6 + r * 0.32 * math.sin(a)))
            paint("Ruff", (236, 232, 220), ruff, 1)
            paint("Fur", (150, 150, 160), _ellipse(0, 0.35, 0.72, 0.8, 28), 2)
            for sx in (-1, 1):
                for k, dy in enumerate((0.06, 0.0, -0.06)):
                    x0, y0 = sx * 0.14, 0.12 + dy * 0.5
                    x1, y1 = sx * 0.62, 0.12 + dy * 2.2 + 0.03 * k
                    paint("Ink", BLACK, [(x0, y0 - 0.008), (x1, y1 - 0.006), (x1, y1 + 0.006), (x0, y0 + 0.008)], 3)
            for sx in (-1, 1):
                paint("Fur", (150, 150, 160), circle(sx * 0.68, 1.05, 0.42, 20), 1)
                paint("EarPink", (226, 150, 160), circle(sx * 0.68, 1.05, 0.26, 16), 2)
                paint("Ink", BLACK, circle(sx * 0.26, 0.45, 0.08, 10), 3)
            paint("EarPink", (226, 150, 160), circle(0, 0.12, 0.1, 10), 3)
            paint("Chain", GOLD, [(-0.5, -0.95), (0.5, -0.95), (0.1, -1.4), (-0.1, -1.4)], 2)
        else:
            paint("Table", (70, 52, 40), [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, -0.6), (-w / 2, -0.6)], 1)
            paint("Cheese", (240, 196, 80), [(-1.3, -0.6), (0.2, -0.6), (0.2, 0.35)], 2)
            for cx, cyy, r in ((-0.45, -0.35, 0.09), (-0.05, -0.1, 0.07), (-0.2, -0.45, 0.06)):
                paint("MoonHole", (204, 166, 80), circle(cx, cyy, r, 10), 3)
            for k in range(7):
                gx = 0.9 + (k % 3) * 0.2 + (0.1 if k >= 3 else 0)
                gy = -0.45 + (k // 3) * 0.18
                paint("Grape", (96, 60, 110), circle(gx, gy, 0.11, 10), 2)
            tear = [(0.55, 0.95), (0.75, 0.55), (1.05, 0.7), (0.95, 0.3), (1.35, 0.15), (0.9, 0.05), (0.7, -0.2), (0.55, 0.2), (0.25, 0.3), (0.5, 0.55)]
            paint("Tear", (24, 20, 18), tear, 4)
    return s


# ------------------------------------------------------------------ cobweb


def corner_web() -> Sculpt:
    """A cobweb strung across a corner: the corner's ceiling is y = 0, its back wall z = 0
    and its side wall x = 0 (the room is toward -X and -Z, so the side wall is on the model's
    +X side). Threads run from a hub out to the three edges, a sagging spiral round them, a few
    loose strands hang down, and a little spider waits on it."""
    s = Sculpt()
    rng = np.random.default_rng(4)
    L = 2.6
    P = [np.array([-L, 0.0, 0.0]), np.array([0.0, 0.0, -L]), np.array([0.0, -L, 0.0])]
    hub = (P[0] + P[1] + P[2]) / 3 * 0.85
    ends = []
    for e in range(3):
        a, b = P[e], P[(e + 1) % 3]
        for f in (0.12, 0.38, 0.62, 0.88):
            ends.append(a + (b - a) * (f + rng.uniform(-0.05, 0.05)))
    for p in ends:
        s.mesh("Web", WEB, _rod(tuple(hub), tuple(p), 0.012, 3))
    for k in range(1, 7):
        f = k / 7
        ring = [hub + (p - hub) * (f + rng.uniform(-0.03, 0.03)) for p in ends]
        for j in range(len(ring)):
            a, b = ring[j], ring[(j + 1) % len(ring)]
            mid = (a + b) / 2 + np.array([0, -0.05 * f - 0.02, 0])
            s.rope("Web", WEB, [tuple(a), tuple(mid), tuple(b)], 0.01, sides=3, samples=2, caps=False)
    for _ in range(3):
        a = hub + (ends[int(rng.integers(0, len(ends)))] - hub) * rng.uniform(0.3, 0.9)
        drop = rng.uniform(0.4, 0.9)
        s.rope("Web", WEB, [tuple(a), tuple(a + np.array([0.03, -drop * 0.5, 0.02])), tuple(a + np.array([0.0, -drop, 0.05]))], 0.01, sides=3, samples=3, caps=False)
    s.style("Web", transparency=0.35)
    sp = hub + (ends[5] - hub) * 0.45 + np.array([0, -0.02, 0])
    s.mesh("Spider", BLACK, _ball(sp, 0.07))
    s.mesh("Spider", BLACK, _ball(sp + np.array([0.08, 0.04, 0.06]), 0.045))
    for k in range(8):
        a = math.radians(-60 + (k % 4) * 40) + (math.pi if k >= 4 else 0)
        knee = sp + np.array([0.13 * math.cos(a), 0.08, 0.13 * math.sin(a)])
        foot = sp + np.array([0.22 * math.cos(a), -0.04, 0.22 * math.sin(a)])
        s.mesh("Spider", BLACK, _rod(tuple(sp), tuple(knee), 0.012, 3))
        s.mesh("Spider", BLACK, _rod(tuple(knee), tuple(foot), 0.01, 3))
    return s


# ------------------------------------------------------------------ pipes along the wall


def pipe_run() -> Sculpt:
    """16 studs of the two service pipes along a wall (z = 0), hung under the beams (y = 0):
    a copper pipe 1.15 down and 1.4 out, a steel one 2.15 down and 2 out, the steel one flanged
    and bolted at x = -8 and the copper one soldered into a coupling there, both clamped onto a
    wall bracket at x = 0. Lay runs end to end along x."""
    s = Sculpt()
    cu = ((-8.0, -1.15, -1.4), (8.0, -1.15, -1.4))
    st = ((-8.0, -2.15, -2.0), (8.0, -2.15, -2.0))
    s.mesh("Copper", COPPER, _rod(cu[0], cu[1], 0.35, 14))
    s.style("Copper", reflectance=0.12)
    s.mesh("Steel", STEEL, _rod(st[0], st[1], 0.45, 14))
    s.lathe("CopperDark", COPPER_DARK, [(0.34, -0.22), (0.4, -0.22), (0.42, -0.18), (0.42, 0.18), (0.4, 0.22), (0.34, 0.22), (0.34, -0.22)], at=(-7.8, -1.15, -1.4), R=rot_z(90), segments=14)
    for side in (-1, 1):
        x = -8.0 + side * 0.07
        s.lathe("SteelDark", (110, 116, 124), [(0.44, -0.06), (0.72, -0.06), (0.72, 0.06), (0.44, 0.06), (0.44, -0.06)], at=(x, -2.15, -2.0), R=rot_z(90), segments=16)
    for k in range(6):
        a = math.radians(k * 60 + 30)
        y, z = -2.15 + 0.6 * math.cos(a), -2.0 + 0.6 * math.sin(a)
        s.mesh("SteelDark", (110, 116, 124), _rod((-8.22, y, z), (-7.78, y, z), 0.05, 6))
        for x0, x1 in ((-8.13, -8.2), (-7.87, -7.8)):
            s.mesh("SteelDark", (110, 116, 124), _rod((x0, y, z), (x1, y, z), 0.075, 6))
    # the wall bracket: a plate, two arms and a clamp round each pipe
    s.box("Bracket", CHARCOAL, (0, -1.8, -0.04), (0.28, 1.15, 0.04), 0.02, tol=0.02)
    for y in (-0.85, -2.85):
        s.mesh("Bolts", IRON_DARK, _rod((0, y, -0.08), (0, y, -0.14), 0.06, 6))
    for (y, z, r) in ((-1.15, -1.4, 0.35), (-2.15, -2.0, 0.45)):
        arm_y = y - r - 0.06
        s.box("Bracket", CHARCOAL, (0, arm_y, (z - r - 0.15) / 2), (0.14, 0.06, (-(z - r - 0.15)) / 2), 0.015, tol=0.02)
        clamp = [(0, arm_y + 0.02, z - r - 0.04)] + [(0, y + (r + 0.04) * math.sin(math.radians(a)), z - (r + 0.04) * math.cos(math.radians(a))) for a in range(0, 181, 20)] + [(0, arm_y + 0.02, z + r + 0.04)]
        s.rope("Bracket", CHARCOAL, clamp, 0.035, sides=6, samples=1)
    return s


def pipe_valve() -> Sculpt:
    """A gate valve on the steel pipe (its axis along X through the origin): a cast body round
    the pipe, a bonnet and stem out toward -Z and a red handwheel facing the room."""
    s = Sculpt()
    s.lathe("Body", IRON, fillet([(0, -0.55), (0.5, -0.55), (0.62, -0.3), (0.66, 0), (0.62, 0.3), (0.5, 0.55), (0, 0.55)], [0, 0.04, 0.1, 0.1, 0.1, 0.04, 0], 3), R=rot_z(90), segments=18)
    for x in (-0.6, 0.6):
        s.lathe("Body", IRON, [(0.44, -0.07), (0.66, -0.07), (0.66, 0.07), (0.44, 0.07), (0.44, -0.07)], at=(x, 0, 0), R=rot_z(90), segments=16)
    s.lathe("Body", IRON, fillet([(0, 0), (0.36, 0), (0.36, 0.5), (0.24, 0.62), (0.24, 0.8), (0, 0.8)], [0, 0, 0.04, 0.04, 0.02, 0], 2), at=(0, 0, -0.5), R=FRONT, segments=14)
    s.mesh("Stem", STEEL, _rod((0, 0, -1.25), (0, 0, -1.75), 0.05, 6))
    _hoop(s, "Wheel", RED, (0, 0, -1.7), 0.55, 0.065, R=rot_x(90), segments=22, sides=6)
    for a in (0, 60, 120):
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.mesh("Wheel", RED, _rod((-0.55 * c, -0.55 * sn, -1.7), (0.55 * c, 0.55 * sn, -1.7), 0.04, 6))
    s.lathe("Wheel", RED, [(0, 0), (0.12, 0), (0.12, 0.12), (0, 0.14)], at=(0, 0, -1.62), R=FRONT, segments=10)
    return s


# ------------------------------------------------------------------ drain and puddle


def drain() -> Sculpt:
    """A round cast-iron floor drain, 1.6 across, its grate slotted in rings; it sits on the
    floor at y = 0 (0.04 proud)."""
    s = Sculpt()
    s.lathe("Recess", (24, 24, 28), [(0, 0.004), (0.66, 0.004), (0.66, 0.01), (0, 0.01)], segments=24)
    slots = []
    for ring_r, n in ((0.24, 6), (0.44, 10), (0.6, 14)):
        for k in range(n):
            a0 = k * 360 / n + 4
            a1 = (k + 1) * 360 / n - 4
            outer = arc_points(0, 0, ring_r + 0.045, a0, a1, 4)
            inner = arc_points(0, 0, ring_r - 0.045, a1, a0, 4)
            slots.append(outer + inner)
    s.mesh("Grate", IRON, extrude_mesh(circle(0, 0, 0.72, 32), 0.0, 0.04, holes=slots, R=rot_x(-90)))
    s.lathe("Grate", IRON, [(0.7, 0.0), (0.8, 0.0), (0.8, 0.02), (0.72, 0.045), (0.7, 0.045), (0.7, 0.0)], segments=32)
    return s


def water_puddle() -> Sculpt:
    """A shallow puddle of water about 3.4 by 2.6, 0.02 deep on the floor."""
    s = Sculpt()
    rng = np.random.default_rng(14)
    pts = []
    for k in range(40):
        a = k / 40 * 2 * math.pi
        r = 1.0 + 0.12 * math.sin(3 * a + 1.0) + 0.08 * math.sin(5 * a + 2.0) + rng.uniform(-0.02, 0.02)
        pts.append((1.7 * r * math.cos(a), 1.3 * r * math.sin(a)))
    # sharp-edged and flat-shaded: rounded edges would shade the whole puddle like a dome
    s.mesh("Water", WATER, extrude_mesh(pts, 0.0, 0.02, R=rot_x(-90)))
    s.style("Water", transparency=0.3, reflectance=0.35)
    for cx, cz, r in ((2.05, 0.4, 0.22), (-2.0, -0.6, 0.16), (1.6, -1.25, 0.12)):
        s.mesh("Water", WATER, extrude_mesh(circle(cx, -cz, r, 12), 0.0, 0.02, R=rot_x(-90)))
    return s


# ------------------------------------------------------------------ the mouse's front door


def mouse_door() -> Sculpt:
    """A mouse's front door in the foot of a wall: an arched hole (part Hole, black) in a rim
    of tiny bricks, a little red door standing open on its hinges with a brass knob and a round
    window, a doormat, a lantern glowing by the door (part Lantern) and a little board above for
    a sign (anchor Sign). The door's face is at z = 0 and the wall at z = 0.26 behind it, so it
    stands proud of a skirting board; the bricks, the hole and the sign reach back to the wall."""
    s = Sculpt()
    hw, top = 0.55, 0.62
    back = 0.26
    hole = [(-hw, 0.0), (hw, 0.0)] + arc_points(0, top, hw, 0, 180, 14)
    s.mesh("Hole", (14, 12, 12), extrude_mesh(hole, -0.012, back))
    # the brick rim round the arch
    n = 11
    for k in range(n):
        a0 = k * 180 / n
        a1 = (k + 1) * 180 / n
        brick = arc_points(0, top, hw + 0.16, a0 + 1.5, a1 - 1.5, 3) + arc_points(0, top, hw + 0.01, a1 - 1.5, a0 + 1.5, 3)
        t = k % 3
        s.mesh(f"Brick{t}", BRICK_TONES[t], extrude_mesh(brick, -0.07, back))
    for sx in (-1, 1):
        for j in range(3):
            y0 = j * 0.2
            s.mesh(f"Brick{(j + 1) % 3}", BRICK_TONES[(j + 1) % 3], _block((sx * (hw + 0.085), y0 + 0.095, (back - 0.07) / 2), (0.075, 0.09, (back + 0.07) / 2)))
    # the door, hinged on the -X jamb and swung open 70 degrees into the room
    door = [(-hw + 0.03, 0.0), (hw - 0.03, 0.0)] + arc_points(0, top, hw - 0.03, 0, 180, 12)
    pivot = np.array([-hw + 0.03, 0.0, -0.02])
    Rd = rot_y(70)
    win = circle(0.1, 0.72, 0.12, 14)
    leaf = extrude_mesh([(x - pivot[0], y) for x, y in door], -0.05, 0.0, holes=[[(x - pivot[0], y) for x, y in win]])
    s.mesh("Door", MOUSE_DOOR, _turned(leaf, Rd, pivot))
    s.mesh("DoorGlass", (180, 210, 230), _turned(extrude_mesh([(x - pivot[0], y) for x, y in win], -0.035, -0.015), Rd, pivot))
    s.style("DoorGlass", transparency=0.4, material="Glass")
    knob = Rd @ np.array([0.95, 0.42, -0.08]) + pivot
    s.mesh("Brass", BRASS, _ball(knob, 0.045))
    for y in (0.15, 0.85):
        s.mesh("Brass", BRASS, _rod(tuple(pivot + np.array([0, y, 0])), tuple(pivot + np.array([0, y + 0.14, 0])), 0.025, 5))
    # the doormat
    s.box("Mat", (60, 128, 120), (0.0, 0.012, -0.38), (0.42, 0.012, 0.24), 0.01, tol=0.02)
    for x in (-0.3, -0.1, 0.1, 0.3):
        s.box("MatStripe", (236, 196, 80), (x, 0.026, -0.38), (0.035, 0.003, 0.2), 0.0)
    # the lantern on a little bracket by the door (on the +X side)
    lx = hw + 0.42
    s.mesh("Iron", IRON_DARK, _rod((lx, 1.0, back), (lx, 1.0, -0.2), 0.015, 4))
    s.box("Iron", IRON_DARK, (lx, 1.0, back - 0.01), (0.05, 0.08, 0.01), 0.0)
    s.mesh("Iron", IRON_DARK, _rod((lx, 1.0, -0.2), (lx, 0.94, -0.2), 0.012, 4))
    s.lathe("Iron", IRON_DARK, [(0, 0.86), (0.08, 0.86), (0.05, 0.94), (0, 0.95)], at=(lx, 0, -0.2), segments=6)
    s.lathe("Lantern", (255, 200, 110), [(0, 0.7), (0.06, 0.7), (0.07, 0.78), (0.06, 0.86), (0, 0.86)], at=(lx, 0, -0.2), segments=6)
    s.style("Lantern", material="Neon")
    s.lathe("Iron", IRON_DARK, [(0, 0.66), (0.07, 0.66), (0.07, 0.7), (0, 0.7)], at=(lx, 0, -0.2), segments=6)
    # the sign board above
    s.box("SignBoard", (214, 168, 112), (0.0, 1.55, back - 0.025), (0.5, 0.17, 0.025), 0.01, tol=0.02)
    for x in (-0.42, 0.42):
        s.mesh("Iron", IRON_DARK, _rod((x, 1.55, back - 0.05), (x, 1.55, back - 0.07), 0.015, 4))
    s.anchor("Sign", (0.0, 1.55, back - 0.052), size=(0.86, 0.26))
    return s


MODELS = {
    "BrickPillar": brick_pillar,
    "CellarBulb": cellar_bulb,
    "Barrel": barrel(False),
    "BarrelLabelled": barrel(True),
    "CoveredBust": covered_bust,
    "CoveredMouse": covered_mouse,
    "Boiler": boiler,
    "LeaningPaintings": leaning_paintings,
    "CornerWeb": corner_web,
    "PipeRun": pipe_run,
    "PipeValve": pipe_valve,
    "Drain": drain,
    "WaterPuddle": water_puddle,
    "MouseDoor": mouse_door,
}
