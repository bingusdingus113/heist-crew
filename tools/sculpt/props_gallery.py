"""The Hall of Cheeses' furnishings, sculpted: display cases, chandeliers, potted palms, picture
frames, security cameras, the information desk, a wet-floor sign and a mop bucket.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise.
"""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, band_mesh, circle, cylinder_mesh, extrude_mesh, frame_mesh, rounded_prism, rounded_rect, sheet_mesh
from mesher import loft_mesh
from model import Sculpt
from palette import (
    BARK,
    BLACK,
    CHARCOAL,
    CHEESE,
    CHROME,
    CREAM,
    GLASS,
    IVORY,
    LEAF,
    LEAF_DARK,
    LEAF_LIGHT,
    NAVY,
    RED,
    SKY,
    STEEL,
    STRIPE,
    WARM_LIGHT,
    WHITE,
    WOOD,
    WOOD_DARK,
    WOOD_LIGHT,
)
from sdf import fillet, rot_x, rot_z

GOLD = (222, 178, 70)
GOLD_DARK = (176, 132, 52)
VELVET = (150, 28, 40)
MARBLE = (240, 234, 222)
STONE = (196, 176, 150)
STONE_DARK = (172, 150, 124)
SOIL = (84, 58, 40)
BARK_LIGHT = (134, 96, 64)


def _frame_bars(s: Sculpt, part: str, color, cx: float, cy: float, z: float, hx: float, hy: float, w: float, depth: float, r: float):
    """A moulded rectangular frame on a face looking -Z: four rounded bars."""
    s.box(part, color, (cx, cy + hy - w, z), (hx, w, depth), r, tol=0.01)
    s.box(part, color, (cx, cy - hy + w, z), (hx, w, depth), r, tol=0.01)
    s.box(part, color, (cx - hx + w, cy, z), (w, hy - 2 * w + 0.01, depth), r, tol=0.01)
    s.box(part, color, (cx + hx - w, cy, z), (w, hy - 2 * w + 0.01, depth), r, tol=0.01)


# ------------------------------------------------------------------ display case


def display_case() -> Sculpt:
    """A museum display case: a panelled wooden cabinet with gold mouldings, a velvet deck under
    a glass vitrine with gilt corners, a wooden lid, and three little cards for what's inside.
    6 wide, 3 deep, 5.6 tall; the deck is at y = 3.12."""
    s = Sculpt()
    s.box("Kick", BLACK, (0, 0.2, 0.05), (2.8, 0.2, 1.3), 0.03, tol=0.01)
    s.box("Cabinet", WOOD_DARK, (0, 1.7, 0), (3.0, 1.3, 1.5), 0.06, tol=0.01)
    for x in (-1.45, 1.45):
        s.box("Panels", WOOD, (x, 1.7, -1.52), (1.2, 0.8, 0.04), 0.04, tol=0.01)
        _frame_bars(s, "Panels", WOOD, x, 1.7, -1.53, 1.36, 0.96, 0.08, 0.05, 0.03)
    for y, r in ((0.45, 0.06), (2.96, 0.07)):
        s.tube("Gold", GOLD, (-3.02, y, -1.52), (3.02, y, -1.52), r, tol=0.01, reflectance=0.2)
    s.box("Velvet", VELVET, (0, 3.07, 0), (2.92, 0.05, 1.42), 0.03, tol=0.01)
    for z in (-1.41, 1.41):
        s.box("Glass", GLASS, (0, 4.32, z), (2.88, 1.2, 0.02), 0.0)
    for x in (-2.91, 2.91):
        s.box("Glass", GLASS, (x, 4.32, 0), (0.02, 1.2, 1.39), 0.0)
    s.style("Glass", transparency=0.7, reflectance=0.15)
    for x in (-2.93, 2.93):
        for z in (-1.43, 1.43):
            s.box("Gold", GOLD, (x, 4.32, z), (0.05, 1.22, 0.05), 0.02, tol=0.01)
    for z in (-1.43, 1.43):
        s.box("Gold", GOLD, (0, 5.52, z), (2.95, 0.04, 0.05), 0.02, tol=0.01)
    s.box("Lid", WOOD_DARK, (0, 5.62, 0), (3.08, 0.08, 1.58), 0.04, tol=0.01)
    s.box("Lid", WOOD_DARK, (0, 5.74, 0), (2.9, 0.05, 1.4), 0.04, tol=0.01)
    # a card in front of each thing on show
    for x in (-1.8, 0.0, 1.8):
        s.box("Cards", WHITE, (x, 3.22, -0.95), (0.32, 0.17, 0.012), 0.0, R=rot_x(-25))
    s.anchor("Card1", (-1.8, 3.22, -0.975), look=(0, math.sin(math.radians(25)), -math.cos(math.radians(25))), size=(0.6, 0.3))
    s.anchor("Card2", (0.0, 3.22, -0.975), look=(0, math.sin(math.radians(25)), -math.cos(math.radians(25))), size=(0.6, 0.3))
    s.anchor("Card3", (1.8, 3.22, -0.975), look=(0, math.sin(math.radians(25)), -math.cos(math.radians(25))), size=(0.6, 0.3))
    return s


