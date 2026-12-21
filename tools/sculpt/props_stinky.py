"""The Stinky Room, sculpted: aging racks full of cheeses at every stage of going off, the
cage lamps, the Ancient Brie under its cloche, the Hall of Fame plinth and its three famous
cheeses, the gas-mask board, the Smell-o-Meter, the dead extractor fan, the old stone climbing
wall with its ivy, goo puddles and mould patches.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise. Things fixed to a
wall have their back on the wall at z = 0 and stick out toward -Z. (Seen from the front, a
model's +X side is on the viewer's left.)
"""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, circle, extrude_mesh, frame_mesh, rounded_prism
from mesher import Mesh, box_mesh, lathe_mesh
from model import Sculpt
from palette import (
    BLACK,
    BRASS,
    CHARCOAL,
    CREAM,
    GLASS,
    LEAF,
    LEAF_DARK,
    NAVY,
    RED,
    STEEL,
    STRIPE,
    WHITE,
    WOOD_DARK,
    WOOD_LIGHT,
)
from props_staff import FRONT, _ball, _pill, _rod, _towards, _turned
from sdf import blend, ellipsoid, fillet, rot_x, rot_y, rot_z

RACK_WOOD = (120, 86, 56)
RACK_WOOD_DARK = (104, 74, 48)
SLAT = (150, 110, 70)
SLAT_DARK = (134, 98, 62)
BACK = (100, 72, 48)
BACK_DARK = (88, 63, 42)
KNOT = (72, 50, 34)
PASTE = (240, 222, 170)
MOULD = ((116, 156, 92), (74, 112, 140), (236, 236, 226))
OOZE = (236, 206, 120)
SLATE = (78, 88, 70)
SLATE_DARK = (58, 64, 52)
RUBBER = (70, 84, 64)
GOO = (150, 194, 70)
STONE = ((128, 124, 106), (112, 108, 92), (140, 132, 112))
HOLD = (156, 146, 120)
MORTAR = (86, 84, 72)
PLASTER = (150, 160, 124)
DIAL = (244, 236, 214)

# the wheels on the racks: colour, kind and how glossy
WHEEL_KINDS = {
    "Brie": ((245, 236, 210), "bloomy", 0.0),
    "Gold": ((236, 200, 120), "natural", 0.0),
    "Washed": ((220, 150, 64), "natural", 0.08),
    "Ash": ((190, 188, 170), "bloomy", 0.0),
    "Tomme": ((176, 160, 120), "natural", 0.0),
    "Wax": ((190, 44, 44), "waxed", 0.12),
    "Cloth": ((226, 214, 178), "tall", 0.0),
}


def _wheel_profile(kind: str, r: float, h: float):
    if kind == "bloomy":
        pts, radii = [(0, 0), (r * 0.97, 0), (r, h * 0.5), (r * 0.96, h), (0, h * 1.03)], [0, h * 0.3, h * 0.4, h * 0.3, 0]
    elif kind == "waxed":
        pts, radii = [(0, 0), (r * 0.86, 0), (r, h * 0.5), (r * 0.86, h), (0, h)], [0, h * 0.35, h * 0.6, h * 0.35, 0]
    else:  # natural rind, tall or squat
        pts, radii = [(0, 0), (r * 0.95, 0), (r, h * 0.5), (r * 0.95, h), (0, h)], [0, h * 0.12, h * 0.6, h * 0.12, 0]
    return fillet(pts, radii, 2)


def _wheel(s: Sculpt, name: str, at, d: float, h: float, segments: int = 20, cut=None):
    """A cheese wheel of one of WHEEL_KINDS standing at `at`. With cut = (from, to) degrees
    (lathe angles: 270 faces -Z) a wedge is taken out and the paste shows inside."""
    color, kind, gloss = WHEEL_KINDS[name]
    prof = _wheel_profile(kind, d / 2, h)
    at = np.asarray(at, dtype=np.float64)
    if cut is None:
        s.lathe(f"Wheel{name}", color, prof, at=at, segments=segments, reflectance=gloss)
        return
    outer = Solid.of(lathe_mesh(prof, segments, None, at))
    inner_prof = _wheel_profile(kind, d / 2 - 0.05, h - 0.1)
    inner = Solid.of(lathe_mesh(inner_prof, segments, None, at + np.array([0, 0.05, 0])))
    a0, a1 = math.radians(cut[0]), math.radians(cut[1])
    R = d
    wedge_xz = [(0, 0)] + [(R * math.cos(a), R * math.sin(a)) for a in np.linspace(a0, a1, 5)]
    wedge = Solid.of(extrude_mesh([(x + at[0], z + at[2]) for x, z in wedge_xz], -(at[1] + h + 0.2), -(at[1] - 0.2), R=rot_x(90)))
    s.mesh(f"Wheel{name}", color, ((outer - inner) - wedge).mesh(), reflectance=gloss)
    s.mesh("Paste", PASTE, (inner - wedge).mesh())


def _mould(s: Sculpt, rng, c, spread: float, n: int):
    """A fuzzy patch of mould: a few overlapping low-poly balls on a surface around c."""
    c = np.asarray(c, dtype=np.float64)
    k = int(rng.integers(0, len(MOULD)))
    for _ in range(n):
        off = np.array([rng.uniform(-spread, spread), 0, rng.uniform(-spread, spread)])
        s.mesh(f"Mould{k}", MOULD[k], _ball(c + off, rng.uniform(0.06, 0.13)))


def _hoop(s: Sculpt, part: str, color, c, major: float, minor: float, R=None, segments: int = 16, sides: int = 6):
    """A low-poly torus lying in its local XZ plane (turned by R)."""
    prof = [(major + minor * math.cos(t), minor * math.sin(t)) for t in np.linspace(-math.pi, math.pi, sides + 1)]
    s.mesh(part, color, lathe_mesh(prof, segments, R, np.asarray(c, dtype=np.float64), 80.0))


# ------------------------------------------------------------------ the aging racks


