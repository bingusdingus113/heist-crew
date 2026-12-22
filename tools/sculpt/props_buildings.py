"""The town's buildings round the museum (Backdrop.luau): a kit that dresses their plain brick
and plaster blocks. A sash window in a moulded surround with a stone sill and a keystone (also
with drapes), a crown cornice run to stretch along a flat roof, a door hood on scrolled brackets,
a roller shutter for loading bays, a chimney top with two pots, a wooden water tank on a steel
stand and a lighter version of the rooftop condenser for the dozens on the town's roofs.

Everything that hangs on a wall has its origin on the wall at z = 0 and faces -Z. Part Frame is
recoloured per building (its trim colour)."""

from __future__ import annotations

import math

from csg import extrude_mesh, frame_mesh
from model import Sculpt
from props_facade import _profile_run
from props_staff import _rod
from props_yard import COPPER, UNIT, UNIT_DARK
from sdf import rot_x, rot_y, rot_z

TRIM = (240, 234, 220)  # part Frame, recoloured per building
LEAD = (86, 92, 102)
STEEL = (150, 156, 166)
CHARCOAL = (58, 60, 66)
HAZARD = (236, 190, 40)
BLACK = (28, 28, 32)
TERRACOTTA = (178, 98, 66)
CAP_STONE = (120, 114, 110)
STAVE = (146, 102, 64)
DECK = (110, 78, 52)
TANK_ROOF = (64, 62, 68)

WIN_W, WIN_H = 2.6, 4.32
# the surround's moulding, from the opening's edge out (offset, z): a lip, a bead and a flat
SURROUND = [(0.0, -0.04), (0.0, -0.17), (0.05, -0.22), (0.22, -0.22), (0.27, -0.17), (0.29, -0.1), (0.29, 0.0)]


def town_window(drapes: bool):
    def build() -> Sculpt:
        """A sash window for a 2.6 by 4.32 opening (its middle at the origin): a moulded
        surround, two sashes with a meeting rail and a glazing bar down each, a stone sill with
        a weathered top under it and a cap with a keystone over it. The glass is the game's own
        part (dark or lit) at z -0.04 to 0. With `drapes`, a pair of tied-back curtains and a
        pelmet hang between the glass and the sashes. Stretch it for other sizes."""
        s = Sculpt()
        hx, hy = WIN_W / 2, WIN_H / 2
        s.mesh("Frame", TRIM, frame_mesh(hx, hy, SURROUND))
        # sashes: stiles, top and bottom rails, the meeting rail, a glazing bar
        z, t = -0.11, 0.03
        for sx in (-1, 1):
            s.box("Frame", TRIM, (sx * (hx - 0.07), 0.0, z), (0.07, hy, t), 0.0)
        s.box("Frame", TRIM, (0.0, hy - 0.07, z), (hx - 0.14, 0.07, t), 0.0)
        s.box("Frame", TRIM, (0.0, -hy + 0.1, z), (hx - 0.14, 0.1, t), 0.0)
        s.box("Frame", TRIM, (0.0, 0.0, z - 0.01), (hx - 0.14, 0.05, t + 0.01), 0.0)
        s.box("Frame", TRIM, (0.0, 0.0, z + 0.01), (0.025, hy - 0.14, 0.02), 0.0)
        # the sill, sloped to shed rain, and the cap and keystone over the head
        sill = [(0.0, -0.36), (0.36, -0.36), (0.4, -0.32), (0.4, -0.08), (0.34, -0.02), (0.0, 0.03)]
        s.mesh("Frame", TRIM, _profile_run([(o, y - hy) for o, y in sill], -hx - 0.4, hx + 0.4))
        cap = [(0.0, 0.0), (0.31, 0.0), (0.35, 0.04), (0.35, 0.15), (0.3, 0.2), (0.0, 0.2)]
        s.mesh("Frame", TRIM, _profile_run([(o, y + hy + 0.29) for o, y in cap], -hx - 0.38, hx + 0.38))
        key = [(-0.16, 0.0), (0.16, 0.0), (0.22, 0.56), (-0.22, 0.56)]
        s.mesh("Frame", TRIM, extrude_mesh(key, -0.27, 0.0, t=(0.0, hy - 0.1, 0.0)))
        if drapes:
            top, bottom = hy - 0.14, -hy + 0.2
            for sx in (-1, 1):
                left = -hx + 0.14
                outline = [
                    (left, top),
                    (left + 0.8, top),
                    (left + 0.6, top - 0.9),
                    (left + 0.34, -0.15),
                    (left + 0.27, -0.4),
                    (left + 0.36, -0.7),
                    (left + 0.44, bottom),
                    (left, bottom),
                ]
                pts = [(sx * x, y) for x, y in outline]
                if sx > 0:
                    pts.reverse()
                s.mesh("Frame", TRIM, extrude_mesh(pts, -0.075, -0.045))
            s.box("Frame", TRIM, (0.0, top - 0.18, -0.062), (hx - 0.14, 0.18, 0.016), 0.0)
        return s

    return build