def cheese_grater() -> Sculpt:
    """An antique box grater: four tapered steel sides punched with holes (big ones on the
    front and back, small ones on the sides), a closed top and a loop handle. About 1.3 tall."""
    s = Sculpt()

    def taper(y: float) -> float:
        return 1.0 - 0.28 * y

    outer = Solid.of(loft_mesh(rounded_rect(0.32, 0.24, 0.04, 3), [(0.0, taper(0.0)), (1.0, taper(1.0))]))
    inner = Solid.of(loft_mesh(rounded_rect(0.295, 0.215, 0.03, 3), [(-0.05, taper(-0.05)), (0.97, taper(0.97))]))
    holes = []
    for face in range(4):
        across = face < 2  # front/back faces span x; the sides span z
        sign = -1.0 if face % 2 == 0 else 1.0
        cols, rows, radius = (3, 4, 0.045) if across else (4, 6, 0.022)
        for row in range(rows):
            y = 0.16 + row * (0.7 / (rows - 1))
            sc = taper(y)
            half = (0.32 if across else 0.24) * sc * 0.62
            for k in range(cols):
                u = -half + 2 * half * k / (cols - 1)
                if across:
                    c = np.array([u, y, sign * 0.24 * sc])
                    n = np.array([0.0, 0.0, sign])
                else:
                    c = np.array([sign * 0.32 * sc, y, u * 0.9])
                    n = np.array([sign, 0.0, 0.0])
                holes.append(Solid.of(cylinder_mesh(c - n * 0.08, c + n * 0.08, radius, segments=10 if across else 8)))
    s.mesh("Steel", CHROME, (outer - inner - Solid.union_all(holes)).mesh(), reflectance=0.2)
    # the handle: a flat steel loop over the top, with a black grip
    s.mesh("Steel", CHROME, band_mesh([(-0.17, 0.98, 0), (-0.15, 1.2, 0), (0.0, 1.29, 0), (0.15, 1.2, 0), (0.17, 0.98, 0)], 0.1, 0.03, [(-1, 0, 0), (-0.6, 1, 0), (0, 1, 0), (0.6, 1, 0), (1, 0, 0)], samples=4), reflectance=0.2)
    s.box("Handle", BLACK, (0, 1.3, 0), (0.13, 0.035, 0.06), 0.03, tol=0.01)
    return s


def mousetrap() -> Sculpt:
    """An old wooden mousetrap, set, with a cheese wedge on its trigger: the base board, the
    steel kill bar folded back, its springs, the holding bar and the staples. About 1 long."""
    from props_merch import wedge_parts

    s = Sculpt()
    s.box("Board", WOOD_LIGHT, (0, 0.045, 0), (0.5, 0.045, 0.22), 0.02, tol=0.01)
    # the kill bar: a rectangle of wire lying folded back over the far half
    bar = [(0.02, 0.1, -0.19), (0.44, 0.1, -0.19), (0.44, 0.1, 0.19), (0.02, 0.1, 0.19)]
    s.rope("Steel", STEEL, bar, 0.012, sides=5, samples=1, reflectance=0.2)
    # two springs, coiled round the middle
    for side in (-1, 1):
        coil = []
        for k in range(29):
            a = 2 * math.pi * 3 * k / 28
            coil.append((0.02 + 0.04 * math.cos(a), 0.12 + 0.04 * math.sin(a), side * (0.06 + 0.1 * k / 28)))
        s.rope("Steel", STEEL, coil, 0.01, sides=4, samples=1, reflectance=0.2)
    # the holding bar across to the trigger, and the staples holding everything down
    s.rope("Steel", STEEL, [(0.42, 0.1, 0.0), (0.0, 0.11, 0.0), (-0.22, 0.11, 0.0)], 0.01, sides=4, samples=1, reflectance=0.2)
    for x, z in ((0.47, -0.16), (0.47, 0.16), (-0.1, 0.0)):
        s.rope("Steel", STEEL, [(x - 0.04, 0.09, z), (x - 0.04, 0.12, z), (x + 0.04, 0.12, z), (x + 0.04, 0.09, z)], 0.008, sides=4, samples=1)
    # the trigger plate, and the bait
    s.box("Pedal", STEEL, (-0.28, 0.1, 0.0), (0.1, 0.01, 0.08), 0.005, tol=0.01, reflectance=0.2)
    cheese, rind = wedge_parts(0.16, 0.1, seed=5, holes=3, at=(-0.3, 0.11, 0.0), yaw=30)
    s.mesh("Cheese", CHEESE, cheese)
    s.mesh("Rind", (232, 150, 38), rind)
    return s


