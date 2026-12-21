"""Street furniture round the museum, sculpted: traffic cones, bollards, street lamps, the plaza's
twin-globe lamps, the fire hydrant, the mailbox, litter bins, park benches and the bus shelter.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise.
"""

from __future__ import annotations

import math

import numpy as np
from shapely.geometry import LineString
from shapely.ops import unary_union

from csg import arc_points, extrude_mesh, rounded_prism
from model import Sculpt
from palette import BLACK, BRASS, CHARCOAL, CHROME, NAVY, ORANGE, RED, STEEL, STRIPE, WHITE, WOOD
from props_street import SIDE, _outline
from sdf import fillet, rot_x, rot_y, rot_z

ORANGE_DARK = (214, 96, 30)
LAMP_IRON = (52, 56, 64)
LAMP_GREEN = (40, 70, 56)
GLOBE = (255, 236, 196)
BIN_BODY = (60, 110, 160)  # recoloured per bin in the game (the Body part)
IRON = (46, 50, 58)
GLASS = (170, 210, 230)


def _band(prof_r, y0: float, y1: float, proud: float = 0.012, sink: float = 0.03):
    """A thin ring hugging a turned surface between y0 and y1 (prof_r(y) is its radius there):
    a closed (r, y) profile for lathe."""
    return [(prof_r(y0) - sink, y0), (prof_r(y0) + proud, y0), (prof_r(y1) + proud, y1), (prof_r(y1) - sink, y1), (prof_r(y0) - sink, y0)]


# ------------------------------------------------------------------ cones and bollards


def traffic_cone() -> Sculpt:
    """A traffic cone, 2.6 tall on a 1.6 square foot, with two white reflective bands."""
    s = Sculpt()
    s.box("Base", ORANGE_DARK, (0, 0.1, 0), (0.8, 0.1, 0.8), 0.08, tol=0.01)
    r0, r1, y0, y1 = 0.62, 0.15, 0.2, 2.55

    def radius(y):
        return r0 + (r1 - r0) * (y - y0) / (y1 - y0)

    s.lathe("Cone", ORANGE, fillet([(0, y0), (r0, y0), (r1, y1), (0, y1 + 0.03)], [0, 0.03, 0.08, 0], 3), segments=24)
    for a, b in ((0.95, 1.3), (1.6, 1.85)):
        s.lathe("Bands", WHITE, _band(radius, a, b), segments=24, crease=60.0)
    s.style("Bands", reflectance=0.2)
    return s


def bollard() -> Sculpt:
    """A yellow steel bollard, 3.2 tall and 1 across, with a black band and a bolted foot."""
    s = Sculpt()
    s.lathe("Foot", STEEL, fillet([(0, 0), (0.72, 0), (0.72, 0.08), (0.55, 0.14), (0, 0.14)], [0, 0.02, 0.03, 0.02, 0], 2), segments=24, reflectance=0.15)
    body = [(0, 0.1), (0.5, 0.1), (0.5, 2.75)]
    for k in range(1, 9):
        a = math.radians(90 * k / 8)
        body.append((0.5 * math.cos(a), 2.75 + 0.42 * math.sin(a)))
    s.lathe("Body", STRIPE, body, segments=28)
    s.lathe("Band", BLACK, _band(lambda y: 0.5, 2.0, 2.35), segments=28, crease=60.0)
    s.style("Band", reflectance=0.15)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        s.lathe("Foot", STEEL, [(0, 0.08), (0.08, 0.08), (0.08, 0.2), (0, 0.2)], at=(0.6 * math.cos(a), 0.0, 0.6 * math.sin(a)), segments=6, reflectance=0.15)
    return s


# ------------------------------------------------------------------ lamps


