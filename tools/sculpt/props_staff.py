"""The staff wing, sculpted. The corridor: door leaves, the swing doors from the Hall, the back
door, the notice board, the time clock, the coat stand, slatted benches, the fire extinguisher
and wall clocks. The break room: the kitchenette with its microwave and coffee maker, the fridge,
the vending machine, the table and chairs, Gary's birthday cake, the sofa and the TV.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise. Things fixed to a
wall have their back on the wall at z = 0 and stick out toward -Z. (Seen from the front, a
model's +X side is on the viewer's left.)
"""

from __future__ import annotations

import math

import numpy as np
from shapely.geometry import LineString

from csg import Solid, arc_points, cylinder_mesh, extrude_mesh, frame_mesh, rounded_prism, rounded_rect
from kit import surface_hit, surface_normal
from mesher import Mesh, box_mesh, lathe_mesh
from model import Sculpt
from palette import (
    BLACK,
    BRASS,
    CHARCOAL,
    CHEESE,
    CHROME,
    CREAM,
    GLASS,
    LEAF,
    NAVY,
    ORANGE,
    PINK,
    PURPLE,
    RED,
    RED_DARK,
    RIND,
    SKY,
    STEEL,
    STRIPE,
    TEAL,
    WARM_LIGHT,
    WHITE,
    WOOD_DARK,
    WOOD_LIGHT,
)
from props_street import side_mesh
from sdf import blend, capsule, ellipsoid, fillet, half_space, intersect, place, rot_x, rot_y, rot_z, round_box

CABINET = (110, 150, 170)
CABINET_DARK = (88, 124, 146)
CORK = (196, 150, 100)
CORK_DARK = (172, 126, 80)
DOOR_GREEN = (70, 110, 96)
SWING = (150, 160, 176)
FRIDGE = (244, 240, 226)
SOFA_DARK = (116, 76, 170)
NAVY_DARK = (28, 38, 70)
SPONGE = (255, 228, 160)
JAM = (196, 40, 64)
COFFEE = (74, 44, 26)
SCREEN = (30, 60, 110)
GROUT = (196, 200, 208)
LED_GREEN = (80, 255, 120)
FLAME = (255, 196, 90)


# ------------------------------------------------------------------ helpers


def _turned(mesh: Mesh, R, t) -> Mesh:
    R = np.asarray(R, dtype=np.float64)
    return Mesh((mesh.verts @ R.T + np.asarray(t)).astype(mesh.verts.dtype), mesh.faces, (mesh.normals @ R.T).astype(mesh.normals.dtype))


def _box(c, half, r=0.04, R=None) -> Solid:
    return Solid.of(box_mesh(np.asarray(c, dtype=np.float64), np.asarray(half, dtype=np.float64), r, R))


def _ball(c, r: float) -> Mesh:
    """A small low-poly ball."""
    return lathe_mesh([(0, -r), (r * 0.7, -r * 0.7), (r, 0), (r * 0.7, r * 0.7), (0, r)], 8, t=np.asarray(c, dtype=np.float64), crease_deg=80.0)


def _ball_profile(r: float, y: float, n: int = 8):
    """The profile of a ball of radius r centred at height y, for a lathe."""
    return [(r * math.sin(math.pi * k / n), y - r * math.cos(math.pi * k / n)) for k in range(n + 1)]


def _towards(d):
    """A rotation turning local +Y onto direction d."""
    d = np.asarray(d, dtype=np.float64)
    d = d / np.linalg.norm(d)
    a = np.array([1.0, 0.0, 0.0]) if abs(d[0]) < 0.9 else np.array([0.0, 0.0, 1.0])
    x = np.cross(d, a)
    x /= np.linalg.norm(x)
    z = np.cross(x, d)
    return np.stack([x, d, z], axis=1)


def _hand(length: float, width: float, tail: float, angle: float):
    """A clock hand's outline, pointing `angle` degrees clockwise from 12 as seen from -Z."""
    pts = np.array([(-width, -tail), (width, -tail), (width * 0.6, length - 3 * width), (0, length), (-width * 0.6, length - 3 * width)])
    R = rot_z(angle)[:2, :2]
    return [tuple(R @ p) for p in pts]


FRONT = rot_x(-90)  # turns a lathe's axis (+Y) to point out of a wall (-Z)


def _rod(a, b, r: float, segments: int = 8) -> Mesh:
    """A plain cylinder from a to b with few sides, for small fittings."""
    return cylinder_mesh(np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64), r, segments=segments)


def _pill(a, b, r: float, segments: int = 8) -> Mesh:
    """A low-poly capsule from a to b."""
    a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    L = float(np.linalg.norm(b - a))
    prof = [(0, -r), (r * 0.71, -r * 0.71), (r, 0), (r, L), (r * 0.71, L + r * 0.71), (0, L + r)]
    return lathe_mesh(prof, segments, _towards(b - a), a, crease_deg=80.0)


def _handle(s: Sculpt, part: str, a, b, z: float, r: float = 0.03, stand: float = 0.1):
    """A bar handle from a to b (x, y) standing out from a face at z toward -Z."""
    (ax, ay), (bx, by) = a, b
    s.mesh(part, CHROME, _pill((ax, ay, z - stand), (bx, by, z - stand), r))
    for (x, y) in (a, b):
        s.mesh(part, CHROME, _rod((x, y, z + 0.01), (x, y, z - stand), r * 0.75, 6))


def _stud(s: Sculpt, part: str, color, at, r: float, depth: float, segments: int = 12, material="SmoothPlastic"):
    """A round button or boss on a face looking toward -Z."""
    s.lathe(part, color, [(0, 0), (r, 0), (r, depth * 0.6), (r * 0.75, depth), (0, depth)], at=at, R=FRONT, segments=segments, material=material)


# ------------------------------------------------------------------ the corridor


def wall_clock() -> Sculpt:
    """A round wall clock, 2.2 across, its centre at the origin and its back on the wall: a
    charcoal case with a rolled rim, a white dial with hour marks, black hands at 3:14 (the
    time on the clocking-in machine) and a red second hand, under a glass cover."""
    s = Sculpt()
    case = fillet([(0, 0), (1.04, 0), (1.1, 0.2), (1.05, 0.34), (0.95, 0.31), (0.95, 0.12), (0, 0.12)], [0, 0.03, 0.09, 0.04, 0.02, 0.01, 0], 4)
    s.lathe("Case", CHARCOAL, case, R=FRONT, tol=0.003)
    s.lathe("Dial", WHITE, [(0, 0.12), (0.95, 0.12), (0.95, 0.14), (0, 0.14)], R=FRONT, segments=48)
    for k in range(12):
        a = 30 * k
        big = k % 3 == 0
        x, y = -math.sin(math.radians(a)) * 0.8, math.cos(math.radians(a)) * 0.8
        s.box("Ticks", BLACK, (x, y, -0.15), (0.04 if big else 0.022, 0.12 if big else 0.07, 0.012), 0.006, rot_z(a))
    for length, width, tail, angle, z0 in ((0.5, 0.055, 0.1, 97, -0.17), (0.78, 0.04, 0.12, 84, -0.19)):
        s.mesh("Hands", BLACK, extrude_mesh(_hand(length, width, tail, angle), z0, z0 + 0.02))
    s.mesh("Second", RED, extrude_mesh(_hand(0.82, 0.014, 0.22, 240), -0.215, -0.2))
    s.cyl("Second", RED, (0, 0, -0.14), (0, 0, -0.225), 0.045, 0.01)
    s.lathe("Glass", GLASS, [(0, 0.27), (0.955, 0.27), (0.955, 0.285), (0.5, 0.31), (0, 0.32)], R=FRONT, segments=48)
    s.style("Glass", transparency=0.85, reflectance=0.15)
    return s