def ancient_cracker() -> Sculpt:
    """THE ANCIENT CRACKER: one round cracker, pricked with holes, standing on a little brass
    easel. About 0.9 tall."""
    s = Sculpt()
    s.lathe("Brass", GOLD, fillet([(0, 0), (0.28, 0), (0.28, 0.05), (0.22, 0.08), (0, 0.08)], [0, 0.01, 0.02, 0.01, 0], 2), segments=16, reflectance=0.2)
    s.rope("Brass", GOLD, [(0.0, 0.07, 0.12), (0.0, 0.4, 0.2), (0.0, 0.7, 0.12)], 0.018, sides=5, samples=2, reflectance=0.2)
    s.rope("Brass", GOLD, [(-0.18, 0.07, -0.08), (-0.18, 0.16, -0.08), (0.18, 0.16, -0.08), (0.18, 0.07, -0.08)], 0.015, sides=5, samples=1, reflectance=0.2)
    # the cracker leans back on the easel, a little scalloped round with docking holes
    lean = rot_x(-12)
    outline = []
    for k in range(96):
        a = 2 * math.pi * k / 96
        r = 0.34 + 0.012 * math.cos(16 * a)
        outline.append((r * math.cos(a), r * math.sin(a)))
    cracker = Solid.of(extrude_mesh(outline, -0.035, 0.035, R=lean, t=(0.0, 0.5, 0.02)))
    holes = []
    for x, y in [(0, 0), (0.16, 0), (-0.16, 0), (0, 0.16), (0, -0.16), (0.12, 0.12), (-0.12, 0.12), (0.12, -0.12), (-0.12, -0.12)]:
        a = lean @ np.array([x, y, 0.06]) + np.array([0.0, 0.5, 0.02])
        b = lean @ np.array([x, y, -0.06]) + np.array([0.0, 0.5, 0.02])
        holes.append(Solid.of(cylinder_mesh(a, b, 0.022, segments=8)))
    s.mesh("Cracker", (226, 170, 92), (cracker - Solid.union_all(holes)).mesh())
    return s


# ------------------------------------------------------------------ chandelier


def chandelier() -> Sculpt:
    """A brass chandelier: eight curling arms with candles, crystal drops, a turned body and a
    chain up to a ceiling rose. The body's middle is at y = 0; the ceiling is 7 above."""
    s = Sculpt()
    body = fillet(
        [(0, -1.75), (0.09, -1.6), (0.2, -1.2), (0.12, -1.0), (0.32, -0.75), (0.58, -0.45), (0.74, -0.15), (0.75, 0.0), (0.6, 0.12), (0.22, 0.25), (0.13, 0.5), (0.22, 0.68), (0.12, 0.8), (0.1, 0.95), (0, 0.95)],
        [0, 0.04, 0.08, 0.06, 0.1, 0.12, 0.08, 0.04, 0.1, 0.06, 0.06, 0.05, 0.03, 0.02, 0],
        3,
    )
    s.lathe("Brass", GOLD, body, tol=0.02, reflectance=0.25)
    s.lathe("Brass", GOLD, fillet([(0, 6.72), (0.62, 6.74), (0.72, 6.84), (0.78, 7.0), (0, 7.0)], [0, 0.04, 0.05, 0.02, 0], 3), tol=0.02, reflectance=0.25)
    # the chain: links turned alternately, from the rose down to the body
    y = 6.72
    k = 0
    while y > 1.0:
        cy = y - 0.17
        ring = [(0.09 * math.cos(a), cy + 0.16 * math.sin(a), 0.0) for a in np.linspace(0, 2 * math.pi, 9)]
        if k % 2:
            ring = [(0.0, p[1], p[0]) for p in ring]
        s.rope("Brass", GOLD, ring, 0.028, sides=4, samples=1, caps=False, reflectance=0.25)
        y -= 0.27
        k += 1
    # arms, cups, candles and flames
    for i in range(8):
        a = math.radians(i * 45 + 22.5)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(r * ca, yy, r * sa) for r, yy in ((0.55, -0.12), (1.1, -0.55), (1.8, -0.52), (2.3, -0.2), (2.45, 0.12))]
        s.rope("Brass", GOLD, pts, 0.07, sides=6, samples=2, reflectance=0.25)
        cup = (2.45 * ca, 0.0, 2.45 * sa)
        s.lathe("Brass", GOLD, fillet([(0, 0.08), (0.1, 0.08), (0.3, 0.24), (0.32, 0.29), (0.12, 0.26), (0, 0.26)], [0, 0.03, 0.03, 0.01, 0.02, 0], 2), at=cup, segments=10, reflectance=0.25)
        s.lathe("Candles", IVORY, [(0, 0.26), (0.1, 0.26), (0.1, 0.9), (0.08, 0.95), (0, 0.93)], at=cup, segments=10)
        s.lathe("Flames", WARM_LIGHT, [(0, 0.97), (0.07, 1.04), (0.06, 1.16), (0, 1.3)], at=cup, segments=8)
        # a crystal drop under each cup
        s.lathe("Crystal", (220, 236, 250), [(0, -0.42), (0.06, -0.3), (0.07, -0.22), (0.03, -0.12), (0, -0.1)], at=(2.45 * ca, 0.08, 2.45 * sa), segments=6)
        # and a ring of them round the body's rim
        b = math.radians(i * 45)
        s.lathe("Crystal", (220, 236, 250), [(0, -0.36), (0.07, -0.24), (0.08, -0.15), (0.03, -0.05), (0, -0.03)], at=(0.74 * math.cos(b), -0.2, 0.74 * math.sin(b)), segments=6)
    s.style("Flames", material="Neon")
    s.style("Crystal", transparency=0.25, reflectance=0.35)
    return s


