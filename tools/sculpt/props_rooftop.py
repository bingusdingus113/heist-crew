"""Clutter for the museum's flat roofs, which the heist crosses from the Stinky Room's skylight to
the vault's (Exterior.luau): a satellite dish on a ballasted frame, the vault's alarm radio mast
with its guy wires, plumbing vent stacks, roof drains, and lightning rods with the copper cable
that joins them along the vault's coping.

Everything stands on the roof with its origin at its foot."""

from __future__ import annotations

import math

import numpy as np

from mesher import box_mesh, lathe_mesh
from model import Sculpt
from palette import CHROME, WHITE
from props_staff import _pill, _rod
from props_townhall import _turned
from sdf import rot_x, rot_z

STEEL = (150, 156, 166)
GALV = (176, 182, 188)
RUBBER = (40, 40, 44)
PAVER = (164, 162, 156)
DISH = (236, 238, 240)
CABLE = (30, 30, 34)
BOX_GREY = (196, 200, 204)
LEAD = (96, 100, 108)
PIPE = (226, 226, 222)
IRON = (52, 54, 60)
SUMP = (44, 46, 52)
COPPER = (196, 116, 72)
BEACON = (255, 40, 40)


def _turnbuckle(s: Sculpt, a, b):
    """A little turnbuckle body on a guy wire, from a to b."""
    s.mesh("Steel", STEEL, _rod(a, b, 0.05, 6))