def _iron_base(s: Sculpt, part: str, colour, r: float, h: float):
    """A cast-iron lamp base: a stepped plinth, a fluted-looking drum with rings, tapering into
    the pole. Returns the height the pole starts at."""
    prof = fillet(
        [(0, 0), (r, 0), (r, 0.22), (r * 0.86, 0.3), (r * 0.86, 0.42), (r * 0.74, 0.5), (r * 0.7, h * 0.55), (r * 0.78, h * 0.6), (r * 0.78, h * 0.66),
         (r * 0.62, h * 0.7), (r * 0.5, h * 0.9), (r * 0.42, h), (0, h)],
        [0, 0.03, 0.04, 0.03, 0.03, 0.04, 0.04, 0.03, 0.03, 0.06, 0.08, 0, 0], 3)
    s.lathe(part, colour, prof, segments=16)
    # vertical flutes round the drum
    for k in range(8):
        a = 2 * math.pi * k / 8
        s.lathe(part, colour, [(0, 0.6), (0.045, 0.62), (0.05, h * 0.5), (0, h * 0.53)], at=(r * 0.71 * math.cos(a), 0.0, r * 0.71 * math.sin(a)), segments=6)
    return h


def street_lamp() -> Sculpt:
    """A cast-iron street lamp, 15.6 tall: a fluted base, a tapering pole with collars and a
    shepherd's-crook arm with a curly bracket, holding a lantern over -Z (its glowing bowl's
    bottom is anchor Lamp, at (0, 13.75, -3.4), looking down)."""
    s = Sculpt()
    top = _iron_base(s, "Iron", LAMP_IRON, 0.85, 2.6)
    s.lathe("Iron", LAMP_IRON, [(0, top - 0.1), (0.3, top - 0.1), (0.22, 14.3), (0.2, 14.5), (0, 14.55)], segments=12)
    for y in (top + 0.15, 8.2, 13.4):
        s.ring("Iron", LAMP_IRON, (0, y, 0), 0.3 if y < 8 else 0.25, 0.07, tol=0.03)
    # the crook: up, over and down to the lantern
    crook = [(0, 14.3, 0.0), (0, 15.1, -0.35), (0, 15.35, -1.3), (0, 15.25, -2.5), (0, 15.0, -3.2), (0, 14.85, -3.4)]
    s.rope("Iron", LAMP_IRON, crook, 0.13, sides=8, samples=4)
    # a scroll under the arm
    scroll = [(0, 12.9, -0.18), (0, 13.6, -0.5), (0, 14.4, -1.2), (0, 14.85, -2.0), (0, 14.6, -2.5), (0, 14.25, -2.3), (0, 14.3, -1.95), (0, 14.5, -2.05)]
    s.rope("Iron", LAMP_IRON, scroll, 0.055, sides=5, samples=3)
    # the lantern: a domed cap, a glowing bowl and a finial
    cx, cz = 0.0, -3.4
    cap = fillet([(0, 14.25), (0.95, 14.25), (0.95, 14.38), (0.72, 14.55), (0.28, 14.85), (0.18, 14.9), (0, 14.92)], [0, 0.03, 0.04, 0.08, 0.05, 0.02, 0], 3)
    s.lathe("Iron", LAMP_IRON, cap, at=(cx, 0, cz), segments=16)
    bowl = [(0, 13.72), (0.3, 13.75), (0.6, 13.9), (0.78, 14.1), (0.82, 14.27), (0, 14.27)]
    s.lathe("Glow", GLOBE, bowl, at=(cx, 0, cz), segments=16)
    s.style("Glow", material="Neon")
    s.ring("Iron", LAMP_IRON, (cx, 14.25, cz), 0.84, 0.05, tol=0.02)
    s.anchor("Lamp", (cx, 13.75, cz), look=(0, -1, 0), up=(0, 0, -1), size=(1.0, 1.0))
    return s


def lane_lamp() -> Sculpt:
    """A plain lamp for the lanes round the edge of town, 10 tall: a slim pole, a short arm and
    a small lamp head over -Z (its glowing underside is the Glow part)."""
    s = Sculpt()
    s.lathe("Iron", LAMP_IRON, fillet([(0, 0), (0.42, 0), (0.42, 0.2), (0.3, 0.32), (0.24, 1.0), (0.2, 9.7), (0.17, 9.9), (0, 9.92)], [0, 0.02, 0.03, 0.05, 0.05, 0, 0.03, 0], 2), segments=10)
    s.rope("Iron", LAMP_IRON, [(0, 9.5, 0), (0, 9.95, -0.4), (0, 10.0, -1.3), (0, 9.85, -2.05)], 0.09, sides=6, samples=3)
    head = fillet([(0, 9.55), (0.62, 9.55), (0.62, 9.62), (0.45, 9.85), (0.15, 9.98), (0, 10.0)], [0, 0.02, 0.04, 0.06, 0.03, 0], 2)
    s.lathe("Iron", LAMP_IRON, head, at=(0, 0, -2.1), segments=12)
    s.lathe("Glow", GLOBE, [(0, 9.42), (0.4, 9.46), (0.56, 9.56), (0, 9.56)], at=(0, 0, -2.1), segments=12)
    s.style("Glow", material="Neon")
    return s