# ------------------------------------------------------------------ potted palm


def _frond(base, az: float, length: float, lift: float, droop: float, width: float, nu: int = 22, nv: int = 5):
    """A cartoon palm frond: a long blade with saw-toothed edges, folded along its spine,
    rising out of `base` toward azimuth `az` and arching over."""
    b = np.asarray(base, dtype=np.float64)
    out = np.array([math.cos(az), 0.0, math.sin(az)])
    up = np.array([0.0, 1.0, 0.0])
    side = np.cross(up, out)
    P = np.zeros((nu, nv, 3))
    spine = []
    for i, t in enumerate(np.linspace(0, 1, nu)):
        c = b + out * (length * t) + up * (lift * t - droop * t * t)
        spine.append(c)
        tooth = 0.55 + 0.45 * abs(math.sin(7.0 * math.pi * t))
        w = width * math.sin(math.pi * min(1.0, t * 1.15) ** 0.6) * (1 - 0.6 * t) * tooth
        if i == 0 or i == nu - 1:
            w = 0.0
        for j, v in enumerate(np.linspace(-1, 1, nv)):
            P[i, j] = c + side * (v * w) + up * (0.35 * abs(v) * w)
    return sheet_mesh(P, thickness=0.02, closed_u=False), spine


def palm() -> Sculpt:
    """A potted palm: a stone urn, a scaly trunk that leans a little, and nine arching fronds."""
    s = Sculpt()
    urn = fillet(
        [(0, 0), (0.92, 0), (0.96, 0.16), (0.8, 0.32), (1.32, 1.3), (1.48, 2.06), (1.62, 2.2), (1.62, 2.42), (1.46, 2.42), (1.4, 2.28), (0, 2.28)],
        [0, 0.04, 0.05, 0.08, 0.3, 0.1, 0.05, 0.04, 0.03, 0.02, 0],
        3,
    )
    s.lathe("Urn", STONE, urn, tol=0.02)
    s.lathe("UrnBand", STONE_DARK, [(1.26, 1.1), (1.33, 1.12), (1.38, 1.24), (1.33, 1.36), (1.28, 1.36)], tol=0.012)
    s.lathe("Soil", SOIL, [(0, 2.2), (1.4, 2.2), (1.36, 2.26), (0.6, 2.32), (0, 2.33)], tol=0.015)
    # the trunk: stacked scaly rings, each wider at its top, leaning a little
    y, lean = 2.25, 0.0
    for k in range(6):
        r0, r1 = 0.36 - 0.025 * k, 0.46 - 0.025 * k
        h = 0.86
        prof = [(0, 0), (r0, 0), (r1 * 0.95, h * 0.75), (r1, h * 0.9), (r1 * 0.8, h), (0, h)]
        part, col = ("Trunk", BARK) if k % 2 == 0 else ("TrunkLight", BARK_LIGHT)
        s.lathe(part, col, prof, at=(lean, y, 0.0), segments=10)
        y += h * 0.92
        lean += 0.07
    top = np.array([lean, y, 0.0])
    s.lathe("Crown", LEAF_DARK, fillet([(0, -0.1), (0.42, -0.1), (0.36, 0.2), (0, 0.34)], [0, 0.05, 0.1, 0], 3), at=tuple(top), segments=12)
    rng = np.random.default_rng(3)
    for i in range(9):
        az = 2 * math.pi * i / 9 + rng.uniform(-0.15, 0.15)
        L = rng.uniform(3.6, 4.4)
        lift = rng.uniform(1.4, 2.4) if i % 3 else rng.uniform(2.6, 3.2)
        mesh, spine = _frond(top + np.array([0, 0.15, 0]), az, L, lift, rng.uniform(2.6, 3.4), rng.uniform(0.95, 1.2))
        part, col = ("Fronds", LEAF) if i % 2 == 0 else ("FrondsDark", LEAF_DARK)
        if i % 4 == 3:
            part, col = ("FrondsLight", LEAF_LIGHT)
        s.mesh(part, col, mesh)
        s.rope("Spines", (96, 124, 52), [tuple(p) for p in spine[::3]], 0.045, sides=4, samples=1, caps=False)
    return s


