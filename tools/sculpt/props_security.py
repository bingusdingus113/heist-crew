"""The Security Room and the laser corridor, sculpted: the guards' desk with its wall of six CRT
monitors, the guard's taped-up chair, Gary's donut box, THE camera switch and its lever, the key
cabinet, the water cooler, the tube lights, the "days without a heist" board and the steel
door; then the laser emitters and their wall mounts, the laser control panel, the alarm
beacon brackets, the hazard stripes and the cellar ladder.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise. Things fixed to a
wall have their back on the wall at z = 0 and stick out toward -Z. (Seen from the front, a
model's +X side is on the viewer's left.)
"""

from __future__ import annotations

import math

import numpy as np
from shapely.geometry import Polygon

from csg import Solid, circle, extrude_mesh, rounded_prism, rounded_rect
from mesher import Mesh, box_mesh, lathe_mesh, merge
from model import Sculpt
from palette import BLACK, BRASS, CHARCOAL, CHROME, CREAM, NAVY, RED, STEEL, STRIPE, WHITE
from props_staff import FRONT, _ball, _box, _handle, _pill, _rod, _turned
from props_stinky import _hoop
from sdf import fillet, rot_x, rot_y, rot_z

DESK_STEEL = (122, 134, 130)
DESK_STEEL_DARK = (98, 108, 106)
LAMINATE = (196, 166, 124)
CRT = (206, 200, 182)
CRT_DARK = (172, 168, 152)
CRT_BACK = (156, 152, 136)
SCREEN_GLASS = (22, 36, 46)
RACK = (70, 74, 82)
LED_GREEN = (80, 255, 120)
KEYCAP = (226, 222, 206)
KEYCAP_DARK = (180, 176, 160)
CHAIR = NAVY
CHAIR_DARK = (30, 40, 72)
TAPE = (176, 180, 184)
CARDBOARD_PINK = (240, 140, 176)
CARDBOARD_INNER = (236, 196, 206)
DOUGH = (214, 160, 100)
DOUGH_DARK = (190, 132, 76)
ICING = ((240, 120, 160), (96, 58, 40), (250, 244, 236))
SPRINKLES = ((230, 60, 60), (250, 210, 60), (70, 140, 230), (250, 250, 250), (90, 190, 90))
SWITCH_BOX = (110, 120, 130)
SWITCH_DOOR = (118, 128, 138)
WOOD = (120, 82, 52)
FELT = (56, 96, 70)
COOLER = (236, 236, 232)
BOTTLE = (170, 210, 236)
WATER = (90, 160, 220)
TUBE = (240, 248, 255)
FITTING = (226, 228, 230)
BOARD = (240, 240, 236)
HEADER_GREEN = (40, 130, 70)
TILE = (30, 34, 38)
DOOR_STEEL = (120, 130, 140)
LASER_RED = (255, 40, 40)
EMITTER = (40, 42, 48)
PANEL = (86, 92, 104)
NOTE_YELLOW = (252, 232, 120)


def _block(c, half, R=None) -> Mesh:
    """A sharp-edged box: 12 triangles."""
    return box_mesh(np.asarray(c, dtype=np.float64), np.asarray(half, dtype=np.float64), 0.0, R)


def _frustum(z0: float, h0, z1: float, h1, c0, c1) -> Mesh:
    """A flat-shaded box that tapers from a rectangle (half sizes h0, centred on c0 = (x, y)) at
    z0 to another (h1 round c1) at z1: the back of a CRT."""
    corners = []
    for z, (hx, hy), (cx, cy) in ((z0, h0, c0), (z1, h1, c1)):
        corners.append([(cx - hx, cy - hy, z), (cx + hx, cy - hy, z), (cx + hx, cy + hy, z), (cx - hx, cy + hy, z)])
    a, b = corners
    quads = [a[::-1], b, [a[0], a[1], b[1], b[0]], [a[1], a[2], b[2], b[1]], [a[2], a[3], b[3], b[2]], [a[3], a[0], b[0], b[3]]]
    verts, norms, faces = [], [], []
    centre = np.mean(np.asarray(a + b, dtype=np.float64), axis=0)
    for q in quads:
        q = np.asarray(q, dtype=np.float64)
        n = np.cross(q[1] - q[0], q[2] - q[0])
        if np.linalg.norm(n) < 1e-12:
            n = np.cross(q[2] - q[1], q[3] - q[1])
        n /= np.linalg.norm(n)
        if float(n @ (q.mean(axis=0) - centre)) < 0:
            q = q[::-1]
            n = -n
        k = len(verts)
        verts.extend(q)
        norms.extend([n] * 4)
        faces.extend([(k, k + 1, k + 2), (k, k + 2, k + 3)])
    return Mesh(np.asarray(verts, dtype=np.float32), np.asarray(faces, dtype=np.int64), np.asarray(norms, dtype=np.float32))


def _scale_all(s: Sculpt, k: float):
    """Shrinks or grows a finished model of ready-made meshes (and its anchors) about its
    origin."""
    for part in s.parts.values():
        for piece in part.pieces:
            piece.mesh = Mesh((piece.mesh.verts * k).astype(piece.mesh.verts.dtype), piece.mesh.faces, piece.mesh.normals)
    for a in s.anchors.values():
        a["pos"] = [x * k for x in a["pos"]]
        if "size" in a:
            a["size"] = [x * k for x in a["size"]]


def _stripes(hx: float, hy: float, width: float, gap: float, slant: float, cx: float = 0.0, cy: float = 0.0):
    """Slanted hazard stripes clipped to a hx-by-hy (half size) rectangle: a list of outlines."""
    band = Polygon([(cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy)])
    out = []
    x = cx - hx - 2 * hy * slant - width
    while x < cx + hx + width:
        p = Polygon([(x, cy - hy), (x + width, cy - hy), (x + width + 2 * hy * slant, cy + hy), (x + 2 * hy * slant, cy + hy)])
        q = band.intersection(p)
        if not q.is_empty and q.area > 1e-4 and q.geom_type == "Polygon":
            out.append([(float(u), float(v)) for u, v in list(q.exterior.coords)[:-1]])
        x += width + gap
    return out


# ------------------------------------------------------------------ the guards' desk


def _crt(s: Sculpt, k: int, cx: float, cy: float, dark: bool):
    """A chunky CRT monitor, its screen's middle at (cx, cy), its front at z = -0.2."""
    part, colour = ("CasingDark", CRT_DARK) if dark else ("Casing", CRT)
    s.mesh(part, colour, rounded_prism(rounded_rect(1.32, 0.98, 0.16, 4), -0.2, 0.25, 0.05, holes=[rounded_rect(1.1, 0.76, 0.1, 4)], t=(cx, cy, 0), segments=6).mesh())
    s.mesh("CrtBack", CRT_BACK, _frustum(0.2, (1.22, 0.9), 1.45, (0.74, 0.58), (cx, cy), (cx, cy - 0.12)))
    s.mesh("Glass", SCREEN_GLASS, _block((cx, cy, -0.1), (1.12, 0.78, 0.05)))
    s.style("Glass", reflectance=0.15)
    s.anchor(f"Screen{k}", (cx, cy, -0.158), size=(2.16, 1.48))
    # the buttons and the power light along the bottom of the bezel (on the viewer's right)
    for i in range(3):
        s.box("Buttons", CRT_BACK, (cx - 0.55 - i * 0.16, cy - 0.88, -0.215), (0.05, 0.03, 0.02), 0.0)
    s.mesh("Led", LED_GREEN, _block((cx - 1.08, cy - 0.88, -0.212), (0.03, 0.03, 0.015)))
    s.box("Badge", CHROME, (cx + 0.6, cy - 0.88, -0.208), (0.2, 0.035, 0.01), 0.0)
    # the tilt-and-swivel foot
    s.lathe("Foot", CRT_BACK, [(0, 0), (0.62, 0), (0.6, 0.06), (0.45, 0.12), (0, 0.12)], at=(cx, cy - 1.1, 0.55), segments=16)