def aging_rack(seed: int) -> Sculpt:
    """An aging rack, 10 long, 2.6 deep and 10 tall, its back boards on the +Z side (put that
    against a wall): rough-hewn posts, four slatted shelves (tops at 0.725, 3.225, 5.725 and
    8.225) of cheeses at every stage of going off, some cut, some furred with mould, a cheese
    iron left in one, knots in the back boards and a chalk tag hanging off the top (anchor
    Tag)."""
    s = Sculpt()
    rng = np.random.default_rng(seed)
    L, D, H = 10.0, 2.6, 10.0
    for x in (-4.75, 0.0, 4.75):
        for z in (-1.1, 1.1):
            part, col = ("Posts", RACK_WOOD) if rng.random() < 0.6 else ("PostsDark", RACK_WOOD_DARK)
            s.box(part, col, (x, H / 2, z), (0.2, H / 2, 0.2), 0.03, rot_z(rng.uniform(-0.6, 0.6)) @ rot_x(rng.uniform(-0.6, 0.6)), tol=0.02)
    tops = (0.725, 3.225, 5.725, 8.225)
    for top in tops:
        for z in (-1.04, -0.52, 0.0, 0.52, 1.04):
            part, col = ("Slats", SLAT) if rng.random() < 0.55 else ("SlatsDark", SLAT_DARK)
            s.box(part, col, (rng.uniform(-0.03, 0.03), top - 0.06, z + rng.uniform(-0.02, 0.02)), (L / 2, 0.06, 0.205), 0.0)
        for x in (-4.75, 0.0, 4.75):
            s.box("Posts", RACK_WOOD, (x, top - 0.19, 0), (0.22, 0.07, 1.3), 0.0)
    s.box("Posts", RACK_WOOD, (0, H - 0.1, 0), (L / 2 + 0.05, 0.1, D / 2 + 0.05), 0.03, tol=0.02)
    # back boards, with knots
    x = -L / 2 + 0.05
    while x < L / 2 - 0.1:
        w = min(rng.uniform(0.75, 0.95), L / 2 - 0.05 - x)
        part, col = ("Back", BACK) if rng.random() < 0.6 else ("BackDark", BACK_DARK)
        s.box(part, col, (x + w / 2, H / 2 - 0.1, 1.37), (w / 2 - 0.02, H / 2 - 0.35, 0.06), 0.0)
        if rng.random() < 0.45:
            ky = rng.uniform(1, 9)
            kx = x + w / 2 + rng.uniform(-0.2, 0.2)
            knot = [(kx + 0.09 * math.cos(a), ky + 0.05 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
            s.mesh("Knots", KNOT, extrude_mesh(knot, -1.312, -1.306, R=rot_y(180)))
        x += w + 0.03
    # the cheeses
    names = list(WHEEL_KINDS)
    weights = np.array([3, 3, 2, 1.5, 1.5, 1.2, 1.2])
    weights /= weights.sum()
    iron_done = False
    for k, top in enumerate(tops):
        x = -3.9
        while x < 4.0:
            d = rng.uniform(1.5, 2.0)
            if rng.random() < 0.9:
                name = str(rng.choice(names, p=weights))
                kind = WHEEL_KINDS[name][1]
                h = rng.uniform(0.85, 1.0) if kind == "tall" else rng.uniform(0.5, 0.8)
                if k == 3:
                    h = min(h, 0.8)
                z = rng.uniform(-0.25, 0.25)
                cut = None
                if name in ("Wax", "Gold", "Tomme") and rng.random() < 0.35:
                    a = rng.uniform(220, 300)
                    cut = (a, a + 50)
                _wheel(s, name, (x, top, z), d, h, cut=cut)
                if kind == "tall":
                    for fy in (0.3, 0.7):
                        y0 = top + fy * h
                        s.lathe("Seams", (200, 186, 150), [(d / 2 - 0.01, y0 - 0.02), (d / 2 + 0.012, y0 - 0.02), (d / 2 + 0.012, y0 + 0.02), (d / 2 - 0.01, y0 + 0.02)], at=(x, 0, z), segments=18)
                if rng.random() < 0.55:
                    _mould(s, rng, (x, top + h, z), d * 0.25, int(rng.integers(2, 4)))
                if k < 3 and kind != "tall" and h < 0.65 and rng.random() < 0.3:
                    name2 = str(rng.choice(names[:5]))
                    _wheel(s, name2, (x + rng.uniform(-0.1, 0.1), top + h, z + rng.uniform(-0.1, 0.1)), d * rng.uniform(0.85, 0.95), rng.uniform(0.45, 0.6))
                elif not iron_done and k in (1, 2) and kind != "waxed":
                    # a cheese iron, left standing in the wheel
                    iron_done = True
                    tip = np.array([x + 0.2, top + h * 0.4, z - 0.1])
                    head = tip + np.array([0.05, 0.75, -0.25])
                    s.mesh("Iron", STEEL, _pill(tip, head, 0.035, 6))
                    s.mesh("Iron", STEEL, _pill(head + np.array([-0.18, 0, 0]), head + np.array([0.18, 0, 0]), 0.05, 6))
            x += d + rng.uniform(0.2, 0.5)
    # cobwebs in a top corner
    cx = -4.55 if rng.random() < 0.5 else 4.55
    sx = 1 if cx < 0 else -1
    corner = np.array([cx, 9.78, -1.25])
    for a in np.linspace(0, 90, 5):
        d = np.array([sx * math.cos(math.radians(a)), -math.sin(math.radians(a)), 0])
        s.mesh("Web", WHITE, _rod(corner, corner + d * 0.9, 0.006, 4))
    for rad in (0.35, 0.6, 0.85):
        pts = [corner + rad * np.array([sx * math.cos(math.radians(a)), -math.sin(math.radians(a)), 0]) for a in np.linspace(0, 90, 6)]
        for p0, p1 in zip(pts[:-1], pts[1:]):
            s.mesh("Web", WHITE, _rod(p0 + np.array([0, -0.03, 0]), p1 + np.array([0, -0.03, 0]), 0.005, 4))
    s.style("Web", transparency=0.5)
    # the tag, on a nail at the front of the top
    tx = rng.uniform(-2.5, 2.5)
    tilt = rot_z(rng.uniform(-5, 5))
    s.mesh("Nail", CHARCOAL, _rod((tx, 9.86, -1.32), (tx, 9.86, -1.48), 0.03, 6))
    tag_c = np.array([tx, 9.52, -1.39]) + tilt @ np.array([0, 0.0, 0])
    s.mesh("Tag", (60, 64, 58), box_mesh(tag_c, np.array([0.95, 0.32, 0.02]), 0.03, tilt))
    s.mesh("Tag", (60, 64, 58), _rod((tx - 0.5, 9.84, -1.43), (tx + 0.5, 9.84, -1.43), 0.008, 4))
    s.anchor("Tag", tag_c + tilt @ np.array([0, 0, -0.022]), look=tilt @ np.array([0, 0, -1.0]), up=tilt @ np.array([0, 1.0, 0]), size=(1.8, 0.58))
    return s


# ------------------------------------------------------------------ lamps


def cage_lamp() -> Sculpt:
    """An enamel cage lamp hanging below the ceiling (y = 0) on a chain: a ceiling rose, the
    chain, a dark green enamel shade (white inside), the bulb (anchor Bulb, at y = -5.15) and
    its wire guard."""
    s = Sculpt()
    s.lathe("Iron", CHARCOAL, [(0, -0.14), (0.3, -0.14), (0.36, -0.08), (0.36, 0.0), (0, 0.0)], segments=16)
    ring = [(0.06 + 0.018 * math.cos(t), 0.018 * math.sin(t)) for t in np.linspace(-math.pi, math.pi, 6)]
    y = -0.2
    k = 0
    while y > -4.3:
        R = rot_x(90) if k % 2 == 0 else rot_y(90) @ rot_x(90)
        link = lathe_mesh(ring, 6, R, np.array([0, y, 0]), 80.0)
        V = link.verts.astype(np.float64)
        V[:, 1] = y + (V[:, 1] - y) * 1.6  # stretch into an oval link
        s.mesh("Iron", CHARCOAL, Mesh(V.astype(link.verts.dtype), link.faces, link.normals))
        y -= 0.19
        k += 1
    s.mesh("Iron", CHARCOAL, _rod((0, -4.25, 0), (0, -4.5, 0), 0.06, 10))
    # the shade: green outside, white inside, a rolled rim
    top_out, top_mid, top_in, rim = -4.45, -4.5, -4.53, -4.98
    s.lathe("Shade", (52, 84, 56), [(0, top_mid), (0.3, top_mid - 0.04), (0.62, rim + 0.18), (0.8, rim + 0.01), (0.84, rim), (0.86, rim + 0.03), (0.66, rim + 0.22), (0.32, top_out - 0.03), (0, top_out)], segments=28)
    s.lathe("ShadeInside", (236, 236, 222), [(0, top_in), (0.3, top_in - 0.04), (0.6, rim + 0.17), (0.8, rim), (0.82, rim + 0.0), (0.8, rim + 0.012), (0.62, rim + 0.18), (0.3, top_mid - 0.04), (0, top_mid)], segments=28)
    s.lathe("Iron", CHARCOAL, [(0, -4.86), (0.14, -4.86), (0.14, -4.55), (0, -4.55)], segments=12)
    bulb = [(0, -5.42), (0.12, -5.4), (0.2, -5.3), (0.22, -5.17), (0.16, -5.02), (0.1, -4.94), (0.09, -4.86), (0, -4.86)]
    s.lathe("Bulb", (214, 236, 150), fillet(bulb, [0, 0.05, 0.06, 0.06, 0.05, 0.02, 0, 0], 3), segments=16)
    s.style("Bulb", material="Neon")
    # the guard: four bent wires and a ring at the bottom
    for k in range(4):
        a = math.radians(45 + 90 * k)
        d = np.array([math.cos(a), 0, math.sin(a)])
        pts = [d * 0.7 + np.array([0, rim + 0.02, 0]), d * 0.42 + np.array([0, -5.25, 0]), d * 0.22 + np.array([0, -5.52, 0])]
        s.rope("Guard", CHARCOAL, [tuple(p) for p in pts], 0.018, sides=5, samples=4)
    _hoop(s, "Guard", CHARCOAL, (0, -5.52, 0), 0.22, 0.02, segments=14, sides=5)
    _hoop(s, "Guard", CHARCOAL, (0, -5.2, 0), 0.4, 0.016, segments=18, sides=5)
    s.anchor("Bulb", (0, -5.15, 0), look=(0, -1, 0), up=(0, 0, -1))
    return s


# ------------------------------------------------------------------ the Ancient Brie


def ancient_brie() -> Sculpt:
    """The Ancient Brie, standing on y = 0 (the pedestal's top): a round oak board, the brie
    (2.8 across) gone runny where a wedge was cut out (toward -Z), its rind furred with
    grey-green mould, a cheese knife, a toothpick flag (anchor Flag) and the glass cloche over
    it all (4.1 across, its knob's top at 3.0)."""
    s = Sculpt()
    s.lathe("Board", WOOD_LIGHT, fillet([(0, 0), (2.2, 0), (2.22, 0.11), (2.2, 0.22), (0, 0.22)], [0, 0.03, 0.05, 0.03, 0], 3), segments=48)
    s.ring("BoardGroove", (176, 132, 84), (0, 0.222, 0), 1.98, 0.02, tol=0.006)
    top = 0.22
    # the brie: rind shell and paste, a wedge gone (toward -Z)
    _brie(s, top)
    # the knife, lying on the board
    blade = [(0, 0), (1.0, -0.02), (1.12, 0.06), (1.16, 0.16), (1.1, 0.2), (1.02, 0.12), (0.96, 0.2), (0.9, 0.14), (0.0, 0.16)]
    R = rot_y(-28) @ rot_x(90)
    s.mesh("Knife", (200, 204, 210), _turned(extrude_mesh(blade, -0.012, 0.012), R, np.array([0.55, top + 0.015, -1.45])), reflectance=0.2)
    hold = R @ np.array([0, 0.08, 0]) + np.array([0.55, top + 0.04, -1.45])
    tail = hold + R @ np.array([-0.62, 0, 0])
    s.mesh("KnifeHandle", WOOD_DARK, _pill(hold, tail, 0.045, 8))
    # the flag on its toothpick
    stick_foot = np.array([-0.55, top + 0.8, 0.35])
    stick_top = stick_foot + np.array([0.04, 0.9, 0])
    s.mesh("Toothpick", WOOD_LIGHT, _rod(stick_foot, stick_top, 0.018, 6))
    s.box("Flag", CREAM, stick_top + np.array([-0.26, -0.16, 0]), (0.25, 0.15, 0.006), 0.0)
    s.anchor("Flag", stick_top + np.array([-0.26, -0.16, -0.008]), size=(0.46, 0.26))
    # the cloche
    inner = [(0, 2.6), (0.9, 2.48), (1.58, 2.15), (1.94, 1.6), (2.0, 1.0), (2.0, top)]
    outer = [(2.06, top), (2.06, 1.0), (2.0, 1.62), (1.63, 2.2), (0.92, 2.55), (0, 2.68)]
    s.lathe("Cloche", (206, 232, 214), fillet(inner + outer, [0, 0.1, 0.12, 0.12, 0.1, 0, 0, 0.1, 0.12, 0.12, 0.1, 0], 4), segments=48)
    s.style("Cloche", transparency=0.62, reflectance=0.25)
    s.lathe("Knob", BRASS, fillet([(0, 2.62), (0.16, 2.62), (0.09, 2.7), (0.08, 2.76), (0.16, 2.84), (0.15, 2.96), (0, 3.0)], [0, 0.02, 0.02, 0.02, 0.05, 0.04, 0], 3), segments=16, reflectance=0.1)
    return s


def _brie(s: Sculpt, top: float):
    d, h = 2.8, 0.8
    prof = _wheel_profile("bloomy", d / 2, h)
    at = np.array([0, top, 0])
    outer = Solid.of(lathe_mesh(prof, 48, None, at))
    inner = Solid.of(lathe_mesh(_wheel_profile("bloomy", d / 2 - 0.05, h - 0.1), 48, None, at + np.array([0, 0.05, 0])))
    wedge_xz = [(0, 0)] + [(3 * math.cos(math.radians(a)), 3 * math.sin(math.radians(a))) for a in np.linspace(245, 295, 5)]
    wedge = Solid.of(extrude_mesh(wedge_xz, -(top + h + 0.3), -(top - 0.01), R=rot_x(90)))
    s.mesh("Rind", (236, 230, 206), ((outer - inner) - wedge).mesh())
    s.mesh("BriePaste", (240, 216, 150), (inner - wedge).mesh())
    # ooze: a glossy tongue of runny brie slumping out of the cut onto the board, and drips
    # (a tongue sloping out of the cut and spreading into a puddle on the board)
    tongue = [
        ellipsoid((0, top + 0.3, -0.75), (0.26, 0.12, 0.5), R=rot_x(-22)),
        ellipsoid((0, top + 0.14, -1.25), (0.42, 0.1, 0.42), R=rot_x(-12)),
        ellipsoid((-0.08, top + 0.02, -1.7), (0.72, 0.05, 0.42)),
        ellipsoid((0.45, top + 0.02, -1.5), (0.25, 0.04, 0.2)),
    ]
    s.add("Ooze", OOZE, blend(tongue, 0.22), h=0.02, tris=1800, reflectance=0.12)
    # mould: grey-green fur in drifts, and blue spots
    rng = np.random.default_rng(1302)
    for _ in range(9):
        a = rng.uniform(0, 2 * math.pi)
        if 1.2 * math.pi < a < 1.75 * math.pi:
            continue  # not where the wedge was
        r = rng.uniform(0.2, 1.15)
        c = (r * math.cos(a), top + h + 0.02, r * math.sin(a))
        _mould(s, rng, c, 0.16, int(rng.integers(3, 7)))


# ------------------------------------------------------------------ the Hall of Fame


def stink_plinth() -> Sculpt:
    """A slate plinth for a famously smelly cheese, 3 x 3, its cap's top at 3.3, with a
    brass-framed label on its front (anchor Label) and a little bell for sniffing visitors."""
    s = Sculpt()
    s.box("Slate", SLATE, (0, 0.15, 0), (1.6, 0.15, 1.6), 0.03)
    s.box("Slate", SLATE, (0, 1.6, 0), (1.45, 1.35, 1.45), 0.03)
    s.box("SlateDark", SLATE_DARK, (0, 3.15, 0), (1.68, 0.15, 1.68), 0.05)
    s.box("SlateDark", SLATE_DARK, (0, 2.94, 0), (1.52, 0.07, 1.52), 0.02)
    # rough veins in the slate
    rng = np.random.default_rng(3)
    for _ in range(5):
        y0, x0 = rng.uniform(0.6, 2.6), rng.uniform(-1.2, 1.2)
        pts = [(x0 + 0.25 * k + rng.uniform(-0.05, 0.05), y0 + rng.uniform(-0.12, 0.12)) for k in range(4)]
        for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
            s.mesh("Veins", (96, 108, 86), _rod((ax, ay, -1.452), (bx, by, -1.452), 0.008, 4))
    s.mesh("Brass", BRASS, frame_mesh(1.25, 0.4, [(0, -1.45), (0, -1.5), (0.06, -1.5), (0.06, -1.45)]), reflectance=0.1)
    s.box("LabelCard", CREAM, (0, 2.2, -1.46), (1.25, 0.4, 0.008), 0.0)
    s.anchor("Label", (0, 2.2, -1.47), size=(2.4, 0.72))
    return s


def _shell_and_paste(outer: Solid, inner: Solid, cut: Solid):
    return (outer - inner) - cut, inner - cut


def limburger() -> Sculpt:
    """A brick of Limburger, standing on y = 0: a sticky orange-tan rind, one end sliced off
    and lying beside it, half wrapped in waxed paper."""
    s = Sculpt()
    outer = Solid.of(box_mesh(np.array([0, 0.5, 0]), np.array([0.9, 0.5, 0.6]), 0.12))
    inner = Solid.of(box_mesh(np.array([0, 0.5, 0]), np.array([0.85, 0.45, 0.55]), 0.09))
    cut = Solid.of(box_mesh(np.array([1.3, 0.5, 0]), np.array([0.5, 0.7, 0.8]), 0.0))
    rind, paste = _shell_and_paste(outer, inner, cut)
    s.mesh("Rind", (210, 148, 72), rind.mesh(), reflectance=0.08)
    s.mesh("Paste", (236, 216, 164), paste.mesh())
    # the slice, lying flat
    s.mesh("Rind", (210, 148, 72), box_mesh(np.array([1.35, 0.09, -0.75]), np.array([0.5, 0.09, 0.6]), 0.05, rot_y(25)), reflectance=0.08)
    s.mesh("Paste", (236, 216, 164), box_mesh(np.array([1.35, 0.181, -0.75]), np.array([0.46, 0.002, 0.56]), 0.0, rot_y(25)))
    # waxed paper round the back half
    paper = Solid.of(box_mesh(np.array([-0.35, 0.47, 0]), np.array([0.6, 0.48, 0.63]), 0.1)) - Solid.of(box_mesh(np.array([-0.35, 0.6, 0]), np.array([0.7, 0.5, 0.6]), 0.1))
    s.mesh("Paper", (236, 230, 200), paper.mesh())
    s.box("PaperLabel", RED, (-0.35, 0.3, -0.632), (0.3, 0.14, 0.004), 0.0)
    return s


def epoisses() -> Sculpt:
    """An Époisses in its spruce box, standing on y = 0: the cheese slumping over the rim,
    orange and glossy, the lid leaning against the box."""
    s = Sculpt()
    s.lathe("Box", (214, 178, 120), [(0, 0), (1.05, 0), (1.05, 0.5), (1.0, 0.5), (1.0, 0.06), (0, 0.06)], segments=40)
    s.ring("BoxSeam", (176, 140, 90), (0, 0.25, 0), 1.052, 0.012, tol=0.006)
    goo = blend(
        [
            ellipsoid((0, 0.42, 0), (0.98, 0.2, 0.98)),
            ellipsoid((0.3, 0.52, -0.3), (0.6, 0.14, 0.6)),
            ellipsoid((0.75, 0.4, -0.65), (0.25, 0.14, 0.2)),
            ellipsoid((0.88, 0.25, -0.72), (0.12, 0.2, 0.1)),
        ],
        0.12,
    )
    s.add("Cheese", (222, 128, 52), goo, h=0.02, tris=2200, reflectance=0.14)
    lid = rot_x(-75)
    s.mesh("Box", (214, 178, 120), lathe_mesh([(0, 0), (1.1, 0), (1.1, 0.22), (1.05, 0.22), (1.05, 0.04), (0, 0.04)], 40, lid, np.array([0, 0.95, 1.25]) + lid @ np.array([0, -0.11, 0])))
    s.mesh("Label", CREAM, _turned(extrude_mesh(circle(0, 0, 0.6, 28), -0.012, 0.0), lid @ rot_x(90), np.array([0, 0.95, 1.25]) + lid @ np.array([0, 0.042, 0])))
    s.anchor("Lid", np.array([0, 0.95, 1.25]) + lid @ np.array([0, 0.046, 0]), look=lid @ np.array([0, 1.0, 0]), up=lid @ np.array([0, 0, 1.0]), size=(0.9, 0.5))
    return s


def stinking_bishop() -> Sculpt:
    """A Stinking Bishop, standing on y = 0: a washed pinkish-orange wheel in a beechwood band
    tied with string, and a perry pear sitting beside it."""
    s = Sculpt()
    s.lathe("Rind", (226, 150, 110), _wheel_profile("natural", 1.05, 0.95), segments=40, reflectance=0.08)
    s.lathe("Band", (200, 160, 110), [(1.03, 0.18), (1.09, 0.18), (1.09, 0.78), (1.03, 0.78)], segments=40)
    s.ring("String", (240, 232, 210), (0, 0.48, 0), 1.1, 0.025, tol=0.006)
    s.mesh("String", (240, 232, 210), _pill((0.2, 0.48, -1.1), (0.45, 0.3, -1.12), 0.02, 6))
    s.mesh("String", (240, 232, 210), _pill((0.2, 0.48, -1.1), (-0.05, 0.28, -1.12), 0.02, 6))
    pear = [(0, 0), (0.24, 0.02), (0.32, 0.16), (0.3, 0.3), (0.18, 0.46), (0.14, 0.6), (0.06, 0.7), (0, 0.72)]
    at = np.array([-1.3, 0, -0.75])
    s.lathe("Pear", (196, 200, 80), fillet(pear, [0, 0.06, 0.12, 0.1, 0.08, 0.06, 0.03, 0], 3), at=at, segments=20)
    s.mesh("Stalk", WOOD_DARK, _pill(at + np.array([0, 0.7, 0]), at + np.array([0.06, 0.9, 0]), 0.025, 6))
    s.mesh("Leaf", LEAF, _turned(extrude_mesh([(0, 0), (0.12, 0.05), (0.2, 0.0), (0.12, -0.05)], -0.01, 0.01), rot_z(25) @ rot_x(60), at + np.array([0.05, 0.84, 0])))
    return s


# ------------------------------------------------------------------ the walls


def _mask(s: Sculpt, hook, k: float = 1.25):
    """A gas mask (k times the base size) hanging by its strap from a hook at `hook`, its face
    toward -Z."""
    hook = np.asarray(hook, dtype=np.float64)
    c = hook + np.array([0, -1.3 * k, -0.08 * k])
    face = blend(
        [
            ellipsoid(tuple(c), (0.5 * k, 0.6 * k, 0.26 * k)),
            ellipsoid(tuple(c + np.array([0, -0.3, -0.18]) * k), (0.27 * k, 0.27 * k, 0.24 * k)),
        ],
        0.12 * k,
    )
    s.add("Rubber", RUBBER, face, h=0.02, tris=1400)
    for sx in (-1, 1):
        eye = c + np.array([sx * 0.22, 0.14, -0.2]) * k
        rim = [(0, 0), (0.16, 0), (0.17, 0.04), (0.16, 0.08), (0.12, 0.08), (0.12, 0.05), (0, 0.05)]
        s.lathe("Brass", BRASS, [(a * k, b * k) for a, b in rim], at=eye, R=FRONT, segments=16, reflectance=0.1)
        s.mesh("Lenses", (150, 196, 206), _turned(extrude_mesh(circle(0, 0, 0.12 * k, 16), -0.065 * k, -0.05 * k), np.eye(3), eye), reflectance=0.3)
    canister = c + np.array([0, -0.42, -0.36]) * k
    axis = np.array([0, -0.35, -1.0])
    axis /= np.linalg.norm(axis)
    can = [(0, 0), (0.2 * k, 0), (0.21 * k, 0.32 * k), (0.18 * k, 0.36 * k), (0, 0.36 * k)]
    s.lathe("Canister", CHARCOAL, fillet(can, [0, 0, 0.03, 0.02, 0], 3), at=canister, R=_towards(axis), segments=16)
    for t in (0.1, 0.2):
        _hoop(s, "CanisterRibs", (40, 42, 48), canister + axis * t * k, 0.212 * k, 0.012 * k, R=_towards(axis), segments=16, sides=4)
    # the strap, up to the hook
    strap = [c + np.array([0.4, 0.25, 0.02]) * k, hook + np.array([0.12, -0.12, 0.0]), hook + np.array([0, 0.02, -0.04]), hook + np.array([-0.12, -0.12, 0.0]), c + np.array([-0.4, 0.25, 0.02]) * k]
    s.rope("Strap", (40, 46, 38), [tuple(p) for p in strap], 0.035, sides=6, samples=4)


def gas_mask_board() -> Sculpt:
    """A plank on the wall (back at z = 0) with four hooks and three gas masks hanging from them
    (the third hook is empty: somebody went in and never came back), under an enamel sign
    (anchor Sign)."""
    s = Sculpt()
    s.box("Plank", RACK_WOOD, (0, 0, -0.15), (3.6, 0.45, 0.15), 0.04)
    for x in (-3.3, 3.3):
        s.lathe("Screws", CHARCOAL, [(0, 0), (0.06, 0), (0.05, 0.02), (0, 0.03)], at=(x, 0, -0.3), R=FRONT, segments=8)
    for x in (-3.0, -1.0, 1.0, 3.0):
        s.mesh("Hooks", STEEL, _pill((x, -0.05, -0.3), (x, -0.05, -0.62), 0.04, 8))
        s.mesh("Hooks", STEEL, _pill((x, -0.05, -0.62), (x, 0.12, -0.66), 0.04, 8))
    for x in (3.0, 1.0, -3.0):
        _mask(s, (x, -0.02, -0.56))
    s.box("Sign", STRIPE, (0, 1.1, -0.04), (2.05, 0.48, 0.03), 0.06)
    s.mesh("SignEdge", BLACK, frame_mesh(1.98, 0.41, [(0, -0.07), (0, -0.075), (0.04, -0.075), (0.04, -0.07)]))
    s.anchor("Sign", (0, 1.1, -0.072), size=(3.8, 0.76))
    return s


def smell_o_meter() -> Sculpt:
    """The Smell-o-Meter on the wall (back at z = 0): a big brass gauge (dial 3.7 across, its
    face at z = -0.3) with a green, yellow and red scale, the needle jammed in the red, zone
    labels (anchors Ok, Bad, Run), a name plate under it (anchor Label) and, below, the brass
    sniffing horn that feeds it."""
    s = Sculpt()
    s.lathe("Case", (84, 70, 48), [(0, 0), (2.08, 0), (2.08, 0.22), (2.0, 0.28), (0, 0.28)], R=FRONT, segments=56)
    s.ring("Bezel", BRASS, (0, 0, -0.3), 1.94, 0.1, R=rot_x(90), reflectance=0.12)
    s.mesh("Dial", DIAL, extrude_mesh(circle(0, 0, 1.9, 56), -0.29, -0.28))
    zones = ((-30, 50, (88, 170, 72)), (50, 120, (240, 196, 50)), (120, 210, (210, 52, 48)))
    for a0, a1, col in zones:
        outer = [(1.62 * math.cos(math.radians(a)), 1.62 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 16)]
        inner = [(1.36 * math.cos(math.radians(a)), 1.36 * math.sin(math.radians(a))) for a in np.linspace(a1, a0, 16)]
        s.mesh(f"Zone{col[0]}", col, extrude_mesh(outer + inner, -0.293, -0.29))
    for k, a in enumerate(np.linspace(-30, 210, 25)):
        L = 0.24 if k % 4 == 0 else 0.12
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0])
        s.mesh("Ticks", BLACK, box_mesh(d * (1.7 + L / 2) + np.array([0, 0, -0.293]), np.array([L / 2, 0.018 if k % 4 == 0 else 0.01, 0.003]), 0.0, _towards(np.array([-d[1], d[0], 0])) @ rot_z(90)))
    for name, a in (("Ok", 10), ("Bad", 85), ("Run", 165)):
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0])
        s.anchor(name, d * 1.05 + np.array([0, 0, -0.294]), size=(0.62, 0.26))
    # the needle, jammed hard in the red, and its hub
    ang = 172
    needle = [(-0.35, -0.05), (1.55, -0.012), (1.6, 0.0), (1.55, 0.012), (-0.35, 0.05)]
    s.mesh("Needle", RED, _turned(extrude_mesh(needle, -0.33, -0.31), rot_z(ang), np.zeros(3)))
    s.lathe("Hub", BRASS, [(0, 0), (0.14, 0), (0.12, 0.05), (0, 0.07)], at=(0, 0, -0.31), R=FRONT, segments=16)
    s.mesh("Glass", GLASS, extrude_mesh(circle(0, 0, 1.92, 48), -0.36, -0.345))
    s.style("Glass", transparency=0.85, reflectance=0.3)
    # name plate
    s.box("Plate", NAVY, (0, -2.75, -0.05), (2.15, 0.4, 0.05), 0.05)
    s.mesh("Bezel", BRASS, frame_mesh(2.05, 0.3, [(0, -0.1), (0, -0.115), (0.05, -0.115), (0.05, -0.1)]), reflectance=0.12)
    s.anchor("Label", (0, -2.75, -0.104), size=(3.9, 0.56))
    # pipe down to the sniffing horn, which points out into the room
    pipe = [(1.4, -1.3, -0.12), (1.85, -2.0, -0.12), (2.4, -2.6, -0.12), (2.5, -3.6, -0.2), (2.45, -4.2, -0.45)]
    s.rope("Pipe", BRASS, pipe, 0.06, sides=8, samples=5)
    axis = np.array([0, -0.25, -1.0])
    axis /= np.linalg.norm(axis)
    throat = np.array(pipe[-1])
    bell = [(0.06, 0), (0.08, 0.3), (0.14, 0.55), (0.3, 0.75), (0.5, 0.82), (0.48, 0.84), (0.28, 0.78), (0.12, 0.58), (0.05, 0.32), (0.04, 0)]
    s.lathe("Horn", BRASS, bell, at=throat, R=_towards(axis), segments=24, reflectance=0.12)
    return s