# ------------------------------------------------------------------ picture frames


FRAME_PROFILE = [
    (0.0, -0.2), (0.0, -0.27), (0.05, -0.33), (0.1, -0.33), (0.14, -0.3), (0.2, -0.38), (0.34, -0.5), (0.46, -0.53),
    (0.56, -0.49), (0.62, -0.56), (0.7, -0.57), (0.76, -0.51), (0.78, -0.42), (0.78, 0.0),
]


def picture_frame(w: float, h: float):
    def build() -> Sculpt:
        """An ornate gilt frame for a w x h canvas, hung on a wall at z = 0 (the frame's centre
        is the canvas's centre), with corner rosettes and a brass name plaque underneath."""
        s = Sculpt()
        s.mesh("Gilt", GOLD, frame_mesh(w / 2, h / 2, fillet(FRAME_PROFILE, [0, 0.01, 0.03, 0.03, 0.03, 0.04, 0.08, 0.06, 0.03, 0.02, 0.03, 0.03, 0.02, 0], 2)), reflectance=0.18)
        # a dark gilt liner just inside, round the canvas
        s.mesh("GiltDark", GOLD_DARK, frame_mesh(w / 2 - 0.12, h / 2 - 0.12, [(0.0, -0.2), (0.0, -0.24), (0.12, -0.24), (0.12, -0.2)]))
        for sx in (-1, 1):
            for sy in (-1, 1):
                c = (sx * (w / 2 + 0.66), sy * (h / 2 + 0.66), -0.56)
                s.lathe("Gilt", GOLD, fillet([(0, 0), (0.17, 0), (0.13, 0.08), (0.06, 0.12), (0, 0.13)], [0, 0.03, 0.03, 0.02, 0], 2), at=c, R=rot_x(-90), segments=12, reflectance=0.18)
        pw = min(w, 5.0)
        s.box("Plaque", (210, 170, 80), (0, -h / 2 - 1.4, -0.05), (pw / 2, 0.4, 0.04), 0.03, tol=0.01, reflectance=0.2)
        s.anchor("Plaque", (0, -h / 2 - 1.4, -0.095), size=(pw - 0.2, 0.7))
        s.anchor("Canvas", (0, 0, -0.205), size=(w, h))
        return s

    return build


# ------------------------------------------------------------------ security camera


def camera_mount() -> Sculpt:
    """A security camera's wall bracket: a plate on the wall (z = 0) and an arm out to the
    camera's swivel at (0, -0.2, -1.6)."""
    s = Sculpt()
    s.box("Mount", CHARCOAL, (0, 0, -0.08), (0.55, 0.55, 0.08), 0.05, tol=0.01)
    for x in (-0.38, 0.38):
        for y in (-0.38, 0.38):
            s.lathe("Mount", CHARCOAL, [(0, 0), (0.06, 0), (0.06, 0.03), (0, 0.04)], at=(x, y, -0.16), R=rot_x(-90), segments=8)
    s.rope("Mount", CHARCOAL, [(0, 0, -0.15), (0, 0.05, -0.8), (0, 0.0, -1.35), (0, -0.12, -1.55)], 0.11, sides=8, samples=3)
    s.lathe("Mount", CHARCOAL, [(0, -0.14), (0.12, -0.1), (0.15, 0.0), (0.12, 0.1), (0, 0.14)], at=(0, -0.2, -1.6), segments=10)
    return s


def camera_head() -> Sculpt:
    """A security camera's head, swivelling at its origin and looking out along -Z: a white
    body under a sun hood, a black lens and a red light."""
    s = Sculpt()
    s.box("Body", WHITE, (0, -0.15, -0.62), (0.55, 0.5, 1.15), 0.14, tol=0.01)
    s.box("Hood", WHITE, (0, 0.42, -0.78), (0.68, 0.06, 1.38), 0.05, tol=0.01)
    for x in (-0.66, 0.66):
        s.box("Hood", WHITE, (x, 0.18, -1.25), (0.03, 0.26, 0.9), 0.02, tol=0.01)
    s.box("Back", CHARCOAL, (0, -0.15, 0.5), (0.5, 0.45, 0.08), 0.06, tol=0.01)
    s.lathe("Lens", BLACK, fillet([(0, 0), (0.36, 0), (0.36, 0.3), (0.3, 0.34), (0, 0.34)], [0, 0.03, 0.04, 0.02, 0], 2), at=(0, -0.15, -1.74), R=rot_x(-90), segments=16)
    s.lathe("LensGlass", (60, 90, 140), [(0, 0), (0.26, 0), (0.18, 0.06), (0, 0.08)], at=(0, -0.15, -2.07), R=rot_x(-90), segments=16, reflectance=0.4)
    s.lathe("Led", RED, [(0, -0.07), (0.06, -0.04), (0.07, 0), (0.06, 0.04), (0, 0.07)], at=(0.38, 0.18, -1.78), segments=8)
    s.style("Led", material="Neon")
    s.anchor("Led", (0.38, 0.18, -1.78))
    return s