def satellite_dish() -> Sculpt:
    """A satellite dish on a non-penetrating roof mount: a galvanised frame on rubber pads held
    down by four concrete pavers, a braced mast, and a white dish tipped up 35 degrees toward -Z
    with a rolled rim, a feed arm and LNB at its focus, and its coax looping down to the roof."""
    s = Sculpt()
    cz, h = 0.3, 1.6  # the frame's middle (z) and half size
    for sx in (-1, 1):
        s.box("Frame", GALV, (sx * (h - 0.09), 0.17, cz), (0.09, 0.12, h), 0.01)
        s.box("Frame", GALV, (0.0, 0.17, cz + sx * (h - 0.09)), (h, 0.12, 0.09), 0.01)
        s.box("Rubber", RUBBER, (sx * (h - 0.09), 0.025, cz), (0.14, 0.025, h - 0.2), 0.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            s.box("Paver", PAVER, (sx * (h - 0.5), 0.42, cz + sz * (h - 0.5)), (0.45, 0.13, 0.45), 0.03)
    mast = np.array([0.0, 0.0, 0.5])
    s.mesh("Frame", GALV, _rod(mast + (0, 0.29, 0), mast + (0, 2.72, 0), 0.1, 12))
    s.box("Frame", GALV, (0.0, 0.31, 0.5), (0.32, 0.03, 0.32), 0.01)
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        foot = np.array([sx * (h - 0.12), 0.29, cz + sz * (h - 0.12)])
        s.mesh("Frame", GALV, _rod(foot, mast + (0, 1.55, 0), 0.035, 6))
    # the dish, built round its own axis (+Y) and tipped up toward -Z
    R = rot_x(-55)
    V = np.array([0.0, 2.92, 0.12])  # its vertex
    f = 1.5 * 1.5 / (4 * 0.32)  # focal length
    rs = np.linspace(0.0, 1.5, 7)
    back = [(r, r * r / (4 * f) - 0.045) for r in rs]
    front = [(r, r * r / (4 * f)) for r in rs[::-1]]
    shell = back + [(1.53, 0.3), (1.53, 0.335)] + front
    s.mesh("Dish", DISH, _turned(lathe_mesh(shell, 40, None, np.zeros(3), 40.0), R, V))
    s.mesh("Dish", DISH, _turned(lathe_mesh([(0.0, -0.2), (0.34, -0.2), (0.34, -0.05), (0.0, -0.05)], 16, None, np.zeros(3), 40.0), R, V))
    rim = [(1.5 + 0.035 * math.cos(t), 0.31 + 0.035 * math.sin(t)) for t in np.linspace(-math.pi / 2, 1.5 * math.pi, 7)]
    s.mesh("Dish", DISH, _turned(lathe_mesh(rim, 40, None, np.zeros(3), 80.0), R, V))
    # the feed arm from the bottom of the rim to the LNB at the focus
    arm_foot = np.array([0.0, 0.3, -1.46])
    lnb = np.array([0.0, f, 0.0])
    s.mesh("Frame", GALV, _turned(_rod(arm_foot, lnb + (0, 0.1, -0.1), 0.045, 6), R, V))
    s.mesh("Lnb", (70, 72, 80), _turned(box_mesh(lnb + (0, 0.18, -0.05), np.array([0.09, 0.16, 0.12]), 0.03), R, V))
    s.mesh("Lnb", (70, 72, 80), _turned(lathe_mesh([(0.0, -0.12), (0.12, -0.12), (0.08, 0.04), (0.0, 0.04)], 12, None, lnb, 40.0), R, V))
    # the elevation bracket from the dish's back to the mast's clamp
    back_pt = R @ np.array([0.0, -0.2, 0.0]) + V
    s.box("Frame", GALV, (0.0, 2.72, 0.5), (0.16, 0.12, 0.16), 0.02)
    s.mesh("Frame", GALV, _rod(back_pt, mast + (0, 2.72, 0), 0.07, 8))
    for x in (-0.18, 0.18):
        s.mesh("Frame", GALV, _rod(back_pt + (x, 0, 0), mast + (x, 2.5, 0), 0.03, 6))
    # coax from the LNB, down the arm and the mast, and away across the roof
    pts = [R @ (lnb + (0, 0.02, -0.12)) + V, R @ (arm_foot * 0.5 + lnb * 0.5 + (0, 0, -0.06)) + V, R @ (arm_foot + (0, -0.05, 0)) + V]
    pts += [mast + (0.12, 2.2, -0.1), mast + (0.12, 1.2, -0.1), mast + (0.14, 0.4, -0.1), np.array([0.5, 0.06, 0.1]), np.array([1.2, 0.04, -1.0]), np.array([1.3, 0.04, -2.4])]
    s.rope("Cable", CABLE, [tuple(p) for p in pts], 0.03, sides=6, samples=4)
    return s


def alarm_mast() -> Sculpt:
    """The alarm company's radio mast on the vault roof: a steel base plate, a two-piece mast
    with a coupling flange and three guy wires to anchor plates, a white collinear antenna, a red
    aircraft beacon on top, and a grey transmitter box on legs beside it (anchor Label) with its
    cable running to the mast."""
    s = Sculpt()
    s.box("Steel", STEEL, (0.0, 0.05, 0.0), (0.6, 0.05, 0.6), 0.01)
    s.box("Rubber", RUBBER, (0.0, 0.01, 0.0), (0.66, 0.01, 0.66), 0.0)
    for x, z in ((-0.45, -0.45), (0.45, -0.45), (-0.45, 0.45), (0.45, 0.45)):
        s.lathe("Steel", STEEL, [(0.0, 0.0), (0.06, 0.0), (0.06, 0.05), (0.0, 0.06)], at=(x, 0.1, z), segments=6)
    s.mesh("Steel", STEEL, _rod((0.0, 0.1, 0.0), (0.0, 3.8, 0.0), 0.1, 12))
    s.mesh("Steel", STEEL, _rod((0.0, 3.8, 0.0), (0.0, 7.4, 0.0), 0.085, 12))
    s.lathe("Steel", STEEL, [(0.0, 0.0), (0.2, 0.0), (0.2, 0.08), (0.0, 0.08)], at=(0.0, 3.76, 0.0), segments=12)
    for k in range(6):
        a = k * math.pi / 3
        s.lathe("Steel", STEEL, [(0.0, 0.0), (0.03, 0.0), (0.03, 0.12), (0.0, 0.12)], at=(0.15 * math.cos(a), 3.74, 0.15 * math.sin(a)), segments=6)
    # the antenna: a clamp, a white fibreglass tube with a cap, and the beacon
    s.box("Steel", STEEL, (0.0, 7.3, 0.0), (0.16, 0.14, 0.16), 0.02)
    s.lathe("Antenna", WHITE, [(0.0, 0.0), (0.07, 0.0), (0.06, 2.6), (0.04, 2.7), (0.0, 2.72)], at=(0.0, 7.4, 0.0), segments=10)
    s.lathe("Steel", STEEL, [(0.0, 0.0), (0.12, 0.0), (0.12, 0.08), (0.0, 0.08)], at=(0.0, 10.1, 0.0), segments=12)
    s.lathe("Beacon", BEACON, [(0.0, 0.0), (0.12, 0.0), (0.12, 0.1), (0.1, 0.2), (0.05, 0.26), (0.0, 0.27)], at=(0.0, 10.18, 0.0), segments=12, material="Neon")
    # three guy wires from a ring at 5.6 to anchor plates on the roof, each with a turnbuckle
    s.lathe("Steel", STEEL, [(0.0, 0.0), (0.16, 0.0), (0.16, 0.06), (0.0, 0.06)], at=(0.0, 5.56, 0.0), segments=12)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        d = np.array([math.cos(a), 0.0, -math.sin(a)])
        top = np.array([0.0, 5.58, 0.0]) + d * 0.15
        foot = d * 3.1 + np.array([0.0, 0.12, 0.0])
        s.rope("Wire", CABLE, [tuple(top), tuple(foot)], 0.018, sides=4, samples=1)
        tb = foot + (top - foot) * 0.12
        _turnbuckle(s, tuple(foot + (top - foot) * 0.04), tuple(tb))
        s.box("Steel", STEEL, tuple(d * 3.1 + (0, 0.04, 0)), (0.22, 0.04, 0.22), 0.01)
    # the transmitter box on two legs, its door toward -Z
    bx = np.array([1.2, 0.0, 0.2])
    for x in (-0.55, 0.55):
        s.box("Steel", STEEL, tuple(bx + (x, 0.3, 0.0)), (0.05, 0.3, 0.3), 0.01)
    s.box("Box", BOX_GREY, tuple(bx + (0.0, 1.1, 0.0)), (0.7, 0.5, 0.3), 0.04)
    s.box("Box", BOX_GREY, tuple(bx + (0.0, 1.64, 0.0)), (0.76, 0.04, 0.36), 0.02)
    s.box("Steel", (140, 146, 154), tuple(bx + (0.0, 1.1, -0.305)), (0.64, 0.44, 0.008), 0.0)
    s.box("Box", BOX_GREY, tuple(bx + (0.0, 1.1, -0.31)), (0.6, 0.4, 0.01), 0.02)
    s.mesh("Steel", CHROME, _pill(tuple(bx + (0.48, 0.95, -0.34)), tuple(bx + (0.48, 1.2, -0.34)), 0.025, 6))
    for y in (0.85, 0.95, 1.05):
        s.box("Steel", (140, 146, 154), tuple(bx + (-0.3, y, -0.325)), (0.2, 0.012, 0.01), 0.0)
    s.anchor("Label", tuple(bx + (0.08, 1.33, -0.325)), size=(0.8, 0.22))
    s.rope("Cable", CABLE, [tuple(bx + (-0.5, 0.75, 0.0)), tuple(bx + (-0.8, 0.35, 0.0)), (0.3, 0.14, 0.15), (0.1, 0.4, 0.06), (0.1, 1.4, 0.06)], 0.035, sides=6, samples=4)
    return s


def vent_stack() -> Sculpt:
    """A plumbing vent through a flat roof: a lead slate with a raised boot, a white pipe 1.6
    tall and a rain cap on three little legs."""
    s = Sculpt()
    s.box("Lead", LEAD, (0.0, 0.02, 0.0), (0.5, 0.02, 0.5), 0.03)
    s.lathe("Lead", LEAD, [(0.0, 0.0), (0.3, 0.0), (0.18, 0.3), (0.16, 0.34), (0.0, 0.34)], at=(0.0, 0.03, 0.0), segments=12)
    s.lathe("Pipe", PIPE, [(0.0, 0.0), (0.14, 0.0), (0.14, 1.6), (0.0, 1.6)], segments=14)
    s.lathe("Pipe", PIPE, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.12), (0.0, 0.12)], at=(0.0, 1.0, 0.0), segments=14)
    for k in range(3):
        a = k * 2 * math.pi / 3
        s.mesh("Pipe", PIPE, _rod((0.12 * math.cos(a), 1.55, 0.12 * math.sin(a)), (0.2 * math.cos(a), 1.82, 0.2 * math.sin(a)), 0.02, 4))
    s.lathe("Pipe", PIPE, [(0.0, 0.0), (0.34, 0.0), (0.34, 0.03), (0.0, 0.2)], at=(0.0, 1.8, 0.0), segments=14)
    return s