def town_cornice() -> Sculpt:
    """A 1-stud run of crown cornice for the top of a flat-roofed building (stretch it along x to
    the building's width): a fillet and cove under a deep corona and a cyma on top, 1.1 tall
    (from y = 0) and 0.86 out from the wall."""
    s = Sculpt()
    outline = [
        (0.0, 0.0), (0.1, 0.0), (0.12, 0.04), (0.12, 0.14), (0.2, 0.2), (0.28, 0.26), (0.32, 0.34),
        (0.34, 0.42), (0.66, 0.44), (0.7, 0.48), (0.7, 0.74), (0.74, 0.78), (0.82, 0.84),
        (0.86, 0.94), (0.86, 1.02), (0.82, 1.06), (0.0, 1.1),
    ]
    s.mesh("Frame", TRIM, _profile_run(outline, -0.5, 0.5))
    return s


def door_hood() -> Sculpt:
    """A hood over a front door (its underside's middle on the wall at the origin): a moulded
    slab 4.5 wide and 1.1 deep on two scrolled brackets that stand clear of the door's
    surround, with a lead top sloping back to the wall."""
    s = Sculpt()
    slab = [(0.0, 0.0), (0.95, 0.0), (1.0, 0.05), (1.0, 0.2), (1.08, 0.26), (1.1, 0.34), (0.0, 0.36)]
    s.mesh("Frame", TRIM, _profile_run(slab, -2.25, 2.25))
    bracket = [
        (0.0, 0.02), (0.0, -1.25), (0.15, -1.2), (0.22, -0.9), (0.35, -0.55), (0.6, -0.3),
        (0.85, -0.15), (0.9, 0.02),
    ]
    bracket = [bracket[0]] + bracket[1:][::-1]  # counterclockwise in (out, y)
    for x in (-2.1, 2.1):
        s.mesh("Frame", TRIM, _profile_run(bracket, x - 0.12, x + 0.12))
    top = [(0.0, 0.36), (1.12, 0.36), (1.12, 0.4), (0.0, 0.52)]
    s.mesh("Roof", LEAD, _profile_run(top, -2.27, 2.27))
    return s


def roller_door() -> Sculpt:
    """A roller shutter for a 9 by 8 loading bay (its bottom middle on the wall at the origin):
    a ribbed steel curtain in two guides, a coil box over it, a bottom bar with a handle, and a
    striped bumper post each side."""
    s = Sculpt()
    ribs = []
    y = 0.3
    while y < 7.6:
        ribs += [(0.05, y), (0.12, y + 0.05), (0.12, y + 0.17), (0.05, y + 0.22)]
        y += 0.24
    outline = [(0.0, 0.3)] + ribs + [(0.0, ribs[-1][1])]
    s.mesh("Shutter", STEEL, _profile_run(outline, -4.5, 4.5), material="Metal")
    s.box("Frame", CHARCOAL, (0.0, 0.2, -0.12), (4.5, 0.16, 0.08), 0.0)
    s.box("Frame", CHARCOAL, (0.0, 0.55, -0.22), (0.4, 0.06, 0.05), 0.0)
    for sx in (-1, 1):
        s.box("Frame", CHARCOAL, (sx * 4.62, 3.9, -0.13), (0.16, 3.9, 0.13), 0.0)
    coil = [(0.0, 7.75), (0.62, 7.75), (0.72, 7.85), (0.72, 8.8), (0.62, 8.9), (0.0, 8.9)]
    s.mesh("Frame", CHARCOAL, _profile_run(coil, -4.85, 4.85))
    for sx in (-1, 1):
        x = sx * 5.1
        s.box("Bumper", HAZARD, (x, 1.2, -0.3), (0.28, 1.2, 0.28), 0.0)
        for yb in (0.5, 1.3, 2.1):
            s.box("Bands", BLACK, (x, yb, -0.3), (0.3, 0.16, 0.3), 0.0)
        s.box("Bands", BLACK, (x, 2.42, -0.3), (0.3, 0.03, 0.3), 0.0)
    return s


