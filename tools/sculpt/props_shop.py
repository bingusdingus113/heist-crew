"""Gift shop props, sculpted: the counter and what sits on it, and the stool behind it.

Coordinates: each model stands on y = 0 and faces -Z (the customer's side), in studs, the same
way the old block-built props in src/server/World/Props.luau did, so they drop into place.
Boxes, turned shapes and tubes are built exactly (Sculpt.box, lathe, cyl, tube, ring); only the
free-form bits (the sandwich, the receipt) go through the distance-field mesher.
"""

from __future__ import annotations

import math

import numpy as np

from guards import sandwich
from model import Sculpt
from palette import (
    BLACK,
    BRASS,
    CHARCOAL,
    CHEESE,
    CHROME,
    CREAM,
    RED,
    RED_DARK,
    WHITE,
    WOOD,
    WOOD_DARK,
    WOOD_LIGHT,
)
from sdf import (
    bumps,
    capsule,
    cut,
    cylinder,
    displace,
    fillet,
    half_space,
    intersect,
    rot_x,
    rot_y,
    rot_z,
    round_box,
    shell,
    union,
    vec,
)

KRAFT = (196, 160, 112)
MARBLE = (240, 234, 222)
MARBLE_DARK = (206, 198, 184)
GOUDA_WAX = (246, 178, 52)
GREEN_KEY = (90, 190, 110)
PICKLE = (110, 150, 60)
DRAWER = (74, 76, 86)


# ------------------------------------------------------------------ the counter


def _frame(s: Sculpt, part: str, color, cx: float, cy: float, z: float, hx: float, hy: float, w: float, depth: float, r: float):
    """A rectangular moulded frame on a wall facing -Z: four rounded bars."""
    s.box(part, color, (cx, cy + hy - w, z), (hx, w, depth), r)
    s.box(part, color, (cx, cy - hy + w, z), (hx, w, depth), r)
    s.box(part, color, (cx - hx + w, cy, z), (w, hy - 2 * w + 0.01, depth), r)
    s.box(part, color, (cx + hx - w, cy, z), (w, hy - 2 * w + 0.01, depth), r)