def roof_drain() -> Sculpt:
    """A roof drain in its shallow sump: a dark dished patch, a cast-iron clamping ring and a
    domed strainer of ribs under a little cap."""
    s = Sculpt()
    s.lathe("Sump", SUMP, [(0.0, 0.0), (0.75, 0.0), (0.75, 0.01), (0.0, 0.012)], segments=20)
    s.lathe("Iron", IRON, [(0.0, 0.0), (0.46, 0.0), (0.46, 0.04), (0.4, 0.07), (0.32, 0.07), (0.3, 0.05), (0.0, 0.05)], segments=20)
    for k in range(10):
        a = k * 2 * math.pi / 10
        c, sn = math.cos(a), math.sin(a)
        pts = [(0.28 * c, 0.06, 0.28 * sn), (0.26 * c, 0.2, 0.26 * sn), (0.16 * c, 0.32, 0.16 * sn), (0.06 * c, 0.36, 0.06 * sn)]
        s.rope("Iron", IRON, pts, 0.022, sides=4, samples=2, caps=False)
    s.lathe("Iron", IRON, [(0.0, 0.0), (0.1, 0.0), (0.1, 0.03), (0.0, 0.05)], at=(0.0, 0.35, 0.0), segments=10)
    s.lathe("Iron", IRON, [(0.0, 0.0), (0.29, 0.0), (0.29, 0.03), (0.0, 0.03)], at=(0.0, 0.17, 0.0), segments=14)
    return s


