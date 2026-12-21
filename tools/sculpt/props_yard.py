"""The back alley, the service yard and the roofs, sculpted: dumpsters, the forklift, air
conditioning units, turbine vents, barn lamps, floodlights, the backup generator, gas meters,
the back door's keypad, the roof ladder and drainpipes.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise. Things fixed to a
wall have their back on the wall at z = 0 and stick out toward -Z.
"""

from __future__ import annotations

import math

import numpy as np
from shapely.geometry import Polygon
from shapely.geometry import box as rect
from shapely.ops import unary_union

from csg import Solid, cylinder_mesh, extrude_mesh, rounded_prism, rounded_rect
from mesher import Mesh, box_mesh
from model import Sculpt
from palette import BLACK, CHARCOAL, ORANGE, RED, STEEL, STRIPE, WARM_LIGHT, WHITE
from props_street import SIDE, side_mesh, tyre
from sdf import blend, bumps, displace, ellipsoid, rot_x, rot_y, rot_z, round_cone, sphere, tube

DUMPSTER = (46, 110, 70)
DUMPSTER_DARK = (34, 84, 54)
LID = (36, 40, 44)
BAG = (34, 36, 44)
BONE = (238, 232, 216)
LIFT = (250, 176, 40)
UNIT = (200, 204, 210)
UNIT_DARK = (150, 156, 166)
COPPER = (196, 116, 70)
ENAMEL = (40, 70, 56)
GEN = (238, 186, 46)
LED_GREEN = (80, 255, 120)


def _ccw(points):
    """The points, turned counterclockwise if they run clockwise (for lathe profiles)."""
    p = np.asarray(points, dtype=np.float64)
    area = 0.5 * float(np.sum(p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]))
    return [tuple(q) for q in (p if area > 0 else p[::-1])]


def _turned(mesh: Mesh, R, t) -> Mesh:
    R = np.asarray(R, dtype=np.float64)
    return Mesh((mesh.verts @ R.T + np.asarray(t)).astype(mesh.verts.dtype), mesh.faces, (mesh.normals @ R.T).astype(mesh.normals.dtype))


def _about(mesh: Mesh, R, pivot) -> Mesh:
    """The mesh turned by R about a pivot point."""
    p = np.asarray(pivot, dtype=np.float64)
    return _turned(mesh, R, p - np.asarray(R) @ p)


def _box(c, half, r=0.04, R=None) -> Solid:
    return Solid.of(box_mesh(np.asarray(c, dtype=np.float64), np.asarray(half, dtype=np.float64), r, R))


def _rod(a, b, radius, segments=10) -> Solid:
    return Solid.of(cylinder_mesh(a, b, radius, segments=segments))


# ------------------------------------------------------------------ the dumpster


