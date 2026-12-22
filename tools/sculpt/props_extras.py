"""Small props for the town's shops and roofs (Backdrop.luau): the locksmith's giant key hung on
a scrolled iron bracket, an ice merchandiser outside the mini mart (padlocked for the night), and
the stair hut that stands on many of the flat roofs.

Wall-hung things have their origin on the wall at ground level and face -Z."""

from __future__ import annotations

import math

import numpy as np

from csg import extrude_mesh, frame_mesh, rounded_rect
from mesher import Mesh, lathe_mesh
from model import Sculpt
from palette import BRASS, CHROME
from props_staff import _pill, _rod
from props_townhall import _turned
from sdf import rot_x, rot_y, rot_z

IRON = (44, 46, 54)
STEEL = (150, 156, 166)
DOOR_GREY = (104, 112, 124)
LEAD = (86, 92, 102)
CONCRETE = (176, 172, 166)
ICE_WHITE = (238, 243, 248)
ICE_DOOR = (248, 250, 252)
ICE_BLUE = (56, 132, 214)
LAMP = (255, 214, 150)
DARK_GLASS = (52, 70, 92)
FRONT = rot_x(-90)  # a lathe's axis turned to point out of the wall (-Z)
EDGE_ON = rot_y(90)  # an outline drawn edge-on to the wall: (u, v) is (out from the wall, up)


def _link(c, major: float, minor: float, axis: str) -> Mesh:
    """One round chain link, a low-poly torus round the given axis."""
    prof = [(major + minor * math.cos(t), minor * math.sin(t)) for t in np.linspace(-math.pi / 2, 1.5 * math.pi, 7)]
    R = {"x": rot_z(90), "y": None, "z": rot_x(90)}[axis]
    return lathe_mesh(prof, 8, R, c, crease_deg=80.0)


def _spiral(cy: float, cz: float, r0: float, r1: float, turns: float, start_deg: float = 90.0, n: int = 24):
    """Points of a flat scroll in the wall's side plane (x = 0), winding inwards."""
    pts = []
    for k in range(n):
        f = k / (n - 1)
        a = math.radians(start_deg + 360.0 * turns * f)
        r = r0 + (r1 - r0) * f
        pts.append((0.0, cy + r * math.sin(a), cz + r * math.cos(a)))
    return pts


def key_sign() -> Sculpt:
    """The locksmith's sign (the foot of its wall plate on the wall at the origin): an iron
    bracket with a curved brace, two scrolls and a finial, and a giant brass key hung from it on
    two chains, edge-on to the wall so it reads from along the street. The key's bow is a ring
    with a pierced quatrefoil; its shank has a turned collar; its bit is notched."""
    s = Sculpt()
    yk = 10.25  # the key's axis
    arm = 11.7
    # the wall plate with four bolts
    s.mesh("Iron", IRON, extrude_mesh(rounded_rect(0.4, 0.8, 0.12, 4, 0.0, 11.7), -0.1, 0.0))
    for x in (-0.24, 0.24):
        for y in (11.08, 12.32):
            s.lathe("Iron", IRON, [(0.0, 0.0), (0.07, 0.0), (0.05, 0.04), (0.0, 0.05)], at=(x, y, -0.1), R=FRONT, segments=8)
    # the arm with a finial, the brace curving up into it, and a scroll in each gap between
    s.box("Iron", IRON, (0.0, arm, -2.55), (0.08, 0.08, 2.45), 0.02)
    finial = [(0.0, 0.0), (0.11, 0.0), (0.11, 0.06), (0.16, 0.12), (0.17, 0.2), (0.12, 0.3), (0.06, 0.42), (0.0, 0.52)]
    s.lathe("Iron", IRON, finial, at=(0.0, arm, -5.0), R=FRONT, segments=12)
    brace = [(0.0, arm - 0.08 - 0.67 * math.cos(t), -0.1 - 3.1 * math.sin(t)) for t in np.linspace(0.0, math.pi / 2, 9)]
    s.rope("Iron", IRON, brace, 0.06, sides=8, samples=3)
    s.rope("Iron", IRON, _spiral(11.31, -1.25, 0.27, 0.05, 1.75), 0.04, sides=6, samples=2)
    s.rope("Iron", IRON, _spiral(11.42, -2.4, 0.2, 0.04, 1.6, start_deg=270.0), 0.035, sides=6, samples=2)

    # two chains: links round alternate axes, the top one round the arm, the bottom one round
    # the key (the bow's ring, then the shank)
    def chain(z: float, bottom: float, last: float):
        n = max(3, round((arm - bottom) / 0.2) + 1)
        if n % 2 == 0:
            n += 1
        for i in range(n):
            y = arm + (bottom - arm) * i / (n - 1)
            major = 0.15 if i == 0 else (last if i == n - 1 else 0.11)
            s.mesh("Iron", IRON, _link((0.0, y, z), major, 0.028, "z" if i % 2 == 0 else "x"))

    chain(-2.0, yk + 0.72, 0.2)
    chain(-3.85, yk, 0.21)
    # the key
    s.ring("Brass", BRASS, (0.0, yk, -2.0), 0.72, 0.16, R=rot_z(90), tol=0.01, material="Metal", reflectance=0.25)
    # four little rings inside the bow, joined by a boss in the middle
    for a in np.radians([45.0, 135.0, 225.0, 315.0]):
        c = (0.0, yk + 0.33 * math.sin(a), -2.0 - 0.33 * math.cos(a))
        s.ring("Brass", BRASS, c, 0.2, 0.06, R=rot_z(90), tol=0.012, material="Metal", reflectance=0.25)
    s.lathe("Brass", BRASS, [(0.0, -0.1), (0.07, -0.07), (0.1, 0.0), (0.07, 0.07), (0.0, 0.1)], at=(0.0, yk, -2.0), R=rot_z(90), segments=10, material="Metal", reflectance=0.25)
    shank = [
        (0.0, 0.0), (0.2, 0.0), (0.2, 0.1), (0.26, 0.16), (0.26, 0.28), (0.2, 0.34), (0.17, 0.4), (0.17, 0.5),
        (0.25, 0.56), (0.25, 0.66), (0.17, 0.72), (0.17, 2.2), (0.13, 2.26), (0.0, 2.28),
    ]
    s.lathe("Brass", BRASS, shank, at=(0.0, yk, -2.72), R=FRONT, segments=16, material="Metal", reflectance=0.25)
    bot = yk - 1.05
    bit = [
        (4.27, yk), (4.82, yk), (4.82, yk - 0.42), (4.64, yk - 0.42), (4.64, yk - 0.55), (4.82, yk - 0.55),
        (4.82, bot), (4.72, bot), (4.72, bot + 0.2), (4.62, bot + 0.2), (4.62, bot), (4.5, bot),
        (4.5, bot + 0.32), (4.38, bot + 0.32), (4.38, bot), (4.27, bot),
    ]
    s.mesh("Brass", BRASS, extrude_mesh(bit, -0.07, 0.07, R=EDGE_ON), "Metal", 0.25)
    return s