# ------------------------------------------------------------------ gallery spotlights


def spot_yoke() -> Sculpt:
    """A gallery spotlight's ceiling mount: a round plate (its top at y = 0), a stem and a
    U-shaped yoke whose arms hold the can's pivot at (0, -1, 0). Faces -Z."""
    s = Sculpt()
    s.lathe("Mount", CHARCOAL, fillet([(0, -0.12), (0.45, -0.12), (0.45, -0.02), (0.4, 0.0), (0, 0.0)], [0, 0.03, 0.02, 0.01, 0], 2), segments=16)
    s.cyl("Mount", CHARCOAL, (0, -0.1, 0), (0, -0.42, 0), 0.08, r=0.0, tol=0.02)
    s.box("Mount", CHARCOAL, (0, -0.47, 0), (0.86, 0.06, 0.14), 0.03, tol=0.02)
    for x in (-0.82, 0.82):
        s.box("Mount", CHARCOAL, (x, -0.74, 0), (0.05, 0.3, 0.14), 0.02, tol=0.02)
    return s


def spot_can() -> Sculpt:
    """A gallery spotlight's can, pivoting at its origin and shining along -Z: a turned body
    with cooling fins at the back, side pins for the yoke, a rim and a warm lens (anchor Lens)."""
    s = Sculpt()
    turn = rot_x(-90)  # lathe "up" becomes -Z, the way the light shines
    body = [(0, -0.75), (0.34, -0.75), (0.42, -0.64), (0.47, -0.58), (0.47, -0.5), (0.43, -0.47), (0.43, -0.42), (0.47, -0.39), (0.47, -0.31), (0.43, -0.28), (0.47, -0.2), (0.52, 0.68), (0.47, 0.76), (0.42, 0.76), (0.42, 0.66), (0, 0.66)]
    s.lathe("Can", BLACK, body, R=turn, segments=18, crease=50.0, reflectance=0.1)
    s.lathe("Rim", CHROME, [(0.42, 0.7), (0.56, 0.7), (0.56, 0.8), (0.42, 0.8), (0.42, 0.7)], R=turn, segments=18, reflectance=0.3)
    s.lathe("Lens", WARM_LIGHT, [(0, 0.66), (0.43, 0.66), (0.4, 0.72), (0, 0.74)], R=turn, segments=18)
    s.style("Lens", material="Neon")
    for x in (-1, 1):
        s.cyl("Can", BLACK, (x * 0.5, 0, 0), (x * 0.78, 0, 0), 0.09, r=0.02, tol=0.02)
    s.anchor("Lens", (0, 0, -0.76), size=(0.8, 0.8))
    return s


# ------------------------------------------------------------------ info desk and the cleaner's things