def plaza_lamp() -> Sculpt:
    """The plaza's twin-globe lamp, 12.4 tall, in green iron: a fluted base, a slim pole, a
    curly crossarm with a brass finial and a glowing globe on a cup at each end (anchors
    GlobeR at x = 2 and GlobeL at x = -2)."""
    s = Sculpt()
    top = _iron_base(s, "Iron", LAMP_GREEN, 0.75, 2.2)
    s.lathe("Iron", LAMP_GREEN, [(0, top - 0.1), (0.26, top - 0.1), (0.2, 10.7), (0.24, 10.8), (0, 10.85)], segments=12)
    for y in (top + 0.12, 6.4, 10.2):
        s.ring("Iron", LAMP_GREEN, (0, y, 0), 0.25, 0.06, tol=0.03)
    for sx in (-1, 1):
        arm = [(0, 10.55, 0), (sx * 0.7, 10.75, 0), (sx * 1.4, 10.62, 0), (sx * 2.0, 10.85, 0)]
        s.rope("Iron", LAMP_GREEN, arm, 0.1, sides=7, samples=4)
        curl = [(0, 9.6, 0), (sx * 0.4, 9.75, 0), (sx * 0.9, 10.2, 0), (sx * 1.15, 10.55, 0), (sx * 0.95, 10.4, 0), (sx * 0.85, 10.15, 0), (sx * 1.0, 10.05, 0)]
        s.rope("Iron", LAMP_GREEN, curl, 0.05, sides=5, samples=3)
        gx = sx * 2.0
        s.lathe("Iron", LAMP_GREEN, fillet([(0, 10.8), (0.2, 10.8), (0.45, 11.05), (0.45, 11.12), (0, 11.12)], [0, 0.03, 0.03, 0.02, 0], 2), at=(gx, 0, 0), segments=16)
        globe = [(0, 11.1)]
        for k in range(1, 12):
            a = math.radians(-90 + 180 * k / 12)
            globe.append((0.68 * math.cos(a), 11.72 + 0.62 * math.sin(a)))
        globe.append((0, 12.34))
        s.lathe("Globes", GLOBE, globe, at=(gx, 0, 0), segments=16)
        s.lathe("Iron", LAMP_GREEN, fillet([(0, 12.22), (0.26, 12.22), (0.2, 12.42), (0.06, 12.5), (0, 12.62)], [0, 0.02, 0.04, 0.02, 0], 2), at=(gx, 0, 0), segments=12)
        s.anchor("GlobeR" if sx > 0 else "GlobeL", (gx, 11.72, 0), size=(1.0, 1.0))
    s.style("Globes", material="Neon")
    s.lathe("Finial", BRASS, [(0, 10.8), (0.12, 10.8), (0.22, 11.0), (0.2, 11.2), (0.1, 11.32), (0, 11.5)], segments=12, reflectance=0.2)
    return s


# ------------------------------------------------------------------ hydrant and mailbox