def shop_counter() -> Sculpt:
    """Gary's counter: a panelled wooden counter with a thick bull-nosed top, mouldings, a dark
    plinth, a PAY HERE plaque, and open shelves on Gary's side with his things on them."""
    s = Sculpt()
    W, D = 7.0, 1.5  # half width and half depth of the body
    yb, yt = 0.5, 3.4  # body bottom and top
    ym = (yb + yt) / 2

    s.box("Kick", BLACK, (0, 0.26, 0.12), (W - 0.22, 0.27, D - 0.1), 0.05)

    # the carcass: a front wall, two ends, a floor and a shelf, open at the back (Gary's side)
    s.box("Body", WOOD, (0, ym, -D + 0.16), (W, (yt - yb) / 2, 0.16), 0.06)
    for x in (-W + 0.15, W - 0.15):
        s.box("Body", WOOD, (x, ym, 0), (0.15, (yt - yb) / 2, D), 0.06)
    s.box("Body", WOOD, (0, yb + 0.1, 0.05), (W - 0.1, 0.1, D - 0.05), 0.04)
    s.box("Body", WOOD, (0, 1.95, 0.05), (W - 0.1, 0.07, D - 0.05), 0.03)
    for x in (-2.3, 2.3):
        s.box("Body", WOOD, (x, ym, 0.05), (0.08, (yt - yb) / 2 - 0.02, D - 0.05), 0.03)

    # three raised panels on the front, each in a moulded frame
    zf = -D
    for i in (-1, 0, 1):
        x = i * 4.4
        s.box("Field", WOOD_LIGHT, (x, 1.92, zf - 0.03), (1.5, 0.78, 0.06), 0.05)
        _frame(s, "Trim", WOOD_LIGHT, x, 1.92, zf - 0.04, 1.86, 1.1, 0.09, 0.06, 0.035)
    # pilasters between and beside the panels, with little capitals and bases
    for x in (-6.62, -2.2, 2.2, 6.62):
        s.box("Trim", WOOD_LIGHT, (x, 1.95, zf - 0.04), (0.2, 1.3, 0.08), 0.05)
        s.box("Trim", WOOD_LIGHT, (x, 3.17, zf - 0.07), (0.27, 0.1, 0.11), 0.04)
        s.box("Trim", WOOD_LIGHT, (x, 0.72, zf - 0.07), (0.27, 0.12, 0.11), 0.04)

    # mouldings along the bottom of the body and under the top, front and sides
    for y, r in ((0.56, 0.075), (3.33, 0.08)):
        s.tube("Trim", WOOD_LIGHT, (-W - 0.02, y, zf - 0.02), (W + 0.02, y, zf - 0.02), r)
        for x in (-W - 0.02, W + 0.02):
            s.tube("Trim", WOOD_LIGHT, (x, y, zf), (x, y, D - 0.08), r)

    # the top: a thick slab with a rounded nose, overhanging the front
    s.box("Top", WOOD_DARK, (0, 3.6, -0.08), (W + 0.32, 0.2, D + 0.3), 0.12)

    # the PAY HERE plaque on the middle panel (the words are added in the game)
    s.box("Plaque", CHEESE, (0, 1.92, zf - 0.14), (1.3, 0.4, 0.04), 0.035)
    _frame(s, "PlaqueRim", RED_DARK, 0, 1.92, zf - 0.16, 1.36, 0.46, 0.06, 0.035, 0.025)
    s.anchor("PayHere", (0, 1.92, zf - 0.19), size=(2.4, 0.62))

    # Gary's shelves: paper bags, receipt rolls, a mug of tea and a lost-property hat
    for k, x in enumerate((-6.1, -5.55, -5.0)):
        s.box("Bags", KRAFT, (x, 1.18, 0.62), (0.24, 0.5, 0.62), 0.03, rot_z(5 * (k - 1)))
    for k in range(3):
        y = 2.02 + 0.16 + k * 0.32
        s.cyl("Paper", WHITE, (4.6, y - 0.15, 0.7), (4.6, y + 0.15, 0.7), 0.3, 0.03)
        s.cyl("Bags", KRAFT, (4.6, y - 0.16, 0.7), (4.6, y + 0.16, 0.7), 0.1, 0.02)
    mug = fillet([(0, 0), (0.24, 0), (0.27, 0.06), (0.27, 0.5), (0.235, 0.5), (0.235, 0.08), (0, 0.08)], [0, 0.03, 0.03, 0.012, 0.012, 0.02, 0], 4)
    s.lathe("Mug", RED, mug, at=(2.8, 2.02, 0.9))
    s.ring("Mug", RED, (3.07, 2.3, 0.9), 0.12, 0.035, R=rot_x(90))
    s.lathe("Tea", (150, 90, 50), [(0, 0.0), (0.236, 0.0), (0.236, 0.02), (0, 0.02)], at=(2.8, 2.42, 0.9), segments=32)
    # a bowler hat someone left behind
    hat = fillet([(0, 0), (0.62, 0), (0.64, 0.03), (0.4, 0.05), (0.38, 0.32), (0.25, 0.42), (0, 0.44)], [0, 0.02, 0.02, 0.04, 0.12, 0.12, 0], 6)
    s.lathe("Hat", (52, 48, 46), hat, at=(-0.6, 0.7, 0.45))
    s.lathe("HatBand", RED_DARK, [(0, 0.05), (0.405, 0.05), (0.405, 0.12), (0, 0.12)], at=(-0.6, 0.7, 0.45))

    s.anchor("Body", (0, 1.9, -0.08), size=(14.6, 3.8, 3.6))
    return s


# ------------------------------------------------------------------ the till