def dumpster() -> Sculpt:
    """A commercial dumpster, 7 wide and 4 deep, on four casters: a slant-fronted green bin
    (part Body, recoloured per copy) with ribs and fork sleeves, a lid closed on the left (its
    top at 5.08, where the cat sleeps) and one on the right propped open by a stuffed bin bag
    with a fishbone poking out. Anchor Label: the white plate on its front."""
    s = Sculpt()
    side = [(-1.45, 0.62), (1.95, 0.62), (1.95, 4.72), (-1.98, 4.72), (-1.98, 2.1)]
    body = rounded_prism(side, -3.45, 3.45, 0.1, R=SIDE)
    inner = Solid.of(side_mesh(Polygon([(-1.25, 0.82), (1.75, 0.82), (1.75, 5.2), (-1.78, 5.2), (-1.78, 2.1)]), -3.25, 3.25))
    rim = _box((0, 4.66, -0.015), (3.56, 0.14, 2.04), 0.05) - _box((0, 4.66, -0.015), (3.3, 0.5, 1.8), 0.0)
    shell = (body - inner) + rim
    for sx in (-1, 1):
        for z in (-0.95, 0.95):
            shell = shell + _box((sx * 3.47, 2.7, z), (0.08, 1.85, 0.13), 0.03)
    for x in (-2.6, 2.6):
        shell = shell + _box((x, 3.4, -2.0), (0.14, 1.15, 0.08), 0.03)
    for x in (-2.3, 0.0, 2.3):
        shell = shell + _box((x, 2.7, 1.98), (0.14, 1.85, 0.07), 0.03)
    s.mesh("Body", DUMPSTER, shell.mesh(), material="Metal")
    # fork sleeves down each side
    for sx in (-1, 1):
        sleeve = _box((sx * 3.62, 3.25, 0.0), (0.16, 0.34, 1.9), 0.05) - _box((sx * 3.62, 3.25, 0.0), (0.1, 0.24, 2.2), 0.0)
        s.mesh("Trim", DUMPSTER_DARK, sleeve.mesh(), material="Metal")
    # hinges along the back
    for x in (-2.6, -1.0, 1.0, 2.6):
        s.cyl("Hinges", CHARCOAL, (x - 0.25, 4.88, 2.02), (x + 0.25, 4.88, 2.02), 0.09, r=0.02, tol=0.01)
    # the label plate
    s.box("Label", WHITE, (0, 3.35, -2.0), (1.95, 0.5, 0.02), 0.04, tol=0.01)
    s.anchor("Label", (0, 3.35, -2.03), size=(3.8, 0.9))
    # casters
    for x in (-2.95, 2.95):
        for z in (-1.15, 1.5):
            s.box("Casters", CHARCOAL, (x, 0.54, z), (0.2, 0.08, 0.2), 0.02, tol=0.01)
            s.box("Casters", CHARCOAL, (x, 0.38, z), (0.14, 0.12, 0.06), 0.02, tol=0.01)
            s.cyl("Wheels", BLACK, (x - 0.1, 0.25, z), (x + 0.1, 0.25, z), 0.25, r=0.04, tol=0.01)
    # the lids: an L-shaped sheet with two ribs, hinged at the back
    lid_side = [(-2.14, 4.72), (-2.14, 5.08), (2.1, 5.08), (2.1, 4.95), (-2.0, 4.95), (-2.0, 4.72)]
    hinge = np.array([0.0, 4.9, 2.02])
    for xc, open_deg in ((-1.75, 0.0), (1.75, 12.0)):
        lid = rounded_prism(lid_side, -(xc + 1.68), -(xc - 1.68), 0.04, R=SIDE)
        for dx in (-0.8, 0.8):
            lid = lid + _box((xc + dx, 5.1, 0.0), (0.12, 0.05, 1.9), 0.04)
        lid = lid + _rod((xc - 0.5, 4.86, -2.28), (xc + 0.5, 4.86, -2.28), 0.05) + _box((xc - 0.5, 4.9, -2.2), (0.05, 0.05, 0.1), 0.01) + _box((xc + 0.5, 4.9, -2.2), (0.05, 0.05, 0.1), 0.01)
        mesh = lid.mesh()
        if open_deg:
            mesh = _about(mesh, rot_x(open_deg), hinge)
        s.mesh("Lid", LID, mesh)
    # an overstuffed bin bag propping the right lid open, and a fishbone poking out of it
    bag = blend([
        ellipsoid((1.75, 4.75, -0.75), (1.25, 0.95, 1.0)),
        ellipsoid((2.35, 4.75, 0.45), (0.95, 0.7, 0.95)),
        ellipsoid((1.05, 4.7, 0.35), (0.8, 0.6, 0.85)),
    ], 0.25)
    knot = blend([sphere((2.45, 5.55, -1.25), 0.15), round_cone((2.45, 5.55, -1.25), (2.55, 5.85, -1.45), 0.1, 0.05), round_cone((2.45, 5.55, -1.25), (2.25, 5.8, -1.5), 0.09, 0.04)], 0.06)
    s.add("Bag", BAG, displace(blend([bag, knot], 0.12), bumps(3.0, 4), 0.05), h=0.03, tris=2400, reflectance=0.15)
    root = np.array([0.8, 4.95, -1.0])

    def fp(x, y, z):
        """A fishbone point, 1.7 times the size it was drawn at, round its root."""
        return tuple(root + (np.array([x, y, z]) - root) * 1.7)

    spine = [fp(0.75, 5.0, -1.2), fp(0.55, 5.18, -1.75), fp(0.38, 5.32, -2.3)]
    fish = [tube(spine, 0.045, samples=3), ellipsoid(fp(0.3, 5.36, -2.5), (0.07, 0.2, 0.28), R=rot_x(-14))]
    for i in range(4):
        p = np.array(spine[0]) + (np.array(spine[2]) - np.array(spine[0])) * (0.2 + 0.2 * i)
        for sx in (-1, 1):
            fish.append(round_cone(tuple(p), tuple(p + np.array([sx * 0.32, 0.13, 0.1])), 0.035, 0.022))
    fish.append(round_cone(spine[0], fp(0.86, 4.95, -1.0), 0.045, 0.03))
    for sx in (-1, 1):
        fish.append(round_cone(fp(0.86, 4.95, -1.0), fp(0.86 + sx * 0.16, 5.05, -0.85), 0.045, 0.02))
    s.add("Bone", BONE, blend(fish, 0.03), h=0.016, tris=1400)
    return s


# ------------------------------------------------------------------ the forklift