def chimney_top() -> Sculpt:
    """The top of a 1.8-square brick stack (the origin at the middle of its top): a stone cap
    with a chamfered edge and two terracotta chimney pots."""
    s = Sculpt()
    s.box("Cap", CAP_STONE, (0.0, 0.12, 0.0), (1.1, 0.12, 1.1), 0.0)
    cap = [(0.0, 0.24), (1.04, 0.24), (0.86, 0.36), (0.0, 0.36)]
    s.lathe("Cap", CAP_STONE, cap, segments=4, crease=10.0)
    pot = [(0.0, 0.3), (0.26, 0.3), (0.3, 0.36), (0.28, 0.6), (0.24, 0.98), (0.3, 1.04), (0.3, 1.12), (0.21, 1.12), (0.2, 1.0), (0.0, 1.0)]
    for x in (-0.45, 0.45):
        s.lathe("Pots", TERRACOTTA, pot, at=(x, 0.0, 0.0), segments=12)
    return s


def water_tank() -> Sculpt:
    """A wooden water tank on a city roof (its feet on the roof round the origin): a steel stand
    with cross bracing, a plank deck, a tank of staves held by four iron hoops, a conical roof
    with a ball on top, and a ladder up its front."""
    s = Sculpt()
    for cx in (-2.2, 2.2):
        for cz in (-2.2, 2.2):
            s.box("Steel", CHARCOAL, (cx, 2.5, cz), (0.14, 2.5, 0.14), 0.0)
            s.box("Steel", CHARCOAL, (cx, 0.04, cz), (0.32, 0.04, 0.32), 0.0)
    for a, b in (((-2.2, -2.2), (2.2, -2.2)), ((2.2, -2.2), (2.2, 2.2)), ((2.2, 2.2), (-2.2, 2.2)), ((-2.2, 2.2), (-2.2, -2.2))):
        s.mesh("Steel", CHARCOAL, _rod((a[0], 0.5, a[1]), (b[0], 4.7, b[1]), 0.05, 4))
        s.mesh("Steel", CHARCOAL, _rod((b[0], 0.5, b[1]), (a[0], 4.7, a[1]), 0.05, 4))
        mid = ((a[0] + b[0]) / 2, 4.9, (a[1] + b[1]) / 2)
        half = (abs(b[0] - a[0]) / 2 + 0.14, 0.12, abs(b[1] - a[1]) / 2 + 0.14)
        s.box("Steel", CHARCOAL, mid, (max(half[0], 0.14), half[1], max(half[2], 0.14)), 0.0)
    s.box("Wood", DECK, (0.0, 5.2, 0.0), (3.2, 0.18, 3.2), 0.0)
    staves = [(0.0, 5.38), (3.05, 5.38), (3.12, 5.5), (2.98, 11.15), (0.0, 11.15)]
    s.lathe("Wood", STAVE, staves, segments=24, crease=5.0)
    for y, r in ((6.0, 3.12), (7.6, 3.08), (9.2, 3.04), (10.65, 3.0)):
        s.lathe("Steel", CHARCOAL, [(0.0, y - 0.07), (r, y - 0.07), (r, y + 0.07), (0.0, y + 0.07)], segments=24, crease=5.0)
    roof = [(0.0, 11.1), (3.3, 11.1), (3.3, 11.28), (0.32, 13.0), (0.0, 13.05)]
    s.lathe("Roof", TANK_ROOF, roof, segments=24, crease=5.0)
    s.lathe("Roof", TANK_ROOF, [(0.0, 12.95), (0.14, 13.0), (0.24, 13.18), (0.2, 13.36), (0.0, 13.42)], segments=10)
    # the ladder up the front, from the deck to the roof's edge
    for x in (-0.32, 0.32):
        s.box("Steel", CHARCOAL, (x, 8.3, -3.28), (0.04, 2.95, 0.04), 0.0)
    for k in range(11):
        s.box("Steel", CHARCOAL, (0.0, 5.75 + 0.5 * k, -3.28), (0.32, 0.03, 0.03), 0.0)
    return s