def till() -> Sculpt:
    """A chunky cash register: drawer below, sloped keypad, a screen on a stalk, and a receipt
    curling out of its printer. Stands on y = 0 (the counter top)."""
    s = Sculpt()
    s.box("Body", CHARCOAL, (0, 0.32, 0), (1.15, 0.32, 0.95), 0.1)
    s.box("Drawer", DRAWER, (0, 0.3, -0.94), (1.0, 0.2, 0.04), 0.03)
    s.tube("Chrome", CHROME, (-0.35, 0.3, -1.01), (0.35, 0.3, -1.01), 0.04, reflectance=0.3)
    s.box("Drawer", DRAWER, (0, 0.3, -0.985), (0.05, 0.06, 0.02), 0.015)

    # the keypad: a block tipped towards the customer, sunk into the body
    tip = rot_x(-14)
    kc = vec(0, 0.72, -0.16)
    s.box("Body", CHARCOAL, kc, (1.1, 0.2, 0.8), 0.08, tip)
    for row in range(3):
        for col in range(4):
            local = vec(-0.66 + col * 0.44, 0.2 + 0.03, -0.5 + row * 0.42)
            c = kc + tip @ local
            name, color = "Keys", CREAM
            if (row, col) == (0, 3):
                name, color = "KeyGreen", GREEN_KEY
            elif (row, col) == (2, 3):
                name, color = "KeyRed", RED
            s.box(name, color, c, (0.16, 0.06, 0.15), 0.045, tip)

    # the screen on its stalk, tilted back a little
    s.cyl("Body", CHARCOAL, (0, 0.9, 0.5), (0, 1.62, 0.6), 0.11, 0.03)
    Rs = rot_x(12)
    screen_c = vec(0, 1.9, 0.62)
    s.box("Body", CHARCOAL, screen_c, (0.82, 0.44, 0.13), 0.1, Rs)
    face = Rs @ vec(0, 0, -1)
    glass_c = screen_c + face * 0.11
    s.box("Glass", BLACK, glass_c, (0.68, 0.32, 0.04), 0.035, Rs, reflectance=0.15)
    s.anchor("Screen", glass_c + face * 0.045, look=face, up=Rs @ vec(0, 1, 0), size=(1.25, 0.56))

    # the receipt printer on the right, with paper curling out over the side
    s.box("Body", CHARCOAL, (0.82, 0.92, 0.32), (0.3, 0.22, 0.42), 0.07)
    s.box("Glass", BLACK, (0.82, 1.14, 0.32), (0.2, 0.01, 0.3), 0.008)
    curl = shell(cylinder((1.12, 0.98, 0.32), 0.26, 0.21, 0.0, rot_z(90)), 0.014)
    curl = intersect(curl, half_space((1.12, 0.98, 0.32), (-1, 0.0, 0)))
    paper = union(round_box((0.94, 1.135, 0.32), (0.2, 0.007, 0.2), 0.004), intersect(curl, half_space((1.12, 1.24, 0.32), (0, 1, 0))))
    s.add("Paper", WHITE, paper, h=0.008, tris=600)

    # a cheese sticker on the side, because of course
    s.cyl("Sticker", CHEESE, (-1.155, 0.36, 0.1), (-1.17, 0.36, 0.1), 0.2, 0.005)
    return s


# ------------------------------------------------------------------ the bell


def service_bell() -> Sculpt:
    """A shop counter bell: a brass dome with a plunger on a black base."""
    s = Sculpt()
    s.lathe("Base", BLACK, fillet([(0, 0), (0.47, 0), (0.48, 0.11), (0.42, 0.15), (0, 0.15)], [0, 0.03, 0.03, 0.015, 0]))
    dome = fillet([(0, 0.13), (0.425, 0.13), (0.43, 0.165), (0.405, 0.165)], [0, 0.012, 0.006, 0], 3)[:-1]
    for k in range(0, 25):
        a = math.radians(90 * k / 24)
        dome.append((0.405 * math.cos(a) ** 0.85, 0.165 + 0.33 * math.sin(a)))
    dome[-1] = (0.0, dome[-1][1])
    s.lathe("Brass", BRASS, dome, reflectance=0.3)
    knob = [(0, 0.47), (0.045, 0.47), (0.045, 0.565)]
    for k in range(0, 13):
        a = math.radians(-70 + 160 * k / 12)
        knob.append((0.075 * math.cos(a), 0.635 + 0.075 * math.sin(a)))
    knob[-1] = (0.0, knob[-1][1])
    s.lathe("Brass", BRASS, knob, reflectance=0.3)
    return s


