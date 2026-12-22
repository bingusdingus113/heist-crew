"""The town hall that closes the east end of the street (Backdrop.luau): the entablature and
pediment over its portico (the museum's portico top at a smaller size), a doorcase with a
fanlight, and the clock tower on its roof: a stone shaft with corner pilasters and a clock on
each face, an arched belfry, a copper dome with ribs, a little lantern, a spire and a cheese
weather vane.

Everything that hangs on a wall faces -Z (the street)."""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, extrude_mesh, frame_mesh
from mesher import Mesh, box_mesh, lathe_mesh
from model import Sculpt
from palette import BLACK, BRASS
from props_buildings import TRIM
from props_facade import _profile_run
from props_portico import portico_top
from sdf import rot_x, rot_y, rot_z

STONE = (226, 214, 190)
STONE_LIGHT = (240, 232, 214)
SHADOW = (34, 34, 44)
COPPER = (96, 168, 146)
COPPER_DARK = (70, 132, 114)
DIAL = (255, 246, 222)
CHEESE = (250, 196, 60)
LOBBY = (255, 228, 176)
FRONT = rot_x(-90)  # a lathe's axis turned to point out of the wall (-Z)


def _turned(mesh: Mesh, R, t=(0.0, 0.0, 0.0)) -> Mesh:
    R = np.asarray(R, dtype=np.float64)
    v = mesh.verts @ R.T + np.asarray(t, dtype=np.float64)
    n = mesh.normals @ R.T
    return Mesh(v.astype(mesh.verts.dtype), mesh.faces, n.astype(mesh.normals.dtype))


def _arch(hx: float, y0: float, y1: float, n: int = 10):
    """An arch-topped opening's outline in (x, y): straight sides from y0 up to y1, then a
    half circle."""
    pts = [(-hx, y0), (hx, y0)]
    for k in range(n + 1):
        a = math.pi * k / n
        pts.append((hx * math.cos(a), y1 + hx * math.sin(a)))
    return pts


def _dial(y: float, face_z: float, hour: float, minute: float) -> dict[str, list[Mesh]]:
    """One clock on the tower's -Z face at height y: a brass bezel, a glowing dial, twelve
    marks, two hands and a boss. Returns its meshes by part."""
    out: dict[str, list[Mesh]] = {"Brass": [], "Dial": [], "Ink": []}
    c = np.array([0.0, y, face_z])
    bezel = [(4.2, 0.0), (4.72, 0.0), (4.85, 0.14), (4.72, 0.3), (4.2, 0.3), (4.2, 0.0)]
    out["Brass"].append(lathe_mesh(bezel, 32, FRONT, c))
    out["Dial"].append(lathe_mesh([(0.0, 0.0), (4.25, 0.0), (4.25, 0.1), (0.0, 0.12)], 32, FRONT, c))
    for k in range(12):
        a = math.radians(90 - 30 * k)
        long = k % 3 == 0
        half = (0.15 if long else 0.09, 0.45 if long else 0.28, 0.03)
        r = 3.55 if long else 3.72
        p = c + np.array([r * math.cos(a), r * math.sin(a), -0.14])
        out["Ink"].append(box_mesh(tuple(p), half, 0.0, R=rot_z(-30 * k)))
    # seen from in front, +X is on the viewer's left: a hand `angle` degrees clockwise from
    # twelve points along (-sin, cos)
    for angle, length, width, z in ((hour, 2.3, 0.2, -0.17), (minute, 3.4, 0.13, -0.2)):
        a = math.radians(angle)
        p = c + np.array([-0.43 * length * math.sin(a), 0.43 * length * math.cos(a), z])
        out["Ink"].append(box_mesh(tuple(p), (width, length * 0.5, 0.025), 0.0, R=rot_z(angle)))
    out["Ink"].append(lathe_mesh([(0.0, 0.0), (0.32, 0.0), (0.3, 0.1), (0.0, 0.14)], 12, FRONT, c + np.array([0.0, 0.0, -0.18])))
    return out