def info_desk() -> Sculpt:
    """The information desk: a panelled wooden desk with a marble top, a gold trim band, a navy
    INFORMATION panel, a brochure stand, a monitor, a note, and an office chair behind it.
    9 long; the top is at y = 3.7."""
    s = Sculpt()
    s.box("Kick", BLACK, (0, 0.2, 0.1), (4.3, 0.2, 1.1), 0.03, tol=0.01)
    s.box("Wood", WOOD_DARK, (0, 1.8, 0), (4.5, 1.4, 1.3), 0.06, tol=0.01)
    for x in (-3.4, 3.4):
        s.box("Panels", WOOD, (x, 1.85, -1.32), (0.75, 0.9, 0.04), 0.03, tol=0.01)
        _frame_bars(s, "Panels", WOOD, x, 1.85, -1.33, 0.9, 1.05, 0.07, 0.05, 0.03)
    s.box("Navy", NAVY, (0, 1.95, -1.33), (2.4, 0.85, 0.04), 0.04, tol=0.01)
    _frame_bars(s, "Gold", GOLD, 0, 1.95, -1.35, 2.5, 0.95, 0.06, 0.04, 0.03)
    s.anchor("Sign", (0, 1.95, -1.4), size=(4.4, 1.4))
    s.box("Gold", GOLD, (0, 3.26, 0), (4.56, 0.08, 1.36), 0.04, tol=0.01)
    s.box("Marble", MARBLE, (0, 3.52, -0.02), (4.8, 0.18, 1.6), 0.09, tol=0.01)
    # brochure stand with three brochures
    s.box("Stand", WOOD_LIGHT, (2.8, 3.92, -0.7), (1.0, 0.22, 0.3), 0.04, tol=0.01)
    for i, col in ((-1, SKY), (0, CHEESE), (1, SKY)):
        s.box("Brochure" + ("Y" if i == 0 else "B"), col, (2.8 + i * 0.6, 4.28, -0.72), (0.25, 0.45, 0.03), 0.01, R=rot_x(-14))
    # a monitor facing the chair
    s.box("Monitor", CHARCOAL, (1.4, 4.75, 0.8), (1.1, 0.72, 0.09), 0.06, tol=0.01)
    s.box("Screen", (40, 60, 90), (1.4, 4.78, 0.9), (1.0, 0.62, 0.01), 0.0)
    s.cyl("Monitor", CHARCOAL, (1.4, 3.7, 0.85), (1.4, 4.1, 0.85), 0.08, r=0.0)
    s.box("Monitor", CHARCOAL, (1.4, 3.73, 0.85), (0.4, 0.03, 0.3), 0.02, tol=0.01)
    # a note propped on the desk
    s.box("Note", CREAM, (-0.6, 4.3, -0.2), (1.1, 0.7, 0.01), 0.0, R=rot_x(-15))
    s.anchor("Note", (-0.6, 4.3 + 0.0026, -0.2 - 0.012), look=(0, math.sin(math.radians(15)), -math.cos(math.radians(15))), size=(2.0, 1.25))
    # the chair, behind the desk, facing it
    cz = 2.6
    s.box("Chair", NAVY, (0, 2.02, cz), (0.95, 0.16, 0.9), 0.14, tol=0.01)
    s.box("Chair", NAVY, (0, 3.3, cz + 0.95), (0.9, 1.0, 0.14), 0.14, R=rot_x(-8), tol=0.01)
    s.box("ChairMetal", CHARCOAL, (0, 2.2, cz + 0.88), (0.1, 0.5, 0.05), 0.03, tol=0.01)
    s.cyl("ChairMetal", CHROME, (0, 0.45, cz), (0, 1.88, cz), 0.09, r=0.0, tol=0.02, reflectance=0.2)
    for k in range(5):
        a = math.radians(90 + k * 72)
        tip = (0.85 * math.cos(a), 0.32, cz + 0.85 * math.sin(a))
        s.tube("ChairMetal", CHARCOAL, (0, 0.45, cz), tip, 0.07, tol=0.02)
        s.lathe("ChairMetal", BLACK, [(0, -0.13), (0.11, -0.09), (0.13, 0), (0.11, 0.09), (0, 0.13)], at=(tip[0], 0.13, tip[2]), R=rot_z(90), segments=8)
    return s


def _warning_triangle(cx: float, cy: float, R: float):
    """A caution triangle (outline and exclamation mark) as 2D outlines with holes."""
    from shapely.geometry import Polygon

    tri = Polygon([(cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a))) for a in (90, 210, 330)])
    outer = tri.buffer(0.035, quad_segs=3)
    inner = tri.buffer(-0.075, join_style="mitre")
    shapes = [(list(outer.exterior.coords)[:-1], [list(inner.exterior.coords)[:-1]])]
    shapes.append((rounded_rect(0.032, 0.08, 0.03, 3, cx, cy + 0.1), []))
    shapes.append((circle(cx, cy - 0.07, 0.035, 10), []))
    return shapes


def wet_floor_sign() -> Sculpt:
    """A yellow A-frame CAUTION sign: two boards hinged at the top with a carry handle cut
    through, a black warning triangle printed on each, and room underneath it for the words."""
    s = Sculpt()
    board = rounded_rect(0.8, 1.3, 0.25, 6)
    hole = rounded_rect(0.28, 0.1, 0.09, 4, cy=1.05)
    for sz in (-1, 1):
        # each board leans in so the two meet at the hinge and stand apart at the floor
        R = rot_x(-sz * 14)
        t = np.array([0.0, 1.28, sz * 0.32])
        s.mesh("Board", STRIPE, rounded_prism(board, -0.05, 0.05, 0.03, holes=[hole], R=R, t=t, segments=8).mesh())
        z0, z1 = (0.045, 0.058) if sz > 0 else (-0.058, -0.045)
        for outline, holes in _warning_triangle(0.0, 0.45, 0.42):
            s.mesh("Print", BLACK, extrude_mesh(outline, z0, z1, holes, R=R, t=t))
        look = R @ np.array([0.0, 0.0, float(sz)])
        c = R @ np.array([0.0, -0.47, 0.0]) + t + look * 0.06
        s.anchor("Face" + ("Back" if sz > 0 else "Front"), tuple(c), look=tuple(look), up=tuple(R @ np.array([0.0, 1.0, 0.0])), size=(1.45, 1.25))
    s.cyl("Hinge", BLACK, (-0.62, 2.53, 0.0), (0.62, 2.53, 0.0), 0.05, r=0.0, tol=0.02)
    return s