def air_terminal() -> Sculpt:
    """A lightning rod on a parapet or coping: a bronze clamp base screwed down, a copper rod
    1.3 tall with a pointed tip, and the cable's saddle at its foot."""
    s = Sculpt()
    s.lathe("Base", (150, 110, 70), [(0.0, 0.0), (0.12, 0.0), (0.12, 0.04), (0.06, 0.1), (0.05, 0.16), (0.0, 0.16)], segments=8)
    s.lathe("Copper", COPPER, [(0.0, 0.0), (0.035, 0.0), (0.035, 1.18), (0.0, 1.32)], at=(0.0, 0.14, 0.0), segments=8, reflectance=0.1)
    s.box("Base", (150, 110, 70), (0.0, 0.05, 0.0), (0.16, 0.04, 0.05), 0.01)
    return s


def roof_cable() -> Sculpt:
    """A run of the lightning protection's copper cable, 1 long along X on little saddles, to be
    stretched along X between rods."""
    s = Sculpt()
    s.mesh("Copper", COPPER, _turned(_rod((0.0, 0.0, 0.0), (0.0, 1.0, 0.0), 0.022, 6), rot_z(-90), (0.0, 0.05, 0.0)), reflectance=0.1)
    return s


MODELS = {
    "SatelliteDish": satellite_dish,
    "AlarmMast": alarm_mast,
    "VentStack": vent_stack,
    "RoofDrain": roof_drain,
    "AirTerminal": air_terminal,
    "RoofCable": roof_cable,
}