# ------------------------------------------------------------------ a sandwich on a plate


def sandwich_plate() -> Sculpt:
    """Gary's spare sandwich (the same recipe as the one in his hand), on a diner plate, with
    a pickle."""
    s = Sculpt()
    rim = [(0, 0.02), (0.66, 0.02), (0.7, 0.0), (0.77, 0.0), (0.8, 0.04), (1.06, 0.11), (1.13, 0.13), (1.12, 0.155), (1.04, 0.15), (0.84, 0.088), (0, 0.088)]
    s.lathe("Plate", WHITE, fillet(rim, [0, 0.01, 0.01, 0.01, 0.02, 0.06, 0.02, 0.012, 0.03, 0.06, 0]))
    band = []
    for k in range(13):
        a = math.radians(180 * k / 12)
        band.append((1.0 + 0.022 * math.cos(a), 0.118 + 0.012 * math.sin(a)))
    s.lathe("PlateBand", RED, band + [band[0]], crease=80)
    k = 1.45
    sandwich(s, (-0.12, 0.088 + 0.29 * k, 0.05), rot_y(24), k)
    pickle = displace(capsule((0.55, 0.2, -0.45), (0.86, 0.2, 0.2), 0.12), bumps(40, 11), 0.012)
    s.add("Pickle", PICKLE, pickle, h=0.012, tris=700)
    return s


# ------------------------------------------------------------------ the stool


def stool() -> Sculpt:
    """A diner stool: puffy red cushion with piping, chrome legs and a footrest ring."""
    s = Sculpt()
    seat_y = 2.95
    s.lathe("Cushion", RED, fillet([(0, 0), (0.94, 0), (1.0, 0.16), (0.96, 0.31), (0.62, 0.4), (0, 0.41)], [0, 0.06, 0.08, 0.1, 0.25, 0]), at=(0, seat_y, 0))
    s.ring("Piping", RED_DARK, (0, seat_y + 0.11, 0), 1.0, 0.045)
    s.lathe("Chrome", CHROME, fillet([(0, 0), (0.78, 0), (0.78, 0.1), (0, 0.1)], [0, 0.03, 0.03, 0]), at=(0, seat_y - 0.1, 0), reflectance=0.35)
    ring_y = 1.05
    for k in range(4):
        a = math.radians(45 + 90 * k)
        top = np.array([math.cos(a) * 0.55, seat_y - 0.08, math.sin(a) * 0.55])
        foot = np.array([math.cos(a) * 0.86, 0.12, math.sin(a) * 0.86])
        s.tube("Chrome", CHROME, top, foot, 0.065, reflectance=0.35)
        s.cyl("Feet", BLACK, (foot[0], 0.0, foot[2]), (foot[0], 0.16, foot[2]), 0.1, 0.03)
    ring_r = 0.55 + (0.86 - 0.55) * (seat_y - 0.08 - ring_y) / (seat_y - 0.2)
    s.ring("Chrome", CHROME, (0, ring_y, 0), ring_r, 0.05, reflectance=0.35)
    s.anchor("Body", (0, (seat_y + 0.4) / 2, 0), size=(2, seat_y + 0.4, 2))
    return s


# ------------------------------------------------------------------ the Little Gouda