def forklift() -> Sculpt:
    """A warehouse forklift, 4 wide and about 11 long with its forks, 7.6 tall to the top of its
    overhead guard: a yellow body with a grey counterweight, a bucket seat, a steering wheel, a
    mast with a carriage and two forks out front (toward -Z), chunky tyres and an amber beacon."""
    s = Sculpt()
    body_side = Polygon([(-2.4, 0.55), (3.05, 0.55), (3.05, 3.9), (1.6, 3.9), (1.4, 2.9), (-1.9, 2.9), (-2.4, 2.45)])
    body = rounded_prism([tuple(p) for p in list(body_side.exterior.coords)[:-1]], -1.85, 1.85, 0.16, R=SIDE)
    for z, r in ((-1.4, 1.12), (2.55, 0.92)):
        for sx in (-1, 1):
            body = body - _rod((sx * 1.1, r * 0.9, z), (sx * 2.2, r * 0.9, z), r, segments=28)
    # the dashboard rising in front of the driver
    body = body + rounded_prism([(-2.05, 2.8), (-1.45, 2.8), (-1.55, 4.0), (-2.05, 3.85)], -1.5, 1.5, 0.12, R=SIDE)
    s.mesh("Paint", LIFT, body.mesh())
    weight = rounded_prism([(3.0, 0.62), (4.35, 0.8), (4.45, 3.5), (4.0, 4.0), (3.0, 4.0)], -1.92, 1.92, 0.28, R=SIDE)
    for sx in (-1, 1):
        weight = weight - _rod((sx * 1.1, 0.83, 2.55), (sx * 2.3, 0.83, 2.55), 0.92, segments=28)
    s.mesh("Weight", CHARCOAL, weight.mesh())
    # hazard stripes on the counterweight's back
    stripes = unary_union([Polygon([(x, 1.4), (x + 0.35, 1.4), (x + 0.75, 2.2), (x + 0.4, 2.2)]) for x in np.arange(-2.2, 1.9, 0.75)]).intersection(rect(-1.6, 1.4, 1.6, 2.2))
    for g in getattr(stripes, "geoms", [stripes]):
        s.mesh("Stripes", STRIPE, extrude_mesh([tuple(p) for p in list(g.exterior.coords)[:-1]], 4.39, 4.45))
    # tyres: big at the front, smaller at the back
    for sx in (-1, 1):
        tyre(s, (sx * 1.55, 1.05, -1.4), sx, radius=1.05, width=0.75, rim_r=0.62)
        tyre(s, (sx * 1.55, 0.85, 2.55), sx, radius=0.85, width=0.65, rim_r=0.5)
    # the seat and the steering wheel
    s.box("Seat", BLACK, (0, 4.15, 2.05), (0.85, 0.22, 0.75), 0.15, tol=0.01)
    s.box("Seat", BLACK, (0, 5.0, 2.85), (0.85, 0.75, 0.16), 0.15, R=rot_x(-12), tol=0.01)
    s.cyl("Steering", CHARCOAL, (0, 3.9, -1.75), (0, 4.75, -1.05), 0.09, r=0.03, tol=0.01)
    s.ring("Steering", BLACK, (0, 4.8, -1.0), 0.42, 0.06, R=rot_x(-38), tol=0.006)
    s.cyl("Steering", BLACK, (0.3, 4.8, -1.05), (0.3, 4.98, -1.2), 0.05, r=0.02, tol=0.01)
    # the overhead guard: four posts and a slatted roof
    guard = []
    for sx in (-1, 1):
        guard.append(_rod((sx * 1.62, 2.8, -1.75), (sx * 1.62, 7.35, -1.55), 0.12))
        guard.append(_rod((sx * 1.62, 3.9, 3.55), (sx * 1.62, 7.35, 3.45), 0.12))
        guard.append(_rod((sx * 1.62, 7.42, -1.75), (sx * 1.62, 7.42, 3.65), 0.12))
    for z in np.linspace(-1.55, 3.45, 7):
        guard.append(_box((0, 7.44, z), (1.68, 0.05, 0.09), 0.02))
    s.mesh("Guard", CHARCOAL, Solid.union_all(guard).mesh())
    # an amber beacon and two work lamps on the guard
    s.lathe("Beacon", ORANGE, [(0, 7.5), (0.2, 7.5), (0.2, 7.62), (0.17, 7.82), (0.1, 7.9), (0, 7.92)], at=(1.1, 0, 3.0), segments=12)
    s.style("Beacon", material="Neon")
    for sx in (-1, 1):
        s.cyl("Lamps", CHARCOAL, (sx * 1.62, 6.6, -1.62), (sx * 1.62, 6.6, -1.95), 0.22, r=0.04, tol=0.01)
        s.cyl("LampGlass", WARM_LIGHT, (sx * 1.62, 6.6, -1.95), (sx * 1.62, 6.6, -1.98), 0.17, r=0.0, tol=0.01)
    # the mast: two channels with crossbars, a carriage with its backrest, and two forks
    mast = []
    for sx in (-1, 1):
        mast.append(_box((sx * 0.95, 4.45, -2.72), (0.14, 3.8, 0.22), 0.03))
    for y in (0.95, 4.4, 8.1):
        mast.append(_box((0, y, -2.72), (1.05, 0.12, 0.16), 0.03))
    s.mesh("Mast", CHARCOAL, Solid.union_all(mast).mesh())
    for sx in (-1, 1):
        s.cyl("Ram", STEEL, (sx * 0.6, 1.0, -2.6), (sx * 0.6, 6.6, -2.6), 0.1, r=0.02, tol=0.01, reflectance=0.2)
        s.cyl("Ram", STEEL, (sx * 1.3, 3.2, -1.95), (sx * 1.15, 4.0, -2.55), 0.08, r=0.02, tol=0.01, reflectance=0.2)
    carriage = [_box((0, 1.55, -3.0), (1.35, 0.6, 0.08), 0.03)]
    for x in np.linspace(-1.2, 1.2, 6):
        carriage.append(_box((x, 2.9, -3.0), (0.05, 0.8, 0.05), 0.01))
    carriage.append(_box((0, 3.7, -3.0), (1.35, 0.06, 0.06), 0.02))
    s.mesh("Carriage", BLACK, Solid.union_all(carriage).mesh())
    fork_side = Polygon([(-3.12, 0.25), (-3.12, 2.2), (-2.98, 2.2), (-2.98, 0.42), (-6.4, 0.38), (-6.6, 0.3), (-6.6, 0.25)])
    for x in (-0.75, 0.75):
        s.mesh("Forks", STEEL, rounded_prism([tuple(p) for p in list(fork_side.exterior.coords)[:-1]], -(x + 0.17), -(x - 0.17), 0.03, R=SIDE).mesh(), reflectance=0.15)
    return s