def security_desk() -> Sculpt:
    """The guards' desk, 11 long (x), 4 deep (z from -2.4 to 1.6), its top at 3.1 and its
    back (+Z) against the wall: a steel desk with a laminate top, drawers on one side and a cupboard on the other; on
    it a steel rack of six CRT monitors in two rows (anchors Screen1 to Screen6: the top row
    then the bottom row, each left to right as you face them), a beige keyboard, a desk phone on
    its curly cord and a clipboard of guard log (anchor Log)."""
    s = Sculpt()
    s.box("Laminate", LAMINATE, (0, 3.04, -0.4), (5.5, 0.06, 2.0), 0.03, tol=0.02)
    s.box("SteelDark", DESK_STEEL_DARK, (0, 2.94, -0.38), (5.42, 0.05, 1.92), 0.02, tol=0.02)
    for sx in (-1, 1):
        x = sx * 4.0
        s.box("Steel", DESK_STEEL, (x, 1.46, -0.37), (1.4, 1.44, 1.87), 0.03, tol=0.02)
        s.box("SteelDark", DESK_STEEL_DARK, (x, 0.08, -0.4), (1.36, 0.08, 1.8), 0.0)
    # drawers on the -X pedestal (the viewer's right)
    for y0, y1 in ((0.3, 1.2), (1.3, 2.05), (2.15, 2.85)):
        yc = (y0 + y1) / 2
        s.box("Drawers", DESK_STEEL, (-4.0, yc, -2.26), (1.3, (y1 - y0) / 2 - 0.02, 0.03), 0.02, tol=0.02)
        _handle(s, "Handles", (-4.45, yc + 0.1), (-3.55, yc + 0.1), -2.29, 0.03, 0.08)
    # a cupboard on the +X pedestal
    s.box("Drawers", DESK_STEEL, (4.0, 1.55, -2.26), (1.3, 1.25, 0.03), 0.02, tol=0.02)
    _handle(s, "Handles", (3.0, 1.2), (3.0, 1.9), -2.29, 0.03, 0.08)
    s.box("Steel", DESK_STEEL, (0, 1.75, 1.35), (2.62, 1.15, 0.05), 0.02, tol=0.02)
    # the monitor rack
    for sx in (-1, 1):
        for z in (-0.3, 1.45):
            s.box("Rack", RACK, (sx * 4.62, 5.45, z), (0.07, 2.35, 0.07), 0.02, tol=0.02)
    for y in (5.3, 7.75):
        s.box("Rack", RACK, (0, y, 0.58), (4.7, 0.05, 0.95), 0.02, tol=0.02)
        s.box("Rack", RACK, (0, y - 0.1, -0.33), (4.7, 0.06, 0.03), 0.0)
    cols = (3.0, 0.0, -3.0)
    k = 0
    for row, cy in enumerate((6.47, 4.32)):
        for i, cx in enumerate(cols):
            k += 1
            _crt(s, k, cx, cy, (i + row) % 2 == 1)
    # the keyboard
    kb = (0.0, 3.1, -1.45)
    s.box("Keyboard", CRT, (kb[0], kb[1] + 0.06, kb[2]), (1.55, 0.06, 0.5), 0.03, tol=0.02)
    for r in range(4):
        n = 13 - (r % 2)
        for c in range(n):
            x = kb[0] + 1.32 - c * 0.215 - (r % 2) * 0.1
            s.mesh("Keys" if (c + r) % 5 else "KeysDark", KEYCAP if (c + r) % 5 else KEYCAP_DARK, _block((x, kb[1] + 0.15, kb[2] + 0.3 - r * 0.19), (0.085, 0.035, 0.075)))
    s.mesh("Keys", KEYCAP, _block((kb[0], kb[1] + 0.15, kb[2] - 0.43), (0.6, 0.035, 0.07)))
    s.rope("Cable", CHARCOAL, [(kb[0], kb[1] + 0.08, kb[2] + 0.5), (kb[0] + 0.2, kb[1] + 0.05, kb[2] + 0.9), (kb[0] + 0.5, kb[1] + 0.05, -0.3)], 0.03, sides=5, samples=3)
    # the desk phone, its handset on its cradle and its curly cord
    ph = np.array([-4.3, 3.1, -1.5])
    s.box("Phone", CRT, tuple(ph + (0, 0.13, 0)), (0.45, 0.13, 0.4), 0.06, tol=0.02)
    s.mesh("Phone", CRT, _pill(tuple(ph + (-0.38, 0.34, 0.12)), tuple(ph + (0.38, 0.34, 0.12)), 0.09, 8))
    for sx in (-1, 1):
        s.mesh("Phone", CRT, _ball(ph + (sx * 0.42, 0.33, 0.12), 0.13))
    for r in range(3):
        for c in range(3):
            s.mesh("KeysDark", KEYCAP_DARK, _block(tuple(ph + (0.15 - c * 0.15, 0.27, -0.3 + r * 0.1)), (0.05, 0.02, 0.035)))
    coil = []
    for i in range(40):
        t = i / 39
        base = ph + np.array([0.42 + 0.3 * t, 0.3 - 0.25 * t, 0.15 + 0.2 * t])
        a = t * 2 * math.pi * 9
        coil.append(tuple(base + np.array([0.0, 0.035 * math.cos(a), 0.035 * math.sin(a)])))
    s.rope("Cable", CHARCOAL, coil, 0.012, sides=4, samples=1)
    # the clipboard of guard log
    cb = np.array([-2.25, 3.1, -1.55])
    Rc = rot_y(12)
    s.mesh("Clipboard", (150, 104, 62), _turned(_block((0, 0.012, 0), (0.45, 0.012, 0.6)), Rc, cb))
    s.mesh("Paper", WHITE, _turned(_block((0, 0.027, 0.03), (0.4, 0.004, 0.55)), Rc, cb))
    s.mesh("Clip", CHROME, _turned(_block((0, 0.04, 0.55), (0.18, 0.02, 0.06)), Rc, cb))
    s.anchor("Log", tuple(Rc @ np.array([0, 0.032, -0.02]) + cb), look=(0, 1, 0), up=tuple(Rc @ np.array([0, 0, 1.0])), size=(0.76, 0.95))
    return s


# ------------------------------------------------------------------ the guard's chair