def fire_hydrant() -> Sculpt:
    """A red fire hydrant, 2.4 tall, with chrome caps on its three nozzles, a pentagon nut on
    the bonnet and a little chain on each side cap. The big nozzle points -Z."""
    s = Sculpt()
    body = fillet([(0, 0), (0.62, 0), (0.62, 0.12), (0.5, 0.18), (0.47, 0.3), (0.45, 1.42), (0.56, 1.48), (0.56, 1.6), (0.5, 1.64),
                   (0.46, 1.86), (0.32, 2.04), (0.14, 2.12), (0, 2.13)], [0, 0.02, 0.03, 0.03, 0.04, 0.03, 0.02, 0.02, 0.02, 0.08, 0.06, 0.03, 0], 3)
    s.lathe("Body", RED, body, segments=24)
    s.lathe("Caps", CHROME, [(0, 2.05), (0.15, 2.05), (0.15, 2.28), (0.1, 2.33), (0, 2.34)], segments=5, reflectance=0.25)
    for sx in (-1, 1):
        c = np.array([sx * 0.4, 1.08, 0.0])
        d = np.array([float(sx), 0.0, 0.0])
        s.cyl("Body", RED, tuple(c), tuple(c + d * 0.3), 0.18, r=0.03, tol=0.01)
        s.cyl("Caps", CHROME, tuple(c + d * 0.28), tuple(c + d * 0.42), 0.21, r=0.03, tol=0.01, reflectance=0.25)
        R = rot_z(-90) if sx > 0 else rot_z(90)
        s.lathe("Caps", CHROME, [(0, 0.0), (0.09, 0.0), (0.09, 0.1), (0, 0.1)], at=tuple(c + d * 0.42), R=R, segments=6, reflectance=0.25)
        chain = [tuple(c + d * 0.36 + np.array([0, -0.18, 0])), tuple(c + d * 0.3 + np.array([0, -0.42, -0.05])), tuple(np.array([sx * 0.46, 0.75, -0.1]))]
        s.rope("Chain", STEEL, chain, 0.025, sides=4, samples=3)
    c = np.array([0.0, 1.12, -0.42])
    s.cyl("Body", RED, tuple(c), tuple(c + np.array([0, 0, -0.32])), 0.25, r=0.03, tol=0.01)
    s.cyl("Caps", CHROME, tuple(c + np.array([0, 0, -0.3])), tuple(c + np.array([0, 0, -0.46])), 0.29, r=0.03, tol=0.01, reflectance=0.25)
    s.lathe("Caps", CHROME, [(0, 0.0), (0.12, 0.0), (0.12, 0.12), (0, 0.12)], at=tuple(c + np.array([0, 0, -0.46])), R=rot_x(-90), segments=6, reflectance=0.25)
    for k in range(6):
        a = 2 * math.pi * k / 6
        s.lathe("Caps", CHROME, [(0, 0.12), (0.06, 0.12), (0.06, 0.2), (0, 0.2)], at=(0.52 * math.cos(a), 0.0, 0.52 * math.sin(a)), segments=6, reflectance=0.25)
    return s


def mailbox() -> Sculpt:
    """A round-topped navy mailbox on four short legs, 4 tall, with a pull-down chute and its
    handle on the front and a label (anchor Label)."""
    s = Sculpt()
    outline = [(-1.05, 0.75), (1.05, 0.75), (1.05, 2.9)] + arc_points(0.0, 2.9, 1.05, 0, 180, 24)[1:-1] + [(-1.05, 2.9)]
    s.mesh("Body", NAVY, rounded_prism(outline, -1.0, 1.0, 0.08, segments=10).mesh())
    for x in (-0.85, 0.85):
        for z in (-0.8, 0.8):
            s.box("Legs", NAVY, (x, 0.4, z), (0.1, 0.4, 0.1), 0.04, tol=0.01)
            s.box("Legs", CHARCOAL, (x, 0.04, z), (0.18, 0.04, 0.18), 0.02, tol=0.02)
    # the chute: a pull-down door on the front with a handle
    s.box("Flap", (30, 40, 74), (0, 3.25, -1.02), (0.72, 0.32, 0.03), 0.06, tol=0.01)
    s.rope("Handle", CHROME, [(-0.32, 3.42, -1.05), (-0.27, 3.52, -1.12), (0.27, 3.52, -1.12), (0.32, 3.42, -1.05)], 0.045, sides=6, samples=3)
    s.style("Handle", reflectance=0.3)
    s.box("Plate", WHITE, (0, 1.75, -1.01), (0.8, 0.45, 0.02), 0.06, tol=0.02)
    s.anchor("Label", (0, 1.75, -1.04), size=(1.5, 0.8))
    return s


# ------------------------------------------------------------------ bins and benches