# ------------------------------------------------------------------ roof plant


def ac_unit() -> Sculpt:
    """A condenser unit, 5 by 4 and 3.2 tall: a light grey cabinet on rails with louvred sides,
    a service panel, a fan behind a round wire guard on top, and copper pipes out of one end."""
    s = Sculpt()
    s.box("Cabinet", UNIT, (0, 1.65, 0), (2.5, 1.35, 2.0), 0.1, tol=0.01)
    for z in (-1.55, 1.55):
        s.box("Rails", CHARCOAL, (0, 0.15, z), (2.6, 0.15, 0.18), 0.03, tol=0.01)
    # louvres on the front and back, a service panel on the right of the front
    for zf in (-2.0, 2.0):
        sign = -1 if zf < 0 else 1
        for i in range(9):
            y = 0.65 + 0.24 * i
            s.box("Louvres", UNIT_DARK, (-0.75, y, zf + sign * 0.03), (1.5, 0.05, 0.05), 0.0, R=rot_x(sign * -25))
    s.box("Panel", UNIT, (1.55, 1.65, -2.03), (0.75, 1.1, 0.03), 0.04, tol=0.01)
    for x, y in ((0.9, 0.65), (2.2, 0.65), (0.9, 2.65), (2.2, 2.65)):
        s.cyl("Screws", STEEL, (x, y, -2.06), (x, y, -2.09), 0.05, r=0.01, tol=0.01)
    s.box("Sticker", (250, 214, 60), (1.55, 2.35, -2.07), (0.45, 0.2, 0.01), 0.02, tol=0.02)
    # louvres down both ends
    for sx in (-1, 1):
        for i in range(9):
            y = 0.65 + 0.24 * i
            s.box("Louvres", UNIT_DARK, (sx * 2.53, y, 0), (0.05, 0.05, 1.7), 0.0, R=rot_z(sx * 25))
    # the fan: a shroud, blades and a hub under a wire guard
    s.lathe("Shroud", UNIT_DARK, [(1.25, 2.98), (1.5, 2.98), (1.5, 3.12), (1.42, 3.18), (1.25, 3.18)], segments=40)
    s.lathe("Fan", CHARCOAL, [(0, 2.95), (0.3, 2.95), (0.3, 3.05), (0.18, 3.12), (0, 3.13)], segments=16)
    for k in range(4):
        a = 90 * k + 20
        s.box("Fan", CHARCOAL, (0.72 * math.cos(math.radians(a)), 3.02, -0.72 * math.sin(math.radians(a))), (0.48, 0.02, 0.2), 0.02, R=rot_y(a) @ rot_x(22), tol=0.01)
    for r in (0.35, 0.75, 1.15, 1.42):
        s.ring("Guard", BLACK, (0, 3.2, 0), r, 0.025, tol=0.02)
    for k in range(8):
        a = math.pi * k / 4
        s.cyl("Guard", BLACK, (0.3 * math.cos(a), 3.2, 0.3 * math.sin(a)), (1.45 * math.cos(a), 3.2, 1.45 * math.sin(a)), 0.025, r=0.0, tol=0.02)
    # copper pipes, one lagged in black, out of the right end and down
    s.rope("Pipes", COPPER, [(2.5, 0.9, 1.0), (2.85, 0.9, 1.0), (3.0, 0.75, 1.0), (3.0, 0.1, 1.0)], 0.07, sides=8, samples=3)
    s.rope("Lagging", BLACK, [(2.5, 1.3, 1.4), (2.95, 1.3, 1.4), (3.15, 1.1, 1.4), (3.15, 0.1, 1.4)], 0.12, sides=8, samples=3)
    s.box("Isolator", (230, 230, 226), (2.6, 2.2, -1.2), (0.1, 0.35, 0.28), 0.04, tol=0.01)
    s.box("Isolator", RED, (2.72, 2.25, -1.2), (0.04, 0.12, 0.05), 0.02, tol=0.01)
    return s