def little_gouda() -> Sculpt:
    """THE LITTLE GOUDA (replica, please don't): a waxed gouda standing on its edge in a wooden
    cradle, on a marble plinth with a brass plaque."""
    s = Sculpt()
    s.box("Foot", MARBLE_DARK, (0, 0.25, 0), (2.5, 0.25, 2.5), 0.05)
    s.box("Marble", MARBLE, (0, 0.62, 0), (2.3, 0.13, 2.3), 0.12)
    s.box("Marble", MARBLE, (0, 1.85, 0), (2.15, 1.15, 2.15), 0.05)
    s.box("Marble", MARBLE, (0, 3.06, 0), (2.3, 0.11, 2.3), 0.1)
    s.box("Foot", MARBLE_DARK, (0, 3.2, 0), (2.42, 0.1, 2.42), 0.05)
    s.box("Plaque", BRASS, (0, 2.0, -2.18), (1.3, 0.42, 0.03), 0.03, reflectance=0.25)
    s.anchor("Plaque", (0, 2.0, -2.22), size=(2.5, 0.78))
    # the cradle
    s.box("Cradle", WOOD_DARK, (0, 3.48, 0), (1.5, 0.18, 0.8), 0.05)
    wc = vec(0, 5.42, 0)
    arms = cut(round_box((0, 3.95, 0), (1.45, 0.36, 0.62), 0.06), cylinder(wc, 1.98, 1.0, 0.0, rot_x(90)))
    s.add("Cradle", WOOD_DARK, arms, h=0.025, tris=1400)
    # the wheel: a plump waxed gouda, its axis pointing at the visitor
    prof = fillet([(0, -0.88), (1.55, -0.88), (1.92, -0.5), (2.0, 0.0), (1.92, 0.5), (1.55, 0.88), (0, 0.88)], [0, 0.25, 0.35, 0.5, 0.35, 0.25, 0], 8)
    s.lathe("Wax", GOUDA_WAX, prof, at=wc, R=rot_x(90), tol=0.005, reflectance=0.06)
    # a round paper label on the front, with a red ring (the name is written on in the game)
    s.cyl("Label", CREAM, wc + vec(0, 0, -0.86), wc + vec(0, 0, -0.9), 0.72, 0.02)
    s.ring("LabelRing", RED_DARK, wc + vec(0, 0, -0.9), 0.66, 0.025, R=rot_x(90))
    s.anchor("Label", wc + vec(0, 0, -0.915), size=(1.1, 1.1))
    s.anchor("Body", (0, 3.2, 0), size=(5, 6.5, 5))
    return s


# ------------------------------------------------------------------ the claw machine