def extinguisher() -> Sculpt:
    """A fire extinguisher in its wall bracket, with the FIRE sign above it. Origin on the wall at
    floor level. Anchor Sign: the red sign (1 x 1, 4.4 up)."""
    s = Sculpt()
    zc = -0.58
    tank = fillet([(0, 0.9), (0.44, 0.9), (0.44, 2.78), (0.15, 3.08), (0, 3.08)], [0, 0.06, 0.24, 0.05, 0], 5)
    s.lathe("Tank", RED, tank, at=(0, 0, zc))
    s.lathe("Label", WHITE, [(0.443, 1.45), (0.452, 1.45), (0.452, 2.3), (0.443, 2.3)], at=(0, 0, zc), arc=(222, 318), segments=14)
    for y0, y1 in ((2.12, 2.17), (1.98, 2.01), (1.62, 1.66)):
        s.lathe("Print", BLACK, [(0.45, y0), (0.456, y0), (0.456, y1), (0.45, y1)], at=(0, 0, zc), arc=(238, 302), segments=10)
    # valve, pressure gauge, carry handle, squeeze lever and the safety pin's yellow ring
    s.cyl("Valve", CHARCOAL, (0, 3.02, zc), (0, 3.28, zc), 0.12, 0.02)
    s.box("Valve", CHARCOAL, (0, 3.36, zc + 0.02), (0.13, 0.1, 0.22), 0.04)
    s.cyl("Chrome", CHROME, (0, 3.38, zc - 0.18), (0, 3.38, zc - 0.25), 0.1, 0.015)
    s.cyl("Gauge", WHITE, (0, 3.38, zc - 0.25), (0, 3.38, zc - 0.258), 0.078, 0.003)
    s.box("Print", BLACK, (0.02, 3.4, zc - 0.262), (0.008, 0.05, 0.003), 0.002, rot_z(-35))
    s.box("Chrome", CHROME, (0, 3.44, zc + 0.3), (0.07, 0.03, 0.26), 0.02, rot_x(-6))
    s.box("Chrome", CHROME, (0, 3.62, zc + 0.24), (0.07, 0.03, 0.3), 0.02, rot_x(-20))
    s.ring("PinRing", STRIPE, (0.17, 3.5, zc + 0.02), 0.07, 0.016, R=rot_z(90))
    # hose down the side to a nozzle in a clip
    hose = [(0.1, 3.3, zc - 0.12), (0.32, 3.22, zc - 0.3), (0.5, 2.95, zc - 0.26), (0.52, 2.4, zc - 0.23), (0.5, 1.7, zc - 0.25), (0.47, 1.36, zc - 0.3)]
    s.rope("Hose", BLACK, hose, 0.045, sides=8, samples=5)
    s.lathe("Hose", BLACK, [(0, 0), (0.045, 0), (0.07, 0.28), (0, 0.28)], at=(0.47, 1.08, zc - 0.3), segments=10)
    s.box("Valve", CHARCOAL, (0.46, 1.45, zc - 0.22), (0.06, 0.05, 0.06), 0.015)
    # the bracket: a plate on the wall and a strap round the tank
    s.box("Bracket", CHARCOAL, (0, 2.55, -0.04), (0.3, 0.42, 0.04), 0.02)
    s.box("Bracket", CHARCOAL, (0, 2.5, -0.12), (0.1, 0.06, 0.06), 0.015)
    s.ring("Bracket", CHARCOAL, (0, 2.5, zc), 0.455, 0.03)
    # the sign
    s.box("Sign", RED, (0, 4.4, -0.025), (0.5, 0.5, 0.025), 0.04)
    s.anchor("Sign", (0, 4.4, -0.06), size=(0.92, 0.92))
    return s