def guard_chair() -> Sculpt:
    """A worn swivel office chair facing -Z: a five-star base on castors, a gas lift, a navy
    seat (its top at 2.05) patched with a cross of grey tape, a reclined backrest on a steel
    spine and two armrests."""
    s = Sculpt()
    for k in range(5):
        a = math.radians(k * 72 + 18)
        d = np.array([math.cos(a), 0, math.sin(a)])
        tip = d * 1.0 + np.array([0, 0.3, 0])
        s.mesh("Base", CHARCOAL, _pill((0, 0.36, 0), tuple(tip), 0.08, 6))
        s.mesh("Castors", BLACK, _rod(tuple(tip + np.array([0, -0.06, 0])), tuple(tip + np.array([0, -0.12, 0])), 0.03, 5))
        w = tip + np.array([0, -0.2, 0])
        side = np.array([-d[2], 0, d[0]])
        s.mesh("Castors", BLACK, _rod(tuple(w - side * 0.07), tuple(w + side * 0.07), 0.11, 10))
    s.lathe("Base", CHARCOAL, [(0, 0.28), (0.22, 0.28), (0.2, 0.45), (0, 0.48)], segments=10)
    s.lathe("Lift", CHROME, [(0, 0.4), (0.09, 0.4), (0.09, 1.25), (0, 1.25)], segments=10, reflectance=0.2)
    s.lathe("Base", CHARCOAL, [(0, 1.0), (0.13, 1.0), (0.13, 1.6), (0, 1.6)], segments=10)
    s.box("Base", CHARCOAL, (0, 1.62, 0.05), (0.45, 0.06, 0.5), 0.03, tol=0.02)
    seat = rounded_prism(rounded_rect(1.0, 0.95, 0.35, 5), 0.0, 0.4, 0.14, R=rot_x(-90), t=(0, 1.65, 0), segments=8)
    s.mesh("Seat", CHAIR, seat.mesh())
    for ang in (35, -35):
        Rt = rot_y(ang)
        s.mesh("Tape", TAPE, _turned(_block((0, 0, 0), (0.62, 0.006, 0.09)), Rt, (0.05, 2.052, -0.1)))
    # the backrest, reclined a little, on its spine
    Rb = rot_x(-10)
    back = rounded_prism(rounded_rect(0.92, 1.0, 0.38, 5), -0.17, 0.17, 0.12, segments=8)
    s.mesh("Back", CHAIR_DARK, _turned(back.mesh(), Rb, (0, 3.45, 1.05)))
    s.rope("Spine", CHARCOAL, [(0, 1.7, 0.6), (0, 1.75, 1.1), (0, 2.2, 1.28), (0, 2.8, 1.3)], 0.08, sides=6, samples=4)
    for sx in (-1, 1):
        s.mesh("Arms", CHARCOAL, _rod((sx * 1.0, 1.7, 0.1), (sx * 1.08, 2.7, 0.1), 0.06, 6))
        s.mesh("Arms", CHARCOAL, _pill((sx * 1.08, 2.76, -0.45), (sx * 1.08, 2.76, 0.5), 0.1, 8))
    return s


# ------------------------------------------------------------------ Gary's donuts


def _donut(s: Sculpt, c, icing: int | None, rng, bite: bool = False):
    c = np.asarray(c, dtype=np.float64)
    # a ring with a flattish bottom, so it sits down
    arc = [(0.24 + 0.13 * math.cos(t), 0.13 + 0.13 * math.sin(t)) for t in np.linspace(math.radians(-50), math.radians(230), 13)]
    prof = [(0.16, 0.0), (0.32, 0.0)] + arc + [(0.16, 0.0)]
    ring = lathe_mesh(prof, 18, None, c, 60.0)
    if bite:
        solid = Solid.of(ring)
        for off in ((0.34, 0.14, -0.2), (0.22, 0.14, -0.32)):
            solid = solid - Solid.of(lathe_mesh([(0, -0.16), (0.11, -0.11), (0.16, 0), (0.11, 0.11), (0, 0.16)], 10, None, c + np.array(off), 80.0))
        ring = solid.mesh()
    s.mesh("Dough", DOUGH, ring)
    if icing is None:
        return
    top = [(0.24 + 0.145 * math.cos(t), 0.13 + 0.145 * math.sin(t)) for t in np.linspace(-0.35, math.pi + 0.35, 11)]
    s.lathe(f"Icing{icing}", ICING[icing], top, at=tuple(c), segments=18)
    if icing != 1:
        for _ in range(12):
            a = rng.uniform(0, 2 * math.pi)
            r = rng.uniform(0.16, 0.33)
            y = 0.13 + math.sqrt(max(0.145 ** 2 - (r - 0.24) ** 2, 0.0)) + 0.004
            p = c + np.array([r * math.cos(a), y, r * math.sin(a)])
            b = rng.uniform(0, math.pi)
            d = np.array([math.cos(b), 0.0, math.sin(b)]) * 0.035
            k = int(rng.integers(0, len(SPRINKLES)))
            s.mesh(f"Sprinkle{k}", SPRINKLES[k], _rod(tuple(p - d), tuple(p + d), 0.012, 4))


def donut_box() -> Sculpt:
    """Gary's box of donuts, 1.9 by 1.45 and 0.36 deep, its lid flung open on its back hinge
    (anchor Lid on its inside face): two iced donuts with sprinkles, one chocolate, one with
    bites out of it, two empty places and crumbs."""
    s = Sculpt()
    rng = np.random.default_rng(3)
    s.box("Box", CARDBOARD_PINK, (0, 0.015, 0), (1.2, 0.015, 0.9), 0.0)
    for z in (-0.89, 0.89):
        s.box("Box", CARDBOARD_PINK, (0, 0.24, z), (1.2, 0.21, 0.01), 0.0)
    for x in (-1.19, 1.19):
        s.box("Box", CARDBOARD_PINK, (x, 0.24, 0), (0.01, 0.21, 0.88), 0.0)
    s.box("Inside", CARDBOARD_INNER, (0, 0.033, 0), (1.17, 0.003, 0.87), 0.0)
    hinge = np.array([0.0, 0.45, 0.9])
    Rl = rot_x(110)
    s.mesh("Box", CARDBOARD_PINK, _turned(_block((0, 0, -0.9), (1.2, 0.012, 0.9)), Rl, hinge))
    s.mesh("Inside", CARDBOARD_INNER, _turned(_block((0, -0.014, -0.9), (1.14, 0.002, 0.84)), Rl, hinge))
    s.mesh("Grease", (214, 150, 150), _turned(extrude_mesh(circle(0.55, -0.4, 0.16, 12), 0.0, 0.002, R=rot_x(90)), Rl, hinge + Rl @ np.array([0, -0.016, -0.9])))
    face = hinge + Rl @ np.array([0, -0.021, -0.95])
    s.anchor("Lid", tuple(face), look=tuple(Rl @ np.array([0, -1.0, 0])), up=tuple(Rl @ np.array([0, 0, -1.0])), size=(2.0, 1.2))
    _donut(s, (0.75, 0.035, -0.42), 0, rng)
    _donut(s, (0.0, 0.035, -0.42), 1, rng)
    _donut(s, (0.75, 0.035, 0.42), 2, rng)
    _donut(s, (-0.72, 0.035, 0.4), None, rng, bite=True)
    for _ in range(10):
        p = np.array([rng.uniform(-1.05, 0.2), 0.045, rng.uniform(-0.8, 0.0)])
        s.mesh("Crumbs", DOUGH_DARK, lathe_mesh([(0, -0.02), (0.03, 0), (0, 0.025)], 4, rot_y(float(rng.uniform(0, 90))), p, 80.0))
    _scale_all(s, 0.8)
    return s


# ------------------------------------------------------------------ THE camera switch