def wall_fan() -> Sculpt:
    """The dead extractor fan on the wall (back at z = 0): a steel housing 5 across with a round
    shroud, three dusty blades (the fourth is long gone), a wire guard, a cobweb across one
    corner, and a note taped under it (anchor Note)."""
    s = Sculpt()
    housing = Solid.of(box_mesh(np.array([0, 0, -0.3]), np.array([2.5, 2.5, 0.3]), 0.08)) - Solid.of(extrude_mesh(circle(0, 0, 2.0, 48), -0.8, 0.2))
    s.mesh("Housing", (150, 156, 160), housing.mesh())
    s.lathe("Shroud", CHARCOAL, [(2.0, -0.02), (2.12, -0.02), (2.12, 0.2), (2.0, 0.2)], at=(0, 0, -0.45), R=FRONT, segments=48)
    s.box("Back", (40, 42, 46), (0, 0, -0.02), (2.0, 2.0, 0.02), 0.0)
    s.lathe("Motor", CHARCOAL, fillet([(0, 0), (0.42, 0), (0.42, 0.5), (0.3, 0.62), (0, 0.64)], [0, 0, 0.08, 0.06, 0], 3), at=(0, 0, -0.05), R=FRONT, segments=24)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        d = np.array([math.cos(a), math.sin(a), 0])
        s.mesh("Struts", CHARCOAL, _rod(d * 0.38 + np.array([0, 0, -0.35]), d * 2.02 + np.array([0, 0, -0.35]), 0.04, 6))
    blade = [(0.3, -0.2), (1.1, -0.42), (1.75, -0.36), (1.86, -0.05), (1.6, 0.3), (0.9, 0.36), (0.3, 0.16)]
    for k, extra in enumerate((0, 0, 14)):
        a = 20 + 90 * k
        R = rot_z(a) @ rot_x(22 + extra)
        s.mesh("Blades", (172, 176, 182), _turned(rounded_prism(blade, -0.03, 0.03, 0.02, segments=6).mesh(), R, np.array([0, 0, -0.72])))
    s.lathe("Motor", CHARCOAL, [(0, 0), (0.26, 0), (0.24, 0.12), (0, 0.16)], at=(0, 0, -0.69), R=FRONT, segments=16)
    for rad in (0.7, 1.35, 2.0):
        s.ring("Guard", (110, 114, 120), (0, 0, -0.92), rad, 0.022, R=rot_x(90), tol=0.008)
    for k in range(6):
        a = math.radians(30 * k)
        d = np.array([math.cos(a), math.sin(a), 0])
        s.mesh("Guard", (110, 114, 120), _rod(-d * 2.0 + np.array([0, 0, -0.92]), d * 2.0 + np.array([0, 0, -0.92]), 0.02, 5))
    # a cobweb across the top corner on the viewer's right (-X, +Y)
    corner = np.array([-2.45, 2.45, -0.62])
    for a in np.linspace(0, 90, 6):
        d = np.array([math.cos(math.radians(a)), -math.sin(math.radians(a)), 0])
        s.mesh("Web", WHITE, _rod(corner, corner + d * 1.4, 0.007, 4))
    for rad in (0.35, 0.7, 1.05, 1.35):
        pts = [corner + rad * np.array([math.cos(math.radians(a)), -math.sin(math.radians(a)), 0]) for a in np.linspace(0, 90, 7)]
        for p0, p1 in zip(pts[:-1], pts[1:]):
            mid = (p0 + p1) / 2 + np.array([0.03, 0.03, 0])
            s.mesh("Web", WHITE, _rod(p0, mid, 0.006, 4))
            s.mesh("Web", WHITE, _rod(mid, p1, 0.006, 4))
    s.style("Web", transparency=0.45)
    # the note
    tilt = rot_z(-3)
    s.mesh("Note", CREAM, box_mesh(np.array([0, -3.2, -0.02]), np.array([2.1, 0.55, 0.01]), 0.0, tilt))
    for x in (-1.6, 1.6):
        s.mesh("Tape", (230, 214, 160), box_mesh(tilt @ np.array([x, 0.5, 0]) + np.array([0, -3.2, -0.034]), np.array([0.3, 0.1, 0.003]), 0.0, tilt @ rot_z(10 if x > 0 else -10)))
    s.style("Tape", transparency=0.3)
    s.anchor("Note", np.array([0, -3.2, -0.031]), look=tilt @ np.array([0, 0, -1.0]), up=tilt @ np.array([0, 1.0, 0]), size=(4.0, 0.96))
    return s