def street_bin() -> Sculpt:
    """A round litter bin, 3.3 tall: a ribbed drum (its Body part is recoloured per bin) under a
    domed rain cap on four posts, with the dark mouth showing between them."""
    s = Sculpt()
    s.lathe("Body", BIN_BODY, fillet([(0, 0.06), (0.84, 0.06), (0.9, 0.2), (0.9, 2.55), (0, 2.55)], [0, 0.04, 0.03, 0, 0], 3), segments=28)
    for y in (0.55, 1.35, 2.15):
        s.ring("Trim", CHARCOAL, (0, y, 0), 0.9, 0.06, tol=0.01)
    s.lathe("Trim", CHARCOAL, fillet([(0, 0), (0.8, 0), (0.86, 0.08), (0.8, 0.1), (0, 0.1)], [0, 0.02, 0.02, 0, 0], 2), segments=24)
    s.lathe("Trim", CHARCOAL, [(0.75, 2.5), (0.97, 2.5), (0.97, 2.62), (0.75, 2.62), (0.75, 2.5)], segments=28, crease=60.0)
    s.lathe("Mouth", BLACK, [(0, 2.5), (0.78, 2.5), (0.78, 2.9), (0, 2.9)], segments=20)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        s.box("Trim", CHARCOAL, (0.86 * math.cos(a), 2.78, 0.86 * math.sin(a)), (0.07, 0.17, 0.07), 0.03, R=rot_y(-math.degrees(a)), tol=0.02)
    dome = [(0, 2.92), (1.02, 2.92), (1.02, 2.98)]
    for k in range(1, 9):
        a = math.radians(90 * k / 8)
        dome.append((1.0 * math.cos(a), 2.98 + 0.36 * math.sin(a)))
    s.lathe("Lid", CHARCOAL, dome, segments=28)
    s.lathe("Lid", CHARCOAL, fillet([(0, 3.3), (0.12, 3.3), (0.12, 3.4), (0.07, 3.45), (0, 3.46)], [0, 0, 0.03, 0.02, 0], 2), segments=10)
    return s


def _bench_end_outline():
    """The cast-iron end of a park bench, side view (z, y): legs, seat rail, a curving back
    support and an armrest with a scroll."""
    paths = [
        [(0.72, 0.05), (0.66, 0.9), (0.62, 1.62), (0.72, 2.4), (0.88, 3.1), (1.0, 3.6)],  # back leg and back rest
        [(-0.74, 0.05), (-0.68, 0.9), (-0.66, 1.62)],  # front leg
        [(-0.8, 1.58), (0.7, 1.58)],  # seat rail
        [(-0.66, 1.62), (-0.7, 2.15), (-0.62, 2.45), (-0.3, 2.55), (0.3, 2.5), (0.74, 2.48)],  # armrest
        [(-0.66, 2.45), (-0.88, 2.42), (-0.95, 2.25), (-0.85, 2.12), (-0.72, 2.2)],  # scroll at the arm's front
        [(-0.68, 0.45), (0.66, 0.45)],  # foot rail
    ]
    shapes = [LineString(p).buffer(0.08, quad_segs=4) for p in paths]
    return unary_union(shapes).buffer(0.02, quad_segs=3)


def park_bench() -> Sculpt:
    """A park bench, 6 long: cast-iron scrolled ends and wooden slats, seat at 1.8. The back is
    toward +Z."""
    s = Sculpt()
    ring, holes = _outline(_bench_end_outline())
    for x in (-2.6, 2.6):
        s.mesh("Iron", IRON, rounded_prism(ring, -x - 0.1, -x + 0.1, 0.035, holes=holes, R=SIDE, segments=6).mesh())
    for z in (-0.62, -0.22, 0.18, 0.56):
        s.box("Wood", WOOD, (0, 1.74, z), (2.95, 0.07, 0.17), 0.05, tol=0.01)
    back_bottom, back_top = np.array([0.0, 2.15, 0.72]), np.array([0.0, 3.45, 0.98])
    lean = math.degrees(math.atan2(back_top[2] - back_bottom[2], back_top[1] - back_bottom[1]))
    for t in (0.12, 0.47, 0.82):
        c = back_bottom + (back_top - back_bottom) * t + np.array([0, 0, -0.1])
        s.box("Wood", WOOD, tuple(c), (2.95, 0.19, 0.06), 0.05, R=rot_x(lean), tol=0.01)
    return s


# ------------------------------------------------------------------ the bus shelter