def camera_switch() -> Sculpt:
    """The cameras' master switch on a wall: a steel cabinet 3.4 wide and 4.4 tall (its middle
    at y = 0, 0.84 deep) with a hazard band, a label plate (anchor Label), an ON/OFF plate
    (anchors On and Off), the slot the lever works in (the lever is SwitchLever, pivoting at
    (-0.4, -0.5, -0.86)), a status lamp (part Lamp, recolour it), a conduit up to the beams
    (7.95 above the middle) and a sticky note (anchor Note)."""
    s = Sculpt()
    s.mesh("Cabinet", SWITCH_BOX, rounded_prism(rounded_rect(1.7, 2.2, 0.15, 4), -0.8, 0.0, 0.05, segments=6).mesh())
    s.mesh("Door", SWITCH_DOOR, rounded_prism(rounded_rect(1.6, 2.1, 0.12, 4), -0.845, -0.78, 0.02, segments=4).mesh())
    for y in (-1.5, 1.5):
        s.mesh("Hinges", CHARCOAL, _rod((1.66, y - 0.3, -0.82), (1.66, y + 0.3, -0.82), 0.05, 8))
    s.box("BandBlack", BLACK, (0, 1.78, -0.85), (1.5, 0.2, 0.006), 0.0)
    for poly in _stripes(1.5, 0.2, 0.18, 0.18, 0.9, 0.0, 1.78):
        s.mesh("Stripes", STRIPE, extrude_mesh(poly, -0.862, -0.855))
    s.box("Plate", STRIPE, (-0.25, 1.2, -0.855), (1.05, 0.28, 0.012), 0.0)
    s.anchor("Label", (-0.25, 1.2, -0.869), size=(2.0, 0.5))
    s.box("OnOff", WHITE, (1.0, -0.5, -0.855), (0.45, 1.15, 0.012), 0.0)
    s.anchor("On", (1.0, 0.3, -0.869), size=(0.8, 0.5))
    s.anchor("Off", (1.0, -1.3, -0.869), size=(0.8, 0.5))
    # the slot and its chrome surround
    s.box("Slot", BLACK, (-0.4, -0.5, -0.85), (0.1, 1.12, 0.01), 0.0)
    s.mesh("Chrome", CHROME, extrude_mesh(rounded_rect(0.2, 1.22, 0.06, 3, -0.4, -0.5), -0.865, -0.85, holes=[rounded_rect(0.1, 1.12, 0.03, 3, -0.4, -0.5)]))
    # the status lamp
    s.lathe("Chrome", CHROME, [(0, 0), (0.16, 0), (0.16, 0.05), (0.12, 0.08), (0, 0.08)], at=(1.25, 1.2, -0.85), R=FRONT, segments=14, reflectance=0.25)
    s.lathe("Lamp", LED_GREEN, [(0, 0), (0.11, 0), (0.1, 0.06), (0.06, 0.1), (0, 0.11)], at=(1.25, 1.2, -0.93), R=FRONT, segments=12)
    s.style("Lamp", material="Neon")
    # the conduit up to the beams
    s.box("Cabinet", SWITCH_BOX, (0.9, 2.3, -0.3), (0.2, 0.12, 0.2), 0.03, tol=0.02)
    s.mesh("Conduit", STEEL, _rod((0.9, 2.4, -0.3), (0.9, 7.95, -0.3), 0.1, 10))
    for y in (3.6, 5.4, 7.2):
        s.box("Conduit", STEEL, (0.9, y, -0.15), (0.16, 0.06, 0.15), 0.0)
    # Gary's sticky note
    Rn = rot_z(-8)
    s.mesh("Note", NOTE_YELLOW, _turned(_block((0, 0, 0), (0.36, 0.34, 0.004)), Rn, (-1.15, -1.62, -0.852)))
    s.anchor("Note", tuple(np.array([-1.15, -1.62, -0.857])), up=tuple(Rn @ np.array([0, 1.0, 0])), size=(0.66, 0.62))
    return s


def switch_lever() -> Sculpt:
    """The camera switch's lever, pivoting about the X axis at its origin: a chrome hub, a steel
    arm along +Y and a red knob at y = 1.9. Tilt it toward -Z for ON and down for OFF."""
    s = Sculpt()
    s.mesh("Hub", CHROME, _rod((-0.2, 0, 0), (0.2, 0, 0), 0.16, 12))
    for x in (-0.21, 0.21):
        s.lathe("Hub", CHROME, [(0, 0), (0.1, 0), (0.08, 0.04), (0, 0.05)], at=(x, 0, 0), R=rot_z(-90 if x > 0 else 90), segments=10)
    s.mesh("Arm", STEEL, _pill((0, 0.0, 0), (0, 1.65, 0), 0.07, 8))
    s.lathe("Collar", BLACK, [(0, 1.55), (0.1, 1.55), (0.1, 1.7), (0, 1.7)], segments=10)
    s.lathe("Knob", RED, fillet([(0, 1.62), (0.18, 1.66), (0.27, 1.85), (0.25, 2.02), (0.15, 2.14), (0, 2.17)], [0, 0.04, 0.08, 0.06, 0.04, 0], 3), segments=16, reflectance=0.1)
    return s


# ------------------------------------------------------------------ key cabinet


def key_cabinet() -> Sculpt:
    """A wooden key cabinet on a wall, 2.6 wide and 2.4 tall (its middle at y = 0, 0.5 deep),
    its glass door standing open on the +X side: green felt inside, two rows of four brass
    hooks with keys on paper tags (one tag red, one hook empty) and a brass plate on top
    (anchor Label)."""
    s = Sculpt()
    rng = np.random.default_rng(2)
    shell = _box((0, 0, -0.25), (1.3, 1.2, 0.25), 0.04) - _box((0, 0, -0.35), (1.18, 1.08, 0.3), 0.02)
    s.mesh("Wood", WOOD, shell.mesh())
    s.box("Felt", FELT, (0, 0, -0.06), (1.18, 1.08, 0.01), 0.0)
    k = 0
    for row, y in enumerate((0.45, -0.45)):
        for col in range(4):
            x = 0.84 - col * 0.56
            k += 1
            s.mesh("Hooks", BRASS, _rod((x, y + 0.3, -0.07), (x, y + 0.3, -0.24), 0.025, 5))
            s.mesh("Hooks", BRASS, _rod((x, y + 0.3, -0.24), (x, y + 0.36, -0.26), 0.022, 5))
            if k == 6:
                continue  # this one's key is missing
            # the key hangs off the hook: its bow round the hook, the blade down
            z = -0.2
            _hoop(s, "Keys", BRASS, (x, y + 0.22, z), 0.07, 0.018, R=rot_x(90), segments=10, sides=4)
            s.mesh("Keys", BRASS, _rod((x, y + 0.15, z), (x, y - 0.17, z), 0.025, 5))
            s.box("Keys", BRASS, (x + 0.04, y - 0.12, z), (0.04, 0.05, 0.012), 0.0)
            tag = "TagRed" if k == 3 else "Tags"
            tc = RED if k == 3 else CREAM
            ang = float(rng.uniform(-12, 12))
            s.rope("String", (200, 196, 180), [(x, y + 0.2, z - 0.01), (x - 0.12, y + 0.05, z - 0.03), (x - 0.16, y - 0.1, z - 0.03)], 0.008, sides=3, samples=2)
            s.mesh(tag, tc, _turned(_block((0, -0.12, 0), (0.09, 0.13, 0.004)), rot_z(ang), (x - 0.16, y - 0.08, z - 0.035)))
    # the glass door, open 35 degrees on its hinges at the +X side
    hinge = np.array([1.3, 0.0, -0.5])
    Rd = rot_y(-35)
    frame = extrude_mesh(rounded_rect(1.3, 1.2, 0.02, 2, -1.3, 0.0), -0.04, 0.0, holes=[rounded_rect(1.18, 1.08, 0.01, 2, -1.3, 0.0)])
    s.mesh("Wood", WOOD, _turned(frame, Rd, hinge))
    s.mesh("Glass", (190, 220, 235), _turned(_block((-1.3, 0, -0.02), (1.19, 1.09, 0.008)), Rd, hinge))
    s.style("Glass", transparency=0.65, material="Glass")
    s.mesh("Hooks", BRASS, _turned(_ball((-2.45, 0.0, -0.08), 0.05), Rd, hinge))
    s.box("Plate", BRASS, (0, 1.06, -0.51), (0.4, 0.1, 0.01), 0.0)
    s.anchor("Label", (0, 1.06, -0.522), size=(0.72, 0.16))
    return s