# ------------------------------------------------------------------ the climbing wall


def climb_wall() -> Sculpt:
    """The old stone wall in the Stinky Room's north-east corner, the part you can climb: 12
    wide and 16 tall (its foot on y = 0, centred on x = 0, its back on the wall at z = 0): rough
    courses of stone with deep mortar joints and jutting stones to climb on (lighter, so they
    read as holds), crumbling plaster round the edges and ivy hanging from the skylight."""
    s = Sculpt()
    W, H = 12.0, 16.0
    s.box("Mortar", MORTAR, (0, H / 2, -0.06), (W / 2, H / 2, 0.06), 0.0)
    rng = np.random.default_rng(77)
    y = 0.0
    row = 0
    while y < H - 0.2:
        ch = min(rng.uniform(0.62, 0.92), H - y)
        x = -W / 2 + (0.0 if row % 2 == 0 else -rng.uniform(0.3, 0.6))
        while x < W / 2:
            w = rng.uniform(0.8, 1.5)
            x0, x1 = max(x, -W / 2), min(x + w, W / 2)
            if x1 - x0 > 0.25:
                hold = rng.random() < 0.11 and 0.8 < y < H - 1.5
                depth = rng.uniform(0.3, 0.42) if hold else rng.uniform(0.1, 0.18)
                cx, cy = (x0 + x1) / 2, y + ch / 2
                R = rot_z(rng.uniform(-2.5, 2.5)) @ rot_y(rng.uniform(-3, 3)) @ rot_x(rng.uniform(-3, 3))
                half = np.array([(x1 - x0) / 2 - 0.05, ch / 2 - 0.05, depth / 2])
                if hold:
                    s.mesh("Holds", HOLD, box_mesh(np.array([cx, cy, -0.12 - depth / 2 + 0.06]), half, min(0.08, half[1] * 0.5), R, tol=0.03))
                else:
                    # an ordinary stone: a rough octagon, its corners knocked off
                    hw, hh = half[0], half[1]
                    c = min(0.12, 0.3 * min(hw, hh))
                    ring = [(-hw + c, -hh), (hw - c, -hh), (hw, -hh + c), (hw, hh - c), (hw - c, hh), (-hw + c, hh), (-hw, hh - c), (-hw, -hh + c)]
                    ring = [(px + rng.uniform(-0.03, 0.03), py + rng.uniform(-0.03, 0.03)) for px, py in ring]
                    tone = int(rng.integers(0, len(STONE)))
                    stone = extrude_mesh(ring, -0.12 - depth, -0.06, crease_deg=30.0)
                    s.mesh(f"Stone{tone}", STONE[tone], _turned(stone, R, np.array([cx, cy, 0.0])))
            x += w
        y += ch
        row += 1
    # plaster crumbling round the edges
    for sx in (-1, 1):
        edge = []
        for k in range(17):
            yy = k
            edge.append((sx * (W / 2 - rng.uniform(0.15, 0.55)), float(yy)))
        outline = [(sx * (W / 2 + 0.5), 0.0)] + edge + [(sx * (W / 2 + 0.5), H)]
        s.mesh("Plaster", PLASTER, extrude_mesh(outline, -0.3, 0.0))
    # ivy from the top: wandering vines with leaves
    leaf = [(0, 0), (0.12, 0.07), (0.2, 0.2), (0.14, 0.3), (0.0, 0.24), (-0.14, 0.3), (-0.2, 0.2), (-0.12, 0.07)]
    for i in range(6):
        x0 = -4.5 + i * 1.8 + rng.uniform(-0.3, 0.3)
        length = rng.uniform(4, 9)
        pts = [(x0 + 0.25 * math.sin(t * 1.7 + i), H - t, -0.42 - 0.08 * math.sin(t * 2.3)) for t in np.linspace(0, length, 8)]
        s.rope("Vines", (70, 90, 50), pts, 0.04, sides=5, samples=3)
        for t in np.linspace(0.2, length - 0.1, int(length * 2.2)):
            px = x0 + 0.25 * math.sin(t * 1.7 + i) + rng.uniform(-0.15, 0.15)
            pz = -0.46 - 0.08 * math.sin(t * 2.3)
            R = rot_z(rng.uniform(-70, 70)) @ rot_x(rng.uniform(-30, 10))
            part, col = ("Leaves", LEAF_DARK) if rng.random() < 0.6 else ("LeavesLight", LEAF)
            scale = rng.uniform(0.9, 1.4)
            s.mesh(part, col, _turned(extrude_mesh([(a * scale, b * scale) for a, b in leaf], -0.012, 0.012), R, np.array([px, H - t, pz])))
    return s