def claw_machine() -> Sculpt:
    """CLAW-SOME!: a red claw machine with a cheese-yellow frame, a glass case of prize
    capsules, a chrome claw on its gantry, a sloped control panel with a joystick and a big
    button, a marquee ringed with bulbs and a grinning cheese on top. Out of order (it bites).
    Stands on y = 0, 4 x 4, its panel sticking out at the front (-Z)."""
    from csg import Solid, arc_points, extrude_mesh, rounded_prism, rounded_rect, sphere_mesh
    from props_merch import wedge_parts

    s = Sculpt()
    PINK = (240, 120, 160)
    SKY = (90, 170, 230)
    PURPLE = (140, 96, 200)
    LEAF = (88, 164, 72)
    GLASS = (150, 200, 225)
    WARM = (255, 214, 160)
    TAPE = (238, 228, 186)

    # the cabinet
    s.box("Kick", BLACK, (0, 0.15, 0), (1.9, 0.15, 1.9), 0.04)
    s.box("Body", RED, (0, 1.75, 0), (2.0, 1.45, 2.0), 0.12)
    s.box("Frame", CHEESE, (0, 3.3, 0), (2.07, 0.1, 2.07), 0.05)
    # cheese holes on the sides
    for sx in (-1, 1):
        for cy, cz, r in ((2.1, 0.6, 0.55), (1.0, -0.7, 0.35), (2.55, -0.95, 0.22), (0.9, 1.15, 0.2)):
            s.lathe("Dots", CHEESE, [(0, 0), (r, 0), (r, 0.02), (0, 0.02)], at=(sx * 2.0, cy, cz), R=rot_z(-90 * sx), segments=24)
    # the prize door, bottom right, and the coin door, bottom left
    door = rounded_rect(0.68, 0.55, 0.14, 5)
    hole = rounded_rect(0.52, 0.4, 0.08, 4)
    s.mesh("Chrome", CHROME, rounded_prism(door, -0.04, 0.04, 0.03, holes=[hole[::-1]], t=(1.0, 1.15, -2.02), segments=8).mesh(), reflectance=0.25)
    s.box("Hole", BLACK, (1.0, 1.15, -1.98), (0.52, 0.4, 0.03), 0.0)
    s.box("Flap", (60, 60, 70), (1.0, 1.25, -2.0), (0.5, 0.3, 0.012), 0.01, R=rot_x(-12))
    s.box("Chrome", CHROME, (-1.0, 1.35, -2.02), (0.42, 0.6, 0.03), 0.03, reflectance=0.25)
    s.box("Hole", BLACK, (-1.0, 1.65, -2.05), (0.05, 0.16, 0.012), 0.0)
    s.box("Coin", RED_DARK, (-1.0, 1.15, -2.05), (0.2, 0.12, 0.01), 0.01)

    # the sloped control panel
    side = [(-1.97, 2.35), (-2.72, 2.5), (-2.72, 2.88), (-1.97, 3.22)]
    s.mesh("Panel", RED_DARK, rounded_prism(side, -1.72, 1.72, 0.06, R=rot_y(-90), segments=8).mesh())
    slope = math.degrees(math.atan2(3.22 - 2.88, 2.72 - 1.97))
    s.box("Deck", BLACK, (0, 3.06, -2.345), (1.6, 0.012, 0.36), 0.008, R=rot_x(-slope))

    def on_deck(x, z):
        y = 2.88 + (z + 2.72) / 0.75 * 0.34 + 0.02
        return (x, y, z)

    jx, jy, jz = on_deck(-0.85, -2.32)
    s.lathe("Boot", BLACK, fillet([(0, 0), (0.2, 0), (0.08, 0.14), (0.05, 0.16), (0, 0.16)], [0, 0.05, 0.03, 0.01, 0], 3), at=(jx, jy, jz), segments=16)
    s.cyl("Chrome", CHROME, (jx, jy + 0.1, jz), (jx, jy + 0.55, jz), 0.035, r=0.0, reflectance=0.25)
    s.lathe("Knob", RED, [(0, -0.17), (0.12, -0.12), (0.17, 0.0), (0.12, 0.12), (0, 0.17)], at=(jx, jy + 0.68, jz), segments=18)
    bx, by, bz = on_deck(0.75, -2.32)
    s.lathe("Chrome", CHROME, fillet([(0, 0), (0.26, 0), (0.26, 0.06), (0, 0.06)], [0, 0.02, 0.02, 0], 2), at=(bx, by, bz), R=rot_x(-slope), segments=20, reflectance=0.25)
    s.lathe("Button", SKY, [(0, 0.04), (0.2, 0.04), (0.2, 0.1), (0.14, 0.15), (0, 0.17)], at=(bx, by, bz), R=rot_x(-slope), segments=20)
    s.style("Button", material="Neon")
    for x in (0.05, 1.3):
        cx, cy, cz = on_deck(x, -2.5)
        s.lathe("Knob", RED, [(0, 0.0), (0.08, 0.0), (0.08, 0.06), (0, 0.08)], at=(cx, cy, cz), R=rot_x(-slope), segments=12)

    # the glass case: yellow corner posts, a top frame and four panes
    for x in (-1.86, 1.86):
        for z in (-1.86, 1.86):
            s.box("Frame", CHEESE, (x, 5.5, z), (0.16, 2.1, 0.16), 0.05)
    for z in (-1.86, 1.86):
        s.box("Frame", CHEESE, (0, 7.52, z), (1.9, 0.1, 0.14), 0.04)
    for x in (-1.86, 1.86):
        s.box("Frame", CHEESE, (x, 7.52, 0), (0.14, 0.1, 1.9), 0.04)
    s.box("Floor", (40, 36, 48), (0, 3.43, 0), (1.72, 0.03, 1.72), 0.0)
    for z in (-1.86, 1.86):
        s.box("Glass", GLASS, (0, 5.45, z), (1.72, 2.0, 0.03), 0.0)
    for x in (-1.86, 1.86):
        s.box("Glass", GLASS, (x, 5.45, 0), (0.03, 2.0, 1.72), 0.0)
    s.style("Glass", transparency=0.7, reflectance=0.15)
    # the drop chute in the front right corner
    s.lathe("Chrome", CHROME, [(0.42, 3.4), (0.5, 3.4), (0.5, 3.95), (0.42, 3.95)], at=(1.0, 0, -1.0), segments=24, reflectance=0.25)
    s.lathe("Hole", BLACK, [(0, 3.45), (0.43, 3.45), (0.43, 3.47), (0, 3.47)], at=(1.0, 0, -1.0), segments=24)

    # a heap of prize capsules, two-tone, on the floor of the case
    rng = np.random.default_rng(8)
    tops = (("CapsPink", PINK), ("CapsSky", SKY), ("CapsYellow", CHEESE), ("CapsPurple", PURPLE), ("CapsGreen", LEAF))
    placed = []
    tries = 0
    while len(placed) < 17 and tries < 4000:
        tries += 1
        r = rng.uniform(0.3, 0.38)
        x, z = rng.uniform(-1.6 + r, 1.6 - r), rng.uniform(-1.6 + r, 1.6 - r)
        if (x - 1.0) ** 2 + (z + 1.0) ** 2 < (0.6 + r) ** 2:
            continue  # keep the chute clear
        # settle it on the floor or on the capsules under it
        y = 3.46 + r
        for (px, py, pz, pr) in placed:
            d2 = (x - px) ** 2 + (z - pz) ** 2
            if d2 < (r + pr) ** 2:
                y = max(y, py + math.sqrt((r + pr) ** 2 - d2))
        if y > 3.46 + r + 0.75:
            continue
        placed.append((x, y, z, r))
    for k, (x, y, z, r) in enumerate(placed):
        name, col = tops[k % len(tops)]
        R = rot_x(rng.uniform(-35, 35)) @ rot_z(rng.uniform(-35, 35))
        top = [(0, 0.0)] + [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)][:-1] + [(0, r)]
        bot = [(0, -r)] + [(r * math.cos(a), r * math.sin(a)) for a in np.linspace(-math.pi / 2, 0, 6)][1:] + [(0, 0.0)]
        s.lathe(name, col, top, at=(x, y, z), R=R, segments=14)
        s.lathe("CapsWhite", WHITE, bot, at=(x, y, z), R=R, segments=14)

    # the claw on its gantry
    for z in (-1.55, 1.55):
        s.cyl("Chrome", CHROME, (-1.7, 7.3, z), (1.7, 7.3, z), 0.05, r=0.0, reflectance=0.25)
    s.cyl("Chrome", CHROME, (0.5, 7.25, -1.55), (0.5, 7.25, 1.55), 0.05, r=0.0, reflectance=0.25)
    s.box("Carriage", CHARCOAL, (0.5, 7.12, 0.3), (0.22, 0.12, 0.22), 0.04)
    s.cyl("Cable", BLACK, (0.5, 7.0, 0.3), (0.5, 6.32, 0.3), 0.022, r=0.0)
    hub = fillet([(0, 0), (0.17, 0), (0.2, 0.12), (0.13, 0.3), (0.06, 0.34), (0, 0.34)], [0, 0.03, 0.06, 0.05, 0.02, 0], 3)
    s.lathe("Chrome", CHROME, hub, at=(0.5, 6.0, 0.3), segments=18, reflectance=0.25)
    for k in range(3):
        a = math.radians(k * 120 + 30)
        ca, sa = math.cos(a), math.sin(a)
        prong = []
        for rr, dy in ((0.13, 0.02), (0.3, -0.18), (0.36, -0.46), (0.22, -0.7)):
            prong.append((0.5 + rr * ca, 6.0 + dy, 0.3 + rr * sa))
        s.rope("Chrome", CHROME, prong, 0.04, sides=8, samples=4, reflectance=0.25)

    # the marquee, its bulbs and a pink glow underneath
    s.box("Body", RED, (0, 8.27, 0), (2.1, 0.66, 2.1), 0.12)
    s.box("Sign", CHEESE, (0, 8.27, -2.12), (1.78, 0.42, 0.03), 0.04)
    s.anchor("Marquee", (0, 8.27, -2.16), size=(3.3, 0.78))
    bulbs = []
    for k in range(9):
        bulbs.append((-1.9 + 3.8 * k / 8, 8.8))
        bulbs.append((-1.9 + 3.8 * k / 8, 7.74))
    bulbs += [(-1.98, 8.27), (1.98, 8.27)]
    for bx2, by2 in bulbs:
        s.lathe("Bulbs", WARM, [(0, -0.075), (0.06, -0.05), (0.075, 0.0), (0.06, 0.05), (0, 0.075)], at=(bx2, by2, -2.11), segments=8)
    s.style("Bulbs", material="Neon")
    for z in (-2.13, 2.13):
        s.box("Glow", PINK, (0, 7.6, z), (2.05, 0.04, 0.03), 0.0)
    for x in (-2.13, 2.13):
        s.box("Glow", PINK, (x, 7.6, 0), (0.03, 0.04, 2.05), 0.0)
    s.style("Glow", material="Neon")

    # a grinning cheese on the roof, its holey face to the front
    at = np.array([0.0, 8.93, 0.45])
    cheese, rind = wedge_parts(1.8, 1.15, seed=21, holes=5, at=tuple(at), yaw=0)
    s.mesh("Cheese", CHEESE, cheese)
    s.mesh("Rind", (232, 150, 38), rind)
    half = math.radians(22)
    along = np.array([-math.cos(half), 0.0, -math.sin(half)])  # from the point, along the front face
    out = np.array([math.sin(half), 0.0, -math.cos(half)])  # straight out of the front face
    apex = at + np.array([0.9, 0.0, 0.0])
    face_R = rot_y(-22) @ rot_x(-90)
    for d in (0.68, 1.28):
        c = apex + along * d + np.array([0, 0.74, 0])
        s.lathe("Eyes", WHITE, [(0, -0.19), (0.14, -0.13), (0.19, 0), (0.14, 0.13), (0, 0.19)], at=tuple(c + out * 0.02), R=face_R, segments=16)
        s.lathe("Pupils", BLACK, [(0, -0.09), (0.08, -0.06), (0.09, 0), (0.08, 0.06), (0, 0.09)], at=tuple(c + out * 0.16 + along * 0.03 - np.array([0, 0.03, 0])), R=face_R, segments=12)
    smile = [apex + along * d + np.array([0, y, 0]) + out * 0.03 for d, y in ((0.58, 0.44), (0.82, 0.32), (1.14, 0.32), (1.38, 0.44))]
    s.rope("Pupils", BLACK, [tuple(p) for p in smile], 0.035, sides=6, samples=4)

    # the apology, taped to the glass
    tilt = rot_z(-6)
    s.box("Paper", WHITE, (0, 5.2, -1.91), (0.9, 0.5, 0.006), 0.0, R=tilt)
    for tx in (-0.75, 0.75):
        p = tilt @ np.array([tx, 0.45, 0.0])
        s.box("Tape", TAPE, (p[0], 5.2 + p[1], -1.915), (0.16, 0.06, 0.004), 0.0, R=tilt @ rot_z(18 if tx < 0 else -18))
    up = tilt @ np.array([0.0, 1.0, 0.0])
    s.anchor("Sorry", (0, 5.2, -1.92), look=(0, 0, -1), up=tuple(up), size=(1.7, 0.92))
    s.anchor("Body", (0, 4.45, 0), size=(4.2, 8.9, 4.2))
    return s


MODELS = {
    "LittleGouda": little_gouda,
    "ShopCounter": shop_counter,
    "Till": till,
    "ServiceBell": service_bell,
    "SandwichPlate": sandwich_plate,
    "Stool": stool,
    "ClawMachine": claw_machine,
}