def mop_bucket() -> Sculpt:
    """A yellow mop bucket on castors: murky water, a grey wringer press clamped on one end with
    its lever, and a string mop standing in the other end."""
    s = Sculpt()
    bucket = rounded_prism(rounded_rect(0.95, 0.72, 0.3, 6), 0.0, 1.3, 0.06, R=rot_x(-90), t=(0, 0.28, 0), segments=8)
    inner = rounded_prism(rounded_rect(0.87, 0.64, 0.26, 6), 0.1, 1.4, 0.04, R=rot_x(-90), t=(0, 0.28, 0), segments=6)
    s.mesh("Bucket", STRIPE, (bucket - inner).mesh())
    # a lip round the rim
    lip = rounded_prism(rounded_rect(0.99, 0.76, 0.32, 6), 1.5, 1.6, 0.04, holes=[rounded_rect(0.87, 0.64, 0.26, 6)], R=rot_x(-90), t=(0, 0, 0), segments=6)
    s.mesh("Bucket", STRIPE, lip.mesh())
    s.box("Water", (150, 170, 120), (0, 1.0, 0), (0.86, 0.02, 0.63), 0.0)
    # the wringer: a tapered press box (wide at the top) sitting in the +x end
    press_side = [(-0.3, 1.2), (0.3, 1.2), (0.42, 2.0), (-0.42, 2.0)]
    press = rounded_prism(press_side, -0.62, 0.62, 0.05, R=np.eye(3), t=(0.5, 0, 0), segments=6)
    press = press - Solid.of(extrude_mesh(rounded_rect(0.26, 0.5, 0.08, 3), 1.6, 2.2, R=rot_x(-90), t=(0.5, 0.0, 0.0)))
    s.mesh("Wringer", STEEL, press.mesh(), reflectance=0.1)
    s.box("Wringer", CHARCOAL, (0.5, 1.62, 0), (0.25, 0.03, 0.49), 0.02, tol=0.02)
    # the lever: hinged on the press, rising up and back, with a black grip
    s.cyl("Lever", STEEL, (0.88, 1.9, -0.5), (0.88, 1.9, 0.5), 0.05, r=0.0, tol=0.02)
    s.rope("Lever", STEEL, [(0.88, 1.9, 0.0), (1.0, 2.5, 0.0), (1.05, 3.2, 0.0)], 0.05, sides=6, samples=2)
    s.tube("Grip", BLACK, (1.05, 3.2, -0.22), (1.05, 3.2, 0.22), 0.07, tol=0.02)
    for x in (-0.75, 0.75):
        for z in (-0.5, 0.5):
            s.lathe("Castors", BLACK, [(0, -0.14), (0.12, -0.1), (0.14, 0.0), (0.12, 0.1), (0, 0.14)], at=(x, 0.14, z), R=rot_z(90), segments=10)
            s.box("Castors", CHARCOAL, (x, 0.3, z), (0.08, 0.04, 0.12), 0.02, tol=0.02)
    # the mop: a wooden handle leaning out, a head of strings down in the water
    s.cyl("Mop", WOOD_LIGHT, (-0.4, 1.3, 0.1), (-0.05, 5.6, 0.3), 0.07, r=0.03, tol=0.02)
    s.lathe("Mop", STEEL, [(0, 1.15), (0.12, 1.15), (0.12, 1.4), (0.08, 1.47), (0, 1.47)], at=(-0.4, 0.0, 0.1), segments=10)
    rng = np.random.default_rng(4)
    for k in range(12):
        a = 2 * math.pi * k / 12
        p0 = (-0.4 + 0.08 * math.cos(a), 1.18, 0.1 + 0.08 * math.sin(a))
        p1 = (-0.4 + 0.28 * math.cos(a) + rng.uniform(-0.04, 0.04), 1.04, 0.1 + 0.26 * math.sin(a))
        p2 = (-0.4 + 0.42 * math.cos(a) + rng.uniform(-0.06, 0.04), 0.99, 0.1 + 0.4 * math.sin(a))
        s.rope("Strings", (236, 232, 220), [p0, p1, p2], 0.045, sides=4, samples=2)
    return s


MODELS = {
    "DisplayCase": display_case,
    "CheeseGrater": cheese_grater,
    "Mousetrap": mousetrap,
    "AncientCracker": ancient_cracker,
    "Chandelier": chandelier,
    "Palm": palm,
    "Frame5x6": picture_frame(5, 6),
    "Frame6x5": picture_frame(6, 5),
    "Frame5x5": picture_frame(5, 5),
    "Frame8x4": picture_frame(8, 4),
    "Frame7x9": picture_frame(7, 9),
    "SpotYoke": spot_yoke,
    "SpotCan": spot_can,
    "CameraMount": camera_mount,
    "CameraHead": camera_head,
    "InfoDesk": info_desk,
    "WetFloorSign": wet_floor_sign,
    "MopBucket": mop_bucket,
}