def bus_shelter() -> Sculpt:
    """A bus shelter, 10 wide, opening toward -Z: a steel frame, a curved roof, glass back and
    end panels, a lit advert box (anchor Ad), a bench, and the bus stop sign on its own pole
    (anchors BusSign and Timetable)."""
    s = Sculpt()
    for x in (-4.85, 4.85):
        for z in (2.0, -0.9):
            s.box("Frame", CHARCOAL, (x, 4.0, z), (0.14, 4.0, 0.14), 0.05, tol=0.01)
    s.box("Frame", CHARCOAL, (0.0, 4.0, 2.0), (0.12, 4.0, 0.12), 0.05, tol=0.01)
    # the roof: a gentle arch from the front edge (z = -1.6) to the back (z = 2.3), side view (z, y)
    outline = arc_points(0.35, 4.0, 4.45, 64, 116, 18) + arc_points(0.35, 4.0, 4.3, 116, 64, 18)
    s.mesh("Roof", CHARCOAL, extrude_mesh(outline, -5.2, 5.2, R=SIDE))
    # glass: two panels at the back and one at the west end
    for x0, x1 in ((-4.7, -0.15), (0.15, 4.7)):
        s.box("Glass", GLASS, ((x0 + x1) / 2, 4.2, 2.0), ((x1 - x0) / 2, 3.4, 0.04), 0.0)
        s.box("Frame", CHARCOAL, ((x0 + x1) / 2, 0.8, 2.0), ((x1 - x0) / 2, 0.06, 0.08), 0.02, tol=0.02)
        s.box("Frame", CHARCOAL, ((x0 + x1) / 2, 7.6, 2.0), ((x1 - x0) / 2, 0.06, 0.08), 0.02, tol=0.02)
    s.box("Glass", GLASS, (-4.85, 4.2, 0.55), (0.04, 3.4, 1.3), 0.0)
    s.box("Frame", CHARCOAL, (-4.85, 0.8, 0.55), (0.08, 0.06, 1.3), 0.02, tol=0.02)
    s.box("Frame", CHARCOAL, (-4.85, 7.6, 0.55), (0.08, 0.06, 1.3), 0.02, tol=0.02)
    s.style("Glass", transparency=0.6, reflectance=0.25, material="Glass")
    # the advert box, lit from inside, in front of the east back panel
    s.box("AdFrame", CHARCOAL, (2.6, 4.4, 1.84), (1.85, 2.45, 0.12), 0.08, tol=0.01)
    s.box("AdPanel", NAVY, (2.6, 4.4, 1.71), (1.7, 2.3, 0.02), 0.0)
    s.anchor("Ad", (2.6, 4.4, 1.68), size=(3.4, 4.6))
    # the bench
    s.box("Bench", STEEL, (-1.8, 1.8, 1.4), (2.9, 0.1, 0.55), 0.06, tol=0.01, reflectance=0.15)
    for x in (-4.3, 0.7):
        s.box("Frame", CHARCOAL, (x, 0.9, 1.55), (0.08, 0.9, 0.35), 0.03, tol=0.02)
    # the bus stop sign on its own pole, just outside the shelter
    sx = -5.8
    s.cyl("Pole", STEEL, (sx, 0.0, -0.3), (sx, 9.0, -0.3), 0.1, r=0.02, tol=0.01, reflectance=0.15)
    s.lathe("Sign", WHITE, [(0, -0.06), (0.85, -0.06), (0.85, 0.06), (0, 0.06)], at=(sx, 9.55, -0.3), R=rot_x(-90), segments=28)
    s.ring("Pole", STEEL, (sx, 9.55, -0.3), 0.86, 0.05, R=rot_x(-90), tol=0.01)
    s.anchor("BusSign", (sx, 9.55, -0.38), size=(1.3, 1.3))
    s.anchor("BusSignBack", (sx, 9.55, -0.22), look=(0, 0, 1), size=(1.3, 1.3))
    s.box("Sign", WHITE, (sx, 6.3, -0.42), (0.38, 0.55, 0.02), 0.03, tol=0.02)
    s.anchor("Timetable", (sx, 6.3, -0.45), size=(0.7, 1.0))
    return s


MODELS = {
    "TrafficCone": traffic_cone,
    "Bollard": bollard,
    "StreetLamp": street_lamp,
    "LaneLamp": lane_lamp,
    "PlazaLamp": plaza_lamp,
    "FireHydrant": fire_hydrant,
    "Mailbox": mailbox,
    "StreetBin": street_bin,
    "ParkBench": park_bench,
    "BusShelter": bus_shelter,
}