def _snowflake(s: Sculpt, part: str, color, cx: float, cy: float, z: float, r: float):
    """A six-armed snowflake of thin bars standing on a face at z (facing -Z)."""
    t = 0.012
    for a in (90.0, 30.0, -30.0):
        s.box(part, color, (cx, cy, z - t), (r, 0.022, t), 0.0, R=rot_z(a))
    for k in range(6):
        a = math.radians(30.0 + 60.0 * k)
        bx, by = cx + 0.58 * r * math.cos(a), cy + 0.58 * r * math.sin(a)
        for d in (-50.0, 50.0):
            b = a + math.radians(d)
            L = 0.32 * r
            c = (bx + 0.5 * L * math.cos(b), by + 0.5 * L * math.sin(b), z - t)
            s.box(part, color, c, (0.5 * L, 0.02, t), 0.0, R=rot_z(math.degrees(b)))


def ice_freezer() -> Sculpt:
    """An ice merchandiser for the pavement (the middle of its foot at the origin, its front
    facing -Z, the wall 1.5 behind it): a white cabinet on a dark plinth with a louvred grille, a
    blue header for the ICE sign (anchor Plate), two doors with snowflakes and chrome handles,
    padlocked for the night, and a lead to a socket on the wall."""
    s = Sculpt()
    s.box("Body", ICE_WHITE, (0.0, 1.84, 0.0), (2.2, 1.46, 1.1), 0.14)
    s.box("Body", ICE_WHITE, (0.0, 3.34, 0.0), (2.24, 0.08, 1.14), 0.06)
    s.box("Dark", IRON, (0.0, 0.2, 0.05), (2.08, 0.2, 1.0), 0.03)
    s.box("Dark", IRON, (0.0, 0.62, -1.1), (1.9, 0.18, 0.02), 0.0)
    for k in range(4):
        s.box("Chrome", CHROME, (0.0, 0.5 + 0.08 * k, -1.125), (1.85, 0.016, 0.018), 0.0)
    s.box("Blue", ICE_BLUE, (0.0, 2.88, -1.12), (2.06, 0.34, 0.03), 0.02)
    s.anchor("Plate", (0.0, 2.88, -1.155), size=(3.9, 0.62))
    for sx in (-1, 1):
        s.box("Door", ICE_DOOR, (sx * 1.04, 1.6, -1.12), (0.98, 0.78, 0.03), 0.04)
        x = sx * 0.22
        s.mesh("Chrome", CHROME, _pill((x, 1.25, -1.24), (x, 1.95, -1.24), 0.04))
        for y in (1.3, 1.9):
            s.mesh("Chrome", CHROME, _rod((x, y, -1.15), (x, y, -1.24), 0.025, 6))
        _snowflake(s, "Blue", ICE_BLUE, sx * 1.12, 1.66, -1.15, 0.42)
    # a hasp across the doors' meeting edges and a padlock hanging from it
    s.box("Chrome", CHROME, (0.0, 1.05, -1.165), (0.24, 0.07, 0.02), 0.01)
    s.mesh("Chrome", CHROME, _link((0.0, 1.05, -1.22), 0.06, 0.016, "x"))
    s.ring("Chrome", CHROME, (0.0, 0.93, -1.23), 0.06, 0.016, R=rot_x(90), tol=0.01, arc=(180, 360))
    for x in (-0.06, 0.06):
        s.mesh("Chrome", CHROME, _rod((x, 0.93, -1.23), (x, 0.86, -1.23), 0.016, 6))
    s.box("Brass", BRASS, (0.0, 0.77, -1.23), (0.11, 0.11, 0.045), 0.03, material="Metal", reflectance=0.2)
    # the power lead and its socket on the wall
    s.rope("Dark", IRON, [(1.85, 0.9, 1.1), (1.95, 0.35, 1.25), (2.05, 0.4, 1.38), (2.05, 0.8, 1.44)], 0.03, sides=6, samples=4)
    s.box("Body", ICE_WHITE, (2.05, 0.9, 1.46), (0.12, 0.16, 0.04), 0.02)
    return s