def clock_tower() -> Sculpt:
    """The clock tower on the town hall's roof (its foot's middle at the origin): a stone shaft
    12 square and 26 tall with corner pilasters, a string course and a cornice, a clock on each
    face, an arched belfry with dark openings, an octagonal drum, a ribbed copper dome, a
    lantern of six little columns, a brass spire and a weather vane with a cheese on it."""
    s = Sculpt()
    s.box("Stone", STONE, (0.0, 13.0, 0.0), (6.0, 13.0, 6.0), 0.0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            s.box("Trim", STONE_LIGHT, (sx * 5.6, 13.0, sz * 5.6), (0.55, 13.0, 0.55), 0.0)
    for y, half in ((12.0, 6.2), (26.25, 6.5), (26.75, 6.7)):
        s.box("Trim", STONE_LIGHT, (0.0, y, 0.0), (half, 0.25, half), 0.0)
    # a clock on each face, all showing 12:36, the time the night lighting is set to
    for k in range(4):
        R = rot_y(90 * k)
        for part, meshes in _dial(18.0, -6.0, 18.0, 216.0).items():
            colour = {"Brass": BRASS, "Dial": DIAL, "Ink": BLACK}[part]
            material = {"Brass": "Metal", "Dial": "Neon", "Ink": "SmoothPlastic"}[part]
            for m in meshes:
                s.mesh(part, colour, _turned(m, R), material=material)
    # the belfry: arched openings through a stone block, dark inside
    block = Solid.of(box_mesh((0.0, 31.0, 0.0), (5.0, 4.0, 5.0), 0.0))
    arch = _arch(1.5, 27.8, 32.4)
    through_z = Solid.of(extrude_mesh(arch, -6.0, 6.0))
    through_x = Solid.of(_turned(extrude_mesh(arch, -6.0, 6.0), rot_y(90)))
    s.mesh("Stone", STONE, (block - through_z - through_x).mesh())
    s.box("Shadow", SHADOW, (0.0, 31.0, 0.0), (3.6, 3.95, 3.6), 0.0)
    for k in range(4):
        R = rot_y(90 * k)
        for i in range(4):
            y = 28.6 + 0.95 * i
            s.mesh("Trim", STONE_LIGHT, _turned(box_mesh((0.0, y, -4.2), (1.5, 0.06, 0.32), 0.0, R=rot_x(35)), R))
        outer = [(1.8 * math.cos(t), 32.4 + 1.8 * math.sin(t)) for t in np.linspace(0.0, math.pi, 9)]
        inner = [(1.5 * math.cos(t), 32.4 + 1.5 * math.sin(t)) for t in np.linspace(math.pi, 0.0, 9)]
        s.mesh("Trim", STONE_LIGHT, _turned(extrude_mesh(outer + inner, -5.12, -4.98), R))
    s.box("Trim", STONE_LIGHT, (0.0, 35.2, 0.0), (5.5, 0.2, 5.5), 0.0)
    s.box("Trim", STONE_LIGHT, (0.0, 35.6, 0.0), (5.25, 0.2, 5.25), 0.0)
    # the drum and the copper dome with ribs
    s.lathe("Stone", STONE, [(0.0, 35.8), (4.2, 35.8), (4.2, 37.6), (0.0, 37.6)], segments=8, crease=10.0)
    s.lathe("Trim", STONE_LIGHT, [(0.0, 37.6), (4.5, 37.6), (4.5, 37.9), (0.0, 37.9)], segments=8, crease=10.0)
    prof = [(4.3 * math.cos(t), 37.9 + 4.2 * math.sin(t)) for t in np.linspace(0.0, math.pi / 2, 9)]
    prof[-1] = (0.0, prof[-1][1])
    s.lathe("Copper", COPPER, [(0.0, 37.9)] + prof, segments=24)
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        pts = [(math.cos(a) * (r + 0.04), y, math.sin(a) * (r + 0.04)) for r, y in prof[:-2]]
        s.rope("Ribs", COPPER_DARK, pts, 0.1, sides=4, samples=1)
    # the lantern: six little columns under a cap and a small dome
    s.lathe("Copper", COPPER, [(0.0, 41.9), (1.1, 41.9), (1.1, 42.2), (0.0, 42.2)], segments=12)
    for k in range(6):
        a = math.radians(60 * k)
        s.cyl("Trim", STONE_LIGHT, (0.85 * math.cos(a), 42.2, 0.85 * math.sin(a)), (0.85 * math.cos(a), 44.0, 0.85 * math.sin(a)), 0.12, r=0.0, tol=0.02)
    s.lathe("Shadow", SHADOW, [(0.0, 42.2), (0.6, 42.2), (0.6, 44.0), (0.0, 44.0)], segments=8)
    s.lathe("Copper", COPPER, [(0.0, 44.0), (1.15, 44.0), (1.15, 44.25), (0.9, 44.5), (0.5, 45.0), (0.0, 45.2)], segments=12)
    # the spire, a ball and the weather vane
    s.lathe("Brass", BRASS, [(0.0, 45.1), (0.22, 45.1), (0.05, 49.0), (0.0, 49.0)], segments=8, material="Metal")
    s.lathe("Brass", BRASS, [(0.0, 48.6), (0.3, 48.75), (0.42, 49.0), (0.3, 49.25), (0.0, 49.4)], segments=10, material="Metal")
    s.box("Brass", BRASS, (0.0, 50.0, 0.0), (1.7, 0.05, 0.05), 0.0, material="Metal")
    s.mesh("Brass", BRASS, extrude_mesh([(1.7, 49.75), (2.3, 50.0), (1.7, 50.25)], -0.04, 0.04), material="Metal")
    s.mesh("Brass", BRASS, extrude_mesh([(-1.7, 49.7), (-1.3, 49.95), (-1.3, 50.05), (-1.7, 50.3), (-2.0, 50.3), (-1.6, 50.0), (-2.0, 49.7)], -0.04, 0.04), material="Metal")
    s.cyl("Brass", BRASS, (0.0, 49.3, 0.0), (0.0, 50.0, 0.0), 0.05, r=0.0, tol=0.02, material="Metal")
    holes = []
    for cx, cy, r in ((-0.55, 50.35, 0.12), (-0.1, 50.25, 0.09), (-0.65, 50.62, 0.08)):
        holes.append([(cx + r * math.cos(t), cy + r * math.sin(t)) for t in np.linspace(0.0, 2 * math.pi, 9)[:-1]])
    wedge = [(-0.9, 50.08), (0.5, 50.08), (-0.9, 51.0)]
    s.mesh("Cheese", CHEESE, extrude_mesh(wedge, -0.09, 0.09, holes=holes))
    return s


def civic_doorcase() -> Sculpt:
    """The surround of the town hall's front door (the opening's bottom middle on the wall at the
    origin; the opening is 6 wide and 12 tall, the doors filling its lower 9): a moulded
    architrave, a transom bar, a half-round fanlight with radiating glazing bars over a stone
    panel, a keystone and a cornice over the top."""
    s = Sculpt()
    edge = [(0.0, -0.04), (0.0, -0.2), (0.06, -0.26), (0.34, -0.26), (0.42, -0.18), (0.5, -0.1), (0.5, 0.0)]
    s.mesh("Frame", TRIM, _turned(frame_mesh(3.0, 6.0, edge), np.eye(3), (0.0, 6.0, 0.0)))
    s.box("Frame", TRIM, (0.0, 9.0, -0.14), (3.0, 0.16, 0.12), 0.0)
    s.box("Frame", TRIM, (0.0, 10.5, -0.02), (3.0, 1.5, 0.02), 0.0)
    fan = [(2.85 * math.cos(t), 9.15 + 2.85 * math.sin(t)) for t in np.linspace(0.0, math.pi, 17)]
    s.mesh("Glow", LOBBY, extrude_mesh(fan, -0.1, -0.04), material="Neon")
    for k in range(1, 6):
        a = 180.0 * k / 6
        r = 1.45
        c = (r * math.cos(math.radians(a)), 9.15 + r * math.sin(math.radians(a)), -0.12)
        s.box("Frame", TRIM, c, (1.4, 0.05, 0.03), 0.0, R=rot_z(a))
    s.lathe("Frame", TRIM, [(0.0, 0.0), (0.5, 0.0), (0.5, 0.06), (0.0, 0.08)], at=(0.0, 9.15, -0.12), R=FRONT, segments=12, arc=(0, 180))
    key = [(-0.32, 0.0), (0.32, 0.0), (0.42, 1.0), (-0.42, 1.0)]
    s.mesh("Frame", TRIM, extrude_mesh(key, -0.34, 0.0, t=(0.0, 11.6, 0.0)))
    cap = [(0.0, 0.0), (0.4, 0.0), (0.46, 0.06), (0.46, 0.22), (0.56, 0.3), (0.62, 0.42), (0.0, 0.46)]
    s.mesh("Frame", TRIM, _profile_run([(o, y + 12.55) for o, y in cap], -3.9, 3.9))
    return s


MODELS = {
    "TownHallPorticoTop": lambda: portico_top(hx=11.0, depth=5.0, pitch=24.0),
    "ClockTower": clock_tower,
    "CivicDoorcase": civic_doorcase,
}