# ------------------------------------------------------------------ water cooler


def water_cooler() -> Sculpt:
    """A water cooler: a white cabinet 1.3 square and 3.2 tall with a blue and a red tap in a
    dark alcove over a drip grille, an upside-down bottle of water (part Bottle, see-through,
    about two thirds full) and a stack of paper cups in a holder on its +X side."""
    s = Sculpt()
    s.box("Cabinet", COOLER, (0, 1.6, 0), (0.65, 1.6, 0.65), 0.08, tol=0.01)
    s.box("Alcove", (70, 74, 80), (0, 2.25, -0.64), (0.42, 0.42, 0.02), 0.03, tol=0.02)
    s.box("Grille", (110, 114, 120), (0, 1.88, -0.7), (0.38, 0.03, 0.08), 0.01, tol=0.02)
    for x, col in ((0.18, (60, 120, 230)), (-0.18, (220, 60, 60))):
        s.box("Taps", COOLER, (x, 2.5, -0.7), (0.07, 0.06, 0.07), 0.02, tol=0.02)
        s.mesh(f"Tap{0 if x > 0 else 1}", col, _block((x, 2.6, -0.72), (0.06, 0.04, 0.05)))
        s.mesh("Taps", COOLER, _rod((x, 2.44, -0.72), (x, 2.36, -0.72), 0.025, 6))
    s.lathe("Cabinet", COOLER, [(0, 3.15), (0.5, 3.15), (0.52, 3.3), (0.3, 3.34), (0, 3.34)], segments=20)
    bottle = fillet([(0, 3.22), (0.16, 3.22), (0.16, 3.5), (0.55, 3.85), (0.58, 4.25), (0.61, 4.3), (0.58, 4.35), (0.58, 4.7), (0.61, 4.75), (0.58, 4.8), (0.56, 5.1), (0.3, 5.3), (0, 5.32)], [0, 0, 0.05, 0.15, 0.03, 0.02, 0.03, 0.03, 0.02, 0.03, 0.1, 0.1, 0], 3)
    s.lathe("Bottle", BOTTLE, bottle, segments=22)
    s.style("Bottle", transparency=0.55, material="Glass")
    water = [(0, 3.26), (0.12, 3.26), (0.12, 3.5), (0.5, 3.86), (0.53, 4.3), (0.53, 4.7), (0, 4.7)]
    s.lathe("Water", WATER, water, segments=18)
    s.style("Water", transparency=0.35)
    # paper cups in a holder on the side
    s.lathe("Holder", COOLER, [(0, 0), (0.13, 0), (0.13, 0.9), (0.1, 0.9), (0, 0.9)], at=(0.78, 1.6, -0.2), segments=12)
    s.box("Holder", COOLER, (0.7, 2.2, -0.2), (0.06, 0.08, 0.06), 0.0)
    s.lathe("Cups", WHITE, [(0, 0), (0.07, 0), (0.11, 0.22), (0.1, 0.22), (0, 0.05)], at=(0.78, 1.38, -0.2), segments=12)
    return s


# ------------------------------------------------------------------ tube light, days board, door


def tube_fitting() -> Sculpt:
    """A fluorescent fitting 6 long (x) under a ceiling at y = 0: a steel housing on two short
    rods, two bare tubes (part Tube, glowing) in end holders, the far end of one tube burnt
    dark."""
    s = Sculpt()
    for x in (-2.2, 2.2):
        s.mesh("Rods", CHARCOAL, _rod((x, 0.0, 0), (x, -0.08, 0), 0.04, 6))
    s.box("Housing", FITTING, (0, -0.18, 0), (3.0, 0.11, 0.42), 0.04, tol=0.02)
    for x in (-2.93, 2.93):
        s.box("Holders", (196, 198, 202), (x, -0.38, 0), (0.07, 0.12, 0.36), 0.02, tol=0.02)
    for z in (-0.18, 0.18):
        s.mesh("Tube", TUBE, _rod((-2.86, -0.45, z), (2.86, -0.45, z), 0.075, 10))
    s.style("Tube", material="Neon")
    s.mesh("Burnt", (110, 110, 114), _rod((-2.87, -0.45, 0.18), (-2.55, -0.45, 0.18), 0.078, 10))
    return s


def days_board() -> Sculpt:
    """An industrial safety board on a wall, 5.6 wide and 2.6 tall (its middle at y = 0): a
    green header strip (anchor Header), four flip-number tiles for the days (anchors Digit1 to
    Digit4, left to right as you face it) with a comma after the first, and a note taped on
    below (anchor Note)."""
    s = Sculpt()
    s.mesh("Board", BOARD, rounded_prism(rounded_rect(2.8, 1.3, 0.1, 4), -0.12, 0.0, 0.03, segments=4).mesh())
    s.box("Header", HEADER_GREEN, (0, 0.88, -0.125), (2.68, 0.3, 0.006), 0.0)
    s.anchor("Header", (0, 0.88, -0.133), size=(5.1, 0.46))
    xs = (1.62, 0.52, -0.42, -1.36)
    for k, x in enumerate(xs):
        s.box("Tiles", TILE, (x, -0.08, -0.15), (0.4, 0.52, 0.03), 0.02, tol=0.02)
        s.box("TileLine", (70, 76, 84), (x, -0.08, -0.181), (0.38, 0.008, 0.002), 0.0)
        for dx in (-0.22, 0.22):
            s.mesh("Rings", CHROME, _rod((x + dx, 0.48, -0.15), (x + dx, 0.38, -0.15), 0.03, 6))
        s.anchor(f"Digit{k + 1}", (x, -0.08, -0.184), size=(0.66, 0.92))
    s.mesh("Tiles", TILE, extrude_mesh([(1.12, -0.5), (1.04, -0.5), (1.0, -0.68), (1.06, -0.68)], -0.15, -0.12))
    Rn = rot_z(6)
    s.mesh("Note", WHITE, _turned(_block((0, 0, 0), (0.55, 0.22, 0.003)), Rn, (-1.9, -0.95, -0.124)))
    for dx in (-0.5, 0.5):
        s.mesh("Tape", (220, 214, 180), _turned(_block((dx, 0.2, -0.002), (0.08, 0.04, 0.002)), Rn, (-1.9, -0.95, -0.124)))
    s.anchor("Note", (-1.9, -0.95, -0.129), up=tuple(Rn @ np.array([0, 1.0, 0])), size=(1.0, 0.38))
    return s