def stair_hut() -> Sculpt:
    """The housing over a flat roof's stair (the middle of its foot on the roof at the origin,
    its door facing -Z): walls (part Wall, recoloured per building) on a lead-flashed kerb, an
    overhanging concrete roof slab with a vent cowl, a steel door with a wired-glass light, a push
    bar and a kick plate in a steel frame, a canopy on brackets and a caged lamp."""
    s = Sculpt()
    s.box("Wall", (190, 120, 100), (0.0, 2.2, 0.0), (2.5, 2.2, 2.5), 0.03)
    s.box("Lead", LEAD, (0.0, 0.2, 0.0), (2.56, 0.2, 2.56), 0.03)
    s.box("Cap", CONCRETE, (0.0, 4.52, 0.0), (2.76, 0.14, 2.76), 0.04)
    s.box("Cap", CONCRETE, (0.0, 4.7, 0.0), (2.55, 0.05, 2.55), 0.02)
    # a vent stack with a cowl on the roof
    s.cyl("Steel", STEEL, (1.5, 4.7, 1.4), (1.5, 5.5, 1.4), 0.16)
    cowl = [(0.0, 0.0), (0.18, 0.0), (0.34, 0.12), (0.36, 0.2), (0.22, 0.34), (0.06, 0.42), (0.0, 0.44)]
    s.lathe("Steel", STEEL, cowl, at=(1.5, 5.5, 1.4), segments=12)
    # the door in its frame on the -Z face (opening 1.6 by 3.2 from y 0.4)
    edge = [(0.0, -0.02), (0.0, -0.09), (0.04, -0.12), (0.14, -0.12), (0.16, -0.06), (0.16, 0.0)]
    s.mesh("Steel", STEEL, _turned(frame_mesh(0.8, 1.6, edge), np.eye(3), (0.0, 2.0, -2.5)))
    s.box("Door", DOOR_GREY, (0.0, 2.0, -2.53), (0.79, 1.59, 0.03), 0.02)
    s.box("Glass", DARK_GLASS, (0.0, 2.8, -2.565), (0.22, 0.34, 0.008), 0.0, material="Glass")
    for k in range(-1, 2):
        s.box("Steel", STEEL, (0.0, 2.8 + 0.17 * k, -2.57), (0.22, 0.008, 0.006), 0.0)
        s.box("Steel", STEEL, (0.11 * k, 2.8, -2.57), (0.008, 0.34, 0.006), 0.0)
    s.mesh("Steel", CHROME, _pill((-0.6, 1.85, -2.66), (0.6, 1.85, -2.66), 0.035))
    for x in (-0.55, 0.55):
        s.mesh("Steel", STEEL, _rod((x, 1.85, -2.56), (x, 1.85, -2.66), 0.022, 6))
    s.box("Steel", STEEL, (0.0, 0.66, -2.565), (0.74, 0.22, 0.008), 0.0)
    for y in (0.9, 2.0, 3.1):
        s.box("Steel", STEEL, (-0.84, y, -2.56), (0.05, 0.14, 0.04), 0.01)
    # canopy on two brackets, a caged bulkhead lamp beside the door
    s.box("Cap", CONCRETE, (0.0, 3.98, -2.86), (1.2, 0.06, 0.38), 0.02)
    for x in (-1.0, 1.0):
        s.mesh("Steel", STEEL, _rod((x, 3.4, -2.5), (x, 3.93, -3.1), 0.03, 6))
    s.lathe("Steel", STEEL, [(0.0, 0.0), (0.2, 0.0), (0.2, 0.05), (0.0, 0.06)], at=(1.35, 3.0, -2.5), R=FRONT, segments=12)
    s.lathe("Lamp", LAMP, [(0.0, 0.0), (0.16, 0.0), (0.15, 0.08), (0.1, 0.15), (0.0, 0.18)], at=(1.35, 3.0, -2.56), R=FRONT, segments=12, material="Neon")
    for a in (0.0, 60.0, 120.0):
        s.box("Steel", STEEL, (1.35, 3.0, -2.66), (0.18, 0.012, 0.012), 0.0, R=rot_z(a))
    return s


MODELS = {
    "KeySign": key_sign,
    "IceFreezer": ice_freezer,
    "StairHut": stair_hut,
}