def time_clock() -> Sculpt:
    """The clocking-in machine and its card rack (the rack to its right, at x = -2). The clock's
    middle is at the origin, its back on the wall: a cream cabinet with an arched top, a card
    pushed into the slot on top, a black display (anchor Face, 1 x 0.6, for the time), a red
    PUNCH button and a brass maker's plate (anchor Brand)."""
    s = Sculpt()
    outline = [(-0.8, -1.0), (0.8, -1.0)] + arc_points(0, 0.45, 0.8, 0, 180, 16)
    s.mesh("Body", CREAM, rounded_prism(outline, -0.8, 0.0, 0.08).mesh())
    # a chrome bezel round the display, and the display
    bezel = fillet([(0, -0.0), (0, -0.04), (0.05, -0.06), (0.1, -0.04), (0.1, 0.0)], [0, 0.02, 0.02, 0.02, 0], 2)
    s.mesh("Chrome", CHROME, _turned(frame_mesh(0.52, 0.31, bezel), np.eye(3), (0, 0.5, -0.8)))
    s.box("Display", BLACK, (0, 0.5, -0.8), (0.53, 0.32, 0.02), 0.01)
    s.anchor("Face", (0, 0.5, -0.83), size=(1.0, 0.6))
    # the slot on top with a card in it
    s.box("Slot", BLACK, (0, 1.24, -0.4), (0.34, 0.03, 0.05), 0.015)
    s.box("Cards", WHITE, (0, 1.5, -0.4), (0.25, 0.3, 0.012), 0.01)
    s.box("CardLines", (200, 80, 80), (0, 1.7, -0.414), (0.21, 0.02, 0.003), 0.0)
    for k in range(3):
        s.box("CardLines", (120, 140, 170), (0, 1.58 - k * 0.1, -0.414), (0.21, 0.008, 0.003), 0.0)
    # the button and the maker's plate
    _stud(s, "Button", RED, (-0.48, -0.3, -0.8), 0.13, 0.1, 16)
    s.lathe("Chrome", CHROME, [(0.13, 0), (0.17, 0), (0.17, 0.03), (0.13, 0.03)], at=(-0.48, -0.3, -0.8), R=FRONT, segments=16)
    s.box("Plate", BRASS, (0, -0.72, -0.81), (0.5, 0.11, 0.012), 0.01, reflectance=0.2)
    s.anchor("Brand", (0, -0.72, -0.826), size=(0.96, 0.2))
    for x in (-0.62, 0.62):
        _stud(s, "Chrome", CHROME, (x, 0.95, -0.8), 0.04, 0.03, 8)
    # the card rack: a steel back with two rows of pockets, five cards in them
    rx = -2.05
    s.box("Rack", STEEL, (rx, 0.2, -0.03), (0.95, 1.45, 0.03), 0.02)
    for row_y in (1.0, -0.2):
        s.box("Rack", STEEL, (rx, row_y - 0.4, -0.22), (0.95, 0.2, 0.015), 0.01)
        s.box("Rack", STEEL, (rx, row_y - 0.6, -0.12), (0.95, 0.015, 0.1), 0.008)
        for x in (rx - 0.94, rx + 0.94):
            s.box("Rack", STEEL, (x, row_y - 0.4, -0.12), (0.015, 0.2, 0.1), 0.008)
    stripes = [(220, 70, 70), (70, 130, 210), (80, 170, 90), (230, 170, 40), (150, 90, 190)]
    for i in range(5):
        x = -2.6 + (i % 3) * 0.6
        y = 1.0 - (i // 3) * 1.2
        tilt = rot_z((i * 7) % 5 - 2)
        s.box("Cards", WHITE, (x, y - 0.1, -0.13), (0.22, 0.42, 0.01), 0.01, tilt)
        s.box(f"Stripe{i}", stripes[i], (x, y + 0.2, -0.142), (0.2, 0.04, 0.003), 0.0, tilt)
    return s


def coat_stand() -> Sculpt:
    """A bentwood coat stand with a guard's navy coat on the hook toward -Z and his peaked cap on
    top."""
    s = Sculpt()
    pole = fillet([(0, 0.5), (0.14, 0.5), (0.11, 1.4), (0.1, 5.9), (0.13, 6.0), (0.13, 6.06), (0, 6.06)], [0, 0.03, 0.3, 0.05, 0.02, 0.02, 0], 4)
    s.lathe("Wood", WOOD_DARK, pole)
    s.lathe("Wood", WOOD_DARK, _ball_profile(0.17, 6.2, 8), segments=16)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        d = np.array([math.cos(a), 0.0, math.sin(a)])
        pts = [np.array([0, 1.3, 0]) + 0.05 * d, np.array([0, 0.95, 0]) + 0.32 * d, np.array([0, 0.48, 0]) + 0.68 * d, np.array([0, 0.16, 0]) + 0.98 * d, np.array([0, 0.07, 0]) + 1.12 * d]
        s.rope("Wood", WOOD_DARK, pts, 0.07, sides=8, samples=3)
        foot = np.array([0, 0, 0]) + 1.12 * d
        s.lathe("Feet", BLACK, [(0, 0), (0.1, 0), (0.1, 0.06), (0, 0.06)], at=foot, segments=10)
    s.ring("Wood", WOOD_DARK, (0, 1.25, 0), 0.14, 0.04)
    for k in range(4):
        a = math.radians(270 + 90 * k)
        d = np.array([math.cos(a), 0.0, math.sin(a)])
        y0 = 5.7 if k % 2 == 0 else 5.35
        pts = [np.array([0, y0, 0]) + 0.06 * d, np.array([0, y0 - 0.06, 0]) + 0.36 * d, np.array([0, y0 + 0.04, 0]) + 0.6 * d, np.array([0, y0 + 0.28, 0]) + 0.66 * d]
        s.rope("Wood", WOOD_DARK, pts, 0.045, sides=7, samples=3)
        s.mesh("Wood", WOOD_DARK, _ball(pts[-1] + np.array([0, 0.03, 0]), 0.07))

    # the coat, hanging by its collar from the front hook: a fitted body flaring to the hem,
    # sleeves hanging at its sides, lapels, epaulettes, brass buttons and a star badge
    zc = -0.78
    torso = round_box((0, 4.3, zc), (0.46, 1.08, 0.14), 0.14)
    hem = round_box((0, 3.0, zc), (0.56, 0.46, 0.15), 0.14)
    shoulders = capsule((-0.48, 5.22, zc), (0.48, 5.22, zc), 0.2)
    collar = round_box((0, 5.48, zc + 0.03), (0.3, 0.13, 0.17), 0.09)
    body = blend([torso, hem, shoulders, collar], 0.12)
    sleeves = [round_box((sx * 0.64, 4.3, zc + 0.02), (0.14, 0.86, 0.15), 0.13, R=rot_z(sx * 3)) for sx in (-1, 1)]
    coat = blend([body, *sleeves], 0.04)
    s.add("Coat", NAVY, coat, h=0.025, tol=0.008, tris=3600)
    for sx in (-1, 1):
        s.box("CoatTrim", NAVY_DARK, (sx * 0.66, 3.52, zc + 0.02), (0.16, 0.07, 0.17), 0.06)
        s.box("CoatTrim", NAVY_DARK, (sx * 0.4, 5.43, zc), (0.17, 0.05, 0.12), 0.04, rot_z(sx * -8))
        lapel = [(0.0, 0.0), (sx * 0.3, 0.42), (sx * 0.12, 0.5)]
        p = surface_hit(coat, (sx * 0.12, 5.0, zc - 1.0), (0, 0, 1))
        s.mesh("CoatTrim", NAVY_DARK, extrude_mesh(lapel, -0.03, 0.0, t=(0, 4.75, p[2] - 0.004)))
    for y in (4.55, 4.15, 3.75, 3.35):
        p = surface_hit(coat, (0.1, y, zc - 1.0), (0, 0, 1))
        _stud(s, "Brass", BRASS, p + np.array([0, 0, 0.01]), 0.05, 0.035, 10)
    badge = surface_hit(coat, (-0.28, 4.75, zc - 1.0), (0, 0, 1))
    star = [(0.13 * math.sin(math.radians(36 * k)) * (1 if k % 2 == 0 else 0.45), 0.13 * math.cos(math.radians(36 * k)) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
    s.mesh("Brass", BRASS, extrude_mesh(star, -0.02, 0.0, t=badge + np.array([0, 0, 0.005])))
    for sx in (-1, 1):
        p = surface_hit(coat, (sx * 0.3, 3.15, zc - 1.0), (0, 0, 1))
        s.box("CoatTrim", NAVY_DARK, p + np.array([0, 0, -0.005]), (0.19, 0.06, 0.02), 0.015)

    # the cap on top
    crown = fillet([(0, 0), (0.29, 0), (0.3, 0.12), (0.42, 0.3), (0.41, 0.37), (0, 0.39)], [0, 0.02, 0.05, 0.06, 0.06, 0], 4)
    cap_at = np.array([0, 6.22, 0])
    tilt = rot_x(6)
    s.lathe("Cap", NAVY, crown, at=cap_at, R=tilt, tol=0.006)
    s.lathe("CapBand", BLACK, [(0.305, 0.03), (0.322, 0.03), (0.33, 0.14), (0.313, 0.14)], at=cap_at, R=tilt)
    peak = intersect(ellipsoid((0, 0.06, -0.22), (0.31, 0.03, 0.25), R=rot_x(-14)), half_space((0, 0, -0.2), (0, 0, 1)))
    s.add("CapBand", BLACK, place(peak, tilt, cap_at), h=0.012, tol=0.004, tris=500)
    s.mesh("Brass", BRASS, _turned(extrude_mesh(star, -0.015, 0.0), tilt, cap_at + tilt @ np.array([0, 0.22, -0.33])))
    return s


def slat_bench(length: float, legs) -> Sculpt:
    """A changing-room bench `length` long and 1.6 deep: four wooden slats (top at 1.8) on
    charcoal steel leg frames at the given x positions."""
    s = Sculpt()
    for z in (-0.6, -0.2, 0.2, 0.6):
        s.box("Slats", WOOD_LIGHT, (0, 1.73, z), (length / 2, 0.07, 0.175), 0.05)
    for x in legs:
        s.box("Frame", CHARCOAL, (x, 1.6, 0), (0.07, 0.06, 0.76), 0.02)
        for z in (-0.62, 0.62):
            s.box("Frame", CHARCOAL, (x, 0.82, z), (0.06, 0.78, 0.06), 0.02)
        s.box("Frame", CHARCOAL, (x, 0.06, 0), (0.08, 0.06, 0.74), 0.02)
        for z in (-0.62, 0.62):
            s.cyl("Feet", BLACK, (x, 0.0, z), (x, 0.03, z), 0.09, 0.01)
    span = max(legs) - min(legs)
    s.box("Frame", CHARCOAL, ((max(legs) + min(legs)) / 2, 0.5, 0), (span / 2, 0.05, 0.05), 0.02)
    return s


def door_leaf(width: float = 4.8, height: float = 8.4) -> Sculpt:
    """A panelled wooden door leaf: hinged at the origin (the foot of its hinge edge), reaching
    out along -Z, 0.24 thick across x. Two sunk panels a face, lever handles on both faces by
    the free edge, three brass hinges. Part Leaf is recoloured per copy."""
    s = Sculpt()
    t = 0.12
    zc = -width / 2
    leaf = _box((0, height / 2, zc), (t, height / 2, width / 2), 0.03)
    pz0, pz1 = -width + 0.6, -0.6
    hz = (pz1 - pz0) / 2
    pockets, fields = [], []
    for y0, y1 in ((0.9, 3.9), (4.5, 7.6)):
        yc, hy = (y0 + y1) / 2, (y1 - y0) / 2
        for sx in (-1, 1):
            pockets.append(_box((sx * t, yc, zc), (0.05, hy, hz), 0.02))
            fields.append(_box((sx * (t - 0.035), yc, zc), (0.03, hy - 0.16, hz - 0.16), 0.03))
    leaf = leaf - Solid.union_all(pockets) + Solid.union_all(fields)
    s.mesh("Leaf", WOOD_LIGHT, leaf.mesh())
    zh = -width + 0.42
    for sx in (-1, 1):
        x0 = sx * t
        s.cyl("Handle", CHROME, (x0, 3.6, zh), (x0 + sx * 0.04, 3.6, zh), 0.13, 0.015)
        s.mesh("Handle", CHROME, _rod((x0 + sx * 0.03, 3.6, zh), (x0 + sx * 0.2, 3.6, zh), 0.035))
        s.mesh("Handle", CHROME, _pill((x0 + sx * 0.2, 3.6, zh), (x0 + sx * 0.2, 3.6, zh + 0.5), 0.042, 10))
        s.cyl("Handle", CHROME, (x0, 3.05, zh), (x0 + sx * 0.03, 3.05, zh), 0.065, 0.01)
        s.box("Keyhole", BLACK, (x0 + sx * 0.032, 3.05, zh), (0.004, 0.04, 0.015), 0.0)
    for y in (0.9, 4.2, 7.5):
        s.cyl("Hinges", BRASS, (0, y - 0.3, 0.03), (0, y + 0.3, 0.03), 0.065, 0.01)
    return s


def back_door_leaf() -> Sculpt:
    """The back door's steel leaf, 5.6 wide and 8.8 tall, hinged at the origin like door_leaf: a
    wired-glass window, a push bar on its inside face (+X) and a closer at the top, kick plates,
    and outside (-X) a pull handle, a lock and a STAFF ONLY plate (anchor Sign). Part Leaf is
    recoloured per copy."""
    s = Sculpt()
    w, h, t = 5.6, 8.8, 0.15
    zc = -w / 2
    slab = _box((0, h / 2, zc), (t, h / 2, w / 2), 0.04)
    hole = _box((0, 6.4, zc), (0.5, 1.0, 0.6), 0.06)
    s.mesh("Leaf", DOOR_GREEN, (slab - hole).mesh())
    s.box("Glass", GLASS, (0, 6.4, zc), (0.03, 1.0, 0.6), 0.0)
    s.style("Glass", transparency=0.5, reflectance=0.1)
    for k in range(1, 5):
        s.box("Wire", (96, 102, 110), (0, 6.4, zc - 0.6 + k * 0.24), (0.034, 1.0, 0.007), 0.0)
    for k in range(1, 8):
        s.box("Wire", (96, 102, 110), (0, 5.4 + k * 0.25, zc), (0.034, 0.007, 0.6), 0.0)
    for sx in (-1, 1):
        x = sx * (t + 0.025)
        s.box("Trim", STEEL, (x, 6.4 + 1.06, zc), (0.03, 0.08, 0.68), 0.02)
        s.box("Trim", STEEL, (x, 6.4 - 1.06, zc), (0.03, 0.08, 0.68), 0.02)
        for z in (zc - 0.66, zc + 0.66):
            s.box("Trim", STEEL, (x, 6.4, z), (0.03, 0.98, 0.08), 0.02)
        s.box("Trim", STEEL, (sx * (t + 0.012), 0.5, zc), (0.012, 0.46, w / 2 - 0.12), 0.01)
    # inside: the push bar and its housings, and the closer at the top by the hinge
    s.box("Bar", CHROME, (t + 0.22, 3.9, -2.6), (0.06, 0.1, 1.9), 0.05)
    s.box("BarEnds", CHARCOAL, (t + 0.14, 3.9, -4.85), (0.14, 0.18, 0.36), 0.05)
    s.box("BarEnds", CHARCOAL, (t + 0.1, 3.9, -0.58), (0.1, 0.14, 0.12), 0.04)
    for z in (-1.3, -3.9):
        s.box("BarEnds", CHARCOAL, (t + 0.1, 3.9, z), (0.1, 0.05, 0.05), 0.02)
    s.box("BarEnds", CHARCOAL, (t + 0.12, 8.35, -1.0), (0.12, 0.15, 0.6), 0.04)
    s.box("BarEnds", CHARCOAL, (t + 0.3, 8.48, -0.4), (0.05, 0.04, 0.45), 0.02, rot_y(-25))
    # outside: pull handle, lock and the plate
    s.tube("Bar", CHROME, (-t - 0.22, 3.2, -4.95), (-t - 0.22, 4.6, -4.95), 0.05)
    for y in (3.2, 4.6):
        s.cyl("Bar", CHROME, (-t + 0.01, y, -4.95), (-t - 0.22, y, -4.95), 0.04, 0.01)
    s.cyl("Bar", CHROME, (-t + 0.01, 5.0, -4.95), (-t - 0.06, 5.0, -4.95), 0.09, 0.015)
    s.box("Keyhole", BLACK, (-t - 0.065, 5.0, -4.95), (0.004, 0.045, 0.012), 0.0)
    s.box("Sign", WHITE, (-t - 0.012, 4.85, zc + 0.4), (0.012, 0.28, 0.9), 0.02)
    s.anchor("Sign", (-t - 0.03, 4.85, zc + 0.4), look=(-1, 0, 0), size=(1.7, 0.5))
    for y in (1.0, 4.4, 7.8):
        s.cyl("Hinges", STEEL, (0, y - 0.32, 0.05), (0, y + 0.32, 0.05), 0.075, 0.01)
    return s


def swing_door() -> Sculpt:
    """One leaf of the swing doors from the Hall, centred on the origin: brushed steel, 9 tall,
    3.8 wide along z (hinge edge at +z) and 0.3 thick, with a porthole, push and kick plates on
    both faces and a rubber strip down the free edge."""
    s = Sculpt()
    t, hy, hz = 0.15, 4.5, 1.9
    slab = _box((0, 0, 0), (t, hy, hz), 0.05)
    hole = Solid.of(cylinder_mesh((-0.5, 2.0, 0), (0.5, 2.0, 0), 0.72, segments=32))
    s.mesh("Leaf", SWING, (slab - hole).mesh())
    s.cyl("Glass", GLASS, (-0.04, 2.0, 0), (0.04, 2.0, 0), 0.73, 0.0)
    s.style("Glass", transparency=0.45, reflectance=0.1)
    for sx in (-1, 1):
        s.ring("Trim", CHROME, (sx * (t + 0.01), 2.0, 0), 0.78, 0.07, R=rot_z(90))
        s.box("Trim", CHROME, (sx * (t + 0.012), -3.85, 0), (0.012, 0.6, hz - 0.08), 0.01)
        s.box("Trim", CHROME, (sx * (t + 0.012), 0.2, -1.35), (0.012, 0.75, 0.3), 0.02)
    s.box("Rubber", BLACK, (0, 0, -hz - 0.03), (t - 0.03, hy - 0.08, 0.05), 0.03)
    return s


def cork_board() -> Sculpt:
    """The staff notice board, centred on the origin with its back on the wall: a 6 x 4 cork
    board (its face at z = -0.3, where the memos go) in a moulded wooden frame, with the memos'
    four pins and a polaroid of a cheese."""
    s = Sculpt()
    s.box("Cork", CORK, (0, 0, -0.15), (3.02, 2.02, 0.15), 0.01)
    rng = np.random.default_rng(7)
    for _ in range(110):
        x, y = rng.uniform(-2.9, 2.9), rng.uniform(-1.9, 1.9)
        r = rng.uniform(0.015, 0.04)
        dot = [(x + r * math.cos(a) * rng.uniform(0.7, 1.0), y + r * math.sin(a) * rng.uniform(0.7, 1.0)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
        s.mesh("Speckle", CORK_DARK, extrude_mesh(dot, -0.303, -0.299))
    profile = fillet([(0, -0.3), (0, -0.4), (0.07, -0.46), (0.17, -0.44), (0.25, -0.36), (0.25, 0.0)], [0, 0.02, 0.04, 0.04, 0.04, 0], 3)
    s.mesh("Frame", WOOD_DARK, frame_mesh(3.0, 2.0, profile))
    head = [(0, 0), (0.05, 0), (0.05, 0.03), (0.035, 0.05), (0.035, 0.09), (0.075, 0.11), (0.075, 0.15), (0.05, 0.165), (0, 0.17)]
    pins = [(-1.6, 1.5, "PinRed", RED), (1.5, 1.7, "PinBlue", SKY), (1.4, -0.2, "PinGreen", LEAF), (-1.4, -0.3, "PinYellow", STRIPE), (-0.1, 0.42, "PinRed", RED)]
    for x, y, part, color in pins:
        s.lathe(part, color, head, at=(x, y, -0.355 if y != 0.42 else -0.318), R=FRONT, segments=8)
    # a polaroid tucked under the memos
    pol = rot_z(8)
    s.box("Polaroid", WHITE, (-0.05, 0.05, -0.312), (0.36, 0.44, 0.006), 0.005, pol)
    s.box("Photo", (60, 90, 140), pol @ np.array([0, 0.07, 0]) + np.array([-0.05, 0.05, -0.32]), (0.3, 0.3, 0.003), 0.0, pol)
    wedge = [(-0.18, -0.1), (0.2, -0.1), (0.2, 0.08)]
    s.mesh("Polaroid2", CHEESE, extrude_mesh([tuple(pol[:2, :2] @ np.array(p)) for p in wedge], -0.326, -0.322, t=pol @ np.array([0, 0.04, 0]) + np.array([-0.05, 0.05, 0])))
    return s


# ------------------------------------------------------------------ the break room


def kitchenette() -> Sculpt:
    """The break room's kitchenette, 14 long with its back on the wall at z = 1.2: base units
    with drawers and doors on a dark plinth, a cream worktop (top at 3.3) with a steel sink and
    a swan-neck tap at x = -3, a tiled splashback with a row of cheese-yellow tiles, wall
    cupboards from 6.5 to 9.5 with a warm light strip under them, kitchen roll, washing-up
    liquid and a sponge. (The microwave and the coffee maker are separate models.)"""
    s = Sculpt()
    W = 7.0
    s.box("Plinth", CHARCOAL, (0, 0.26, 0.12), (W - 0.04, 0.26, 1.02), 0.02)
    s.box("Cabinet", CABINET, (0, 1.78, 0.06), (W, 1.24, 1.14), 0.03)
    for i in range(7):
        x = -6 + i * 2
        drawer = _box((x, 2.74, -1.12), (0.96, 0.24, 0.04), 0.03)
        door = _box((x, 1.47, -1.12), (0.96, 0.96, 0.04), 0.03) - _box((x, 1.47, -1.17), (0.74, 0.74, 0.025), 0.03)
        s.mesh("Doors", CABINET, (drawer + door).mesh())
        _handle(s, "Handles", (x - 0.36, 2.74), (x + 0.36, 2.74), -1.16)
        hx = x + (1 if i % 2 == 0 else -1) * 0.74
        _handle(s, "Handles", (hx, 1.95), (hx, 2.25), -1.16)
    # the worktop with the sink let into it
    top = _box((0, 3.15, -0.06), (W + 0.1, 0.15, 1.3), 0.05) - _box((-3, 3.15, -0.1), (1.1, 0.4, 0.7), 0.12)
    s.mesh("Worktop", CREAM, top.mesh())
    bowl = _box((-3, 2.86, -0.1), (1.14, 0.44, 0.74), 0.12) - _box((-3, 3.02, -0.1), (1.04, 0.5, 0.64), 0.14)
    rim = _box((-3, 3.31, -0.1), (1.24, 0.02, 0.84), 0.015) - _box((-3, 3.31, -0.1), (1.04, 0.1, 0.64), 0.12)
    s.mesh("Steel", STEEL, (bowl + rim).mesh(), reflectance=0.15)
    s.cyl("Drain", CHARCOAL, (-3, 2.53, 0.0), (-3, 2.545, 0.0), 0.12, 0.0)
    s.cyl("Chrome", CHROME, (-3, 3.3, 0.86), (-3, 3.5, 0.86), 0.1, 0.02)
    neck = [(-3, 3.45, 0.86), (-3, 4.15, 0.86), (-3, 4.45, 0.68), (-3, 4.35, 0.42), (-3, 4.08, 0.34)]
    s.rope("Chrome", CHROME, neck, 0.05, sides=10, samples=5)
    s.box("Chrome", CHROME, (-2.82, 3.72, 0.86), (0.14, 0.03, 0.03), 0.02, rot_z(15))
    # tiled splashback: white tiles, grout lines and a row of cheese tiles
    s.box("Tiles", WHITE, (0, 4.9, 1.17), (W, 1.6, 0.03), 0.0)
    for k in range(29):
        s.box("Grout", GROUT, (-W + k * 0.5, 4.9, 1.136), (0.012, 1.6, 0.004), 0.0)
    for k in range(1, 7):
        s.box("Grout", GROUT, (0, 3.3 + k * 0.5, 1.136), (W, 0.012, 0.004), 0.0)
    s.box("TilesCheese", CHEESE, (0, 5.55, 1.135), (W, 0.24, 0.006), 0.0)
    # wall cupboards with a crown moulding and a light strip underneath
    s.box("Cabinet", CABINET, (0, 8.0, 0.4), (W, 1.5, 0.8), 0.03)
    s.box("Cabinet", CABINET_DARK, (0, 9.53, 0.36), (W + 0.12, 0.07, 0.9), 0.03)
    for i in range(7):
        x = -6 + i * 2
        door = _box((x, 8.0, -0.43), (0.96, 1.44, 0.04), 0.03) - _box((x, 8.0, -0.48), (0.74, 1.22, 0.025), 0.03)
        s.mesh("Doors", CABINET, door.mesh())
        hx = x + (1 if i % 2 == 0 else -1) * 0.74
        _handle(s, "Handles", (hx, 6.75), (hx, 7.05), -0.47)
    s.box("LightStrip", WARM_LIGHT, (0, 6.47, -0.25), (W - 0.4, 0.02, 0.05), 0.0, material="Neon")
    # kitchen roll on its stand, washing-up liquid and a sponge
    s.cyl("Chrome", CHROME, (0.4, 3.3, 0.7), (0.4, 3.33, 0.7), 0.24, 0.01)
    s.cyl("Chrome", CHROME, (0.4, 3.3, 0.7), (0.4, 4.6, 0.7), 0.025, 0.01)
    s.lathe("Roll", WHITE, [(0.05, 3.36), (0.22, 3.36), (0.22, 4.4), (0.05, 4.4)], at=(0.4, 0, 0.7), segments=20)
    bottle = fillet([(0, 0), (0.16, 0), (0.16, 0.55), (0.06, 0.68), (0.05, 0.8), (0, 0.8)], [0, 0.03, 0.06, 0.04, 0.01, 0], 3)
    s.lathe("Soap", (90, 190, 110), bottle, at=(-4.55, 3.3, 0.55), segments=14)
    s.lathe("Soap2", WHITE, [(0, 0.8), (0.04, 0.8), (0.04, 0.9), (0, 0.9)], at=(-4.55, 3.3, 0.55), segments=8)
    s.box("Sponge", STRIPE, (-1.6, 3.38, 0.45), (0.22, 0.06, 0.14), 0.03, rot_y(20))
    s.box("Sponge2", LEAF, (-1.6, 3.46, 0.45), (0.22, 0.025, 0.14), 0.015, rot_y(20))
    return s


def microwave() -> Sculpt:
    """A microwave, 2.4 wide, 1.5 tall and 1.6 deep: a white case, the door with a dark window
    on the left (as you face it), the keypad on the right with a display (anchor Display, for
    its blinking 12:00)."""
    s = Sculpt()
    s.box("Body", WHITE, (0, 0.78, 0), (1.2, 0.72, 0.8), 0.1)
    door = _box((0.3, 0.78, -0.8), (0.86, 0.66, 0.05), 0.05) - _box((0.36, 0.78, -0.86), (0.62, 0.46, 0.03), 0.04)
    s.mesh("Door", (236, 236, 238), door.mesh())
    s.box("Window", (26, 28, 34), (0.36, 0.78, -0.8), (0.64, 0.48, 0.02), 0.02)
    s.box("Handle", CHARCOAL, (-0.48, 0.78, -0.9), (0.045, 0.52, 0.05), 0.03)
    s.box("Panel", (214, 216, 222), (-0.86, 0.78, -0.81), (0.29, 0.64, 0.02), 0.02)
    s.box("Display", BLACK, (-0.86, 1.2, -0.83), (0.22, 0.09, 0.01), 0.01)
    s.anchor("Display", (-0.86, 1.2, -0.845), size=(0.4, 0.16))
    for r in range(4):
        for c in range(3):
            s.box("Buttons", CHARCOAL, (-0.98 + c * 0.12, 0.95 - r * 0.12, -0.835), (0.045, 0.04, 0.012), 0.012)
    s.box("Start", (90, 190, 110), (-0.86, 0.38, -0.835), (0.18, 0.06, 0.014), 0.014)
    for k in range(5):
        s.box("Vents", CHARCOAL, (-1.205, 1.05 - k * 0.12, 0.25), (0.006, 0.025, 0.4), 0.0)
    for x in (-1.0, 1.0):
        for z in (-0.6, 0.6):
            s.cyl("Feet", BLACK, (x, 0.0, z), (x, 0.06, z), 0.07, 0.01)
    return s


def coffee_maker() -> Sculpt:
    """A drip coffee maker, 1.25 wide: a charcoal base and tower with a water window, a hot plate
    with a glass pot of coffee on it, and a red power light."""
    s = Sculpt()
    s.box("Body", CHARCOAL, (0, 0.09, 0.0), (0.62, 0.09, 0.66), 0.05)
    s.box("Body", CHARCOAL, (0, 1.0, 0.42), (0.62, 0.95, 0.24), 0.08)
    s.box("Body", CHARCOAL, (0, 1.78, 0.0), (0.62, 0.17, 0.66), 0.08)
    s.box("Water", (110, 170, 210), (0, 1.05, 0.175), (0.28, 0.5, 0.012), 0.01)
    s.style("Water", transparency=0.3)
    s.box("Light", (255, 70, 60), (0.42, 0.1, -0.665), (0.06, 0.03, 0.01), 0.008, material="Neon")
    s.cyl("Plate", (40, 40, 44), (0, 0.18, -0.2), (0, 0.2, -0.2), 0.4, 0.01)
    pot = fillet([(0, 0), (0.36, 0), (0.42, 0.22), (0.37, 0.52), (0.26, 0.7), (0.27, 0.8), (0, 0.8)], [0, 0.04, 0.12, 0.1, 0.03, 0.01, 0], 4)
    s.lathe("Pot", GLASS, pot, at=(0, 0.2, -0.2), segments=24)
    s.style("Pot", transparency=0.55, reflectance=0.1)
    s.lathe("Coffee", COFFEE, fillet([(0, 0.01), (0.34, 0.01), (0.39, 0.22), (0.375, 0.4), (0, 0.4)], [0, 0.04, 0.1, 0.02, 0], 3), at=(0, 0.2, -0.2), segments=24)
    s.lathe("Lid", BLACK, [(0, 0.78), (0.29, 0.78), (0.29, 0.88), (0.2, 0.93), (0, 0.94)], at=(0, 0.2, -0.2), segments=20)
    s.rope("Lid", BLACK, [(0.3, 0.92, -0.2), (0.5, 0.9, -0.2), (0.58, 0.65, -0.2), (0.44, 0.42, -0.2)], 0.05, sides=8, samples=4)
    return s


def fridge() -> Sculpt:
    """A rounded retro fridge, 3 wide, 7.2 tall and 2.6 deep: a freezer door over the main door,
    long chrome handles on the left (as you face it), a chrome badge, a kick grille, magnets, a
    photo and the note (anchor Note: the yellow note on the freezer door)."""
    s = Sculpt()
    s.box("Body", FRIDGE, (0, 3.72, 0.08), (1.5, 3.48, 1.22), 0.32)
    s.box("Doors", FRIDGE, (0, 6.15, -1.17), (1.46, 1.0, 0.09), 0.14)
    s.box("Doors", FRIDGE, (0, 2.62, -1.17), (1.46, 2.42, 0.09), 0.14)
    s.box("Gasket", (200, 200, 196), (0, 5.115, -1.12), (1.38, 0.03, 0.05), 0.0)
    for (y0, y1) in ((5.55, 6.75), (2.9, 4.6)):
        _handle(s, "Chrome", (1.18, y0), (1.18, y1), -1.25, 0.065, 0.2)
    badge = [(0.3 * math.cos(math.radians(a)), 0.11 * math.sin(math.radians(a))) for a in range(0, 360, 20)]
    s.mesh("Chrome", CHROME, extrude_mesh(badge, -0.03, 0.0, t=(-0.75, 4.75, -1.26)))
    s.box("Grille", CHARCOAL, (0, 0.32, -1.02), (1.3, 0.13, 0.04), 0.03)
    for k in range(9):
        s.box("Grille2", (90, 92, 100), (-1.12 + k * 0.28, 0.32, -1.065), (0.05, 0.09, 0.006), 0.0)
    for x in (-1.2, 1.2):
        for z in (-0.9, 1.0):
            s.cyl("Feet", BLACK, (x, 0.0, z), (x, 0.2, z), 0.1, 0.02)
    # the note, held by a red magnet
    tilt = rot_z(math.degrees(0.08))
    s.box("Note", CHEESE, (-0.4, 6.0, -1.266), (0.8, 0.6, 0.006), 0.0, tilt)
    _stud(s, "Magnets", RED, tilt @ np.array([0, 0.5, 0]) + np.array([-0.4, 6.0, -1.27]), 0.09, 0.06, 12)
    up = tilt @ np.array([0, 1.0, 0])
    s.anchor("Note", (-0.4, 6.0, -1.275), up=up, size=(1.52, 1.12))
    # more magnets: a cheese wedge, a mouse, two buttons, and a photo
    s.mesh("Magnets2", CHEESE, extrude_mesh([(-0.18, -0.1), (0.2, -0.1), (0.2, 0.1)], -1.32, -1.26, t=(0.55, 3.95, 0)))
    s.add("Magnets3", (150, 150, 160), ellipsoid((-0.75, 3.3, -1.29), (0.16, 0.09, 0.05)), h=0.01, tol=0.004, tris=200)
    s.mesh("Magnets3", (150, 150, 160), _ball((-0.62, 3.36, -1.3), 0.05))
    s.mesh("Magnets3", (150, 150, 160), _ball((-0.66, 3.4, -1.3), 0.035))
    _stud(s, "Magnets4", SKY, (0.3, 2.5, -1.265), 0.07, 0.05, 10)
    _stud(s, "Magnets", RED, (-0.2, 1.4, -1.265), 0.07, 0.05, 10)
    photo = rot_z(-6)
    s.box("Photo", WHITE, (-0.2, 1.05, -1.265), (0.34, 0.4, 0.006), 0.0, photo)
    s.box("Photo2", (120, 180, 120), photo @ np.array([0, 0.06, 0]) + np.array([-0.2, 1.05, -1.272]), (0.28, 0.27, 0.003), 0.0, photo)
    return s


def vending_machine() -> Sculpt:
    """SNAX (cheese only): a red vending machine, 4 wide, 8 tall and 2.8 deep. A lit window on
    the left (as you face it) shows four shelves of spiral coils holding cheese snacks; on the
    right are a display, a keypad, a coin slot and a card reader; a push flap at the bottom and
    the logo header on top (anchor Logo). The light is added in the game."""
    s = Sculpt()
    W, D = 2.0, 1.4
    wx, wy, whx, why = 0.42, 4.6, 1.3, 2.55  # the window's middle and half size
    body = _box((0, 4.06, 0), (W, 3.94, D), 0.12)
    recess = _box((wx, wy, -D), (whx, why, 1.0), 0.05)
    tray = _box((wx, 1.08, -D), (whx, 0.42, 0.5), 0.05)
    s.mesh("Body", RED_DARK, (body - recess - tray).mesh())
    s.box("Backlight", (255, 236, 196), (wx, wy, -D + 0.97), (whx - 0.02, why - 0.02, 0.02), 0.0, material="Neon")
    s.box("Glass", GLASS, (wx, wy, -D - 0.02), (whx, why, 0.015), 0.0)
    s.style("Glass", transparency=0.7, reflectance=0.15)
    frame = rounded_rect(whx + 0.12, why + 0.12, 0.1, 3, wx, wy)
    hole = rounded_rect(whx, why, 0.05, 3, wx, wy)
    s.mesh("Trim", CHARCOAL, extrude_mesh(frame, -D - 0.06, -D + 0.01, holes=[hole]))
    cols = (wx - 0.86, wx, wx + 0.86)
    colors = [(CHEESE, "SnackA"), (ORANGE, "SnackB"), (SKY, "SnackC"), (LEAF, "SnackD"), (RED, "SnackE"), (PURPLE, "SnackF")]
    rng = np.random.default_rng(11)
    for r in range(4):
        y = 2.3 + r * 1.22
        s.box("Shelves", STEEL, (wx, y, -D + 0.5), (whx - 0.02, 0.025, 0.48), 0.0)
        s.box("Labels", WHITE, (wx, y - 0.02, -D + 0.03), (whx - 0.1, 0.05, 0.01), 0.0)
        for c, x in enumerate(cols):
            pts = []
            turns, per = 3, 8
            for k in range(turns * per + 1):
                a = 2 * math.pi * k / per
                zz = -D + 0.88 - 0.78 * k / (turns * per)
                pts.append((x + 0.3 * math.cos(a), y + 0.33 + 0.3 * math.sin(a), zz))
            s.rope("Coils", CHROME, pts, 0.022, sides=5, samples=2)
            color, part = colors[rng.integers(0, len(colors))]
            for k in range(2):
                z = -D + 0.22 + k * 0.27
                s.box(part, color, (x, y + 0.36, z), (0.24, 0.3, 0.06), 0.05)
    # the right-hand column: display, keypad, coin slot, card reader, coin return
    px = -1.42
    s.box("Panel", CHARCOAL, (px, 4.9, -D - 0.01), (0.42, 1.6, 0.02), 0.03)
    s.box("Display", BLACK, (px, 5.95, -D - 0.035), (0.3, 0.14, 0.01), 0.01)
    s.box("LED", LED_GREEN, (px, 5.95, -D - 0.047), (0.24, 0.07, 0.003), 0.0, material="Neon")
    for r in range(4):
        for c in range(3):
            s.box("Keys", CHROME, (px - 0.22 + c * 0.22, 5.4 - r * 0.22, -D - 0.045), (0.08, 0.08, 0.02), 0.02)
    s.box("Coin", CHROME, (px, 4.25, -D - 0.04), (0.18, 0.24, 0.02), 0.02)
    s.box("Slot", BLACK, (px, 4.3, -D - 0.062), (0.025, 0.12, 0.004), 0.0)
    s.box("Reader", BLACK, (px, 3.65, -D - 0.06), (0.22, 0.2, 0.04), 0.03)
    s.box("LED", LED_GREEN, (px + 0.14, 3.78, -D - 0.1), (0.025, 0.025, 0.004), 0.0, material="Neon")
    s.box("Slot", BLACK, (px, 3.25, -D - 0.03), (0.2, 0.12, 0.02), 0.02)
    # the flap in the tray and the logo header
    s.box("Flap", CHARCOAL, (wx, 1.12, -D + 0.12), (whx - 0.08, 0.36, 0.03), 0.03, rot_x(-12))
    s.box("Logo", CHEESE, (0, 7.48, -D - 0.025), (1.75, 0.42, 0.03), 0.08)
    s.anchor("Logo", (0, 7.48, -D - 0.06), size=(3.4, 0.82))
    for x in (-1.7, 1.7):
        for z in (-1.1, 1.1):
            s.cyl("Feet", BLACK, (x, 0.0, z), (x, 0.14, z), 0.1, 0.02)
    return s


def break_table() -> Sculpt:
    """The break room table, 6 x 3.6: a wood-look top (at 3.15) with a dark edge on four chrome
    legs and a charcoal apron."""
    s = Sculpt()
    s.mesh("Edge", CHARCOAL, _turned(rounded_prism(rounded_rect(3.0, 1.8, 0.35, 6), -0.13, 0.13, 0.04).mesh(), rot_x(90), (0, 2.98, 0)))
    s.mesh("Top", WOOD_LIGHT, _turned(extrude_mesh(rounded_rect(2.97, 1.77, 0.33, 6), -0.02, 0.02), rot_x(90), (0, 3.12, 0)))
    for x in (-2.5, 2.5):
        s.box("Apron", CHARCOAL, (x, 2.68, 0), (0.06, 0.16, 1.4), 0.02)
    for z in (-1.4, 1.4):
        s.box("Apron", CHARCOAL, (0, 2.68, z), (2.5, 0.16, 0.06), 0.02)
    for x in (-2.5, 2.5):
        for z in (-1.4, 1.4):
            s.cyl("Legs", CHROME, (x, 0.04, z), (x, 2.85, z), 0.1, 0.02)
            s.cyl("Feet", BLACK, (x, 0.0, z), (x, 0.05, z), 0.11, 0.01)
    return s


def break_chair() -> Sculpt:
    """A stacking chair: a teal moulded shell (part Shell) on four chrome legs. Seat top about
    2.1 up; the back at +Z."""
    s = Sculpt()
    centre = LineString([(-0.92, 1.9), (-0.82, 2.02), (-0.4, 2.06), (0.3, 2.04), (0.62, 2.1), (0.8, 2.4), (0.9, 3.0), (0.98, 3.6), (1.04, 4.05)])
    smooth = LineString(fillet(list(centre.coords), 0.25, 6))
    profile = smooth.buffer(0.065, cap_style="round", quad_segs=4)
    shell = Solid.of(side_mesh(profile, -0.86, 0.86))
    # narrow the back a little toward the top
    trim = []
    for sx in (-1, 1):
        trim.append(_box((sx * 1.05, 3.6, 1.0), (0.2, 0.7, 0.4), 0.0, rot_z(sx * -10)))
    s.mesh("Shell", TEAL, (shell - Solid.union_all(trim)).mesh())
    for sx in (-1, 1):
        for (z0, z1) in ((-0.62, -0.74), (0.56, 0.7)):
            s.cyl("Legs", CHROME, (sx * 0.7, 1.98, z0), (sx * 0.8, 0.04, z1), 0.055, 0.01)
            s.cyl("Feet", BLACK, (sx * 0.8, 0.0, z1), (sx * 0.8, 0.05, z1), 0.07, 0.01)
        s.cyl("Legs", CHROME, (sx * 0.76, 0.9, -0.69), (sx * 0.76, 0.9, 0.64), 0.04, 0.01)
    s.cyl("Legs", CHROME, (-0.72, 1.9, 0.0), (0.72, 1.9, 0.0), 0.04, 0.01)
    return s


def birthday_cake() -> Sculpt:
    """Gary's birthday cake on a cake stand (origin: the foot of the stand on the table): pink
    icing over sponge and jam, piped white icing, drips, a slice cut out and served on a plate
    beside it with a fork, and one blue candle (anchor Flame: where its flame is)."""
    s = Sculpt()
    stand = fillet([(0, 0), (0.5, 0), (0.46, 0.05), (0.17, 0.12), (0.14, 0.3), (1.2, 0.34), (1.22, 0.4), (0, 0.4)], [0, 0.02, 0.04, 0.05, 0.03, 0.02, 0.02, 0], 3)
    s.lathe("Stand", WHITE, stand)
    # the cake, in layers, with a slice taken out toward the front
    def cyl_solid(r, y0, y1):
        return Solid.of(lathe_mesh([(0, y0), (r, y0), (r, y1), (0, y1)], 40))
    a0, a1 = 228.0, 282.0
    wedge_out = [(0, 0)] + [(1.6 * math.cos(math.radians(a)), -1.6 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 6)]
    wedge = Solid.of(extrude_mesh(wedge_out, 0.2, 2.0, R=rot_x(-90)))
    sponge = cyl_solid(0.92, 0.42, 0.78) + cyl_solid(0.92, 0.85, 1.2)
    jam = cyl_solid(0.92, 0.78, 0.85)
    frosting = (cyl_solid(0.98, 0.4, 1.3) - cyl_solid(0.92, 0.3, 1.2))
    for part, color, solid in (("Sponge", SPONGE, sponge), ("Jam", JAM, jam), ("Frosting", PINK, frosting)):
        s.mesh(part, color, (solid - wedge).mesh())
    # piped icing round the top and drips down the side
    rng = np.random.default_rng(4)
    for k in range(22):
        a = 360.0 * k / 22
        if a0 - 6 < a < a1 + 6:
            continue
        c, sn = math.cos(math.radians(a)), math.sin(math.radians(a))
        s.mesh("Piping", WHITE, _ball((0.86 * c, 1.34, 0.86 * sn), 0.07))
        length = rng.uniform(0.12, 0.34)
        s.mesh("Frosting", PINK, _pill((0.975 * c, 1.24, 0.975 * sn), (0.975 * c, 1.24 - length, 0.975 * sn), 0.045, 6))
    # the candle and its flame
    cx, cz = 0.3, 0.3
    s.lathe("Candle", SKY, [(0, 1.3), (0.06, 1.3), (0.06, 1.82), (0, 1.82)], at=(cx, 0, cz), segments=10)
    for y in (1.42, 1.58, 1.74):
        s.lathe("Stripes", WHITE, [(0.058, y), (0.064, y), (0.064, y + 0.04), (0.058, y + 0.04)], at=(cx, 0, cz), segments=10)
    s.cyl("Wick", BLACK, (cx, 1.82, cz), (cx, 1.88, cz), 0.012, 0.0)
    flame = fillet([(0, 1.86), (0.05, 1.9), (0.055, 1.96), (0.02, 2.06), (0, 2.12)], [0, 0.02, 0.03, 0.02, 0], 3)
    s.lathe("Flame", FLAME, flame, at=(cx, 0, cz), segments=10, material="Neon")
    s.anchor("Flame", (cx, 1.98, cz), size=(0.2, 0.3))
    # the slice on a plate, with a fork
    plate = fillet([(0, 0), (0.42, 0), (0.5, 0.06), (0.52, 0.07), (0, 0.06)], [0, 0.02, 0.02, 0.01, 0], 2)
    px, pz = 1.6, -0.85
    s.lathe("Stand", WHITE, plate, at=(px, 0, pz), segments=24)
    mid = math.radians((a0 + a1) / 2)
    turn = rot_y(math.degrees(mid) + 90.0 + 35.0)
    tip = np.array([0.46 * math.cos(mid), 0, 0.46 * math.sin(mid)])
    for part, color, solid in (("Sponge", SPONGE, sponge), ("Jam", JAM, jam), ("Frosting", PINK, frosting)):
        piece = (solid & wedge).mesh()
        piece = Mesh(piece.verts - tip.astype(piece.verts.dtype), piece.faces, piece.normals)
        s.mesh(part, color, _turned(piece, turn, (px, 0.06 - 0.4, pz)))
    fork = [(-0.03, -0.3), (0.03, -0.3), (0.035, 0.05), (0.07, 0.08), (0.07, 0.22), (0.045, 0.22), (0.045, 0.1), (0.012, 0.1), (0.012, 0.22), (-0.012, 0.22), (-0.012, 0.1), (-0.045, 0.1), (-0.045, 0.22), (-0.07, 0.22), (-0.07, 0.08), (-0.035, 0.05)]
    s.mesh("Fork", CHROME, _turned(extrude_mesh(fork, -0.008, 0.008), rot_y(-30) @ rot_x(90), (px - 0.1, 0.085, pz - 0.28)))
    return s


def sofa() -> Sculpt:
    """The break room sofa, 8 wide and 2.75 deep (z from -1.25 to 1.5): purple, on short wooden
    feet, three seat cushions, three tufted back cushions, rolled arms, a cheese cushion with
    holes printed on it and the TV remote."""
    s = Sculpt()
    s.box("Base", SOFA_DARK, (0, 0.86, 0.12), (3.9, 0.46, 1.33), 0.14)
    s.box("Base", SOFA_DARK, (0, 2.72, 1.18), (3.9, 1.34, 0.3), 0.22)
    feet = fillet([(0, 0), (0.08, 0), (0.12, 0.42), (0, 0.42)], [0, 0.01, 0.01, 0], 2)
    for x in (-3.55, 3.55):
        for z in (-0.98, 1.2):
            s.lathe("Feet", WOOD_DARK, feet, at=(x, 0, z), segments=10)
    for x in (-2.3, 0.0, 2.3):
        s.box("Cushions", PURPLE, (x, 1.69, -0.18), (1.12, 0.36, 1.1), 0.28)
        s.box("Cushions", PURPLE, (x, 2.86, 0.72), (1.1, 0.94, 0.27), 0.25, rot_x(10))
        for bx in (-0.45, 0.45):
            for by in (2.55, 3.25):
                p = np.array([x + bx, by, 0.72 + (by - 2.86) * math.tan(math.radians(10)) - 0.28 / math.cos(math.radians(10))])
                s.lathe("Buttons", SOFA_DARK, [(0, -0.02), (0.06, -0.02), (0.065, 0.0), (0.04, 0.03), (0, 0.035)], at=p, R=rot_x(10) @ FRONT, segments=10)
    for sx in (-1, 1):
        s.box("Base", SOFA_DARK, (sx * 3.58, 1.85, 0.1), (0.42, 0.95, 1.34), 0.24)
        s.cyl("Base", SOFA_DARK, (sx * 3.6, 2.78, -1.24), (sx * 3.6, 2.78, 1.42), 0.47, 0.22)
    # the cheese cushion, and the remote
    pillow = round_box((0, 0, 0), (0.6, 0.55, 0.13), 0.13)
    R = rot_z(12) @ rot_x(-22)
    at = np.array([-2.05, 2.62, 0.32])
    placed = place(pillow, R, at)
    s.add("Pillow", CHEESE, placed, h=0.02, tol=0.006, tris=900)
    rng = np.random.default_rng(2)
    for k in range(6):
        local = np.array([rng.uniform(-0.42, 0.42), rng.uniform(-0.38, 0.38), -0.5])
        o = R @ local + at
        d = R @ np.array([0, 0, 1.0])
        p = surface_hit(placed, o, d)
        n = surface_normal(placed, p)
        s.lathe("PillowSpots", RIND, [(0, 0), (0.07 + 0.03 * (k % 2), 0), (0.07 + 0.03 * (k % 2), 0.012), (0, 0.012)], at=p - n * 0.004, R=_towards(n), segments=10)
    s.box("Remote", BLACK, (1.6, 2.1, -0.4), (0.09, 0.04, 0.32), 0.03, rot_y(25))
    for k in range(3):
        s.box("RemoteKeys", (200, 60, 60) if k == 0 else (180, 180, 190), rot_y(25) @ np.array([0, 0, -0.2 + k * 0.1]) + np.array([1.6, 2.145, -0.4]), (0.04, 0.008, 0.025), 0.006, rot_y(25))
    return s


def wall_tv() -> Sculpt:
    """CHEESE NEWS 24's set: a slim black TV, 6 x 3.6, on a wall arm. Its middle is at the origin
    and its back on the wall. Anchor Screen: the picture (5.6 x 3.2)."""
    s = Sculpt()
    s.box("Mount", CHARCOAL, (0, 0, -0.04), (0.6, 0.5, 0.04), 0.02)
    s.box("Mount", CHARCOAL, (0, 0, -0.16), (0.12, 0.12, 0.12), 0.03)
    s.box("Body", BLACK, (0, 0, -0.27), (2.4, 1.3, 0.06), 0.2)
    bezel = _box((0, 0, -0.39), (3.0, 1.8, 0.07), 0.05) - _box((0, 0, -0.47), (2.82, 1.62, 0.04), 0.02)
    s.mesh("Body", BLACK, bezel.mesh())
    s.box("Screen", SCREEN, (0, 0, -0.43), (2.83, 1.63, 0.005), 0.0)
    s.anchor("Screen", (0, 0, -0.445), size=(5.6, 3.2))
    s.box("Logo", CHROME, (0, -1.71, -0.462), (0.2, 0.035, 0.004), 0.0)
    s.box("LED", (255, 60, 50), (2.75, -1.71, -0.462), (0.025, 0.025, 0.004), 0.0, material="Neon")
    return s


MODELS = {
    "WallClock": wall_clock,
    "Extinguisher": extinguisher,
    "TimeClock": time_clock,
    "CoatStand": coat_stand,
    "SlatBench5": lambda: slat_bench(5.0, (-2.0, 2.0)),
    "SlatBench9": lambda: slat_bench(9.0, (-3.8, 0.0, 3.8)),
    "DoorLeaf": door_leaf,
    "BackDoorLeaf": back_door_leaf,
    "SwingDoor": swing_door,
    "CorkBoard": cork_board,
    "Kitchenette": kitchenette,
    "Microwave": microwave,
    "CoffeeMaker": coffee_maker,
    "Fridge": fridge,
    "VendingMachine": vending_machine,
    "BreakTable": break_table,
    "BreakChair": break_chair,
    "BirthdayCake": birthday_cake,
    "Sofa": sofa,
    "WallTV": wall_tv,
}