def turbine_vent() -> Sculpt:
    """A whirlybird roof vent, 3.1 tall: a flashed base, a round stack and a turbine of
    twisted fins under a dome."""
    s = Sculpt()
    s.box("Base", (120, 124, 132), (0, 0.05, 0), (0.95, 0.05, 0.95), 0.03, tol=0.01)
    s.lathe("Stack", STEEL, [(0, 0.1), (0.85, 0.1), (0.85, 0.16), (0.58, 0.4), (0.55, 1.6), (0.62, 1.66), (0.62, 1.72), (0, 1.72)], segments=24, reflectance=0.15)
    s.ring("Turbine", STEEL, (0, 1.75, 0), 0.72, 0.05, tol=0.01, reflectance=0.2)
    s.ring("Turbine", STEEL, (0, 2.62, 0), 0.62, 0.05, tol=0.01, reflectance=0.2)
    for k in range(18):
        a = 360 * k / 18
        r = 0.68
        c = (r * math.cos(math.radians(a)), 2.18, -r * math.sin(math.radians(a)))
        s.box("Turbine", STEEL, c, (0.02, 0.44, 0.17), 0.01, R=rot_y(a) @ rot_y(-38) @ rot_x(8), tol=0.01, reflectance=0.2)
    s.lathe("Dome", STEEL, [(0, 2.6), (0.66, 2.6), (0.62, 2.75), (0.5, 2.92), (0.3, 3.04), (0, 3.08)], segments=24, reflectance=0.2)
    s.lathe("Dome", STEEL, [(0, 3.06), (0.07, 3.06), (0.07, 3.16), (0, 3.18)], segments=8)
    return s


# ------------------------------------------------------------------ lights


def barn_lamp() -> Sculpt:
    """A wall-mounted gooseneck barn lamp: a round wall plate, a curling arm and a green enamel
    shade over a glowing bulb, 1.3 out from the wall. Anchor Bulb looks down from under the
    shade (for its spotlight)."""
    s = Sculpt()
    s.lathe("Iron", ENAMEL, [(0, 0), (0.34, 0), (0.34, 0.05), (0.28, 0.1), (0, 0.1)], R=rot_x(-90), segments=20)
    s.rope("Iron", ENAMEL, [(0, 0, -0.08), (0, 0.4, -0.2), (0, 0.8, -0.55), (0, 0.88, -0.95), (0, 0.74, -1.28), (0, 0.58, -1.32)], 0.055, sides=8, samples=4)
    shade_out = [(0.08, 0.6), (0.14, 0.56), (0.3, 0.5), (0.5, 0.38), (0.66, 0.22), (0.76, 0.06)]
    shade_in = [(0.72, 0.06), (0.62, 0.2), (0.47, 0.34), (0.28, 0.45), (0.08, 0.5)]
    loop = [(0, 0.62)] + shade_out + [(0.77, 0.02), (0.72, 0.02)] + shade_in + [(0, 0.52)]
    s.lathe("Shade", ENAMEL, _ccw(loop), at=(0, 0, -1.32), segments=28, crease=60.0)
    # its inside is white enamel: a thin skin just under the shade's inner face
    skin = [(r, y - 0.006) for r, y in shade_in] + [(0, 0.514), (0, 0.5)] + [(r, y - 0.02) for r, y in shade_in[::-1]]
    s.lathe("ShadeInside", WHITE, _ccw(skin), at=(0, 0, -1.32), segments=28, crease=60.0)
    s.lathe("Bulb", WARM_LIGHT, [(0, 0.12), (0.1, 0.14), (0.18, 0.22), (0.18, 0.3), (0.11, 0.39), (0.07, 0.46), (0, 0.5)], at=(0, 0, -1.32), segments=12)
    s.style("Bulb", material="Neon")
    s.anchor("Bulb", (0, 0.12, -1.32), look=(0, -1, 0), up=(0, 0, -1))
    return s