def steel_door(width: float = 4.8, height: float = 7.9) -> Sculpt:
    """A steel door leaf hinged at the origin (the foot of its hinge edge), reaching out along
    -Z, 0.2 thick across x: a wired-glass vision panel, kick plates and lever handles on both
    faces by the free edge, three hinges, and a plate on its -X face (anchor Plate). Part Leaf
    is recoloured per copy."""
    s = Sculpt()
    t = 0.1
    zc = -width / 2
    zw = -width + 1.35
    leaf = _box((0, height / 2, zc), (t, height / 2, width / 2), 0.03) - _box((0, 5.9, zw), (0.2, 0.75, 0.42), 0.0)
    s.mesh("Leaf", DOOR_STEEL, leaf.mesh())
    s.box("Glass", (170, 200, 215), (0, 5.9, zw), (0.02, 0.75, 0.42), 0.0)
    s.style("Glass", transparency=0.5, material="Glass")
    for y in np.linspace(5.25, 6.55, 6):
        s.mesh("Wire", (120, 124, 130), _rod((0, float(y), zw - 0.42), (0, float(y), zw + 0.42), 0.008, 3))
    for z in np.linspace(zw - 0.35, zw + 0.35, 5):
        s.mesh("Wire", (120, 124, 130), _rod((0, 5.15, float(z)), (0, 6.65, float(z)), 0.008, 3))
    for sx in (-1, 1):
        s.box("Kick", (170, 176, 184), (sx * (t + 0.004), 0.55, zc), (0.004, 0.45, width / 2 - 0.15), 0.0)
        x0 = sx * t
        zh = -width + 0.42
        s.mesh("Handle", CHROME, _rod((x0, 3.6, zh), (x0 + sx * 0.05, 3.6, zh), 0.13, 12))
        s.mesh("Handle", CHROME, _rod((x0 + sx * 0.04, 3.6, zh), (x0 + sx * 0.2, 3.6, zh), 0.035, 8))
        s.mesh("Handle", CHROME, _pill((x0 + sx * 0.2, 3.6, zh), (x0 + sx * 0.2, 3.6, zh + 0.5), 0.042, 10))
        s.box("Handle", CHROME, (x0 + sx * 0.02, 3.05, zh), (0.02, 0.09, 0.05), 0.0)
    for y in (0.9, 4.0, 7.1):
        s.mesh("Hinges", CHARCOAL, _rod((0, y - 0.3, 0.03), (0, y + 0.3, 0.03), 0.065, 10))
    s.box("Plate", (230, 230, 226), (-t - 0.005, 4.7, zc + 0.3), (0.005, 0.22, 0.75), 0.0)
    s.anchor("Plate", (-t - 0.012, 4.7, zc + 0.3), look=(-1, 0, 0), size=(1.4, 0.38))
    return s


# ------------------------------------------------------------------ the laser corridor


def laser_mount() -> Sculpt:
    """A laser emitter's wall mount: a square plate on the wall (z = 0) with four screws, and a
    socket 0.2 out (where LaserEmitter's ball sits)."""
    s = Sculpt()
    s.box("Mount", EMITTER, (0, 0, -0.03), (0.25, 0.25, 0.03), 0.02, tol=0.02)
    for x in (-0.17, 0.17):
        for y in (-0.17, 0.17):
            s.mesh("Screws", CHROME, _rod((x, y, -0.05), (x, y, -0.075), 0.03, 6))
    s.mesh("Mount", EMITTER, _rod((0, 0, -0.05), (0, 0, -0.12), 0.07, 8))
    s.lathe("Mount", EMITTER, [(0, 0), (0.1, 0), (0.12, 0.05), (0.11, 0.08), (0, 0.06)], at=(0, 0, -0.11), R=FRONT, segments=10)
    return s


def laser_emitter() -> Sculpt:
    """A laser emitter's head, swivelling on a ball at its origin and looking along -Z: a finned
    body, a chrome bezel and a glowing red lens (part Lens) whose face is at z = -0.44."""
    s = Sculpt()
    s.mesh("Body", EMITTER, _ball((0, 0, 0), 0.1))
    body = [(0, 0), (0.1, 0), (0.13, 0.03), (0.13, 0.08), (0.17, 0.08), (0.17, 0.11), (0.13, 0.11), (0.13, 0.14), (0.17, 0.14), (0.17, 0.17), (0.13, 0.17), (0.13, 0.2), (0.17, 0.2), (0.17, 0.23), (0.13, 0.23), (0.13, 0.31), (0, 0.31)]
    s.lathe("Body", EMITTER, body, at=(0, 0, -0.07), R=FRONT, segments=12)
    s.lathe("Chrome", CHROME, [(0, 0), (0.14, 0), (0.14, 0.03), (0.1, 0.05), (0, 0.05)], at=(0, 0, -0.38), R=FRONT, segments=12, reflectance=0.25)
    s.lathe("Lens", LASER_RED, [(0, 0), (0.08, 0), (0.075, 0.015), (0, 0.025)], at=(0, 0, -0.42), R=FRONT, segments=10)
    s.style("Lens", material="Neon")
    return s


def laser_panel() -> Sculpt:
    """The laser corridor's control panel on a wall, 2 wide and 2.8 tall (its middle at y = 0,
    0.42 deep): a screen (anchor Screen) under a little hood, a 3 x 4 keypad, a red armed lamp
    (part Lamp), a key switch with its key in, and a conduit down to the floor 4.5 below."""
    s = Sculpt()
    s.mesh("Housing", PANEL, rounded_prism(rounded_rect(1.0, 1.4, 0.12, 4), -0.4, 0.0, 0.04, segments=4).mesh())
    s.box("Bezel", BLACK, (0, 0.72, -0.405), (0.86, 0.42, 0.01), 0.02, tol=0.02)
    s.box("Screen", (14, 20, 16), (0, 0.72, -0.418), (0.78, 0.34, 0.004), 0.0)
    s.anchor("Screen", (0, 0.72, -0.424), size=(1.5, 0.62))
    s.box("Housing", PANEL, (0, 1.17, -0.5), (0.9, 0.03, 0.12), 0.015, tol=0.02)
    for r in range(4):
        for c in range(3):
            s.box("Keys", (196, 200, 208), (0.42 - c * 0.42, 0.0 - r * 0.32, -0.42), (0.15, 0.12, 0.03), 0.02, tol=0.03)
    s.lathe("Chrome", CHROME, [(0, 0), (0.14, 0), (0.14, 0.04), (0.1, 0.06), (0, 0.06)], at=(0.62, 1.28, -0.4), R=FRONT, segments=12)
    s.lathe("Lamp", LASER_RED, [(0, 0), (0.1, 0), (0.09, 0.05), (0.05, 0.09), (0, 0.1)], at=(0.62, 1.28, -0.46), R=FRONT, segments=12)
    s.style("Lamp", material="Neon")
    s.lathe("Chrome", CHROME, [(0, 0), (0.12, 0), (0.12, 0.06), (0, 0.06)], at=(-0.62, 1.28, -0.4), R=FRONT, segments=12)
    s.box("Key", BRASS, (-0.62, 1.28, -0.5), (0.02, 0.05, 0.04), 0.0)
    _hoop(s, "Key", BRASS, (-0.62, 1.28, -0.6), 0.07, 0.018, R=rot_z(90), segments=10, sides=4)
    s.mesh("Conduit", STEEL, _rod((0, -1.4, -0.2), (0, -4.5, -0.2), 0.08, 8))
    s.lathe("Conduit", STEEL, [(0, 0), (0.18, 0), (0.18, 0.05), (0.1, 0.08), (0, 0.08)], at=(0, -4.5, -0.2), segments=10)
    return s


