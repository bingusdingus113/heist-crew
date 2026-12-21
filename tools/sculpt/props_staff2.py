"""The staff wing, sculpted, part two. The locker room: lockers (shut, padlocked, and Gary's
one standing open), a folded towel, a pair of boots, the wash basin under its mirror and the
cap rail. The curator's office: the pedestal desk and everything on it, the banker's lamp, the
leather chair, visitors' chairs, bookcases, the floor globe and filing cabinets. The storage
room: steel shelving full of boxes, the janitor's cart, a stepladder, the lost and found box
and paint tins.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise. Things fixed to a
wall have their back on the wall at z = 0 and stick out toward -Z. (Seen from the front, a
model's +X side is on the viewer's left.)
"""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, arc_points, extrude_mesh, frame_mesh, rounded_prism, rounded_rect
from mesher import Mesh, box_mesh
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
    LEAF_DARK,
    NAVY,
    ORANGE,
    RED,
    RED_DARK,
    SKY,
    STEEL,
    STRIPE,
    TEAL,
    WHITE,
    WOOD,
    WOOD_DARK,
    WOOD_LIGHT,
)
from props_staff import CORK, CORK_DARK, FRONT, _ball, _pill, _rod, _towards, _turned
from sdf import blend, bumps, capsule, displace, ellipsoid, fillet, half_space, inflate, intersect, place, rot_x, rot_y, rot_z, round_box, sphere, union

METAL = (120, 132, 150)
LOCKER_DOOR = (140, 152, 170)
LEATHER = (96, 40, 32)
LEATHER_DARK = (70, 28, 24)
SEAT_RED = (150, 42, 52)
DESK_TOP = (90, 56, 36)
INLAY = (40, 92, 62)
GOLD = (236, 186, 64)
KRAFT = (196, 156, 110)
KRAFT_DARK = (172, 132, 88)
TAPE = (222, 200, 150)
NAVY_DARK = (28, 38, 70)
CERAMIC = (246, 246, 242)
MIRROR = (200, 220, 230)
CHICKEN = (252, 214, 60)
LAMP_GREEN = (30, 120, 70)
ALU = (190, 196, 204)


def _box(c, half, r=0.04, R=None) -> Solid:
    return Solid.of(box_mesh(np.asarray(c, dtype=np.float64), np.asarray(half, dtype=np.float64), r, R))


def _about(mesh: Mesh, R, pivot) -> Mesh:
    """The mesh turned by R about a pivot point."""
    p = np.asarray(pivot, dtype=np.float64)
    return _turned(mesh, R, p - np.asarray(R) @ p)


