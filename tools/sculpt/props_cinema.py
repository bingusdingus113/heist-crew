"""The Roquefort, the art deco picture house that closes the west end of the street
(Backdrop.luau): its stepped red tower with neon tubes, a name board and a star on top, the
marquee with rows of bulbs round its letter board and lights in its soffit, the bank of lobby
doors in a stepped surround, and the tall deco windows up the front.

Everything hangs on the front wall at z = 0 and faces -Z (the street)."""

from __future__ import annotations

import math

from csg import extrude_mesh, frame_mesh
from model import Sculpt
from palette import BRASS
from props_diner import FLAT, _moved
from sdf import rot_x, rot_y

CINEMA_RED = (170, 36, 48)  # part Frame on the doors and windows, recoloured per copy
NEON_CHEESE = (255, 206, 60)
NAME_BOARD = (40, 30, 40)
MARQUEE = (40, 40, 54)
CHROME = (206, 210, 218)
LETTER_BOARD = (246, 242, 232)
BULB = (255, 214, 140)
LOBBY = (255, 228, 176)


def _star(r: float, inner: float, cx: float = 0.0, cy: float = 0.0):
    pts = []
    for k in range(10):
        a = math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else inner
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return pts


def cinema_tower() -> Sculpt:
    """The tall red middle bay (its foot's middle on the wall at the origin, 14 wide): two
    shoulders with brass ribs and a neon tube each, a fin up the middle with a brass edge, a
    dark name board with a brass frame (anchor Name), three stepped setbacks with brass caps and
    a neon star on a short pole."""
    s = Sculpt()
    s.box("Red", CINEMA_RED, (0.0, 9.8, 0.5), (7.0, 9.8, 1.5), 0.0)
    s.box("Red", CINEMA_RED, (0.0, 10.8, -1.6), (2.0, 10.8, 0.6), 0.0)
    s.box("Brass", BRASS, (0.0, 10.8, -2.25), (0.25, 10.4, 0.05), 0.0, material="Metal")
    s.box("Brass", BRASS, (0.0, 21.72, -1.6), (2.2, 0.12, 0.75), 0.0, material="Metal")
    for x in (-4.6, 4.6):
        s.box("Brass", BRASS, (x, 9.8, -1.06), (0.16, 9.4, 0.08), 0.0, material="Metal")
    for x in (-6.3, 6.3):
        s.cyl("Neon", NEON_CHEESE, (x, 0.6, -1.2), (x, 19.0, -1.2), 0.16, r=0.0, tol=0.02, material="Neon")
    # setbacks, each capped in brass
    y = 19.6
    for hx, z0, rise in ((6.0, -0.4, 2.0), (4.5, 0.0, 1.75), (2.8, 0.2, 1.45)):
        s.box("Red", CINEMA_RED, (0.0, y + rise / 2, (z0 + 2.0) / 2), (hx, rise / 2, (2.0 - z0) / 2), 0.0)
        y += rise
        s.box("Brass", BRASS, (0.0, y + 0.12, (z0 + 2.0) / 2), (hx + 0.3, 0.12, (2.0 - z0) / 2 + 0.3), 0.0, material="Metal")
        y += 0.24
    # the star on its pole
    s.cyl("Brass", BRASS, (0.0, y, 1.0), (0.0, y + 1.0, 1.0), 0.12, r=0.0, tol=0.02, material="Metal")
    s.mesh("Neon", NEON_CHEESE, extrude_mesh(_star(1.35, 0.58), -0.22, 0.22, t=(0.0, y + 2.1, 1.0)), material="Neon")
    # the name board across the fin
    s.box("Board", NAME_BOARD, (0.0, 14.0, -2.45), (6.0, 2.1, 0.15), 0.0)
    rim = [(-0.02, -0.02), (-0.02, -0.12), (0.1, -0.16), (0.22, -0.12), (0.22, -0.02)]
    s.mesh("Brass", BRASS, _moved(frame_mesh(6.0, 2.1, rim), (0.0, 14.0, -2.58)), material="Metal")
    s.anchor("Name", (0.0, 14.0, -2.62), size=(11.2, 3.6))
    return s