def flood_base() -> Sculpt:
    """A floodlight's foot: a bolted plate, a short post and a yoke whose arms hold the lamp's
    pivot at y 0.95 (the head is a separate model, tilted toward what it lights)."""
    s = Sculpt()
    s.box("Foot", CHARCOAL, (0, 0.06, 0), (0.6, 0.06, 0.6), 0.03, tol=0.01)
    for x in (-0.45, 0.45):
        for z in (-0.45, 0.45):
            s.lathe("Bolts", STEEL, [(0, 0.12), (0.06, 0.12), (0.06, 0.17), (0, 0.18)], at=(x, 0, z), segments=6)
    s.cyl("Foot", CHARCOAL, (0, 0.1, 0), (0, 0.5, 0), 0.14, r=0.02, tol=0.01)
    yoke = Solid.union_all([_box((0, 0.52, 0), (0.78, 0.06, 0.16), 0.03), _box((-0.76, 0.75, 0), (0.05, 0.28, 0.14), 0.03), _box((0.76, 0.75, 0), (0.05, 0.28, 0.14), 0.03)])
    s.mesh("Foot", CHARCOAL, yoke.mesh())
    return s


def flood_head() -> Sculpt:
    """A floodlight's lamp head round its pivot (the origin), its lens looking along -Z: a
    finned housing, a bezel, a glowing lens and pivot knobs on both sides."""
    s = Sculpt()
    s.box("Head", CHARCOAL, (0, 0, 0.0), (0.66, 0.5, 0.3), 0.1, tol=0.01)
    for i in range(6):
        s.box("Head", CHARCOAL, (0, -0.38 + 0.15 * i, 0.36), (0.58, 0.03, 0.08), 0.02, tol=0.01)
    s.mesh("Bezel", BLACK, extrude_mesh(rounded_rect(0.66, 0.5, 0.1, 3), -0.38, -0.28, holes=[rounded_rect(0.54, 0.38, 0.05, 2)]))
    s.box("Lens", WARM_LIGHT, (0, 0, -0.31), (0.55, 0.39, 0.03), 0.02, tol=0.01)
    s.style("Lens", material="Neon")
    for sx in (-1, 1):
        s.cyl("Knobs", BLACK, (sx * 0.66, 0, 0), (sx * 0.82, 0, 0), 0.12, r=0.03, tol=0.01)
    return s


# ------------------------------------------------------------------ the generator and meters


def generator() -> Sculpt:
    """The backup generator, 6 by 3.4 on a skid, 4.2 tall (5.7 to its exhaust cap): a yellow
    enclosure with louvred ends, two doors with handles, a control panel with gauges and a red
    stop button, lifting eyes, a hazard-striped skid and an exhaust with a rain flap. Anchor
    Label: a black plate on the front, above the doors."""
    s = Sculpt()
    s.box("Skid", CHARCOAL, (0, 0.2, 0), (3.15, 0.2, 1.75), 0.04, tol=0.01)
    stripes = unary_union([Polygon([(x, 0.06), (x + 0.3, 0.06), (x + 0.6, 0.34), (x + 0.3, 0.34)]) for x in np.arange(-3.4, 3.2, 0.6)]).intersection(rect(-3.0, 0.06, 3.0, 0.34))
    for g in getattr(stripes, "geoms", [stripes]):
        s.mesh("Stripes", STRIPE, extrude_mesh([tuple(p) for p in list(g.exterior.coords)[:-1]], -1.77, -1.75))
    s.box("Body", GEN, (0, 2.3, 0), (3.0, 1.9, 1.6), 0.12, tol=0.01)
    s.box("Roof", GEN, (0, 4.25, 0), (3.08, 0.08, 1.68), 0.05, tol=0.01)
    # doors on the front with handles and louvre strips
    for xc in (-1.5, 1.5):
        s.mesh("Seams", (200, 156, 36), extrude_mesh(rounded_rect(1.38, 1.55, 0.08, 2, xc, 2.25), -1.63, -1.6, holes=[rounded_rect(1.34, 1.51, 0.06, 2, xc, 2.25)]))
        for i in range(6):
            s.box("Grille", (90, 80, 50), (xc - 0.35, 1.15 + 0.16 * i, -1.61), (0.8, 0.04, 0.01), 0.0)
        s.box("Handles", BLACK, (xc + (0.95 if xc < 0 else -0.95), 2.4, -1.66), (0.06, 0.28, 0.05), 0.03, tol=0.01)
    # the control panel and its stop button
    s.box("Panel", (40, 44, 52), (1.5, 3.05, -1.62), (0.85, 0.5, 0.03), 0.04, tol=0.01)
    for k, x in enumerate((1.0, 1.4, 1.8)):
        s.cyl("Gauges", WHITE, (x, 3.15, -1.66), (x, 3.15, -1.68), 0.14, r=0.0, tol=0.01)
        s.ring("Gauges", STEEL, (x, 3.15, -1.67), 0.15, 0.025, R=rot_x(90), tol=0.01)
        s.box("Needles", RED, (x + 0.04, 3.17, -1.69), (0.07, 0.012, 0.004), 0.0, R=rot_z(30 + 35 * k))
    s.lathe("Stop", RED, [(0, 0), (0.16, 0), (0.17, 0.04), (0.14, 0.1), (0, 0.12)], at=(2.1, 2.75, -1.65), R=rot_x(-90), segments=14)
    s.box("Stop", STRIPE, (2.1, 2.75, -1.645), (0.2, 0.2, 0.005), 0.03, tol=0.01)
    s.box("LabelPlate", BLACK, (-1.5, 3.55, -1.62), (1.25, 0.32, 0.02), 0.04, tol=0.01)
    s.anchor("Label", (-1.5, 3.55, -1.65), size=(2.4, 0.6))
    # louvred ends
    for sx in (-1, 1):
        for i in range(8):
            s.box("Grille", (90, 80, 50), (sx * 3.02, 1.2 + 0.28 * i, 0), (0.02, 0.06, 1.2), 0.01, R=rot_z(sx * 20))
    # lifting eyes, the fuel cap and the exhaust with its rain flap
    for x in (-2.6, 2.6):
        for z in (-1.2, 1.2):
            s.ring("Eyes", CHARCOAL, (x, 4.45, z), 0.14, 0.04, R=rot_x(90) if z < 0 else rot_z(90), tol=0.01)
    s.lathe("Cap", BLACK, [(0, 4.33), (0.22, 4.33), (0.22, 4.45), (0.18, 4.5), (0, 4.5)], at=(-2.0, 0, 0.5), segments=14)
    s.lathe("Exhaust", CHARCOAL, [(0, 4.3), (0.3, 4.3), (0.3, 4.4), (0.2, 4.45), (0.2, 5.55), (0.24, 5.55), (0.24, 5.62), (0, 5.62)], at=(2.2, 0, 0.6), segments=16)
    s.box("Flap", CHARCOAL, (2.2, 5.72, 0.6), (0.27, 0.02, 0.27), 0.01, R=rot_x(-25), tol=0.01)
    return s