def _cap(s: Sculpt, at, R, part="Cap", band="CapBand", badge="Brass"):
    """A guard's peaked cap, its crown's middle at `at`, turned by R (upright, peak toward -Z)."""
    at = np.asarray(at, dtype=np.float64)
    crown = fillet([(0, 0), (0.29, 0), (0.3, 0.12), (0.42, 0.3), (0.41, 0.37), (0, 0.39)], [0, 0.02, 0.05, 0.06, 0.06, 0], 4)
    s.lathe(part, NAVY, crown, at=at, R=R, tol=0.006)
    s.lathe(band, BLACK, [(0.305, 0.03), (0.322, 0.03), (0.33, 0.14), (0.313, 0.14)], at=at, R=R)
    peak = intersect(ellipsoid((0, 0.06, -0.22), (0.31, 0.03, 0.25), R=rot_x(-14)), half_space((0, 0, -0.2), (0, 0, 1)))
    s.add(band, BLACK, place(peak, R, at), h=0.012, tol=0.004, tris=500)
    star = [(0.1 * math.sin(math.radians(36 * k)) * (1 if k % 2 == 0 else 0.45), 0.1 * math.cos(math.radians(36 * k)) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
    s.mesh(badge, BRASS, _turned(extrude_mesh(star, -0.015, 0.0), R, at + np.asarray(R) @ np.array([0, 0.22, -0.33])))


# ------------------------------------------------------------------ the locker room


def _locker_door(s: Sculpt, number_anchor: bool, R=None, pivot=(0, 0, 0)):
    """A locker door in its shut place (front face toward -Z at z = -0.96), optionally swung by
    R about the hinge pivot: louvred vents, a lift handle with a hasp, a number plate and hinges."""
    def put(part, color, mesh, **kw):
        s.mesh(part, color, mesh if R is None else _about(mesh, R, pivot), **kw)

    D = 0.9
    put("Door", LOCKER_DOOR, box_mesh(np.array([0, 3.55, -D - 0.03]), np.array([0.85, 3.3, 0.03]), 0.03))
    for y in [6.4 - k * 0.16 for k in range(5)] + [1.25 - k * 0.16 for k in range(4)]:
        put("Vents", (40, 44, 52), box_mesh(np.array([0, y, -D - 0.062]), np.array([0.42, 0.028, 0.004]), 0.0))
        put("Door", LOCKER_DOOR, box_mesh(np.array([0, y + 0.035, -D - 0.075]), np.array([0.44, 0.012, 0.022]), 0.008, rot_x(-30)))
    put("Chrome", CHROME, box_mesh(np.array([0.6, 3.6, -D - 0.09]), np.array([0.055, 0.3, 0.035]), 0.025))
    put("Chrome", CHROME, box_mesh(np.array([0.6, 3.15, -D - 0.08]), np.array([0.07, 0.05, 0.025]), 0.012))
    put("Plate", WHITE, box_mesh(np.array([0, 5.35, -D - 0.065]), np.array([0.26, 0.16, 0.005]), 0.01))
    for y in (1.0, 3.6, 6.2):
        put("Hinges", STEEL, _rod((-0.88, y - 0.2, -D - 0.03), (-0.88, y + 0.2, -D - 0.03), 0.035, 8))
    if number_anchor:
        pos = np.array([0, 5.35, -D - 0.075])
        look = np.array([0, 0, -1.0])
        if R is not None:
            pos = np.asarray(R) @ (pos - np.asarray(pivot)) + np.asarray(pivot)
            look = np.asarray(R) @ look
        s.anchor("Number", pos, look=look, size=(0.48, 0.28))


def locker(padlock: bool = False) -> Sculpt:
    """A shut steel locker, 1.8 wide, 7 tall and 1.8 deep, hinged on its -X side with the handle
    on +X, on a dark plinth. Anchor Number: the plate on its door. With a brass padlock through
    the hasp if `padlock`."""
    s = Sculpt()
    D = 0.9
    s.box("Body", METAL, (0, 3.6, 0.02), (0.9, 3.42, D - 0.02), 0.03)
    s.box("Body", METAL, (0, 7.0, 0.0), (0.92, 0.03, D + 0.02), 0.015)
    s.box("Plinth", CHARCOAL, (0, 0.09, 0.05), (0.86, 0.09, D - 0.1), 0.02)
    _locker_door(s, True)
    if padlock:
        s.box("Padlock", BRASS, (0.6, 2.86, -D - 0.13), (0.11, 0.13, 0.05), 0.04)
        s.ring("Shackle", CHROME, (0.6, 3.0, -D - 0.13), 0.07, 0.018, R=rot_x(90), arc=(0, 180))
        s.box("Keyhole", BLACK, (0.6, 2.82, -D - 0.181), (0.012, 0.04, 0.003), 0.0)
    return s


def locker_open() -> Sculpt:
    """Gary's locker, standing open (the door swung 105 degrees out on its hinge at -X): his spare
    uniform on a hanger, his cap on the shelf, a photo of a cheese taped inside the door, a little
    mirror, and at the bottom a rubber chicken, obviously. Anchor Number: on the door."""
    s = Sculpt()
    D = 0.9
    # the carcass: back, sides, top, bottom and a shelf
    s.box("Body", METAL, (0, 3.6, D - 0.03), (0.9, 3.42, 0.03), 0.01)
    for x in (-0.87, 0.87):
        s.box("Body", METAL, (x, 3.6, 0.0), (0.03, 3.42, D), 0.01)
    s.box("Body", METAL, (0, 7.0, 0.0), (0.92, 0.03, D + 0.02), 0.015)
    s.box("Body", METAL, (0, 0.22, 0.0), (0.88, 0.04, D), 0.01)
    s.box("Body", METAL, (0, 6.15, 0.05), (0.84, 0.025, D - 0.05), 0.01)
    s.mesh("Chrome", CHROME, _rod((-0.84, 5.95, 0.2), (0.84, 5.95, 0.2), 0.03, 8))
    s.box("Inside", (88, 98, 116), (0, 3.6, D - 0.065), (0.84, 3.36, 0.005), 0.0)
    s.box("Plinth", CHARCOAL, (0, 0.09, 0.05), (0.86, 0.09, D - 0.1), 0.02)
    # the door, swung open
    R = rot_y(105)
    pivot = (-0.88, 0, -D - 0.03)
    _locker_door(s, True, R, pivot)
    s.mesh("Photo", WHITE, _about(box_mesh(np.array([0.1, 4.7, -D + 0.006]), np.array([0.3, 0.36, 0.004]), 0.0, rot_z(-5)), R, pivot))
    s.mesh("Photo2", CHEESE, _about(extrude_mesh([(-0.15, -0.1), (0.18, -0.1), (0.18, 0.12)], -D + 0.008, -D + 0.012, t=(0.1, 4.75, 0)), R, pivot))
    s.mesh("Photo3", RED, _about(extrude_mesh([(0, -0.05), (0.06, 0.02), (0.03, 0.06), (0, 0.035), (-0.03, 0.06), (-0.06, 0.02)], -D + 0.008, -D + 0.012, t=(0.22, 4.52, 0)), R, pivot))
    s.mesh("Mirror", MIRROR, _about(box_mesh(np.array([0.05, 5.6, -D + 0.006]), np.array([0.32, 0.22, 0.004]), 0.01), R, pivot), reflectance=0.5)
    # the spare uniform on a hanger
    s.ring("Chrome", CHROME, (0, 5.95, 0.2), 0.07, 0.012, R=rot_x(90), arc=(-30, 200))
    s.rope("Chrome", CHROME, [(-0.45, 5.55, 0.2), (0, 5.85, 0.2), (0.45, 5.55, 0.2)], 0.018, sides=6, samples=4)
    shirt = blend([round_box((0, 4.65, 0.2), (0.4, 0.95, 0.12), 0.12), capsule((-0.42, 5.5, 0.2), (0.42, 5.5, 0.2), 0.16), capsule((-0.5, 5.45, 0.2), (-0.56, 4.2, 0.22), 0.13), capsule((0.5, 5.45, 0.2), (0.56, 4.2, 0.22), 0.13)], 0.1)
    s.add("Uniform", NAVY, shirt, h=0.025, tol=0.008, tris=1400)
    s.box("Uniform2", NAVY_DARK, (0, 5.5, 0.07), (0.16, 0.12, 0.03), 0.03)
    for y in (5.05, 4.65, 4.25):
        p = np.array([0.08, y, 0.2 - 0.12 - 0.12 + 0.005])
        s.mesh("Brass", BRASS, _ball(p, 0.035))
    _cap(s, (0.0, 6.18, 0.15), rot_y(20))
    # a rubber chicken, obviously
    c = np.array([0.15, 0.16, -0.15])
    body = ellipsoid(c + (0, 0.3, 0), (0.22, 0.2, 0.36), R=rot_x(-20))
    neck = capsule(c + (0, 0.42, -0.22), c + (0, 0.78, -0.36), 0.08)
    head = sphere(c + (0, 0.85, -0.38), 0.12)
    chicken = blend([body, neck, head], 0.06)
    s.add("Chicken", CHICKEN, chicken, h=0.015, tol=0.006, tris=900)
    s.lathe("Beak", ORANGE, [(0, 0), (0.05, 0), (0, 0.12)], at=c + (0, 0.85, -0.48), R=rot_x(-90), segments=8)
    s.add("Comb", RED, union(sphere(c + (0, 0.98, -0.38), 0.05), sphere(c + (0, 0.99, -0.31), 0.045), sphere(c + (0, 0.97, -0.44), 0.04)), h=0.01, tol=0.004, tris=200)
    for sx in (-1, 1):
        s.mesh("Eyes", BLACK, _ball(c + (sx * 0.09, 0.89, -0.46), 0.025))
    return s


def boots() -> Sculpt:
    """A guard's pair of black boots under the bench: one standing, one fallen over."""
    s = Sculpt()

    def boot(at, R):
        shaft = round_box((0, 0.6, 0.05), (0.16, 0.42, 0.18), 0.12)
        foot = round_box((0, 0.17, -0.1), (0.16, 0.13, 0.33), 0.12)
        toe = ellipsoid((0, 0.16, -0.35), (0.16, 0.13, 0.15))
        b = blend([shaft, foot, toe], 0.08)
        s.add("Boots", (34, 34, 38), place(b, R, at), h=0.02, tol=0.006, tris=900)
        sole = round_box((0, 0.03, -0.11), (0.17, 0.035, 0.42), 0.03)
        s.add("Soles", (90, 70, 50), place(sole, R, at), h=0.015, tol=0.004, tris=200)
        for k in range(3):
            y = 0.55 + k * 0.17
            s.mesh("Laces", (200, 200, 200), _turned(box_mesh(np.array([0, y, -0.13]), np.array([0.1, 0.012, 0.01]), 0.0), R, at))

    boot(np.array([0.0, 0.0, 0.0]), rot_y(10))
    boot(np.array([0.55, 0.17, 0.25]), rot_y(-60) @ rot_z(-90))
    return s


def towel() -> Sculpt:
    """A folded towel with a blue stripe."""
    s = Sculpt()
    s.box("Towel", WHITE, (0, 0.06, 0), (0.78, 0.06, 0.58), 0.05)
    s.box("Towel", WHITE, (0, 0.17, 0.02), (0.76, 0.06, 0.56), 0.05)
    s.box("Stripe", SKY, (0.45, 0.12, 0.01), (0.1, 0.12, 0.585), 0.04)
    return s


def wash_basin() -> Sculpt:
    """A wall basin under a mirror. The mirror's middle is at the origin (its back on the wall),
    the basin's rim 2.3 below it: a chrome-framed mirror, a glass shelf with a cup, toothbrush and
    comb, a white basin with a mixer tap and a chrome trap, and a soap dispenser."""
    s = Sculpt()
    s.box("Mirror", MIRROR, (0, 0, -0.05), (1.45, 1.65, 0.02), 0.01, reflectance=0.6)
    prof = fillet([(0, -0.03), (0, -0.09), (0.05, -0.11), (0.1, -0.09), (0.1, 0.0)], [0, 0.02, 0.03, 0.02, 0], 2)
    s.mesh("Chrome", CHROME, frame_mesh(1.45, 1.65, prof))
    s.box("Shelf", GLASS, (0, -1.85, -0.26), (1.1, 0.025, 0.2), 0.01)
    s.style("Shelf", transparency=0.4)
    for x in (-0.9, 0.9):
        s.mesh("Chrome", CHROME, _rod((x, -1.89, 0), (x, -1.89, -0.3), 0.03))
    cup = [(0, 0), (0.12, 0), (0.14, 0.3), (0.12, 0.3), (0.1, 0.03), (0, 0.03)]
    s.lathe("Cup", SKY, cup, at=(0.5, -1.825, -0.26), segments=12)
    s.mesh("Brush", (240, 240, 240), _rod((0.5, -1.8, -0.26), (0.56, -1.35, -0.3), 0.02, 6))
    s.box("Brush2", RED, (0.565, -1.33, -0.31), (0.03, 0.07, 0.03), 0.01)
    s.box("Comb", BLACK, (-0.4, -1.81, -0.24), (0.32, 0.015, 0.05), 0.01, rot_y(10))
    # the basin
    bowl = _box((0, -2.55, -0.82), (1.3, 0.28, 0.8), 0.2) - _box((0, -2.36, -0.86), (1.1, 0.3, 0.6), 0.24)
    s.mesh("Basin", CERAMIC, bowl.mesh())
    s.cyl("Chrome", CHROME, (0, -2.27, -0.2), (0, -2.15, -0.2), 0.09, 0.02)
    s.rope("Chrome", CHROME, [(0, -2.17, -0.2), (0, -1.95, -0.2), (0, -1.92, -0.42), (0, -2.05, -0.58)], 0.04, sides=8, samples=4)
    s.box("Chrome", CHROME, (0.0, -1.94, -0.1), (0.04, 0.03, 0.14), 0.02, rot_x(25))
    s.rope("Chrome", CHROME, [(0, -2.83, -0.85), (0, -3.25, -0.85), (0, -3.5, -0.7), (0, -3.35, -0.45), (0, -3.3, -0.02)], 0.06, sides=8, samples=4)
    # soap dispenser beside the mirror
    s.box("Soap", WHITE, (-1.9, -0.9, -0.2), (0.2, 0.32, 0.2), 0.08)
    s.box("Soap2", (120, 200, 150), (-1.9, -0.95, -0.405), (0.14, 0.16, 0.01), 0.02)
    s.box("Chrome", CHROME, (-1.9, -1.28, -0.24), (0.08, 0.04, 0.1), 0.02)
    return s


def cap_rail() -> Sculpt:
    """A wooden hook rail with three guards' caps hanging on it. The rail is at the origin on
    the wall; the caps hang 0.9 below their hooks, crowns facing out."""
    s = Sculpt()
    s.box("Rail", WOOD_DARK, (0, 0, -0.1), (3.0, 0.2, 0.1), 0.04)
    for x in (-2.0, 0.0, 2.0):
        s.rope("Hooks", BRASS, [(x, 0, -0.18), (x, -0.05, -0.4), (x, 0.05, -0.55), (x, 0.15, -0.55)], 0.035, sides=6, samples=4)
        _cap(s, (x, -0.62, -0.42), rot_x(-35) @ rot_y(math.copysign(10, x) if x else 0))
    for x in (-2.8, 2.8):
        s.mesh("Brass", BRASS, _rod((x, 0, -0.2), (x, 0, -0.22), 0.05, 8))
    return s


# ------------------------------------------------------------------ the curator's office


def curator_desk() -> Sculpt:
    """Professor Camembert's pedestal desk, 7.4 x 3.8 (top at 3.3): the visitors' side (-Z) is
    panelled, the curator's side (+Z) has drawers with brass pulls. On it: a green leather inlay,
    papers, an inkwell and quill, a magnifying glass, the gold Gouda trophy and the brass
    nameplate (anchor Nameplate, facing -Z). Anchor Lamp: where the banker's lamp stands."""
    s = Sculpt()
    s.box("Top", DESK_TOP, (0, 3.16, 0), (3.7, 0.11, 1.9), 0.06)
    s.box("Top", DESK_TOP, (0, 3.0, 0), (3.62, 0.06, 1.82), 0.03)
    s.box("Inlay", INLAY, (0, 3.272, 0.12), (2.1, 0.006, 1.05), 0.004)
    for z in (0.12 - 0.98, 0.12 + 0.98):
        s.box("Gold", GOLD, (0, 3.279, z), (2.03, 0.003, 0.012), 0.0)
    for x in (-2.03, 2.03):
        s.box("Gold", GOLD, (x, 3.279, 0.12), (0.012, 0.003, 0.98), 0.0)
    for sx in (-1, 1):
        x = sx * 2.45
        s.box("Wood", WOOD_DARK, (x, 1.62, 0), (1.05, 1.32, 1.72), 0.04)
        s.box("Wood", WOOD_DARK, (x, 0.16, 0), (1.12, 0.16, 1.8), 0.04)
        # visitors' side: a raised panel in a moulded frame
        s.box("Field", WOOD, (x, 1.68, -1.75), (0.8, 1.0, 0.04), 0.06)
        for y in (0.6, 2.76):
            s.box("Wood", WOOD_DARK, (x, y, -1.77), (0.95, 0.06, 0.05), 0.03)
        # the curator's side: three drawers with brass bail pulls and keyholes
        for k, (y, h) in enumerate(((2.55, 0.38), (1.72, 0.38), (0.86, 0.42))):
            s.box("Field", WOOD, (x, y, 1.76), (0.92, h, 0.04), 0.04)
            s.ring("Gold", GOLD, (x, y + 0.05, 1.83), 0.16, 0.02, R=rot_x(90), arc=(180, 360))
            for bx in (x - 0.16, x + 0.16):
                s.mesh("Gold", GOLD, _rod((bx, y + 0.05, 1.8), (bx, y + 0.05, 1.86), 0.035, 8))
            s.mesh("Gold", GOLD, _rod((x, y + h - 0.12, 1.8), (x, y + h - 0.12, 1.82), 0.045, 8))
    # the modesty panel between the pedestals
    s.box("Wood", WOOD_DARK, (0, 1.9, -1.55), (1.4, 1.05, 0.06), 0.03)
    s.box("Field", WOOD, (0, 1.9, -1.62), (1.1, 0.78, 0.03), 0.05)
    # papers, the inkwell and quill, the magnifying glass
    for k in range(3):
        s.box("Papers", WHITE if k != 1 else CREAM, (0.6 + k * 0.03, 3.29 + k * 0.012, -0.2), (0.62, 0.005, 0.85), 0.0, rot_y(8 + k * 5))
    s.lathe("Inkwell", (30, 34, 50), fillet([(0, 0), (0.2, 0), (0.22, 0.12), (0.1, 0.2), (0.07, 0.28), (0, 0.28)], [0, 0.02, 0.06, 0.03, 0.01, 0], 3), at=(-1.2, 3.28, -0.6), segments=14)
    quill = intersect(ellipsoid((0, 0, 0), (0.07, 0.42, 0.015)), half_space((0, -0.05, 0), (0, -1, 0)))
    s.add("Quill", WHITE, place(quill, rot_z(28) @ rot_y(30), np.array([-1.0, 3.8, -0.55])), h=0.01, tol=0.004, tris=250)
    s.mesh("Quill", WHITE, _rod((-1.18, 3.5, -0.6), (-1.06, 3.68, -0.57), 0.012, 5))
    s.ring("Gold", GOLD, (1.1, 3.31, -0.6), 0.28, 0.035, arc=None)
    s.cyl("Lens", GLASS, (1.1, 3.3, -0.6), (1.1, 3.32, -0.6), 0.27, 0.0)
    s.style("Lens", transparency=0.5, reflectance=0.2)
    s.mesh("Wood", WOOD_DARK, _pill((1.38, 3.31, -0.6), (1.95, 3.31, -0.35), 0.06, 8))
    # the trophy: a gold Gouda on a wooden plinth
    s.box("Wood", WOOD_DARK, (2.4, 3.42, 0.6), (0.4, 0.14, 0.4), 0.04)
    s.lathe("Gold", GOLD, fillet([(0, 0), (0.5, 0), (0.56, 0.1), (0.56, 0.3), (0.5, 0.4), (0, 0.4)], [0, 0.05, 0.08, 0.08, 0.05, 0], 4), at=(2.4, 3.86, 0.6), R=rot_x(90), segments=28)
    s.lathe("Gold", GOLD, [(0, 0), (0.1, 0), (0.08, 0.3), (0, 0.3)], at=(2.4, 3.56, 0.6), segments=10)
    # the nameplate
    s.box("Wood", WOOD_DARK, (0, 3.42, -1.45), (1.5, 0.14, 0.18), 0.04)
    tilt = rot_x(12)
    s.box("Gold", GOLD, (0, 3.47, -1.64), (1.42, 0.16, 0.012), 0.02, tilt)
    s.anchor("Nameplate", tilt @ np.array([0, 0, -0.025]) + np.array([0, 3.47, -1.64]), look=tilt @ np.array([0, 0, -1.0]), up=tilt @ np.array([0, 1.0, 0]), size=(2.7, 0.28))
    s.anchor("Lamp", (-2.6, 3.28, 0.6))
    return s


def banker_lamp() -> Sculpt:
    """A banker's desk lamp: a brass foot and stem, a green glass shade with a pull chain.
    Anchor Bulb: under the shade."""
    s = Sculpt()
    s.lathe("Brass", BRASS, fillet([(0, 0), (0.45, 0), (0.45, 0.06), (0.3, 0.12), (0.08, 0.16), (0, 0.16)], [0, 0.02, 0.04, 0.06, 0.02, 0], 3), segments=20, reflectance=0.25)
    s.mesh("Brass", BRASS, _rod((0, 0.1, 0.1), (0, 1.35, 0.1), 0.05, 10), reflectance=0.25)
    s.mesh("Brass", BRASS, _rod((-0.62, 1.32, -0.05), (0.62, 1.32, -0.05), 0.04, 8), reflectance=0.25)
    for x in (-0.55, 0.55):
        s.mesh("Brass", BRASS, _rod((x, 1.32, -0.05), (x, 1.48, -0.18), 0.03, 6), reflectance=0.25)
    shade = [(0.32 * math.cos(math.radians(a)), 0.32 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 14)]
    inner = [(0.29 * math.cos(math.radians(a)), 0.29 * math.sin(math.radians(a))) for a in np.linspace(180, 0, 14)]
    s.mesh("Shade", LAMP_GREEN, _turned(extrude_mesh(shade + inner, -0.7, 0.7), rot_y(90) @ rot_x(-12), (0, 1.42, -0.18)), material="Glass")
    s.style("Shade", transparency=0.12)
    s.mesh("Inside", (250, 240, 200), _turned(extrude_mesh([(0.285 * math.cos(math.radians(a)), 0.285 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 14)], -0.66, 0.66), rot_y(90) @ rot_x(-12), (0, 1.41, -0.18)), material="Neon")
    s.rope("Brass", BRASS, [(0.3, 1.5, -0.4), (0.32, 1.2, -0.42), (0.33, 0.95, -0.42)], 0.01, sides=5, samples=3)
    s.mesh("Brass", BRASS, _ball((0.33, 0.92, -0.42), 0.04))
    s.anchor("Bulb", (0, 1.3, -0.2), look=(0, -1, 0), up=(0, 0, -1))
    return s


def boss_chair() -> Sculpt:
    """The curator's chair: buttoned oxblood leather, a high back (toward +Z), padded arms, on a
    chrome swivel column and a five-star base with casters."""
    s = Sculpt()
    s.box("Leather", LEATHER, (0, 2.12, -0.05), (1.22, 0.3, 1.12), 0.26)
    back = round_box((0, 0, 0), (1.22, 1.85, 0.28), 0.3)
    R = rot_x(10)
    at = np.array([0, 4.15, 1.08])
    s.add("Leather", LEATHER, place(back, R, at), h=0.03, tol=0.006, tris=2200)
    for row, by in enumerate((-1.1, -0.35, 0.4, 1.15)):
        for bx in ((-0.6, 0.0, 0.6) if row % 2 == 0 else (-0.3, 0.3)):
            p = R @ np.array([bx, by, -0.58]) + at
            s.lathe("Buttons", LEATHER_DARK, [(0, -0.02), (0.06, -0.02), (0.065, 0.0), (0.04, 0.03), (0, 0.035)], at=p, R=R @ FRONT, segments=8)
    for sx in (-1, 1):
        s.box("Leather", LEATHER, (sx * 1.38, 2.95, 0.05), (0.18, 0.13, 0.95), 0.12)
        s.mesh("Chrome", CHROME, _rod((sx * 1.38, 2.35, -0.55), (sx * 1.38, 2.85, -0.55), 0.06, 10))
        s.mesh("Chrome", CHROME, _rod((sx * 1.38, 2.35, 0.65), (sx * 1.38, 2.85, 0.65), 0.06, 10))
        s.box("Chrome", CHROME, (sx * 1.3, 2.3, 0.05), (0.1, 0.04, 0.75), 0.02)
    s.lathe("Chrome", CHROME, [(0, 0.5), (0.14, 0.5), (0.14, 1.5), (0.2, 1.6), (0.3, 1.82), (0, 1.86)], segments=16)
    s.lathe("Base", CHARCOAL, [(0, 0.3), (0.2, 0.3), (0.2, 0.55), (0, 0.6)], segments=14)
    for k in range(5):
        a = math.radians(90 + 72 * k)
        d = np.array([math.cos(a), 0.0, math.sin(a)])
        s.mesh("Base", CHARCOAL, _turned(box_mesh(np.array([0, 0, -0.62]), np.array([0.09, 0.06, 0.62]), 0.03), _towards(np.array([0, 1.0, 0])) @ rot_y(-math.degrees(a) - 90), (0, 0.42, 0)))
        foot = d * 1.18
        s.mesh("Casters", BLACK, _ball(foot + np.array([0, 0.13, 0]), 0.13))
        s.mesh("Base", CHARCOAL, _rod(foot + np.array([0, 0.36, 0]), foot + np.array([0, 0.2, 0]), 0.04, 6))
    return s


def visitor_chair() -> Sculpt:
    """A visitor's chair: dark wood with turned front legs, sabre back legs and a curved top
    rail, a red upholstered seat and back pad. Seat top about 2.2; the back toward +Z."""
    s = Sculpt()
    s.box("Seat", SEAT_RED, (0, 2.08, -0.05), (0.9, 0.14, 0.85), 0.12)
    s.box("Wood", WOOD_DARK, (0, 1.88, -0.02), (0.92, 0.09, 0.88), 0.04)
    leg = fillet([(0, 0), (0.1, 0), (0.12, 0.12), (0.07, 0.5), (0.1, 0.9), (0.08, 1.2), (0.11, 1.5), (0.11, 1.84), (0, 1.84)], [0, 0.02, 0.05, 0.1, 0.06, 0.06, 0.02, 0.01, 0], 3)
    for x in (-0.75, 0.75):
        s.lathe("Wood", WOOD_DARK, leg, at=(x, 0, -0.72), segments=10)
        s.rope("Wood", WOOD_DARK, [(x, 0.0, 0.9), (x, 0.9, 0.78), (x, 1.85, 0.72), (x, 3.0, 0.84), (x, 4.0, 0.98)], 0.08, sides=8, samples=3)
    s.rope("Wood", WOOD_DARK, [(-0.8, 3.95, 0.98), (0, 4.12, 1.02), (0.8, 3.95, 0.98)], 0.09, sides=8, samples=4)
    s.box("Seat", SEAT_RED, (0, 3.2, 0.86), (0.66, 0.55, 0.07), 0.07, rot_x(10))
    for z in (-0.72, 0.84):
        s.mesh("Wood", WOOD_DARK, _rod((-0.75, 0.6, z), (0.75, 0.6, z), 0.04, 6))
    return s


BOOK_COLOURS = [RED_DARK, NAVY, LEAF_DARK, (120, 80, 50), TEAL, (130, 40, 80), (60, 60, 70), (170, 120, 50)]


def bookcase(seed: int) -> Sculpt:
    """A tall bookcase, 6 wide, 10 tall and 2.2 deep (z from -1 to 1.2): a moulded cornice and
    plinth, four shelves of books (upright, leaning and stacked, with gold bands on some
    spines) and a few ornaments."""
    s = Sculpt()
    rng = np.random.default_rng(seed)
    s.box("Case", WOOD_DARK, (0, 5.0, 1.12), (2.98, 4.98, 0.08), 0.02)
    for x in (-2.88, 2.88):
        s.box("Case", WOOD_DARK, (x, 5.0, 0.1), (0.12, 4.98, 1.1), 0.03)
    s.box("Case", WOOD_DARK, (0, 0.45, 0.1), (3.05, 0.45, 1.12), 0.04)
    s.box("Case", WOOD_DARK, (0, 9.85, 0.08), (3.15, 0.15, 1.2), 0.05)
    s.box("Case", WOOD_DARK, (0, 9.62, 0.1), (3.05, 0.1, 1.15), 0.04)
    s.box("Trim", WOOD, (0, 0.6, -1.04), (2.82, 0.2, 0.03), 0.03)
    rows = (1.0, 3.3, 5.6, 7.9)
    for y in rows[1:]:
        s.box("Case", WOOD_DARK, (0, y - 0.06, 0.1), (2.78, 0.06, 1.05), 0.02)
        s.box("Trim", WOOD, (0, y - 0.06, -0.96), (2.78, 0.07, 0.03), 0.02)
    for r, y in enumerate(rows):
        x = -2.68
        stop = 2.62
        ornament = rng.integers(0, 3) if r in (1, 3) else -1
        if ornament >= 0:
            stop = 1.4
        while x < stop - 0.25:
            kind = rng.random()
            col = BOOK_COLOURS[rng.integers(0, len(BOOK_COLOURS))]
            part = f"Books{BOOK_COLOURS.index(col)}"
            if kind < 0.1 and x < stop - 1.4:
                # a stack lying down
                h = 0
                for k in range(int(rng.integers(2, 5))):
                    bh = rng.uniform(0.18, 0.28)
                    c2 = BOOK_COLOURS[rng.integers(0, len(BOOK_COLOURS))]
                    s.box(f"Books{BOOK_COLOURS.index(c2)}", c2, (x + 0.62, y + h + bh / 2, -0.35), (rng.uniform(0.48, 0.6), bh / 2, rng.uniform(0.55, 0.7)), 0.02, rot_y(rng.uniform(-6, 6)))
                    h += bh
                x += 1.35
                continue
            bw = rng.uniform(0.24, 0.5)
            bh = rng.uniform(1.25, 1.95)
            bd = rng.uniform(1.2, 1.45)
            lean = 0.0
            if kind > 0.94:
                lean = 14.0
            R = rot_z(lean) if lean else None
            cx = x + bw / 2 + (bh * math.sin(math.radians(lean)) / 2 if lean else 0)
            s.box(part, col, (cx, y + bh / 2 * math.cos(math.radians(lean)) + 0.01, -0.95 + bd / 2), (bw / 2, bh / 2, bd / 2), 0.02, R)
            if rng.random() < 0.55 and not lean:
                for by in (y + bh - 0.22, y + 0.2):
                    s.box("Gold", GOLD, (cx, by, -0.955), (bw / 2 - 0.02, 0.025, 0.005), 0.0)
            x += bw + rng.uniform(0.01, 0.05) + (bh * math.sin(math.radians(lean)) if lean else 0)
        if ornament == 0:
            s.lathe("Vase", (70, 130, 170), fillet([(0, 0), (0.25, 0), (0.38, 0.4), (0.18, 0.9), (0.24, 1.15), (0, 1.15)], [0, 0.03, 0.2, 0.15, 0.03, 0], 4), at=(2.1, y, -0.3), segments=18)
        elif ornament == 1:
            s.lathe("Gold", GOLD, fillet([(0, 0), (0.3, 0), (0.3, 0.12), (0, 0.12)], [0, 0.02, 0.02, 0], 2), at=(2.1, y, -0.3), segments=16)
            s.add("Gold", GOLD, blend([ellipsoid((2.1, y + 0.45, -0.3), (0.2, 0.3, 0.22)), sphere((2.1, y + 0.85, -0.38), 0.16), sphere((2.0, y + 1.02, -0.36), 0.07), sphere((2.2, y + 1.02, -0.36), 0.07)], 0.06), h=0.015, tol=0.005, tris=700)
        elif ornament == 2:
            s.lathe("Gold", GOLD, fillet([(0, 0), (0.42, 0), (0.46, 0.08), (0.46, 0.26), (0.42, 0.32), (0, 0.32)], [0, 0.04, 0.06, 0.06, 0.04, 0], 3), at=(2.1, y + 0.36, -0.3), R=rot_x(90), segments=20)
            s.box("Case", WOOD_DARK, (2.1, y + 0.03, -0.3), (0.3, 0.03, 0.25), 0.02)
            s.box("Case", WOOD_DARK, (2.1, y + 0.18, -0.15), (0.05, 0.15, 0.05), 0.01)
    return s


def floor_globe() -> Sculpt:
    """A floor globe: a blue sea with green continents, tilted on a brass meridian in a wooden
    horizon ring on three curved legs. The globe's middle is 3.8 up."""
    s = Sculpt()
    c = np.array([0, 3.8, 0])
    tilt = rot_z(23)
    sea = [(math.sin(math.pi * k / 24), -math.cos(math.pi * k / 24)) for k in range(25)]
    s.lathe("Sea", SKY, [(0.98 * r, 0.98 * y) for r, y in sea], at=c, R=tilt, segments=40)
    rng = np.random.default_rng(23)
    blobs = []
    for k in range(9):
        th = rng.uniform(0, 2 * math.pi)
        ph = math.acos(rng.uniform(-0.8, 0.85))
        centre = np.array([math.sin(ph) * math.cos(th), math.cos(ph), math.sin(ph) * math.sin(th)])
        for j in range(4):
            off = rng.normal(0, 0.18, 3)
            p = centre + off
            p = p / np.linalg.norm(p)
            blobs.append(sphere(tilt @ p + c, rng.uniform(0.16, 0.3)))
    land = intersect(sphere(c, 0.995), union(*blobs))
    s.add("Land", LEAF, land, h=0.02, tol=0.006, tris=2600)
    s.ring("Brass", BRASS, c, 1.08, 0.035, R=tilt @ rot_x(90), arc=(-110, 110))
    for sgn in (-1, 1):
        s.mesh("Brass", BRASS, _rod(c + tilt @ np.array([0, sgn * 0.97, 0]), c + tilt @ np.array([0, sgn * 1.1, 0]), 0.03, 8))
    s.ring("Wood", WOOD_DARK, c, 1.16, 0.07)
    s.ring("Gold", GOLD, c + np.array([0, 0.075, 0]), 1.16, 0.02)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        d = np.array([math.cos(a), 0.0, math.sin(a)])
        pts = [c + d * 1.16 + np.array([0, -0.02, 0]), d * 1.25 + np.array([0, 2.4, 0]), d * 1.05 + np.array([0, 1.0, 0]), d * 1.25 + np.array([0, 0.05, 0])]
        s.rope("Wood", WOOD_DARK, pts, 0.08, sides=8, samples=4)
        s.mesh("Wood", WOOD_DARK, _ball(d * 1.25 + np.array([0, 0.06, 0]), 0.1))
    s.mesh("Wood", WOOD_DARK, _rod((0, 0.9, 0), (0, 2.68, 0), 0.07, 10))
    for k in range(3):
        a = math.radians(90 + 120 * k)
        d = np.array([math.cos(a), 0.0, math.sin(a)])
        s.mesh("Wood", WOOD_DARK, _rod(np.array([0, 1.0, 0]), d * 1.05 + np.array([0, 1.0, 0]), 0.045, 6))
    return s


def filing_cabinet(top: str) -> Sculpt:
    """A three-drawer steel filing cabinet, 2 wide, 5 tall and 2.4 deep: drawer fronts with
    label cards and chrome pulls. On top: a stack of files ('files') or a cactus ('cactus')."""
    s = Sculpt()
    s.box("Body", STEEL, (0, 2.5, 0.02), (1.0, 2.5, 1.18), 0.04)
    for k in range(3):
        y = 0.9 + k * 1.6
        s.box("Drawers", (170, 176, 186), (0, y, -1.19), (0.92, 0.72, 0.03), 0.03)
        s.box("Chrome", CHROME, (0, y + 0.45, -1.235), (0.26, 0.12, 0.012), 0.01)
        s.box("Cards", WHITE, (0, y + 0.45, -1.24), (0.22, 0.09, 0.006), 0.0)
        s.box("Chrome", CHROME, (0, y + 0.1, -1.28), (0.38, 0.05, 0.05), 0.03)
    if top == "files":
        for k, col in enumerate((SKY, CHEESE, RED, LEAF)):
            s.box(f"File{k}", col, (0.05 + k * 0.02, 5.04 + k * 0.05, -0.1), (0.62, 0.022, 0.82), 0.01, rot_y(k * 7 - 9))
    else:
        s.lathe("Pot", (196, 110, 70), fillet([(0, 0), (0.26, 0), (0.33, 0.5), (0.36, 0.52), (0.36, 0.6), (0, 0.6)], [0, 0.02, 0.02, 0.01, 0.01, 0], 2), at=(0.2, 5.0, -0.2), segments=16)
        cactus = blend([capsule((0.2, 5.55, -0.2), (0.2, 6.45, -0.2), 0.18), capsule((0.2, 5.95, -0.2), (0.52, 6.05, -0.2), 0.1), capsule((0.52, 6.05, -0.2), (0.55, 6.35, -0.2), 0.1), capsule((0.2, 5.8, -0.2), (-0.08, 5.9, -0.2), 0.08), capsule((-0.08, 5.9, -0.2), (-0.1, 6.12, -0.2), 0.08)], 0.05)
        s.add("Cactus", LEAF_DARK, cactus, h=0.02, tol=0.005, tris=800)
        s.mesh("Flower", (240, 120, 160), _ball((0.2, 6.65, -0.2), 0.08))
    return s


# ------------------------------------------------------------------ the storage room


def steel_shelving(seed: int) -> Sculpt:
    """Boltless steel shelving, 6 wide, 9 tall and 2 deep, four shelves of taped-up cardboard
    boxes (some labelled), with a red toolbox or paint tins on one shelf."""
    s = Sculpt()
    rng = np.random.default_rng(seed)
    for x in (-2.9, 2.9):
        for z in (-0.9, 0.9):
            s.box("Frame", (120, 128, 140), (x, 4.5, z), (0.07, 4.5, 0.07), 0.01)
            s.box("Feet", BLACK, (x, 0.03, z), (0.1, 0.03, 0.1), 0.01)
    for k in range(4):
        y = 0.6 + k * 2.6
        s.box("Shelves", (170, 176, 186), (0, y, 0), (2.95, 0.06, 1.0), 0.01)
        for z in (-0.98, 0.98):
            s.box("Frame", (120, 128, 140), (0, y - 0.05, z), (2.9, 0.08, 0.025), 0.01)
    special = int(rng.integers(0, 4))
    for k in range(4):
        y = 0.66 + k * 2.6
        x = -2.55
        if k == special:
            if seed % 2 == 0:
                s.box("Toolbox", RED, (1.6, y + 0.35, -0.2), (0.75, 0.35, 0.4), 0.06)
                s.box("Toolbox2", (180, 30, 30), (1.6, y + 0.72, -0.2), (0.76, 0.04, 0.41), 0.03)
                s.box("Toolbox3", CHARCOAL, (1.6, y + 0.88, -0.2), (0.3, 0.05, 0.05), 0.03)
                for bx in (1.25, 1.95):
                    s.box("Toolbox3", CHARCOAL, (bx, y + 0.8, -0.2), (0.04, 0.09, 0.05), 0.02)
            else:
                for j, col in enumerate((SKY, WHITE, CHEESE)):
                    cx = 0.9 + j * 0.65
                    s.lathe("Tins", STEEL, [(0, 0), (0.28, 0), (0.3, 0.03), (0.3, 0.6), (0.27, 0.63), (0, 0.63)], at=(cx, y, -0.3), segments=14)
                    s.lathe(f"Tin{j}", col, [(0.302, 0.12), (0.308, 0.12), (0.308, 0.46), (0.302, 0.46)], at=(cx, y, -0.3), segments=14)
            stop = 0.6
        else:
            stop = 2.5
        while x < stop:
            bw = min(rng.uniform(0.9, 1.6), 2.78 - x)
            if bw < 0.6:
                break
            bh = rng.uniform(0.8, 1.8)
            bd = rng.uniform(1.2, 1.6)
            z = rng.uniform(-0.15, 0.15)
            col, part = ((KRAFT, "Boxes") if rng.random() < 0.6 else (KRAFT_DARK, "BoxesDark")) if rng.random() < 0.88 else (WHITE, "BoxesWhite")
            yaw = rng.uniform(-4, 4)
            R = rot_y(yaw)
            cx = x + bw / 2
            s.box(part, col, (cx, y + bh / 2, z), (bw / 2, bh / 2, bd / 2), 0.03, R)
            s.box("Tape", TAPE, R @ np.array([0, bh / 2 + 0.003, 0]) + np.array([cx, y + bh / 2, z]), (0.12, 0.004, bd / 2 + 0.003), 0.0, R)
            s.box("Tape", TAPE, R @ np.array([0, bh / 2 - 0.2, -bd / 2 - 0.003]) + np.array([cx, y + bh / 2, z]), (0.12, 0.2, 0.004), 0.0, R)
            if rng.random() < 0.5:
                s.box("Labels", WHITE, R @ np.array([bw / 4, -bh / 6, -bd / 2 - 0.004]) + np.array([cx, y + bh / 2, z]), (min(0.3, bw / 5), 0.16, 0.004), 0.0, R)
            x += bw + rng.uniform(0.08, 0.35)
    return s


def janitor_cart() -> Sculpt:
    """The janitor's cart, 3.6 long: a yellow plastic cart with a grey bag frame holding a black
    bin bag, a tray of spray bottles, a mop bucket with a wringer and the mop in it, on four
    casters."""
    s = Sculpt()
    s.box("Cart", STRIPE, (0, 0.55, 0), (1.8, 0.12, 0.9), 0.08)
    s.box("Cart", STRIPE, (-0.95, 1.8, 0), (0.85, 0.1, 0.9), 0.08)
    for x in (-1.75, -0.15):
        for z in (-0.82, 0.82):
            s.box("Cart", STRIPE, (x, 1.17, z), (0.07, 0.63, 0.07), 0.04)
    s.box("Cart", STRIPE, (-0.95, 1.2, 0.86), (0.85, 0.5, 0.04), 0.04)
    # the bin bag in its frame
    s.box("Frame", (140, 146, 156), (-0.95, 2.95, 0), (0.62, 0.04, 0.62), 0.03)
    for x in (-1.55, -0.35):
        for z in (-0.6, 0.6):
            s.mesh("Frame", (140, 146, 156), _rod((x, 1.9, z), (x, 2.95, z), 0.035, 6))
    bag = blend([round_box((-0.95, 2.55, 0), (0.58, 0.5, 0.58), 0.25), round_box((-0.95, 3.05, 0), (0.66, 0.08, 0.66), 0.05)], 0.12)
    s.add("Bag", (34, 36, 44), bag, h=0.03, tol=0.008, tris=900)
    # spray bottles in the tray
    for k, col in enumerate(((90, 170, 230), (250, 130, 60), (110, 200, 120))):
        x = -1.5 + k * 0.4
        s.lathe(f"Spray{k}", col, fillet([(0, 0), (0.13, 0), (0.14, 0.4), (0.06, 0.55), (0, 0.55)], [0, 0.02, 0.05, 0.02, 0], 2), at=(x, 0.67, -0.5), segments=12)
        s.box("Nozzles", WHITE, (x, 0.67 + 0.62, -0.53), (0.05, 0.08, 0.1), 0.02)
    # the bucket, wringer and mop
    bucket = fillet([(0, 0), (0.55, 0), (0.62, 0.95), (0.58, 0.95), (0.51, 0.08), (0, 0.08)], [0, 0.04, 0.02, 0.02, 0.04, 0], 2)
    s.lathe("Bucket", STRIPE, bucket, at=(0.95, 0.67, 0), segments=24)
    s.lathe("Water", (120, 150, 150), [(0, 0.7), (0.58, 0.7), (0.58, 0.72), (0, 0.72)], at=(0.95, 0.67, 0), segments=20)
    s.box("Wringer", (60, 64, 72), (0.95, 1.75, 0.35), (0.4, 0.18, 0.22), 0.06)
    s.mesh("Wringer", (60, 64, 72), _rod((1.3, 1.85, 0.35), (1.55, 2.85, 0.55), 0.05, 8))
    s.mesh("Mop", WOOD_LIGHT, _rod((0.85, 1.0, -0.15), (0.6, 5.6, -0.45), 0.06, 8))
    s.add("MopHead", (230, 226, 210), displace(round_box((0.86, 0.95, -0.15), (0.3, 0.2, 0.3), 0.15), bumps(9.0, 3), 0.03), h=0.025, tol=0.008, tris=500)
    for x in (-1.6, 1.6):
        for z in (-0.72, 0.72):
            s.mesh("Wheels", BLACK, _rod((x, 0.17, z - 0.06), (x, 0.17, z + 0.06), 0.17, 12))
            s.box("Cart", STRIPE, (x, 0.38, z), (0.08, 0.1, 0.08), 0.03)
    return s


def stepladder() -> Sculpt:
    """An aluminium stepladder standing open, 6 tall: four treads on the front rails (toward -Z),
    rear legs, spreader bars, rubber feet and an orange top cap."""
    s = Sculpt()
    top = np.array([0, 5.8, 0])
    for sx in (-1, 1):
        a = np.array([sx * 0.82, 0.0, -1.1])
        b = np.array([sx * 0.7, 5.75, -0.12])
        s.mesh("Rails", ALU, box_mesh((a + b) / 2, np.array([0.05, np.linalg.norm(b - a) / 2, 0.11]), 0.02, _towards(b - a)))
        c = np.array([sx * 0.78, 0.0, 1.1])
        d = np.array([sx * 0.66, 5.7, 0.14])
        s.mesh("Rails", ALU, box_mesh((c + d) / 2, np.array([0.045, np.linalg.norm(d - c) / 2, 0.06]), 0.02, _towards(d - c)))
        s.box("Feet", BLACK, (a[0], 0.06, a[2]), (0.08, 0.06, 0.14), 0.03)
        s.box("Feet", BLACK, (c[0], 0.06, c[2]), (0.07, 0.06, 0.09), 0.03)
        s.mesh("Spread", (140, 146, 156), _rod((sx * 0.76, 2.6, -0.62), (sx * 0.72, 2.6, 0.6), 0.025, 6))
    for k in range(4):
        t = (k + 1) / 5
        y = 5.75 * t
        z = -1.1 + (1.1 - 0.12) * t
        w = 0.82 - 0.12 * t
        s.box("Treads", ALU, (0, y, z - 0.05), (w - 0.04, 0.04, 0.2), 0.02)
        for j in range(3):
            s.box("Grip", (150, 156, 166), (0, y + 0.045, z - 0.15 + j * 0.1), (w - 0.1, 0.005, 0.015), 0.0)
    s.box("Cap", ORANGE, top + (0, 0.05, 0), (0.85, 0.12, 0.38), 0.06)
    s.box("Cap2", (220, 100, 30), top + (0, 0.18, 0), (0.7, 0.02, 0.28), 0.02)
    return s


def lost_found() -> Sculpt:
    """THE LOST & FOUND: an open cardboard box, 3 x 2 x 2.4, flaps folded out, with the famous red
    sock hanging over its edge, an umbrella, a mitten and a rubber duck. Anchor Label: on the
    front (2.6 x 0.8)."""
    s = Sculpt()
    W, H, D = 1.5, 2.0, 1.2
    shell = _box((0, H / 2, 0), (W, H / 2, D), 0.02) - _box((0, H / 2 + 0.06, 0), (W - 0.05, H / 2, D - 0.05), 0.02)
    s.mesh("Box", KRAFT, shell.mesh())
    s.box("Fill", (60, 60, 70), (0, H - 0.5, 0), (W - 0.06, 0.02, D - 0.06), 0.0)
    for sx in (-1, 1):
        s.mesh("Flaps", KRAFT_DARK, _about(box_mesh(np.array([sx * (W + 0.5), H, 0]), np.array([0.5, 0.012, D - 0.02]), 0.01), rot_z(sx * -25), (sx * W, H, 0)))
    for sz in (-1, 1):
        s.mesh("Flaps", KRAFT_DARK, _about(box_mesh(np.array([0, H, sz * (D + 0.45)]), np.array([W - 0.02, 0.012, 0.45]), 0.01), rot_x(sz * 30), (0, H, sz * D)))
    s.box("Tape", TAPE, (0, H - 0.2, -D - 0.004), (0.15, 0.2, 0.004), 0.0)
    s.box("Paper", WHITE, (0, 1.2, -D - 0.006), (1.3, 0.4, 0.004), 0.0)
    s.anchor("Label", (0, 1.2, -D - 0.012), size=(2.5, 0.75))
    # the sock, over the front edge
    sock = blend([capsule((0.55, H - 0.3, -0.6), (0.55, H + 0.12, -D + 0.02), 0.13), capsule((0.55, H + 0.12, -D + 0.02), (0.55, H - 0.55, -D - 0.12), 0.12), capsule((0.55, H - 0.55, -D - 0.12), (0.4, H - 0.78, -D - 0.2), 0.12)], 0.06)
    s.add("Sock", RED, sock, h=0.02, tol=0.006, tris=900)
    s.add("SockStripe", WHITE, intersect(inflate(sock, 0.01), round_box((0.55, H - 0.25, -D - 0.1), (0.3, 0.06, 0.3), 0.0)), h=0.015, tol=0.005, tris=300)
    # an umbrella's hooked handle, a mitten and a rubber duck
    s.rope("Umbrella", BLACK, [(-0.8, 1.2, 0.4), (-0.9, 2.5, 0.3), (-0.95, 3.0, 0.25), (-0.75, 3.25, 0.22), (-0.55, 3.05, 0.22)], 0.06, sides=8, samples=4)
    s.add("Mitten", (90, 160, 220), blend([round_box((0.0, H - 0.35, 0.5), (0.32, 0.2, 0.12), 0.1, R=rot_z(20)), capsule((0.22, H - 0.12, 0.5), (0.36, H - 0.05, 0.42), 0.07)], 0.05), h=0.02, tol=0.006, tris=500)
    duck = blend([ellipsoid((-0.35, H - 0.3, -0.35), (0.26, 0.2, 0.32)), sphere((-0.35, H - 0.02, -0.55), 0.15)], 0.06)
    s.add("Duck", CHEESE, duck, h=0.015, tol=0.005, tris=600)
    s.lathe("Beak", ORANGE, [(0, 0), (0.06, 0), (0.03, 0.12), (0, 0.13)], at=(-0.35, H - 0.04, -0.66), R=rot_x(-90), segments=8)
    for sx in (-1, 1):
        s.mesh("Eyes", BLACK, _ball((-0.35 + sx * 0.08, H + 0.02, -0.66), 0.025))
    return s


def paint_tins() -> Sculpt:
    """Three tins of paint in a row (blue, white and cheese yellow), 1.1 apart along x with the
    middle one at the origin: steel tins with coloured labels, lids, wire handles and drips."""
    s = Sculpt()
    for j, col in enumerate((SKY, WHITE, CHEESE)):
        x = (j - 1) * 1.1
        tin = [(0, 0), (0.47, 0), (0.5, 0.03), (0.5, 0.94), (0.47, 0.97), (0, 0.97)]
        s.lathe("Tins", STEEL, tin, at=(x, 0, 0), segments=20)
        s.lathe(f"Label{j}", col, [(0.502, 0.2), (0.51, 0.2), (0.51, 0.72), (0.502, 0.72)], at=(x, 0, 0), segments=20)
        s.lathe("Lids", (170, 176, 186), [(0, 0.96), (0.49, 0.96), (0.49, 1.0), (0.4, 1.02), (0, 1.02)], at=(x, 0, 0), segments=20)
        s.ring("Handles", (120, 124, 132), (x, 0.55, 0), 0.52, 0.015, R=rot_z(90), arc=(-70, 70))
        for k in range(2):
            a = math.radians(200 + k * 50 + j * 20)
            p = np.array([x + 0.505 * math.cos(a), 0.97, 0.505 * math.sin(a)])
            s.mesh(f"Drip{j}", col, _pill(p, p + np.array([0, -0.22 - 0.1 * k, 0]), 0.035, 6))
    return s


# ------------------------------------------------------------------ the curator's wall art

BLUEPRINT = (52, 96, 168)
GRID = (92, 136, 204)
CHALK = (226, 236, 252)
GILT = (214, 166, 66)
RIND = (242, 238, 226)
RIND_SPOT = (222, 216, 196)
CANVAS = (40, 58, 48)
WHISKER = (78, 56, 40)
SUIT = (48, 50, 64)
SUIT_DARK = (34, 36, 48)
NOTE_YELLOW = (255, 226, 92)
NOSE = (238, 206, 186)
MARKER_RED = (214, 40, 44)

# the plan drawn on the curator's map board (see museumMap in Staff.luau): studs on the board per
# stud of museum, and the museum point at the middle of the paper
PLAN_SCALE = 0.035


def _flat(points, z0: float, z1: float, r: float = 0.0) -> Mesh:
    """A flat cut-out in the XY plane from z0 to z1 (z0 < z1), its edges rounded by r."""
    if r <= 0:
        return extrude_mesh(points, z0, z1)
    return rounded_prism(points, z0, z1, r, segments=8).mesh()


def _ellipse(cx: float, cy: float, rx: float, ry: float, n: int = 28):
    return [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def map_board() -> Sculpt:
    """The curator's museum plan, its back on the wall at z = 0: a 9 x 6.4 cork board in a
    moulded frame with a blueprint (8.2 x 5.6) pinned to it, its face at z = -0.211 (anchor
    Paper). The rooms are drawn on in the game from the museum's layout, at PLAN_SCALE with
    north up; the board brings the grid, a double border, a compass (anchor North for its N),
    a title anchor under the plan and a sticky note (anchor Note) taped over the back alley."""
    s = Sculpt()
    s.box("Cork", CORK, (0, 0, -0.1), (4.52, 3.22, 0.1), 0.01)
    rng = np.random.default_rng(11)
    placed = 0
    while placed < 70:
        x, y = rng.uniform(-4.45, 4.45), rng.uniform(-3.15, 3.15)
        if abs(x) < 4.14 and abs(y) < 2.84:
            continue  # under the paper
        r = rng.uniform(0.015, 0.035)
        dot = [(x + r * math.cos(a) * rng.uniform(0.7, 1.0), y + r * math.sin(a) * rng.uniform(0.7, 1.0)) for a in np.linspace(0, 2 * math.pi, 6, endpoint=False)]
        s.mesh("Speckle", CORK_DARK, extrude_mesh(dot, -0.203, -0.199))
        placed += 1
    profile = fillet([(0, -0.2), (0, -0.32), (0.08, -0.38), (0.2, -0.36), (0.3, -0.28), (0.3, 0.0)], [0, 0.02, 0.04, 0.04, 0.04, 0], 3)
    s.mesh("Frame", WOOD_DARK, frame_mesh(4.5, 3.2, profile))
    # the blueprint: paper, grid and a double border, all a hair proud of each other
    FACE = -0.211
    s.box("Paper", BLUEPRINT, (0, 0, -0.2055), (4.1, 2.8, 0.0055), 0.0)
    for k in range(-9, 10):
        s.mesh("Grid", GRID, box_mesh(np.array([k * 0.4, 0, FACE - 0.0006]), np.array([0.006, 2.6, 0.0006]), 0.0))
    for k in range(-6, 7):
        s.mesh("Grid", GRID, box_mesh(np.array([0, k * 0.4, FACE - 0.0006]), np.array([3.9, 0.006, 0.0006]), 0.0))
    for hx, hy, w in ((3.9, 2.6, 0.016), (3.83, 2.53, 0.006)):
        for sx in (-1, 1):
            s.mesh("Chalk", CHALK, box_mesh(np.array([sx * hx, 0, FACE - 0.0012]), np.array([w, hy + w, 0.0012]), 0.0))
        for sy in (-1, 1):
            s.mesh("Chalk", CHALK, box_mesh(np.array([0, sy * hy, FACE - 0.0012]), np.array([hx + w, w, 0.0012]), 0.0))
    # a compass over the back alley: a four-point star, each point half light, half shaded
    cx, cy = 0.15, 1.62
    for k in range(4):
        a = math.radians(90 * k)
        L = 0.34 if k % 2 == 0 else 0.22
        tip = (cx + L * math.sin(a), cy + L * math.cos(a))
        side = math.radians(90 * k + 90)
        for sgn, part, col in ((1, "Chalk", CHALK), (-1, "Grid", GRID)):
            w = (cx + 0.06 * sgn * math.sin(side), cy + 0.06 * sgn * math.cos(side))
            s.mesh(part, col, extrude_mesh([(cx, cy), tip, w], FACE - 0.003, FACE - 0.0012))
    s.mesh("Chalk", CHALK, extrude_mesh(_ellipse(cx, cy, 0.17, 0.17, 32), FACE - 0.0024, FACE - 0.0012, holes=[_ellipse(cx, cy, 0.155, 0.155, 32)]))
    s.anchor("North", (cx, cy + 0.46, FACE - 0.003), size=(0.22, 0.22))
    s.anchor("Paper", (0, 0, FACE - 0.0012), size=(8.2, 5.6))
    s.anchor("Title", (0, -2.33, FACE - 0.0012), size=(4.4, 0.3))
    # pins in the paper's corners
    head = [(0, 0), (0.05, 0), (0.05, 0.03), (0.035, 0.05), (0.035, 0.09), (0.075, 0.11), (0.075, 0.15), (0.05, 0.165), (0, 0.17)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            s.lathe("Pins", RED, head, at=(sx * 3.98, sy * 2.68, FACE), R=FRONT, segments=8)
    # the sticky note, taped at the top, its bottom edge curling off the paper
    R = rot_z(7) @ rot_x(5)
    top = R @ np.array([0, 0.6, 0])
    c = np.array([2.75, 1.85, FACE - 0.002]) - np.array([0, 0, top[2]]) + np.array([0, 0, -0.005])
    s.mesh("Note", NOTE_YELLOW, box_mesh(c, np.array([0.75, 0.6, 0.005]), 0.004, R))
    s.mesh("Tape", TAPE, box_mesh(c + top + np.array([0, -0.02, -0.006]), np.array([0.32, 0.09, 0.002]), 0.0, rot_z(4)))
    s.style("Tape", transparency=0.35)
    face = c + R @ np.array([0, -0.04, -0.0055])
    s.anchor("Note", face, look=R @ np.array([0, 0, -1.0]), up=R @ np.array([0, 1.0, 0]), size=(1.3, 0.95))
    return s


def marker_loop() -> Sculpt:
    """A felt-tip loop scrawled round something on paper: the paper's face at z = 0, the loop
    about 2 x 1.64 across, overshooting where the pen came back round."""
    s = Sculpt()
    pts = []
    for t in np.linspace(math.radians(-25), math.radians(395), 46):
        wob = 1 + 0.04 * math.sin(3 * t + 0.6) + 0.02 * math.sin(7 * t)
        grow = 1 + 0.06 * (t - math.radians(-25)) / math.radians(420)
        pts.append((0.98 * wob * grow * math.cos(t), 0.8 * wob * grow * math.sin(t) + 0.03 * math.cos(2 * t), -0.022))
    s.rope("Ink", MARKER_RED, pts, 0.022, sides=6, samples=2)
    return s


def curator_portrait() -> Sculpt:
    """Prof. Camembert in oils, his back on the wall at z = 0: a gilded frame (4.1 x 4.9) round
    a 3.2 x 4 canvas, and on it, in low relief, the professor himself: a camembert with a
    monocle, an arched eyebrow, a handlebar moustache and a mortarboard, in a dark suit and red
    bow tie. A picture light hangs over the frame (anchor Glow, shining down on him) and a
    brass plaque on the wall under it (anchor Plaque)."""
    s = Sculpt()
    HX, HY = 1.6, 2.0
    profile = fillet(
        [(0, -0.1), (0, -0.16), (0.05, -0.2), (0.09, -0.2), (0.11, -0.26), (0.17, -0.26), (0.27, -0.38), (0.37, -0.36), (0.43, -0.28), (0.45, -0.14), (0.45, 0.0)],
        [0, 0.01, 0.015, 0, 0.015, 0, 0.05, 0.04, 0.03, 0.02, 0],
        3,
    )
    s.mesh("Gilt", GILT, frame_mesh(HX, HY, profile), reflectance=0.12)
    # rosettes on the corners
    dome = [(0, 0), (0.16, 0), (0.15, 0.04), (0.1, 0.08), (0, 0.09)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = np.array([sx * (HX + 0.27), sy * (HY + 0.27), -0.36])
            s.lathe("Gilt", GILT, dome, at=at, R=FRONT, segments=12)
            for k in range(8):
                a = 2 * math.pi * k / 8
                s.mesh("Gilt", GILT, _ball(at + np.array([0.17 * math.cos(a), 0.17 * math.sin(a), -0.02]), 0.06))
    # the canvas, darker at the edges, a warm glow behind the head
    s.box("Canvas", CANVAS, (0, 0, -0.07), (HX + 0.02, HY + 0.02, 0.03), 0.0)
    s.mesh("Glow1", (60, 78, 58), extrude_mesh(_ellipse(0, 0.4, 1.3, 1.55, 40), -0.102, -0.1))
    s.mesh("Glow2", (86, 102, 72), extrude_mesh(_ellipse(0, 0.5, 1.0, 1.2, 40), -0.104, -0.102))
    # the suit: shoulders, the shirt's V, notched lapels, a red bow tie and a cheese-yellow
    # pocket square
    # (cut to the canvas, so nothing pokes out over the frame's inner lip)
    shoulder = arc_points(1.02, -1.55, 0.58, 0, 100, 12)
    jacket = [(-HX, -HY), (HX, -HY)] + shoulder + [(0.42, -0.82), (-0.42, -0.82)] + [(-x, y) for x, y in reversed(shoulder)]
    s.mesh("Suit", SUIT, _flat(jacket, -0.24, -0.1, 0.05))
    s.mesh("Shirt", WHITE, _flat([(0.38, -0.8), (-0.38, -0.8), (0, -1.78)], -0.262, -0.2, 0.015))
    lapel = [(0.34, -0.79), (0.68, -0.92), (0.54, -1.2), (0.7, -1.3), (0.08, -2.0), (0.0, -1.76)]
    for sx in (-1, 1):
        pts = [(sx * x, y) for x, y in lapel]
        if sx < 0:
            pts = pts[::-1]
        s.mesh("Lapels", SUIT_DARK, _flat(pts, -0.282, -0.2, 0.018))
    for sx in (-1, 1):
        wing = [(0, -0.97), (sx * 0.36, -0.82), (sx * 0.4, -1.0), (sx * 0.36, -1.15)]
        if sx < 0:
            wing = wing[::-1]
        s.mesh("BowTie", (196, 36, 48), _flat(wing, -0.33, -0.25, 0.025))
    s.mesh("BowTie", (196, 36, 48), _flat(rounded_rect(0.08, 0.09, 0.03, 4, 0, -0.98), -0.35, -0.25, 0.02))
    s.mesh("Pocket", CHEESE, _flat([(-0.72, -1.42), (-1.18, -1.42), (-1.06, -1.22), (-0.96, -1.32), (-0.86, -1.2)], -0.27, -0.2, 0.012))
    # the head: a whole camembert, face on, its bloomy rind a little blotchy
    F0 = -0.1
    head_c = np.array([0, 0.42, F0])
    puck = fillet([(0, 0), (1.0, 0), (1.0, 0.2), (0.97, 0.27), (0, 0.28)], [0, 0, 0.05, 0.03, 0], 4)
    s.lathe("Rind", RIND, puck, at=head_c, R=FRONT, segments=56)
    FACE = F0 - 0.28
    spots = np.random.default_rng(5)
    for _ in range(34):
        rr = math.sqrt(spots.uniform(0.0, 0.86)) * 0.95
        a = spots.uniform(0, 2 * math.pi)
        x, y = rr * math.cos(a), 0.42 + rr * math.sin(a)
        r = spots.uniform(0.03, 0.07)
        blob = [(x + r * math.cos(t) * spots.uniform(0.7, 1.0), y + r * math.sin(t) * spots.uniform(0.6, 1.0)) for t in np.linspace(0, 2 * math.pi, 7, endpoint=False)]
        s.mesh("RindSpots", RIND_SPOT, extrude_mesh(blob, FACE - 0.002, FACE + 0.001))
    # eyes: the left one (his right) narrowed in suspicion, the other wide behind the monocle
    ex, ey = 0.36, 0.66
    s.mesh("EyeWhite", WHITE, extrude_mesh(_ellipse(ex, ey, 0.13, 0.075, 20), FACE - 0.012, FACE + 0.001))
    s.mesh("Pupils", BLACK, extrude_mesh(_ellipse(ex - 0.03, ey - 0.01, 0.045, 0.045, 14), FACE - 0.02, FACE - 0.01))
    s.rope("Lids", WHISKER, [(ex + 0.15, ey + 0.01, FACE - 0.02), (ex, ey + 0.065, FACE - 0.025), (ex - 0.15, ey + 0.02, FACE - 0.02)], 0.022, sides=6, samples=4)
    s.mesh("EyeWhite", WHITE, extrude_mesh(_ellipse(-ex, ey, 0.15, 0.15, 24), FACE - 0.012, FACE + 0.001))
    s.mesh("Pupils", BLACK, extrude_mesh(_ellipse(-ex + 0.02, ey - 0.01, 0.075, 0.075, 18), FACE - 0.02, FACE - 0.01))
    s.mesh("Pupils", WHITE, extrude_mesh(_ellipse(-ex + 0.045, ey + 0.02, 0.022, 0.022, 10), FACE - 0.024, FACE - 0.019))
    mono = np.array([-ex, ey, FACE - 0.07])
    s.ring("Monocle", GILT, mono, 0.23, 0.028, R=rot_x(90), reflectance=0.15)
    s.mesh("Lens", GLASS, _flat(_ellipse(-ex, ey, 0.22, 0.22, 28), FACE - 0.08, FACE - 0.065))
    s.style("Lens", transparency=0.7, reflectance=0.25)
    s.rope("Monocle", GILT, [(-ex - 0.2, ey - 0.12, FACE - 0.07), (-0.72, 0.0, FACE - 0.04), (-0.86, -0.6, -0.27), (-0.66, -1.15, -0.29)], 0.012, sides=5, samples=6)
    # eyebrows: low and cross over the narrowed eye, arched high over the monocle
    s.rope("Brows", WHISKER, [(ex + 0.2, ey + 0.2, FACE - 0.03), (ex + 0.02, ey + 0.17, FACE - 0.04), (ex - 0.16, ey + 0.11, FACE - 0.03)], [0.03, 0.055, 0.035], sides=8, samples=5)
    s.rope("Brows", WHISKER, [(-ex + 0.17, ey + 0.27, FACE - 0.03), (-ex, ey + 0.38, FACE - 0.04), (-ex - 0.2, ey + 0.31, FACE - 0.03)], [0.035, 0.06, 0.03], sides=8, samples=5)
    # nose, a smirk and the moustache
    s.add("Nose", NOSE, ellipsoid((0, 0.37, FACE - 0.02), (0.13, 0.17, 0.11)), h=0.012, tris=260)
    s.rope("Mouth", (130, 50, 54), [(-0.14, 0.02, FACE - 0.008), (0.02, -0.01, FACE - 0.01), (0.17, 0.05, FACE - 0.008)], 0.018, sides=6, samples=4)
    for sx in (-1, 1):
        path = [(sx * 0.0, 0.2), (sx * 0.2, 0.19), (sx * 0.44, 0.13), (sx * 0.64, 0.14), (sx * 0.77, 0.25), (sx * 0.75, 0.36), (sx * 0.66, 0.37)]
        s.rope("Moustache", WHISKER, [(x, y, FACE - 0.04) for x, y in path], [0.075, 0.085, 0.07, 0.05, 0.035, 0.024, 0.016], sides=10, samples=5)
    # the mortarboard, its board seen from a little above, and its tassel
    s.mesh("Mortar", CHARCOAL, _flat([(-0.6, 1.24), (0.6, 1.24), (0.56, 1.6), (-0.56, 1.6)], -0.4, -0.1, 0.03))
    s.mesh("Mortar", CHARCOAL, _flat([(-1.08, 1.68), (0.0, 1.56), (1.08, 1.74), (0.0, 1.9)], -0.46, -0.36, 0.015))
    s.lathe("Tassel", GILT, [(0, 0), (0.05, 0), (0.05, 0.02), (0, 0.03)], at=(0, 1.73, -0.46), R=FRONT, segments=10)
    s.rope("Tassel", GILT, [(0.0, 1.73, -0.48), (0.55, 1.72, -0.48), (0.98, 1.7, -0.47), (1.06, 1.5, -0.45), (1.08, 1.26, -0.44)], 0.018, sides=6, samples=5)
    s.lathe("Tassel", GILT, [(0, 0), (0.07, 0.02), (0.045, 0.22), (0.02, 0.26), (0, 0.26)], at=(1.08, 0.98, -0.44), segments=10)
    # the picture light: brass arms off a wall plate, a brass hood with a warm strip under it
    s.box("Brass", GILT, (0, 2.82, -0.03), (0.22, 0.09, 0.03), 0.02)
    for sx in (-1, 1):
        s.rope("Brass", GILT, [(sx * 0.16, 2.82, -0.05), (sx * 0.2, 2.9, -0.3), (sx * 0.22, 2.83, -0.56)], 0.022, sides=6, samples=5)
    s.mesh("Brass", GILT, _rod((-0.85, 2.72, -0.6), (0.85, 2.72, -0.6), 0.12, 16))
    for sx in (-1, 1):
        s.lathe("Brass", GILT, [(0, 0), (0.12, 0), (0.1, 0.03), (0, 0.04)], at=(sx * 0.85, 2.72, -0.6), R=rot_z(-90 * sx), segments=16)
    s.box("Bulb", (255, 226, 170), (0, 2.6, -0.6), (0.8, 0.012, 0.06), 0.0)
    s.style("Bulb", material="Neon")
    look = np.array([0, -1.0, 0.55])
    s.anchor("Glow", (0, 2.5, -0.62), look=look / np.linalg.norm(look), up=(0, 0, -1))
    # the plaque on the wall under the frame
    s.box("Brass", GILT, (0, -2.78, -0.025), (0.8, 0.17, 0.025), 0.012)
    for sx in (-1, 1):
        s.lathe("Screws", (150, 120, 60), [(0, 0), (0.025, 0), (0.02, 0.012), (0, 0.016)], at=(sx * 0.72, -2.78, -0.05), R=FRONT, segments=8)
    s.anchor("Plaque", (0, -2.78, -0.052), size=(1.32, 0.24))
    return s


MODELS = {
    "Locker": locker,
    "LockerPadlock": lambda: locker(True),
    "LockerOpen": locker_open,
    "Boots": boots,
    "Towel": towel,
    "WashBasin": wash_basin,
    "CapRail": cap_rail,
    "CuratorDesk": curator_desk,
    "BankerLamp": banker_lamp,
    "BossChair": boss_chair,
    "VisitorChair": visitor_chair,
    "BookcaseA": lambda: bookcase(50),
    "BookcaseB": lambda: bookcase(61),
    "FloorGlobe": floor_globe,
    "FilingCabinet": lambda: filing_cabinet("files"),
    "FilingCabinetCactus": lambda: filing_cabinet("cactus"),
    "ShelvingA": lambda: steel_shelving(2),
    "ShelvingB": lambda: steel_shelving(3),
    "JanitorCart": janitor_cart,
    "Stepladder": stepladder,
    "LostFound": lost_found,
    "PaintTins": paint_tins,
    "MapBoard": map_board,
    "MarkerLoop": marker_loop,
    "CuratorPortrait": curator_portrait,
}