# ------------------------------------------------------------------ goo and mould


def goo_puddle(seed: int) -> Sculpt:
    """A glossy puddle of green goo on the floor (about 3 across), with a bubble or two."""
    s = Sculpt()
    rng = np.random.default_rng(seed)
    n = 22
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        r = 1.3 * (1 + 0.18 * math.sin(3 * a + seed) + 0.1 * math.sin(5 * a + 2 * seed)) * rng.uniform(0.95, 1.05)
        out.append((r * math.cos(a), r * math.sin(a) * 0.8))
    s.mesh("Goo", GOO, _turned(rounded_prism(out, -0.06, 0.0, 0.02, segments=6).mesh(), rot_x(90), np.zeros(3)), reflectance=0.18)
    for _ in range(int(rng.integers(2, 4))):
        a, r = rng.uniform(0, 2 * math.pi), rng.uniform(0.2, 0.9)
        b = rng.uniform(0.07, 0.14)
        s.lathe("Bubbles", (176, 214, 100), [(0, 0.03), (b * 0.9, 0.03), (b, 0.03 + b * 0.5), (b * 0.7, 0.03 + b * 0.95), (0, 0.03 + b)], at=(r * math.cos(a), 0.0, r * math.sin(a) * 0.8), segments=10, reflectance=0.2)
    s.style("Goo", transparency=0.12)
    return s