def beacon_bracket() -> Sculpt:
    """A wall bracket for an alarm beacon: a plate on the wall (z = 0) and an arm out to a round
    platform whose top is at y = 0, 0.55 out (put AlarmBeacon on it at (0, 0, -0.55))."""
    s = Sculpt()
    s.box("Bracket", CHARCOAL, (0, -0.25, -0.03), (0.22, 0.32, 0.03), 0.02, tol=0.02)
    s.box("Bracket", CHARCOAL, (0, -0.1, -0.3), (0.06, 0.05, 0.28), 0.015, tol=0.02)
    s.mesh("Bracket", CHARCOAL, _rod((0, -0.5, -0.06), (0, -0.14, -0.5), 0.04, 6))
    s.lathe("Bracket", CHARCOAL, [(0, -0.06), (0.36, -0.06), (0.36, 0.0), (0, 0.0)], at=(0, 0, -0.55), segments=16)
    for y in (-0.05, -0.45):
        s.mesh("Screws", CHROME, _rod((0, y, -0.06), (0, y, -0.08), 0.03, 6))
    return s


def hazard_strip(length: float = 11.4, depth: float = 0.8):
    def build() -> Sculpt:
        """Hazard stripes painted across a floor: yellow and black slanted bands, 11.4 by 0.8,
        a little worn, lying on y = 0 (0.02 proud)."""
        s = Sculpt()
        rng = np.random.default_rng(6)
        s.box("Black", BLACK, (0, 0.008, 0), (length / 2, 0.008, depth / 2), 0.0)
        for poly in _stripes(length / 2, depth / 2, 0.42, 0.42, 0.8):
            if rng.random() < 0.15:
                continue  # worn away
            s.mesh("Stripes", STRIPE, extrude_mesh(poly, 0.0, 0.02, R=rot_x(-90)))
        return s

    return build


def cellar_ladder(height: float = 18.0, drop: float = 3.0, back: float = 1.8):
    def build() -> Sculpt:
        """A steel ladder `height` tall, 2 wide, standing on y = 0 and facing -Z: round rails
        with rungs every 1.2, and at the top the rails bend over into grab hoops that come back
        down `back` behind (+Z) the ladder to the floor `drop` below its top, on bolted feet."""
        s = Sculpt()
        floor = height - drop + 0.06  # standing on the hatch rim
        for sx in (-0.9, 0.9):
            hoop = [(sx, 0.0, 0.0), (sx, height - 0.4, 0.0), (sx, height + 0.05, 0.25), (sx, height + 0.17, back / 2), (sx, height + 0.05, back - 0.25), (sx, height - 0.4, back), (sx, floor + 0.05, back)]
            s.rope("Rails", STEEL, hoop, 0.11, sides=8, samples=4)
            s.lathe("Feet", CHARCOAL, [(0, 0), (0.18, 0), (0.16, 0.08), (0, 0.1)], at=(sx, 0, 0), segments=8)
            s.lathe("Feet", CHARCOAL, [(0, 0), (0.2, 0), (0.2, 0.04), (0.14, 0.07), (0, 0.08)], at=(sx, floor, back), segments=10)
            for dx in (-0.13, 0.13):
                s.mesh("Bolts", CHROME, _rod((sx + dx, floor + 0.03, back), (sx + dx, floor + 0.08, back), 0.03, 6))
        y = 0.8
        while y < height - 0.3:
            s.mesh("Rungs", CHROME, _rod((-0.9, y, 0.0), (0.9, y, 0.0), 0.07, 8))
            y += 1.2
        return s

    return build


# ------------------------------------------------------------------ the cellar hatch in the Hall

HATCH_STEEL = (128, 134, 144)
HATCH_FRAME = (84, 90, 100)


def _tread(hx: float, z0: float, z1: float, y: float, pitch: float = 0.4) -> Mesh:
    """Diamond tread plate: little raised lozenges, turned alternately +-45 degrees in a checker,
    on a flat top at height y covering x +-hx and z0..z1."""
    meshes = []
    nx, nz = int(2 * hx / pitch), int((z1 - z0) / pitch)
    for i in range(nx):
        for j in range(nz):
            x = -hx + (i + 0.5) * 2 * hx / nx
            z = z0 + (j + 0.5) * (z1 - z0) / nz
            meshes.append(box_mesh((x, y + 0.014, z), (0.12, 0.014, 0.042), 0.0, R=rot_y(45 if (i + j) % 2 else -45)))
    return merge(meshes)


def _ring_stripes(outer: Polygon, inner: Polygon, width: float, slant: float = 1.0):
    """Hazard stripes painted on the band between two outlines (in a plane): a list of outlines."""
    band = outer.difference(inner)
    x0, y0, x1, y1 = band.bounds
    out = []
    x = x0 - (y1 - y0) * slant - width
    while x < x1 + width:
        p = Polygon([(x, y0), (x + width, y0), (x + width + (y1 - y0) * slant, y1), (x + (y1 - y0) * slant, y1)])
        q = band.intersection(p)
        for g in getattr(q, "geoms", [q]):
            if g.geom_type == "Polygon" and g.area > 1e-4:
                out.append([(float(u), float(v)) for u, v in list(g.exterior.coords)[:-1]])
        x += 2 * width
    return out


def hatch_lid() -> Sculpt:
    """The Hall's cellar hatch lid, 7.8 wide (x) and 8 long, drawn shut: it lies on y = 0..0.4
    from its hinge line (the x axis) to z = 8. Steel diamond tread on top with a lift handle
    near the free end and a yellow lip on that end, yellow-and-black hazard stripes underneath
    (what shows when it stands open) behind a stiffening frame, and two barrel hinges on the
    hinge line."""
    s = Sculpt()
    hx, L = 3.9, 8.0
    s.box("Plate", HATCH_STEEL, (0, 0.33, L / 2), (hx, 0.07, L / 2), 0.03, tol=0.01, reflectance=0.08)
    s.mesh("Plate", HATCH_STEEL, _tread(hx - 0.12, 0.12, L - 0.12, 0.4))
    # underneath: black paint, yellow stripes, then the frame
    s.box("UnderPaint", BLACK, (0, 0.257, L / 2), (hx - 0.04, 0.004, L / 2 - 0.04), 0.0)
    for poly in _stripes(hx - 0.04, L / 2 - 0.04, 0.55, 0.55, 1.0, 0.0, -L / 2):
        s.mesh("UnderStripes", STRIPE, extrude_mesh(poly, 0.0, 0.006, R=rot_x(-90), t=(0, 0.248, 0)))
    for x in (-hx + 0.14, hx - 0.14, -1.3, 1.3):
        s.box("Frame", HATCH_FRAME, (x, 0.14, L / 2), (0.1, 0.12, L / 2 - 0.04), 0.02, tol=0.02)
    for z in (0.14, L / 2, L - 0.14):
        s.box("Frame", HATCH_FRAME, (0, 0.14, z), (hx - 0.04, 0.12, 0.1), 0.02, tol=0.02)
    # the yellow lip on the free end and the lift handle
    s.box("Lip", STRIPE, (0, 0.27, L + 0.012), (hx, 0.13, 0.012), 0.0)
    s.box("Recess", (40, 42, 46), (0, 0.401, L - 0.9), (0.55, 0.003, 0.2), 0.0)
    for x in (-0.45, 0.45):
        s.box("Handle", CHARCOAL, (x, 0.43, L - 0.9), (0.06, 0.03, 0.08), 0.015, tol=0.01)
    s.rope("Handle", CHARCOAL, [(-0.45, 0.42, L - 0.9), (-0.42, 0.58, L - 0.9), (0.42, 0.58, L - 0.9), (0.45, 0.42, L - 0.9)], 0.045, sides=6, samples=4)
    # barrel hinges: knuckles on the hinge line, a leaf up the lid's end
    for hx_ in (-2.6, 2.6):
        s.box("Hinges", CHARCOAL, (hx_, 0.18, -0.02), (0.4, 0.16, 0.02), 0.0)
        s.mesh("Hinges", CHARCOAL, _rod((hx_ - 0.45, 0, 0), (hx_ + 0.45, 0, 0), 0.13, 10))
        for dx in (-0.25, 0.25):
            s.mesh("Bolts", CHROME, _rod((hx_ + dx, 0.22, -0.04), (hx_ + dx, 0.22, -0.07), 0.035, 6))
    return s