def gas_meters() -> Sculpt:
    """Three gas meters in a row on a wall, 3.9 wide: grey cases with a round dial and a counter
    window each, a pipe up into the wall from each and a manifold along the bottom."""
    s = Sculpt()
    for i, x in enumerate((-1.4, 0.0, 1.4)):
        s.box("Meters", (176, 180, 188), (x, 3.0, -0.45), (0.5, 0.7, 0.32), 0.1, tol=0.01)
        s.box("Meters", (150, 154, 164), (x, 3.72, -0.45), (0.42, 0.06, 0.26), 0.03, tol=0.01)
        s.cyl("Dials", WHITE, (x, 3.2, -0.78), (x, 3.2, -0.79), 0.22, r=0.0, tol=0.01)
        s.ring("Dials", CHARCOAL, (x, 3.2, -0.785), 0.22, 0.03, R=rot_x(90), tol=0.01)
        s.box("Dials", RED, (x + 0.06, 3.23, -0.8), (0.11, 0.015, 0.004), 0.0, R=rot_z(40 + 50 * i))
        s.box("Counter", BLACK, (x, 2.7, -0.78), (0.28, 0.09, 0.01), 0.02, tol=0.02)
        s.rope("Pipes", (210, 190, 60), [(x - 0.25, 3.78, -0.45), (x - 0.25, 4.3, -0.45), (x - 0.25, 4.5, -0.25), (x - 0.25, 4.5, 0.0)], 0.07, sides=8, samples=3)
        s.rope("Pipes", (210, 190, 60), [(x + 0.25, 2.3, -0.45), (x + 0.25, 1.85, -0.45)], 0.07, sides=8, samples=2)
    s.rope("Pipes", (210, 190, 60), [(-1.95, 1.8, -0.45), (1.95, 1.8, -0.45)], 0.1, sides=10, samples=2)
    s.rope("Pipes", (210, 190, 60), [(1.95, 1.8, -0.45), (2.15, 1.8, -0.45), (2.25, 1.65, -0.3), (2.25, 1.6, 0.0)], 0.1, sides=10, samples=3)
    for x in (-1.9, 1.9):
        s.box("Clips", CHARCOAL, (x, 1.8, -0.22), (0.05, 0.14, 0.22), 0.02, tol=0.01)
    return s