def cinema_marquee() -> Sculpt:
    """The marquee over the lobby doors (its underside's back edge on the wall at the origin):
    a dark canopy 30 wide, 7 deep and 3.4 tall with chamfered front corners, chrome edges, a
    white letter board on its front (anchor Board) between two rows of bulbs, and round lights
    in its soffit."""
    s = Sculpt()
    plan = [(-15.0, 0.2), (15.0, 0.2), (15.0, -5.6), (13.6, -7.0), (-13.6, -7.0), (-15.0, -5.6)]
    s.mesh("Body", MARQUEE, extrude_mesh(plan, -3.4, 0.0, R=FLAT))
    s.box("Board", LETTER_BOARD, (0.0, 1.7, -7.03), (13.2, 1.05, 0.04), 0.0)
    s.anchor("Board", (0.0, 1.7, -7.08), size=(25.6, 1.8))
    # chrome along the top and bottom edges, round the chamfers and back along the sides
    for y in (0.05, 3.35):
        s.box("Chrome", CHROME, (0.0, y, -7.02), (13.6, 0.1, 0.06), 0.0, material="Metal")
        for sx in (-1, 1):
            s.box("Chrome", CHROME, (sx * 14.3, y, -6.3), (0.99, 0.1, 0.06), 0.0, R=rot_y(-sx * 45), material="Metal")
            s.box("Chrome", CHROME, (sx * 15.02, y, -2.7), (0.06, 0.1, 2.9), 0.0, material="Metal")
    # two rows of bulbs on the front and round the chamfers
    bulb = [(0.0, -0.13), (0.09, -0.1), (0.13, 0.0), (0.09, 0.1), (0.0, 0.13)]
    for y in (0.38, 3.02):
        n = 40
        for k in range(n + 1):
            x = -13.0 + 26.0 * k / n
            s.lathe("Bulbs", BULB, bulb, at=(x, y, -7.04), segments=6, material="Neon")
        for sx in (-1, 1):
            for f in (0.3, 0.7):
                x = sx * (13.6 + 1.4 * f)
                z = -7.0 + 1.4 * f
                s.lathe("Bulbs", BULB, bulb, at=(x - sx * 0.03, y, z - 0.03), segments=6, material="Neon")
    # round lights in the soffit
    disc = [(0.0, 0.0), (0.36, 0.0), (0.36, 0.03), (0.0, 0.05)]
    for x in range(-12, 13, 4):
        for z in (-1.6, -3.6, -5.6):
            s.lathe("Glow", LOBBY, disc, at=(float(x), -0.02, z), R=rot_x(180), segments=10, material="Neon")
    return s


def cinema_doors() -> Sculpt:
    """The lobby doors (their middle on the wall at the ground): four glazed doors with brass
    frames, push bars and kick plates under a glazed transom, the lit lobby behind the glass,
    all in a stepped red surround (part Frame)."""
    s = Sculpt()
    for x in (-6.0, -2.0, 2.0, 6.0):
        edge = [(-0.02, -0.03), (-0.02, -0.14), (0.18, -0.14), (0.18, -0.03)]
        s.mesh("Brass", BRASS, _moved(frame_mesh(1.62, 2.98, edge), (x, 3.18, 0.0)), material="Metal")
        s.box("Glow", LOBBY, (x, 3.18, -0.05), (1.62, 2.98, 0.03), 0.0, material="Neon")
        s.cyl("Brass", BRASS, (x - 1.2, 3.3, -0.3), (x + 1.2, 3.3, -0.3), 0.06, r=0.0, tol=0.01, material="Metal")
        for dx in (-1.1, 1.1):
            s.box("Brass", BRASS, (x + dx, 3.3, -0.2), (0.04, 0.04, 0.08), 0.0, material="Metal")
        s.box("Brass", BRASS, (x, 0.45, -0.15), (1.5, 0.28, 0.015), 0.0, material="Metal")
    s.box("Brass", BRASS, (0.0, 6.48, -0.1), (8.0, 0.12, 0.08), 0.0, material="Metal")
    s.box("Glow", LOBBY, (0.0, 7.0, -0.05), (8.0, 0.42, 0.03), 0.0, material="Neon")
    for x in (-6.0, -2.0, 2.0, 6.0):
        s.box("Brass", BRASS, (x - 2.0, 7.0, -0.1), (0.06, 0.42, 0.06), 0.0, material="Metal")
    s.box("Brass", BRASS, (6.0 + 2.0, 7.0, -0.1), (0.06, 0.42, 0.06), 0.0, material="Metal")
    s.box("Brass", BRASS, (0.0, 7.5, -0.1), (8.0, 0.1, 0.08), 0.0, material="Metal")
    deco = [(0.0, -0.02), (0.0, -0.28), (0.3, -0.28), (0.3, -0.18), (0.6, -0.18), (0.6, -0.08), (0.9, -0.08), (0.9, 0.0)]
    s.mesh("Frame", CINEMA_RED, _moved(frame_mesh(8.0, 3.8, deco), (0.0, 3.8, 0.0)))
    return s


def deco_window() -> Sculpt:
    """A tall deco window for a 2.4 by 7 opening (its middle at the origin): a stepped flat
    frame, four glazing bars across and one down, a stepped head and a plain sill, all in part
    Frame. The glass is the game's own part."""
    s = Sculpt()
    edge = [(0.0, -0.03), (0.0, -0.14), (0.12, -0.14), (0.12, -0.2), (0.26, -0.2), (0.26, 0.0)]
    s.mesh("Frame", CINEMA_RED, frame_mesh(1.2, 3.5, edge))
    for y in (-2.1, -0.7, 0.7, 2.1):
        s.box("Frame", CINEMA_RED, (0.0, y, -0.08), (1.2, 0.04, 0.03), 0.0)
    s.box("Frame", CINEMA_RED, (0.0, 0.0, -0.08), (0.04, 3.5, 0.03), 0.0)
    for hx, y0, y1, d in ((1.5, 3.76, 4.06, 0.26), (0.95, 4.06, 4.36, 0.22), (0.45, 4.36, 4.72, 0.18)):
        s.box("Frame", CINEMA_RED, (0.0, (y0 + y1) / 2, -d / 2), (hx, (y1 - y0) / 2, d / 2), 0.0)
    s.box("Frame", CINEMA_RED, (0.0, -3.74, -0.16), (1.55, 0.12, 0.16), 0.0)
    return s


MODELS = {
    "CinemaTower": cinema_tower,
    "CinemaMarquee": cinema_marquee,
    "CinemaDoors": cinema_doors,
    "DecoWindow": deco_window,
}