def mould_patch(seed: int) -> Sculpt:
    """A creeping patch of mould on a wall (back at z = 0), about 3 across: overlapping fuzzy
    blotches in two greens with darker spots."""
    s = Sculpt()
    rng = np.random.default_rng(seed)
    for k in range(9):
        cx, cy = rng.normal(0, 0.8), rng.normal(0, 0.6)
        r = rng.uniform(0.25, 0.6)
        blob = [(cx + r * math.cos(a) * rng.uniform(0.75, 1.0), cy + r * math.sin(a) * rng.uniform(0.75, 1.0)) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False)]
        part, col = ("Mould", (112, 142, 80)) if k % 2 == 0 else ("MouldPale", (140, 164, 98))
        z = -0.004 - 0.003 * k
        s.mesh(part, col, extrude_mesh(blob, z - 0.003, z))
    for _ in range(16):
        cx, cy = rng.normal(0, 0.8), rng.normal(0, 0.6)
        r = rng.uniform(0.04, 0.1)
        s.mesh("MouldDark", (70, 96, 58), extrude_mesh(circle(cx, cy, r, 7), -0.04, -0.03))
    s.style("Mould", transparency=0.25)
    s.style("MouldPale", transparency=0.3)
    return s


MODELS = {
    "AgingRackA": lambda: aging_rack(41),
    "AgingRackB": lambda: aging_rack(52),
    "AgingRackC": lambda: aging_rack(63),
    "CageLamp": cage_lamp,
    "AncientBrie": ancient_brie,
    "StinkPlinth": stink_plinth,
    "Limburger": limburger,
    "Epoisses": epoisses,
    "StinkingBishop": stinking_bishop,
    "GasMaskBoard": gas_mask_board,
    "SmellOMeter": smell_o_meter,
    "WallFan": wall_fan,
    "ClimbWall": climb_wall,
    "GooPuddleA": lambda: goo_puddle(1),
    "GooPuddleB": lambda: goo_puddle(2),
    "MouldPatchA": lambda: mould_patch(1),
    "MouldPatchB": lambda: mould_patch(2),
}