def keypad() -> Sculpt:
    """The staff door's keypad, 0.9 by 1.3 on the wall: a steel case under a little rain hood,
    a dark screen (anchor Screen), twelve keys and a status LED (part LED, green)."""
    s = Sculpt()
    s.box("Case", (120, 126, 136), (0, 0, -0.14), (0.45, 0.65, 0.14), 0.06, tol=0.006, reflectance=0.1)
    s.box("Case", (96, 102, 112), (0, 0.66, -0.2), (0.5, 0.04, 0.2), 0.02, R=rot_x(-14), tol=0.006)
    s.box("Screen", (20, 40, 32), (0, 0.38, -0.285), (0.32, 0.13, 0.008), 0.02, tol=0.006)
    s.anchor("Screen", (0, 0.38, -0.295), size=(0.6, 0.22))
    for row in range(4):
        for col in range(3):
            s.box("Keys", (226, 228, 232), (-0.22 + 0.22 * col, 0.08 - 0.17 * row, -0.29), (0.08, 0.06, 0.025), 0.02, tol=0.006)
    s.lathe("LED", LED_GREEN, [(0, 0), (0.04, 0), (0.04, 0.02), (0.025, 0.04), (0, 0.045)], at=(0.33, 0.55, -0.28), R=rot_x(-90), segments=8)
    s.style("LED", material="Neon")
    return s


# ------------------------------------------------------------------ ladders and pipes


def roof_ladder() -> Sculpt:
    """A steel roof ladder with its bottom section taken away, 8.6 tall: two rails on wall
    brackets, round rungs and a safety cage of hoops. Its base (the origin) is 7 above the
    alley; the wall is at z = 0."""
    s = Sculpt()
    rails = []
    for sx in (-1, 1):
        rails.append(_box((sx * 0.9, 4.3, -0.6), (0.06, 4.3, 0.12), 0.02))
        for y in (0.6, 4.2, 7.8):
            rails.append(_box((sx * 0.9, y, -0.3), (0.05, 0.08, 0.3), 0.02))
    for k in range(8):
        y = 0.4 + 1.05 * k
        rails.append(_rod((-0.9, y, -0.6), (0.9, y, -0.6), 0.06, segments=8))
    s.mesh("Ladder", STEEL, Solid.union_all(rails).mesh(), reflectance=0.1)
    hoops = []
    for y in (2.2, 3.7, 5.2, 6.7, 8.2):
        pts = [(0.95 * math.cos(math.radians(a)), y, -0.6 - 0.95 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 13)]
        s.rope("Cage", STEEL, [(0.9, y, -0.6)] + pts[1:-1] + [(-0.9, y, -0.6)], 0.045, sides=6, samples=2)
    for a in (40, 90, 140):
        x, z = 0.95 * math.cos(math.radians(a)), -0.6 - 0.95 * math.sin(math.radians(a))
        hoops.append(_rod((x, 2.2, z), (x, 8.2, z), 0.035, segments=6))
    s.mesh("Cage", STEEL, Solid.union_all(hoops).mesh())
    return s


def drainpipe() -> Sculpt:
    """A cast-iron drainpipe 15 tall: a hopper head at the top, the pipe on collar brackets
    0.35 out from the wall, and a shoe kicking out at the bottom."""
    s = Sculpt()
    z = -0.35
    s.lathe("Pipe", CHARCOAL, [(0, 0.55), (0.24, 0.55), (0.24, 14.1), (0, 14.1)], at=(0, 0, z), segments=12)
    head = Polygon([(-0.45, 14.1), (0.45, 14.1), (0.6, 15.0), (-0.6, 15.0)])
    s.mesh("Pipe", CHARCOAL, rounded_prism([tuple(p) for p in list(head.exterior.coords)[:-1]], -0.75, 0.02, 0.05).mesh())
    s.box("Pipe", CHARCOAL, (0, 15.02, -0.36), (0.66, 0.06, 0.42), 0.02, tol=0.01)
    for y in np.arange(2.0, 14.0, 2.6):
        s.lathe("Collars", (44, 46, 52), [(0, y - 0.1), (0.29, y - 0.1), (0.29, y + 0.1), (0, y + 0.1)], at=(0, 0, z), segments=12)
        s.box("Collars", (44, 46, 52), (0, y, -0.06), (0.06, 0.08, 0.06), 0.01, tol=0.01)
    s.rope("Pipe", CHARCOAL, [(0, 0.8, z), (0, 0.45, z), (0, 0.25, z - 0.25), (0, 0.2, z - 0.55)], 0.24, sides=12, samples=4)
    return s


MODELS = {
    "Dumpster": dumpster,
    "Forklift": forklift,
    "AirCon": ac_unit,
    "TurbineVent": turbine_vent,
    "BarnLamp": barn_lamp,
    "FloodBase": flood_base,
    "FloodHead": flood_head,
    "Generator": generator,
    "GasMeters": gas_meters,
    "Keypad": keypad,
    "RoofLadder": roof_ladder,
    "Drainpipe": drainpipe,
}