def ac_unit_roof() -> Sculpt:
    """A lighter rooftop condenser for the town's roofs, where dozens stand: the same 5 by 4 by
    3.2 unit as props_yard.py's but with fewer louvres and guard rings, square-edged parts and
    four parts in all."""
    s = Sculpt()
    s.box("Body", UNIT, (0.0, 1.65, 0.0), (2.5, 1.35, 2.0), 0.0)
    s.box("Body", UNIT, (1.55, 1.65, -2.02), (0.75, 1.1, 0.03), 0.0)
    for zf in (-2.0, 2.0):
        sign = -1 if zf < 0 else 1
        for i in range(5):
            s.box("Dark", UNIT_DARK, (-0.75, 0.75 + 0.42 * i, zf + sign * 0.03), (1.5, 0.07, 0.05), 0.0, R=rot_x(sign * -25))
    for sx in (-1, 1):
        for i in range(5):
            s.box("Dark", UNIT_DARK, (sx * 2.53, 0.75 + 0.42 * i, 0.0), (0.05, 0.07, 1.7), 0.0, R=rot_z(sx * 25))
    s.lathe("Dark", UNIT_DARK, [(1.25, 2.98), (1.5, 2.98), (1.5, 3.16), (1.25, 3.16), (1.25, 2.98)], segments=20, crease=10.0)
    for z in (-1.55, 1.55):
        s.box("Black", CHARCOAL, (0.0, 0.15, z), (2.6, 0.15, 0.18), 0.0)
    s.lathe("Black", CHARCOAL, [(0.0, 2.95), (0.3, 2.95), (0.3, 3.08), (0.0, 3.1)], segments=8)
    for k in range(4):
        a = 90 * k + 20
        c = (0.72 * math.cos(math.radians(a)), 3.02, -0.72 * math.sin(math.radians(a)))
        s.box("Black", CHARCOAL, c, (0.48, 0.02, 0.2), 0.0, R=rot_y(a) @ rot_x(22))
    for r in (0.7, 1.42):
        s.lathe("Black", BLACK, [(r - 0.03, 3.17), (r + 0.03, 3.17), (r + 0.03, 3.23), (r - 0.03, 3.23), (r - 0.03, 3.17)], segments=16, crease=10.0)
    for k in range(4):
        a = math.pi * k / 4
        s.mesh("Black", BLACK, _rod((1.45 * math.cos(a), 3.2, 1.45 * math.sin(a)), (-1.45 * math.cos(a), 3.2, -1.45 * math.sin(a)), 0.025, 4))
    s.rope("Copper", COPPER, [(2.5, 0.9, 1.0), (2.85, 0.9, 1.0), (3.0, 0.75, 1.0), (3.0, 0.1, 1.0)], 0.07, sides=6, samples=2)
    s.rope("Black", BLACK, [(2.5, 1.3, 1.4), (2.95, 1.3, 1.4), (3.15, 1.1, 1.4), (3.15, 0.1, 1.4)], 0.12, sides=6, samples=2)
    return s


MODELS = {
    "TownWindow": town_window(False),
    "TownWindowDrapes": town_window(True),
    "TownCornice": town_cornice,
    "DoorHood": door_hood,
    "RollerDoor": roller_door,
    "ChimneyTop": chimney_top,
    "WaterTank": water_tank,
    "AirConRoof": ac_unit_roof,
}

assert math.isclose(WIN_W, 2.6)