def hatch_rim() -> Sculpt:
    """The steel frame round the Hall's 8-by-8 cellar hatch opening (x +-4, z 0..8, the floor at
    y = 0): a rim 0.4 wide standing 0.06 proud with countersunk bolts, the fixed leaves of the
    lid's hinges on the north side, and a painted hazard border on the floor round it all."""
    s = Sculpt()
    R = rot_x(-90)  # outlines in (x, -z), extruded up
    rim = rounded_rect(4.4, 4.4, 0.12, 4, 0.0, -4.0)
    hole = rounded_rect(4.0, 4.0, 0.01, 1, 0.0, -4.0)
    s.mesh("Rim", HATCH_STEEL, extrude_mesh(rim, -0.04, 0.06, holes=[hole], R=R))
    spots = [(t * 1.05, z) for t in range(-4, 5) for z in (-0.2, 8.2)] + [(x, 4.0 + t) for t in range(-3, 4) for x in (-4.2, 4.2)]
    for x, z in spots:
        s.lathe("Bolts", HATCH_FRAME, [(0, 0), (0.06, 0), (0.045, 0.012), (0, 0.012)], at=(x, 0.06, z), segments=6)
    for x in (-2.6, 2.6):
        s.box("Hinges", CHARCOAL, (x, 0.075, -0.24), (0.4, 0.015, 0.2), 0.0)
        for dx in (-0.25, 0.25):
            s.mesh("Bolts", CHROME, _rod((x + dx, 0.09, -0.28), (x + dx, 0.11, -0.28), 0.035, 6))
    outer = Polygon(rounded_rect(5.2, 5.2, 0.2, 4, 0.0, -4.0))
    inner = Polygon(rim)
    s.mesh("Border", BLACK, extrude_mesh(list(outer.exterior.coords)[:-1], 0.0, 0.008, holes=[list(inner.exterior.coords)[:-1]], R=R))
    for poly in _ring_stripes(outer, inner, 0.5):
        s.mesh("BorderStripes", STRIPE, extrude_mesh(poly, 0.0, 0.012, R=R))
    return s


def hatch_railing(length: float = 8.0):
    def build() -> Sculpt:
        """A yellow tubular safety railing along z from 0 to `length` on a floor at y = 0: three
        posts on bolted flanges, a top rail at 3.1 bending down into the end posts, a knee rail
        at 1.6, a toe board on the +X side and a yellow CAUTION sign (anchor Sign) hung on its
        -X side."""
        s = Sculpt()
        e0, e1 = 0.25, length - 0.25
        s.rope("Tube", STRIPE, [(0, 0.05, e0), (0, 2.7, e0), (0, 3.0, e0 + 0.1), (0, 3.1, e0 + 0.4), (0, 3.1, e1 - 0.4), (0, 3.0, e1 - 0.1), (0, 2.7, e1), (0, 0.05, e1)], 0.11, sides=10, samples=5)
        s.mesh("Tube", STRIPE, _rod((0, 0.05, length / 2), (0, 3.1, length / 2), 0.11, 10))
        s.mesh("Tube", STRIPE, _rod((0, 1.6, e0), (0, 1.6, e1), 0.1, 10))
        for z in (e0, length / 2, e1):
            s.lathe("Fittings", (226, 186, 40), [(0, -0.13), (0.15, -0.13), (0.15, 0.13), (0, 0.13)], at=(0, 1.6, z), segments=10)
            s.lathe("Flanges", (226, 186, 40), [(0, 0), (0.3, 0), (0.3, 0.04), (0.16, 0.08), (0, 0.08)], at=(0, 0, z), segments=12)
            for a in range(4):
                ang = math.radians(45 + 90 * a)
                bx, bz = 0.22 * math.cos(ang), z + 0.22 * math.sin(ang)
                s.mesh("Bolts", CHROME, _rod((bx, 0.03, bz), (bx, 0.075, bz), 0.035, 6))
        s.box("ToeBoard", STRIPE, (0.14, 0.2, length / 2), (0.02, 0.18, (e1 - e0) / 2 - 0.05), 0.0)
        s.box("ToeBoard", (40, 40, 40), (0.161, 0.2, length / 2), (0.002, 0.07, (e1 - e0) / 2 - 0.05), 0.0)
        # the sign, hung on the -X side between the end post and the middle
        zc = (e0 + length / 2) / 2
        s.box("SignBack", BLACK, (-0.15, 2.32, zc), (0.012, 0.5, 0.82), 0.02, tol=0.01)
        s.box("Sign", STRIPE, (-0.165, 2.32, zc), (0.004, 0.45, 0.77), 0.0)
        for dz in (-0.6, 0.6):
            z = zc + dz
            # cable ties round the sign's edge and the rail
            s.rope("Ties", (30, 30, 30), [(-0.178, 2.74, z), (-0.178, 3.08, z), (-0.1, 3.23, z), (0.04, 3.25, z), (0.13, 3.12, z), (0.06, 2.98, z), (-0.13, 2.74, z)], 0.016, sides=4, samples=3)
            s.rope("Ties", (30, 30, 30), [(-0.178, 1.9, z), (-0.178, 1.62, z), (-0.1, 1.47, z), (0.04, 1.45, z), (0.12, 1.58, z), (0.05, 1.71, z), (-0.13, 1.9, z)], 0.016, sides=4, samples=3)
        s.anchor("Sign", (-0.17, 2.32, zc), look=(-1, 0, 0), size=(1.42, 0.8))
        return s

    return build


MODELS = {
    "SecurityDesk": security_desk,
    "GuardChair": guard_chair,
    "DonutBox": donut_box,
    "CameraSwitch": camera_switch,
    "SwitchLever": switch_lever,
    "KeyCabinet": key_cabinet,
    "WaterCooler": water_cooler,
    "TubeFitting": tube_fitting,
    "DaysBoard": days_board,
    "SteelDoorLeaf": steel_door,
    "LaserMount": laser_mount,
    "LaserEmitter": laser_emitter,
    "LaserPanel": laser_panel,
    "BeaconBracket": beacon_bracket,
    "HazardStrip": hazard_strip(),
    "CellarLadder": cellar_ladder(),
    "HatchLid": hatch_lid,
    "HatchRim": hatch_rim,
    "HatchRailing": hatch_railing(),
}
