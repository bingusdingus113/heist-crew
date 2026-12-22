"""The Armoury, where the Knights of the Round Cheese keep their things: mouse knights in plate, a
rider tilting on an armoured hamster, the round cheese table with the sword Excalibrie stuck in it,
chairs and a throne, a trebuchet that throws cheeses, shields, a weapon rack, oak roof trusses,
candle wheels and a stained-glass window.

Coordinates as everywhere in tools/sculpt: y up, the model faces -Z, studs. Things that hang on a
wall have their back at z = 0.
"""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, band_mesh, extrude_mesh, rounded_prism, sheet_mesh, sphere_mesh
from kit import exit_point, hand, on_surface
from mesher import Mesh, lathe_mesh, merge, sweep_mesh
from model import Sculpt
from palette import CHEESE, RIND, WAX
from sdf import (
    blend,
    bumps,
    cut,
    displace,
    ellipsoid,
    frame,
    half_space,
    intersect,
    place,
    rot_x,
    rot_y,
    rot_z,
    round_box,
    round_cone,
    shell,
    sphere,
    union,
    vec,
)

STEEL = (176, 184, 198)
STEEL_DARK = (104, 110, 124)
GOLD = (222, 178, 70)
OAK = (126, 82, 50)
OAK_DARK = (88, 56, 36)
OAK_LIGHT = (164, 114, 70)
IRON = (58, 60, 68)
RED = (178, 38, 46)
BLUE = (44, 76, 146)
FUR = (206, 150, 92)
FUR_LIGHT = (246, 228, 198)
PINK = (236, 164, 156)
ROPE = (200, 168, 112)
FLAME = (255, 196, 96)
SHINE = 0.22

PLAN = rot_x(-90)


def _flat(outline, z0: float, z1: float, holes=()) -> Mesh:
    return extrude_mesh(outline, z0, z1, holes)


def _disc(x, y, r, n=20):
    return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def _moved(m: Mesh, R, t) -> Mesh:
    R = np.asarray(R, dtype=np.float64)
    return Mesh((m.verts @ R.T + np.asarray(t)).astype(np.float32), m.faces, (m.normals @ R.T).astype(np.float32))


# ------------------------------------------------------------------ plate armour


def _along(a, b) -> np.ndarray:
    """A rotation carrying +Y onto the way from a to b, its -Z as near as it can be to forward."""
    y = np.asarray(b, dtype=np.float64) - np.asarray(a, dtype=np.float64)
    y /= np.linalg.norm(y)
    z = np.array([0, 0, 1.0]) - y * y[2]
    if np.linalg.norm(z) < 0.2:
        z = np.array([0, 1.0, 0]) - y * y[1]
    z /= np.linalg.norm(z)
    return np.stack([np.cross(y, z), y, z], axis=1).astype(np.float32)


def _tube_plate(s: Sculpt, part, colour, a, b, prof, segments=16):
    """A turned plate round a limb: prof is (radius, 0..1 along a to b)."""
    L = float(np.linalg.norm(vec(b) - vec(a)))
    s.mesh(part, colour, lathe_mesh([(r, t * L) for r, t in prof], segments, _along(a, b), vec(a), 38.0), reflectance=SHINE)


def _armour(s: Sculpt, J: dict, tabard=RED):
    """A mouse in full plate, from its joints: hip, chest, head (with its turn), and for each side
    (-1 and 1) shoulder, elbow, wrist, thigh, knee, ankle and toe."""
    hip, chest, head = (vec(J[k]) for k in ("hip", "chest", "head"))
    T = J.get("turn", rot_y(0))
    H = J.get("head_turn", rot_y(0))

    def up(p):
        return T @ vec(p) + chest

    # breast and back, with a keel down the front; a flared skirt of plates under the belt
    keel = blend([ellipsoid((0, 0, 0), (1.08, 1.12, 0.84)), ellipsoid((0, -0.15, -0.3), (0.62, 0.95, 0.78))], 0.3)
    keel = blend([keel, ellipsoid((0, -0.75, 0), (0.84, 0.5, 0.66))], 0.2)
    s.add("Steel", STEEL, place(keel, T, chest), h=0.055, tol=0.01, tris=2200, reflectance=SHINE)
    s.mesh("Gold", GOLD, sweep_mesh([up((0.78, 0.78, -0.42)), up((0.4, 0.45, -0.92)), up((0, 0.3, -1.06)), up((-0.4, 0.45, -0.92)), up((-0.78, 0.78, -0.42))], 0.045, 6, 4), reflectance=SHINE)
    for k in range(4):
        r = 0.86 + 0.13 * k
        y = -0.95 - 0.26 * k
        ring = [[up((r * u * math.cos(a), y + dy, 0.86 * r * u * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)] for dy, u in ((0.18, 0.9), (0.04, 0.99), (-0.16, 1.06))]
        s.mesh("Steel" if k % 2 == 0 else "SteelDark", STEEL if k % 2 == 0 else STEEL_DARK, sheet_mesh(np.array(ring), 0.05, closed_u=True), reflectance=SHINE)
    s.mesh("Leather", (96, 56, 38), sweep_mesh([up((0.88 * math.cos(a), -0.8, 0.72 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 13)], 0.1, 6, 2))
    s.mesh("Gold", GOLD, _moved(rounded_prism([(-0.17, -0.14), (0.17, -0.14), (0.17, 0.14), (-0.17, 0.14)], -0.06, 0.06, 0.03).mesh(), T, up((0, -0.8, -0.8))), reflectance=SHINE)
    # neck guard and helmet: a steel mouse's face with a hinged visor
    neck = chest + T @ vec(0, 1.12, 0)
    s.lathe("SteelDark", STEEL_DARK, [(0.78, -0.18), (0.7, 0.05), (0.56, 0.2), (0.56, 0.42)], at=neck, R=T, segments=22, reflectance=SHINE)
    skull = blend([ellipsoid((0, 0.1, 0.05), (0.88, 0.92, 0.88)), ellipsoid((0, -0.35, 0.0), (0.74, 0.55, 0.74))], 0.25)
    visor = blend([ellipsoid((0, -0.12, -0.28), (0.8, 0.62, 0.74)), round_cone((0, -0.2, -0.7), (0, -0.3, -1.5), 0.48, 0.13)], 0.28)
    slot = union(*[round_box((sx * 0.42, 0.2, -0.9), (0.27, 0.055, 0.6), 0.03, rot_y(-sx * 18) @ rot_z(sx * 8)) for sx in (-1, 1)])
    s.add("Steel", STEEL, place(cut(skull, ellipsoid((0, 0.0, -0.6), (0.72, 0.5, 0.5)), 0.03), H, head), h=0.045, tol=0.008, tris=2000, reflectance=SHINE)
    breaths = union(*[sphere((sx * (0.2 + 0.03 * k), -0.28 - 0.02 * k, -0.95 - 0.14 * k), 0.045) for sx in (-1, 1) for k in range(3)])
    s.add("Visor", STEEL, place(cut(cut(visor, slot, 0.015), breaths, 0.01), H, head), h=0.04, tol=0.007, tris=2400, reflectance=SHINE)
    s.add("Shadow", (26, 26, 32), place(ellipsoid((0, 0.05, -0.2), (0.68, 0.45, 0.62)), H, head), h=0.07, tris=300)
    s.mesh("Gold", GOLD, sweep_mesh([H @ vec(0.88 * math.cos(a), -0.08 + 0.18 * abs(math.sin(a)), 0.05 - 0.9 * math.sin(a)) + head for a in np.linspace(0.1, math.pi - 0.1, 9)], 0.04, 6, 3), reflectance=SHINE)
    for sx in (-1, 1):
        s.mesh("Gold", GOLD, sphere_mesh(H @ vec(sx * 0.9, 0.0, 0.0) + head, 0.12, tol=0.015), reflectance=SHINE)
        E = H @ rot_y(-sx * 16) @ rot_z(-sx * 6)
        at = H @ vec(sx * 0.85, 1.02, 0.12) + head
        s.mesh("Steel", STEEL, lathe_mesh([(0, -0.1), (0.62, -0.08), (0.72, 0.0), (0.62, 0.08), (0, 0.1)], 24, E @ rot_x(90), at, 30.0), reflectance=SHINE)
        s.mesh("SteelDark", STEEL_DARK, lathe_mesh([(0.5, 0.08), (0.5, 0.115), (0, 0.13)], 20, E @ rot_x(-90), at, 30.0), reflectance=SHINE)
    # plume
    spine = [H @ vec(p) + head for p in ((0, 0.98, 0.0), (0, 1.75, 0.15), (0, 2.0, 0.75), (0, 1.55, 1.45), (0, 0.85, 1.7))]
    s.mesh("Plume", tabard, sweep_mesh(spine, [0.14, 0.3, 0.36, 0.3, 0.06], 10, 5))
    for k in range(5):
        t = 0.2 + 0.15 * k
        c = np.array(spine)[min(4, int(t * 5))]
        s.mesh("Plume", tabard, sweep_mesh([c, c + H @ vec(0.2 * (-1) ** k, 0.05, 0.35), c + H @ vec(0.34 * (-1) ** k, -0.35, 0.6)], [0.2, 0.16, 0.03], 7, 3))

    for sx in (-1, 1):
        S, E, W = (vec(J[k][sx]) for k in ("shoulder", "elbow", "wrist"))
        TH, K, A, TO = (vec(J[k][sx]) for k in ("thigh", "knee", "ankle", "toe"))
        # shoulders: three lapped plates
        out = (S - chest) / np.linalg.norm(S - chest)
        for k in range(3):
            c = S + out * (0.04 + 0.1 * k) + vec(0, 0.12 - 0.17 * k, 0)
            cup = shell(ellipsoid(c, (0.6 - 0.03 * k, 0.5 - 0.02 * k, 0.62 - 0.03 * k)), 0.05)
            cup = intersect(cup, half_space(c + vec(0, -0.06, 0), (-out[0] * 0.45, -0.9, -out[2] * 0.45)))
            s.add("Steel" if k % 2 == 0 else "SteelDark", STEEL if k % 2 == 0 else STEEL_DARK, cup, h=0.05, tol=0.012, tris=420, reflectance=SHINE)
        _tube_plate(s, "Steel", STEEL, S, E, [(0.3, 0.05), (0.38, 0.2), (0.39, 0.5), (0.31, 0.85), (0.27, 0.95)])
        s.mesh("SteelDark", STEEL_DARK, lathe_mesh([(0, -0.36), (0.3, -0.24), (0.4, 0), (0.3, 0.24), (0, 0.36)], 14, _along(E, W), E, 60.0), reflectance=SHINE)
        s.mesh("Gold", GOLD, sphere_mesh(E + out * 0.36, 0.1, tol=0.02), reflectance=SHINE)
        _tube_plate(s, "Steel", STEEL, E, W, [(0.28, 0.08), (0.37, 0.25), (0.35, 0.5), (0.28, 0.8), (0.4, 1.02), (0.36, 1.04)])
        # legs
        _tube_plate(s, "Steel", STEEL, TH, K, [(0.44, 0.02), (0.5, 0.2), (0.45, 0.6), (0.36, 0.9), (0.3, 0.98)], 18)
        s.add("SteelDark", STEEL_DARK, blend([ellipsoid(K + vec(0, 0, -0.12), (0.4, 0.42, 0.4)), round_cone(K + vec(0, 0.0, -0.3), K + vec(0, 0.02, -0.55), 0.2, 0.05), ellipsoid(K + vec(sx * 0.4, 0, -0.02), (0.1, 0.3, 0.26))], 0.1), h=0.05, tol=0.012, tris=420, reflectance=SHINE)
        _tube_plate(s, "Steel", STEEL, K, A, [(0.3, 0.06), (0.4, 0.22), (0.41, 0.4), (0.3, 0.78), (0.34, 0.98), (0.28, 1.0)], 18)
        F = frame(vec(TO - A) * vec(1, 0, 1), (0, 1, 0))
        for k in range(4):
            c = A + F @ vec(0, -0.2 - 0.03 * k, -0.02 - 0.28 * k)
            plate = intersect(ellipsoid(c, (0.4 - 0.03 * k, 0.3 - 0.035 * k, 0.34), F), half_space((0, A[1] - 0.44, 0), (0, -1, 0)))
            s.add("Steel" if k % 2 == 0 else "SteelDark", STEEL if k % 2 == 0 else STEEL_DARK, plate, h=0.05, tol=0.012, tris=260, reflectance=SHINE)
    # a mouse's tail in rings of mail, out of the back
    back = J.get("tail") or [hip + vec(0, 0, 0.7), hip + vec(0.1, -0.7, 1.5), hip + vec(0.6, -1.6, 1.6), hip + vec(1.2, -2.2, 1.3)]
    s.mesh("SteelDark", STEEL_DARK, sweep_mesh(back, [0.2, 0.17, 0.13, 0.05], 9, 6), reflectance=SHINE)


def _gauntlet(s: Sculpt, wrist, forward, back, side, curl=62.0):
    s.add("Glove", STEEL_DARK, hand(vec(wrist), forward, back, side, curl=curl, thumb=35.0, chub=1.75), h=0.036, tol=0.009, tris=900, reflectance=SHINE)


def _crest(s: Sculpt, R, t, k: float, part="Gold", colour=GOLD, z0=-0.05, z1=0.05):
    """The order's badge, a mouse's head over a wedge of cheese, k across, facing local -Z."""
    head = Solid.union_all([Solid.of(_flat(o, z0, z1)) for o in (_disc(0, 0.12 * k, 0.26 * k), _disc(-0.27 * k, 0.4 * k, 0.17 * k, 14), _disc(0.27 * k, 0.4 * k, 0.17 * k, 14))]).mesh()
    s.mesh(part, colour, _moved(head, R, t), reflectance=SHINE if part == "Gold" else 0.0)
    s.mesh("CheeseBadge", CHEESE, _moved(_flat([(-0.42 * k, -0.5 * k), (0.42 * k, -0.5 * k), (0.42 * k, -0.18 * k)], z0, z1), R, t))


def _heater(k: float, n: int = 8):
    """A heater shield's outline, k high."""
    w = 0.42 * k
    pts = [(-w, 0.45 * k), (w, 0.45 * k)]
    right = [(w * math.cos(a) ** 0.8, 0.12 * k - 0.62 * k * math.sin(a)) for a in np.linspace(0, math.pi / 2, n)]
    left = [(-x, y) for x, y in right[::-1][1:]]
    return [*pts, *right, *left][::-1]


def knight() -> Sculpt:
    """A mouse knight standing guard on a stone plinth, 10.5 tall to the plume: a cheese fork the
    length of a halberd in one hand, a heater shield resting under the other. The Plume and Field
    parts are recoloured per knight."""
    s = Sculpt()
    s.box("Stone", (150, 146, 140), (0, 0.35, 0), (1.9, 0.35, 1.7), 0.06)
    s.box("StoneDark", (112, 108, 106), (0, 0.8, 0), (1.65, 0.12, 1.45), 0.04)
    y = 0.92
    J = {
        "hip": (0, y + 3.05, 0), "chest": (0, y + 4.55, 0), "head": (0, y + 6.55, -0.05), "head_turn": rot_x(4),
        "shoulder": {-1: (-1.15, y + 5.15, 0), 1: (1.15, y + 5.15, 0)},
        "elbow": {-1: (-1.72, y + 4.0, -0.25), 1: (1.62, y + 3.95, 0.02)},
        "wrist": {-1: (-1.62, y + 4.35, -1.25), 1: (1.42, y + 3.3, -0.92)},
        "thigh": {-1: (-0.52, y + 3.05, 0), 1: (0.52, y + 3.05, 0)},
        "knee": {-1: (-0.62, y + 1.85, -0.1), 1: (0.62, y + 1.85, -0.1)},
        "ankle": {-1: (-0.64, y + 0.44, 0.1), 1: (0.64, y + 0.44, 0.1)},
        "toe": {-1: (-0.8, y + 0.44, -1.0), 1: (0.8, y + 0.44, -1.0)},
    }
    _armour(s, J)
    _gauntlet(s, (-1.62, y + 4.38, -1.3), (0.15, 0.35, -1), (-1, 0.1, 0), "R", 78)
    _gauntlet(s, (1.42, y + 3.28, -0.98), (0.0, -0.45, -1), (0.2, 1, -0.3), "L", 40)
    # the fork
    x, z = -1.55, -1.72
    s.cyl("Wood", OAK, (x, y, z), (x, y + 7.2, z), 0.1, 0.02, tol=0.015)
    s.lathe("Gold", GOLD, [(0.1, 0), (0.22, 0.08), (0.22, 0.2), (0.12, 0.34), (0.1, 0.34)], at=(x, y + 7.1, z), segments=14, reflectance=SHINE)
    s.lathe("Steel", STEEL, [(0, 0), (0.16, 0), (0.12, 0.35), (0, 0.35)], at=(x, y - 0.0, z), segments=12, reflectance=SHINE)
    for f in (-1, 0, 1):
        s.mesh("Steel", STEEL, sweep_mesh([(x, y + 7.35, z), (x + 0.3 * f, y + 7.55, z), (x + 0.36 * f, y + 8.1, z), (x + 0.36 * f, y + 9.0, z)], [0.1, 0.1, 0.085, 0.015], 8, 4), reflectance=SHINE)
    # the shield
    R = rot_x(6) @ rot_y(-10)
    t = vec(1.3, y + 1.75, -1.45)
    out = _heater(3.3)
    s.mesh("Steel", STEEL, _moved(rounded_prism(out, -0.06, 0.1, 0.04).mesh(), R, t), reflectance=SHINE)
    s.mesh("Field", RED, _moved(_flat([(a * 0.88, b * 0.9 - 0.02) for a, b in out], -0.1, 0.0), R, t))
    _crest(s, R, t + R @ vec(0, 0.35, -0.12), 1.7)
    return s


def jouster() -> Sculpt:
    """Sir Rindsworth at the tilt: a mouse knight on a very round armoured hamster, lance level,
    all of it 11 tall and 17 long with the lance, going -Z on a turf base."""
    s = Sculpt()
    s.mesh("Wood", OAK_DARK, extrude_mesh([(2.9 * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), 5.4 * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], 0, 0.55, R=PLAN))
    s.mesh("Gold", GOLD, extrude_mesh([(2.96 * math.copysign(abs(math.cos(a)) ** 0.5, math.cos(a)), 5.46 * math.copysign(abs(math.sin(a)) ** 0.5, math.sin(a))) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], 0.4, 0.5, R=PLAN), reflectance=SHINE)
    turf = intersect(displace(ellipsoid((0, 0.35, 0), (3.0, 0.55, 5.6)), bumps(1.4, 4), 0.1), half_space((0, 0.5, 0), (0, -1, 0)))
    s.add("Turf", (104, 150, 70), turf, h=0.14, tol=0.03, tris=900)
    # the hamster
    body = blend([ellipsoid((0, 3.2, 0.9), (2.0, 1.95, 2.6)), ellipsoid((0, 3.5, -0.9), (1.75, 1.75, 1.7)), ellipsoid((0, 4.0, -2.6), (1.35, 1.3, 1.3)), ellipsoid((0, 3.55, -3.35), (1.05, 0.82, 0.85))], 0.6)
    legs = []
    for sx in (-1, 1):
        legs += [round_cone((sx * 1.05, 2.3, -1.2), (sx * 1.15, 1.35, -2.4), 0.62, 0.42), round_cone((sx * 1.15, 1.35, -2.4), (sx * 1.15, 1.0, -3.1), 0.4, 0.34)]
        legs += [round_cone((sx * 1.3, 2.2, 1.9), (sx * 1.35, 1.1, 2.9), 0.85, 0.46), ellipsoid((sx * 1.35, 0.85, 3.05), (0.48, 0.36, 0.8))]
    coat = blend([body, *legs], 0.3)
    s.add("Fur", FUR, coat, h=0.1, tol=0.018, tris=5200)
    belly = blend([ellipsoid((0, 3.0, -3.55), (0.95, 0.62, 0.75)), ellipsoid((0, 2.3, -1.2), (1.3, 1.1, 1.4))], 0.4)
    s.add("Cream", FUR_LIGHT, on_surface(coat, belly, 0.03, 0.06, 0.05), h=0.09, tol=0.015, tris=1300)
    for sx in (-1, 1):
        s.add("Fur", FUR, ellipsoid((sx * 1.05, 5.15, -2.35), (0.52, 0.55, 0.2), rot_y(-sx * 22)), h=0.06, tol=0.012, tris=420)
        s.add("Pink", PINK, ellipsoid((sx * 1.07, 5.12, -2.48), (0.34, 0.37, 0.13), rot_y(-sx * 22)), h=0.05, tol=0.012, tris=260)
        e = exit_point(coat, (sx * 0.75, 4.35, -3.2), (sx * 0.65, 0.12, -1.0), 3.0, 0.005)
        s.mesh("Eye", (26, 22, 24), sphere_mesh(e, 0.24, tol=0.01), reflectance=0.1)
        s.mesh("Glint", (255, 255, 255), sphere_mesh(vec(*e) + vec(-sx * 0.02, 0.1, -0.19), 0.07, tol=0.015))
        s.add("Pink", PINK, blend([ellipsoid((sx * 1.15 + f, 0.92, -3.42), (0.12, 0.12, 0.26)) for f in (-0.2, 0, 0.2)], 0.04), h=0.04, tris=260)
        for f in (-1, 0, 1):
            s.mesh("Whisker", (90, 70, 60), sweep_mesh([(sx * 0.35, 3.72 + 0.05 * f, -4.12), (sx * 0.95, 3.8 + 0.2 * f, -4.35), (sx * 1.5, 3.76 + 0.34 * f, -4.15)], 0.018, 5, 3))
    s.add("Pink", PINK, ellipsoid((0, 3.88, -4.24), (0.17, 0.13, 0.12)), h=0.03, tris=200)
    s.mesh("Teeth", (252, 248, 232), merge([extrude_mesh([(x - 0.09, -0.16), (x + 0.09, -0.16), (x + 0.09, 0.16), (x - 0.09, 0.16)], -0.05, 0.05, t=(0, 3.3, -4.08)) for x in (-0.11, 0.11)]))
    # its armour: a face plate with a spike, a coat of red and cream quarters
    plate = on_surface(coat, blend([ellipsoid((0, 4.75, -3.35), (0.62, 0.95, 0.95))], 0.1), 0.09, 0.05, 0.03)
    s.add("Steel", STEEL, plate, h=0.05, tol=0.01, tris=900, reflectance=SHINE)
    spike = exit_point(coat, (0, 4.6, -2.8), (0, 0.55, -1.0), 3.0, 0.005)
    s.mesh("Gold", GOLD, sweep_mesh([vec(*spike), vec(*spike) + vec(0, 0.4, -0.35), vec(*spike) + vec(0, 0.85, -0.75)], [0.2, 0.13, 0.02], 10, 2), reflectance=SHINE)
    for part, colour, region_ in (
        ("Field", RED, blend([ellipsoid((0, 3.6, 1.9), (3.0, 2.6, 1.75))], 0.1)),
        ("FieldB", (246, 232, 196), blend([ellipsoid((0, 3.4, -0.75), (3.0, 2.3, 0.85))], 0.1)),
    ):
        keep = intersect(region_, half_space((0, 1.9, 0), (0, -1, 0)))
        s.add(part, colour, on_surface(coat, keep, 0.12, 0.05, 0.03), h=0.09, tol=0.014, tris=2200)
    # saddle
    s.add("Leather", (112, 62, 40), blend([ellipsoid((0, 5.05, 0.6), (0.95, 0.3, 1.2)), ellipsoid((0, 5.5, 1.6), (0.8, 0.55, 0.22)), ellipsoid((0, 5.4, -0.45), (0.5, 0.5, 0.2))], 0.15), h=0.06, tol=0.012, tris=900)
    # the rider
    J = {
        "hip": (0, 5.7, 0.7), "chest": (0, 7.1, 0.45), "head": (0, 8.95, 0.05), "head_turn": rot_x(-4), "turn": rot_x(-8),
        "shoulder": {-1: (-1.12, 7.65, 0.4), 1: (1.12, 7.65, 0.4)},
        "elbow": {-1: (-1.75, 6.6, 0.75), 1: (1.7, 6.6, 0.05)},
        "wrist": {-1: (-1.72, 6.5, -0.35), 1: (0.75, 6.25, -0.85)},
        "thigh": {-1: (-0.7, 5.75, 0.55), 1: (0.7, 5.75, 0.55)},
        "knee": {-1: (-2.05, 4.95, -0.6), 1: (2.05, 4.95, -0.6)},
        "ankle": {-1: (-2.35, 3.35, -0.2), 1: (2.35, 3.35, -0.2)},
        "toe": {-1: (-2.45, 3.35, -1.3), 1: (2.45, 3.35, -1.3)},
        "tail": [vec(0, 5.6, 1.6), vec(0.2, 5.5, 2.6), vec(0.9, 5.9, 3.2), vec(1.0, 6.7, 3.6)],
    }
    _armour(s, J, tabard=(250, 206, 70))
    _gauntlet(s, (-1.72, 6.5, -0.42), (0.1, 0.1, -1), (-1, 0.1, 0), "R", 80)
    _gauntlet(s, (0.72, 6.23, -0.9), (-0.5, -0.2, -1), (0.3, 1, 0), "L", 75)
    # lance, painted in a spiral
    a, b = vec(-1.6, 6.45, 3.4), vec(-1.25, 6.75, -9.2)
    s.mesh("LanceWhite", (246, 236, 214), sweep_mesh([a, a + (b - a) * 0.35, b], [0.15, 0.2, 0.09], 12, 3))
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, vec(0, 1, 0))
    u /= np.linalg.norm(u)
    v = np.cross(u, d)
    turns = []
    for k in range(64):
        t = 0.02 + 0.95 * k / 63
        r = float(np.interp(t, [0, 0.35, 1], [0.15, 0.2, 0.09]))
        q = 2 * math.pi * 7 * t
        turns.append(a + (b - a) * t + (u * math.cos(q) + v * math.sin(q)) * (r - 0.01))
    s.mesh("Field", RED, sweep_mesh(turns, 0.055, 5, 1))
    grip = a + (b - a) * 0.36
    s.mesh("Steel", STEEL, lathe_mesh([(0.16, 0.0), (0.55, -0.12), (0.6, -0.05), (0.22, 0.75), (0.16, 0.75)], 20, _along(vec(0, 0, 0), d), grip, 35.0), reflectance=SHINE)
    s.mesh("Gold", GOLD, lathe_mesh([(0.0, -0.05), (0.13, -0.02), (0.24, 0.16), (0.12, 0.3), (0, 0.3)], 14, _along(vec(0, 0, 0), d), b - d * 0.1, 35.0), reflectance=SHINE)
    # reins
    for sx in (-1, 1):
        s.mesh("Leather", (112, 62, 40), sweep_mesh([(0.55 + 0.1 * sx, 6.05, -1.15), (sx * 0.8, 5.2, -2.1), (sx * 1.12, 4.1, -3.35)], 0.05, 6, 4))
    return s


# ------------------------------------------------------------------ the round table


def cheese_table() -> Sculpt:
    """The Round Table: a wheel of Emmental 14 across and 3.1 high on a carved oak ring, a slice
    missing (front), and the sword Excalibrie stuck fast in the middle. Anchor: Plaque."""
    s = Sculpt()
    R = 7.0
    s.lathe("Oak", OAK_DARK, [(0, 0), (5.2, 0), (5.2, 0.3), (4.8, 0.5), (4.6, 0.9), (5.4, 1.15), (6.3, 1.25), (6.3, 1.45), (0, 1.45)], segments=48)
    for k in range(12):
        q = rot_y(30 * k)
        s.mesh("OakLight", OAK_LIGHT, extrude_mesh([(-0.35, 0.05), (0.35, 0.05), (0.42, 1.2), (-0.42, 1.2)], -5.35, -4.7, R=q))
    wheel = Solid.of(lathe_mesh([(0, 1.45), (R - 0.3, 1.45), (R, 1.8), (R, 2.75), (R - 0.3, 3.1), (0, 3.1)], 72, None, (0, 0, 0), 30.0))
    a0, a1 = -100, -80
    slice_ = extrude_mesh([(0, 0)] + [(9 * math.cos(math.radians(a)), 9 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 6)], 1.3, 3.4, R=PLAN)
    # (plan outlines are (x, -z), so the gap opens toward +Z; it is turned to the front below)
    wheel = wheel - Solid.of(slice_)
    rng = np.random.default_rng(12)
    holes = []
    for _ in range(26):
        q, r = rng.uniform(0, 2 * math.pi), math.sqrt(rng.uniform(0.12, 0.8)) * R
        holes.append(Solid.of(sphere_mesh((r * math.cos(q), 3.12, r * math.sin(q)), float(rng.uniform(0.2, 0.55)), tol=0.04)))
    for _ in range(16):
        q = rng.uniform(0, 2 * math.pi)
        holes.append(Solid.of(sphere_mesh((R * math.cos(q), rng.uniform(2.0, 2.65), R * math.sin(q)), float(rng.uniform(0.14, 0.3)), tol=0.04)))
    wheel = wheel - Solid.union_all(holes)
    s.mesh("Cheese", (255, 212, 92), _moved(wheel.mesh(), rot_y(180), (0, 0, 0)))
    # Excalibrie
    c = vec(0.0, 3.05, 0.9)
    T = rot_z(7) @ rot_x(5)
    blade = [(-0.34, 0), (0, -0.07), (0.34, 0), (0, 0.07)]
    s.mesh("Steel", STEEL, _moved(extrude_mesh(blade, -0.6, 3.3, R=PLAN), T @ rot_y(20), c), reflectance=0.3)
    s.mesh("Gold", GOLD, _moved(sweep_mesh([(-1.15, 3.55, 0), (-0.6, 3.32, 0), (0, 3.36, 0), (0.6, 3.32, 0), (1.15, 3.55, 0)], [0.12, 0.13, 0.17, 0.13, 0.12], 9, 4), T @ rot_y(20), c), reflectance=SHINE)
    s.mesh("Leather", (112, 40, 44), _moved(sweep_mesh([(0, 3.4, 0), (0, 4.55, 0)], 0.14, 10, 1), T @ rot_y(20), c))
    for y in (3.7, 4.0, 4.3):
        s.mesh("Gold", GOLD, _moved(sweep_mesh([(0.15 * math.cos(q), y + 0.02 * q, 0.15 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 9)], 0.025, 5, 1), T @ rot_y(20), c), reflectance=SHINE)
    s.mesh("Gold", GOLD, _moved(extrude_mesh([(-0.4, 4.55), (0.4, 4.55), (0.4, 5.1)], -0.14, 0.14), T @ rot_y(20), c), reflectance=SHINE)
    # goblets, plates and crumbs round the rim
    cup = [(0, 0), (0.26, 0), (0.26, 0.05), (0.07, 0.12), (0.07, 0.42), (0.26, 0.6), (0.32, 0.98), (0.27, 0.98), (0.2, 0.66), (0, 0.6)]
    for k in range(10):
        a = math.radians(36 * k + 18)
        d = vec(math.sin(a), 0, -math.cos(a))
        side = vec(math.cos(a), 0, math.sin(a))
        p = d * 5.6 + vec(0, 3.1, 0)
        s.lathe("Pewter", STEEL_DARK, [(0, 0), (0.5, 0), (0.72, 0.1), (0.72, 0.14), (0.5, 0.05), (0, 0.05)], at=p, segments=20, reflectance=SHINE)
        if k != 9:  # (it would hang over the missing slice)
            s.mesh("Gold", GOLD, lathe_mesh(cup, 12, None, p + side * 1.0 - d * 0.35, 40.0), reflectance=SHINE)
        if k % 3 == 0:
            s.mesh("Wax", WAX, sphere_mesh(p + vec(0, 0.24, 0), 0.26, tol=0.02))
        elif k % 3 == 1:
            s.mesh("Rind", RIND, extrude_mesh([(-0.35, 0), (0.35, 0), (0.35, 0.3)], -0.14, 0.14, R=rot_y(40 * k), t=p + vec(0, 0.06, 0)))
    s.box("Gold", GOLD, (0, 0.78, -5.42), (1.1, 0.3, 0.05), 0.02, reflectance=SHINE)
    s.anchor("Plaque", (0, 0.78, -5.475), size=(2.05, 0.5))
    return s


def gothic_chair() -> Sculpt:
    """A knight's oak chair, 5.6 tall, its back pointed like a chapel window with a pair of round
    ears; a red cushion. You sit facing -Z."""
    s = Sculpt()
    for sx in (-1, 1):
        s.box("Oak", OAK, (sx * 1.0, 1.0, -0.95), (0.16, 1.0, 0.16), 0.04)
        s.box("Oak", OAK, (sx * 1.0, 1.9, 0.95), (0.16, 1.9, 0.14), 0.04)
        s.box("Oak", OAK, (sx * 1.0, 0.55, 0), (0.1, 0.1, 0.9), 0.02)
        s.box("Oak", OAK, (sx * 1.0, 2.95, -0.1), (0.14, 0.1, 1.05), 0.04)
        s.mesh("OakLight", OAK_LIGHT, sphere_mesh((sx * 1.0, 3.0, -1.1), 0.2, tol=0.03))
        s.box("Oak", OAK, (sx * 1.0, 2.45, -0.95), (0.1, 0.45, 0.1), 0.02)
    s.box("Oak", OAK, (0, 2.0, 0), (1.18, 0.12, 1.1), 0.04)
    s.box("Cushion", RED, (0, 2.24, -0.05), (0.98, 0.17, 0.95), 0.14, tol=0.02)

    def ogive(w, y0, y1, n=9):
        h = y1 - y0
        r = (w * w + h * h) / (2 * w)
        right = []
        for k in range(n):
            y = h * k / (n - 1)
            right.append((w - r + math.sqrt(max(r * r - y * y, 0)), y0 + y))
        return right

    side = ogive(1.12, 3.7, 5.35)
    outer = [(1.12, 2.1)] + side + [(-x, y) for x, y in side[::-1][1:]] + [(-1.12, 2.1)]
    side2 = ogive(0.32, 3.9, 4.55, 6)
    holes = []
    for x in (-0.44, 0.44):
        holes.append([(x + 0.32, 2.85)] + [(x + a, b) for a, b in side2] + [(x - a, b) for a, b in side2[::-1][1:]] + [(x - 0.32, 2.85)])
    s.mesh("Oak", OAK, extrude_mesh(outer, 0.82, 1.02, holes))
    for x in (-0.62, 0.62):
        s.lathe("Oak", OAK, [(0, -0.1), (0.36, -0.1), (0.42, 0), (0.36, 0.1), (0, 0.1)], at=(x, 5.35, 0.92), R=rot_x(90), segments=18)
    s.lathe("Cheese", CHEESE, [(0, -0.05), (0.2, -0.05), (0.2, 0.05), (0, 0.05)], at=(0, 4.85, 0.8), R=rot_x(90), segments=14)
    return s


def throne() -> Sculpt:
    """King Cheddar's throne, 9.6 tall on a stepped base 8 wide: gilded oak, red velvet, mouse
    heads on the arms, and a crown over the top. Faces -Z."""
    s = Sculpt()
    for k in range(2):
        s.box("Stone", (150, 146, 140), (0, 0.25 + 0.5 * k, -0.3 + 0.35 * k), (4.0 - 0.7 * k, 0.25, 3.4 - 0.7 * k), 0.05)
    s.box("Carpet", RED, (0, 0.53, -2.7), (1.3, 0.025, 1.0), 0.0)
    s.box("Carpet", RED, (0, 1.03, -0.9), (1.3, 0.025, 1.5), 0.0)
    y = 1.0
    s.box("Oak", OAK_DARK, (0, y + 1.0, 0.4), (1.7, 1.0, 1.5), 0.08)
    for x in (-0.95, 0, 0.95):
        s.box("Gold", GOLD, (x, y + 1.0, -1.12), (0.36, 0.62, 0.05), 0.02, reflectance=SHINE)
        s.box("Velvet", RED, (x, y + 1.0, -1.15), (0.27, 0.52, 0.05), 0.02)
    s.box("Velvet", RED, (0, y + 2.15, 0.25), (1.42, 0.24, 1.3), 0.2, tol=0.02)
    back = [(-1.75, y + 2.0), (1.75, y + 2.0), (1.75, y + 6.3), (1.2, y + 7.0), (0.65, y + 7.25), (0, y + 7.6), (-0.65, y + 7.25), (-1.2, y + 7.0), (-1.75, y + 6.3)]
    s.mesh("Oak", OAK_DARK, extrude_mesh(back, 1.35, 1.8))
    s.mesh("Gold", GOLD, extrude_mesh([(a * 0.96, y + 4.7 + (b - y - 4.7) * 0.965) for a, b in back], 1.22, 1.5, [[(a * 0.8, y + 4.7 + (b - y - 4.7) * 0.82) for a, b in back]]), reflectance=SHINE)
    s.mesh("Velvet", RED, extrude_mesh([(a * 0.82, y + 4.7 + (b - y - 4.7) * 0.84) for a, b in back], 1.28, 1.45))
    for i in range(3):
        for j in range(4):
            s.mesh("Gold", GOLD, sphere_mesh((-0.8 + 0.8 * i + (0.4 if j % 2 else 0) - 0.2, y + 3.3 + 0.85 * j, 1.27), 0.09, tol=0.03), reflectance=SHINE)
    for sx in (-1, 1):
        s.box("Oak", OAK_DARK, (sx * 1.72, y + 2.5, 0.2), (0.24, 0.9, 1.35), 0.05)
        s.box("Gold", GOLD, (sx * 1.72, y + 3.5, 0.1), (0.3, 0.14, 1.45), 0.08, reflectance=SHINE)
        mouse = blend([ellipsoid((sx * 1.72, y + 3.72, -1.4), (0.42, 0.4, 0.42)), round_cone((sx * 1.72, y + 3.64, -1.65), (sx * 1.72, y + 3.58, -2.15), 0.24, 0.1)] + [ellipsoid((sx * 1.72 + e * 0.38, y + 4.12, -1.3), (0.28, 0.28, 0.1)) for e in (-1, 1)], 0.08)
        s.add("Gold", GOLD, mouse, h=0.045, tol=0.01, tris=900, reflectance=SHINE)
        s.lathe("Gold", GOLD, [(0, 0), (0.3, 0), (0.34, 0.2), (0.2, 0.4), (0.3, 0.75), (0.16, 1.05), (0, 1.15)], at=(sx * 1.62, y + 6.4, 1.58), segments=16, reflectance=SHINE)
    # crown
    rows = []
    for j in range(2):
        rows.append([vec(1.0 * math.cos(a), y + 7.75 + (0 if j == 0 else 0.45 + (0.55 if k % 4 == 0 else (0 if k % 4 == 2 else 0.2))), 1.5 + 0.5 * math.sin(a)) for k, a in enumerate(np.linspace(0, 2 * math.pi, 32, endpoint=False))])
    s.mesh("Gold", GOLD, sheet_mesh(np.array(rows), 0.07, closed_u=True, flip=True), reflectance=SHINE)
    s.add("Velvet", RED, ellipsoid((0, y + 8.05, 1.5), (0.88, 0.5, 0.42)), h=0.08, tris=300)
    for k in range(5):
        a = math.pi + math.pi * k / 4
        s.mesh("Gem", BLUE if k % 2 else (60, 150, 110), sphere_mesh((1.02 * math.cos(a), y + 7.98, 1.5 + 0.52 * math.sin(a)), 0.12, tol=0.02), reflectance=0.1)
    return s


# ------------------------------------------------------------------ the trebucheese


def trebuchet() -> Sculpt:
    """The Trebucheese, 13 tall and 13 long, loaded: a wheel of cheese in the sling, a crate of
    very old cheeses for a counterweight. It throws toward -Z."""
    s = Sculpt()

    def beam(a, b, w, t=None, part="Oak", colour=OAK):
        a, b = vec(a), vec(b)
        L = float(np.linalg.norm(b - a))
        s.box(part, colour, (a + b) / 2, (w, L / 2, t or w), 0.05, _along(a, b))

    for sx in (-1, 1):
        x = sx * 1.9
        beam((x, 0.35, -5.6), (x, 0.35, 5.6), 0.35)
        beam((x, 0.6, -3.6), (x * 0.72, 9.3, 0), 0.26)
        beam((x, 0.6, 3.6), (x * 0.72, 9.3, 0), 0.26)
        beam((x, 0.6, 0), (x * 0.72, 9.1, 0), 0.22)
        beam((x * 0.88, 4.6, -2.0), (x * 0.88, 4.6, 2.0), 0.16, part="OakLight", colour=OAK_LIGHT)
        s.box("Iron", IRON, (x * 0.72, 9.35, 0), (0.34, 0.42, 0.42), 0.05)
        for z in (-3.55, 3.55):
            s.box("Iron", IRON, (x, 0.62, z), (0.38, 0.22, 0.5), 0.04)
        for z in (-4.6, 4.6):  # wheels
            s.cyl("Oak", OAK_DARK, (sx * 2.35, 0.95, z), (sx * 2.7, 0.95, z), 0.95, 0.05, tol=0.02)
            s.ring("Iron", IRON, (sx * 2.52, 0.95, z), 0.96, 0.08, R=rot_z(90), tol=0.03)
            s.cyl("Iron", IRON, (sx * 2.2, 0.95, z), (sx * 2.85, 0.95, z), 0.22, 0.03, tol=0.02)
            for k in range(4):
                q = rot_x(45 * k)
                s.box("OakLight", OAK_LIGHT, (sx * 2.72, 0.95, z), (0.04, 0.8, 0.1), 0.0, q)
    for z in (-5.2, -2.4, 2.4, 5.2):
        s.box("Oak", OAK, (0, 0.35, z), (1.7, 0.26, 0.26), 0.04)
    s.cyl("Iron", IRON, (-1.75, 9.35, 0), (1.75, 9.35, 0), 0.2, 0.03, tol=0.02)
    # the arm, cocked back: long end down at the rear, weight up in front
    a, b = vec(0, 12.1, -2.3), vec(0, 2.6, 5.6)
    pivot = vec(0, 9.35, 0)
    beam(pivot, a, 0.3, 0.38)
    s.mesh("Oak", OAK, sweep_mesh([pivot, (pivot + b) / 2, b], [0.36, 0.28, 0.18], 8, 2))
    for f in (0.15, 0.35, 0.55, 0.75):
        c = pivot + (b - pivot) * f
        d = (b - pivot) / np.linalg.norm(b - pivot)
        s.mesh("Rope", ROPE, sweep_mesh([c - d * 0.18, c + d * 0.18], float(np.interp(f, [0, 1], [0.42, 0.24])), 10, 1))
    # counterweight box of cheeses
    s.cyl("Iron", IRON, a + vec(-0.75, 0, 0), a + vec(0.75, 0, 0), 0.12, 0.02, tol=0.02)
    for sx in (-1, 1):
        beam(a + vec(sx * 0.65, 0.1, 0), a + vec(sx * 0.65, -2.0, 0), 0.09, part="Iron", colour=IRON)
    c = a + vec(0, -2.9, 0)
    s.mesh("OakLight", OAK_LIGHT, extrude_mesh([(-1.15, -1.0), (1.15, -1.0), (1.15, 1.0), (-1.15, 1.0)], -0.9, 0.8, [[(-1.0, -0.86), (1.0, -0.86), (1.0, 0.86), (-1.0, 0.86)]], R=PLAN, t=c))
    s.box("OakLight", OAK_LIGHT, c + vec(0, -0.85, 0), (1.1, 0.08, 0.95), 0.0)
    for z in (-1.02, 1.02):
        s.box("Iron", IRON, c + vec(0, 0.45, z), (1.18, 0.1, 0.04), 0.0)
        s.box("Iron", IRON, c + vec(0, -0.55, z), (1.18, 0.1, 0.04), 0.0)
    for k, (dx, dz, r, colour, part) in enumerate(((-0.5, -0.4, 0.55, WAX, "Wax"), (0.5, -0.35, 0.52, (150, 170, 120), "Mouldy"), (0.0, 0.45, 0.56, CHEESE, "Cheese"), (0.45, 0.4, 0.4, (90, 110, 150), "Blue"))):
        s.lathe(part, colour, [(0, -0.3), (r - 0.08, -0.3), (r, -0.2), (r, 0.2), (r - 0.08, 0.3), (0, 0.3)], at=c + vec(dx, 0.75 + 0.14 * (k % 2), dz), R=rot_x(15 * (k - 1)) @ rot_z(12 * (k % 3 - 1)), segments=22)
    # sling and shot in the trough
    s.box("Oak", OAK_LIGHT, (0, 0.72, 1.4), (0.75, 0.08, 3.4), 0.03)
    for sx in (-1, 1):
        s.box("Oak", OAK_LIGHT, (sx * 0.72, 0.92, 1.4), (0.06, 0.22, 3.4), 0.02)
        s.mesh("Rope", ROPE, sweep_mesh([b + vec(0, -0.1, 0), (sx * 0.4, 1.5, 4.2), (sx * 0.55, 1.35, 2.2), (sx * 0.62, 1.3, 1.0)], 0.06, 6, 5))
    s.add("Leather", (112, 62, 40), intersect(shell(ellipsoid((0, 1.65, 0.1), (0.95, 0.85, 1.0)), 0.08), half_space((0, 1.35, 0), (0, 1, 0))), h=0.07, tol=0.02, tris=600)
    s.lathe("Shot", CHEESE, [(0, -0.42), (0.72, -0.42), (0.85, -0.3), (0.85, 0.3), (0.72, 0.42), (0, 0.42)], at=(0, 1.72, 0.1), R=rot_z(78), segments=30)
    s.mesh("Rind", RIND, merge([sphere_mesh((0.4, 1.95 + 0.2 * k, -0.25 + 0.3 * k), 0.13, tol=0.03) for k in range(3)]))
    # windlass
    s.cyl("OakLight", OAK_LIGHT, (-1.7, 1.75, 4.4), (1.7, 1.75, 4.4), 0.3, 0.03, tol=0.02)
    s.mesh("Rope", ROPE, sweep_mesh([(-0.45 + 0.9 * t, 1.75 + 0.36 * math.sin(2 * math.pi * 7 * t), 4.4 + 0.36 * math.cos(2 * math.pi * 7 * t)) for t in np.linspace(0, 1, 60)], 0.07, 5, 1))
    for sx in (-1, 1):
        s.box("Oak", OAK, (sx * 1.75, 1.2, 4.4), (0.14, 0.85, 0.3), 0.03)
        for k in range(2):
            s.box("Oak", OAK, (sx * 2.02, 1.75, 4.4), (0.07, 1.05, 0.09), 0.02, rot_x(45 + 90 * k))
    return s


# ------------------------------------------------------------------ on the walls


def shield_trophy() -> Sculpt:
    """A shield over two crossed cheese forks and swords, 6 across and 6 tall, for a wall. The
    Field and Chief parts are recoloured per shield."""
    s = Sculpt()
    for sx in (-1, 1):
        R = rot_z(sx * 45)

        def put(m, R=R):
            return _moved(m, R, (0, 0, -0.18))

        s.mesh("Wood", OAK_DARK, put(sweep_mesh([(0, -3.4, 0), (0, 2.6, 0)], 0.09, 8, 1)))
        for f in (-1, 0, 1):
            s.mesh("Steel", STEEL, put(sweep_mesh([(0, 2.55, 0), (0.24 * f, 2.75, 0), (0.28 * f, 3.1, 0), (0.28 * f, 3.75, 0)], [0.08, 0.08, 0.07, 0.015], 7, 3)), reflectance=SHINE)
        s.mesh("Gold", GOLD, put(lathe_mesh([(0, -0.1), (0.17, 0), (0.17, 0.12), (0, 0.24)], 12, None, (0, 2.42, 0), 40.0)), reflectance=SHINE)
    out = _heater(4.2)
    s.mesh("Steel", STEEL, rounded_prism(out, -0.62, -0.36, 0.07).mesh(), reflectance=SHINE)
    s.mesh("Field", RED, _flat([(a * 0.89, b * 0.905 - 0.02) for a, b in out], -0.68, -0.5))
    chief = [(-1.55, 0.95), (1.55, 0.95), (1.55, 1.68), (-1.55, 1.68)]
    s.mesh("Chief", (250, 206, 70), _flat(chief, -0.71, -0.5))
    _crest(s, rot_y(0), vec(0, -0.12, -0.72), 1.9)
    for x in (-1.0, 0.0, 1.0):
        s.mesh("Rivet", STEEL_DARK, sphere_mesh((x, 1.32, -0.7), 0.13, tol=0.02), reflectance=SHINE)
    return s


def weapon_rack() -> Sculpt:
    """An oak rack 9 wide and 6.6 tall against the wall: swords, a mace like a cheese grater, a
    pizza wheel, an axe, a morning star that is an olive on a chain. Back at z = 0."""
    s = Sculpt()
    for sx in (-1, 1):
        s.box("Oak", OAK, (sx * 4.3, 3.2, -0.45), (0.22, 3.2, 0.3), 0.05)
        s.box("Oak", OAK, (sx * 4.3, 0.2, -0.7), (0.3, 0.2, 0.7), 0.05)
        s.mesh("Oak", OAK, sphere_mesh((sx * 4.3, 6.55, -0.45), 0.28, tol=0.03))
    for y, d in ((1.0, 0.75), (4.6, 0.5)):
        s.box("OakLight", OAK_LIGHT, (0, y, -0.5), (4.2, 0.16, d / 2 + 0.1), 0.04)
    s.box("OakLight", OAK_LIGHT, (0, 5.9, -0.32), (4.2, 0.42, 0.1), 0.04)
    z = -0.95

    def sword(x, length, guard=GOLD):
        s.mesh("Steel", STEEL, extrude_mesh([(-0.24, 0), (0, -0.05), (0.24, 0), (0, 0.05)], 1.2 + 0.0, 1.2 + length, R=PLAN, t=(x, 0, z)), reflectance=0.3)
        y = 1.2 + length
        s.box("Gold", guard, (x, y + 0.08, z), (0.55, 0.09, 0.1), 0.03, reflectance=SHINE)
        s.cyl("Leather", (112, 40, 44), (x, y + 0.1, z), (x, y + 0.95, z), 0.1, 0.02, tol=0.02)
        s.mesh("Gold", guard, sphere_mesh((x, y + 1.08, z), 0.17, tol=0.02), reflectance=SHINE)

    sword(-3.6, 3.3)
    sword(-2.8, 3.7)
    # grater mace
    x = -1.75
    s.cyl("Wood", OAK_DARK, (x, 1.15, z), (x, 4.2, z), 0.1, 0.02, tol=0.02)
    s.lathe("Steel", STEEL, [(0, 4.1), (0.42, 4.1), (0.5, 4.2), (0.36, 5.4), (0.2, 5.55), (0, 5.55)], at=(x, 0, z), segments=8, crease=20, reflectance=SHINE)
    nubs = []
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        for j in range(4):
            r = 0.46 - 0.035 * j
            nubs.append(sphere_mesh((x + r * math.cos(a), 4.35 + 0.28 * j, z + r * math.sin(a)), 0.06, tol=0.03))
    s.mesh("SteelDark", STEEL_DARK, merge(nubs), reflectance=SHINE)
    # pizza wheel
    x = -0.62
    s.cyl("Wood", OAK_DARK, (x, 1.15, z), (x, 4.0, z), 0.12, 0.02, tol=0.02)
    s.box("Gold", GOLD, (x, 4.25, z), (0.14, 0.42, 0.18), 0.04, reflectance=SHINE)
    s.lathe("Steel", STEEL, [(0, -0.05), (0.8, -0.03), (0.86, 0), (0.8, 0.03), (0, 0.05)], at=(x, 5.0, z), R=rot_x(90), segments=32, reflectance=0.3)
    s.mesh("Gold", GOLD, sphere_mesh((x, 5.0, z - 0.05), 0.14, tol=0.02), reflectance=SHINE)
    # axe
    x = 1.32
    s.cyl("Wood", OAK, (x, 1.15, z), (x, 5.6, z), 0.11, 0.02, tol=0.02)
    for sx in (-1, 1):
        o = [(x + sx * a, b) for a, b in ((0.05, 4.6), (0.55, 4.25), (0.95, 4.05), (1.08, 4.8), (0.95, 5.55), (0.55, 5.35), (0.05, 5.0))]
        s.mesh("Steel", STEEL, _flat(o, z - 0.05, z + 0.05), reflectance=SHINE)
    # the olive morning star
    x = 2.78
    s.cyl("Wood", OAK_DARK, (x, 1.15, z), (x, 4.9, z), 0.11, 0.02, tol=0.02)
    s.lathe("Iron", IRON, [(0, 4.8), (0.18, 4.85), (0.18, 5.1), (0, 5.2)], at=(x, 0, z), segments=12)
    links = [(x + 0.05, 5.15), (x + 0.3, 5.3), (x + 0.58, 5.2), (x + 0.72, 4.9), (x + 0.76, 4.55)]
    for k, (a, b) in enumerate(links):
        s.ring("Iron", IRON, (a, b, z), 0.13, 0.035, R=rot_z(40 * k) @ rot_x(90 * (k % 2)), tol=0.02)
    s.add("Olive", (122, 146, 60), ellipsoid((x + 0.78, 3.95, z), (0.46, 0.5, 0.46)), h=0.04, tol=0.01, tris=500)
    s.mesh("Pimento", WAX, sphere_mesh((x + 0.78, 3.95, z - 0.42), 0.14, tol=0.02))
    spikes = []
    for d in ((1, 0, 0), (-1, 0, 0), (0, -1, 0), (0.7, 0.7, 0), (-0.7, 0.7, 0), (0.7, -0.6, -0.4), (-0.7, -0.6, -0.4), (0, 0.7, -0.7)):
        d = vec(d) / np.linalg.norm(d)
        c = vec(x + 0.78, 3.95, z) + d * 0.42
        spikes.append(sweep_mesh([c, c + d * 0.34], [0.1, 0.01], 7, 1))
    s.mesh("Iron", IRON, merge(spikes))
    return s


def stained_glass() -> Sculpt:
    """The Armoury's north window, filling an opening 10 wide and 11 tall in a wall 1 thick: a
    pointed arch of coloured glass in which a mouse in armour holds up the Holy Grater. The origin
    is the middle of the opening's bottom edge; the room is toward -Z."""
    s = Sculpt()
    HW, H = 5.0, 11.0

    def arch(hw, y0, spring, top, n=10):
        h = top - spring
        r = (hw * hw + h * h) / (2 * hw)
        right = [(hw - r + math.sqrt(max(r * r - (h * k / (n - 1)) ** 2, 0)), spring + h * k / (n - 1)) for k in range(n)]
        return [(-hw, y0), (hw, y0)] + right + [(-x, y) for x, y in right[::-1][1:]]

    opening = [(-HW, 0), (HW, 0), (HW, H), (-HW, H)]
    glass = arch(4.3, 0.55, 5.6, 10.5)
    # stone filling the square opening round the arch, a moulded casing, a sill
    s.mesh("Fill", (150, 146, 140), extrude_mesh(opening, -0.51, 0.51, [glass]))
    s.mesh("Stone", (206, 198, 180), extrude_mesh(arch(4.75, 0.2, 5.6, 10.95), -0.72, -0.48, [glass]))
    s.mesh("Stone", (206, 198, 180), extrude_mesh(arch(4.75, 0.2, 5.6, 10.95), 0.48, 0.72, [glass]))
    s.box("Stone", (206, 198, 180), (0, 0.22, -0.55), (5.2, 0.22, 0.45), 0.05)
    s.box("Stone", (206, 198, 180), (0, 0.22, 0.6), (5.2, 0.22, 0.4), 0.05)

    # the panes: every piece is cut to the arch, so nothing sticks out
    frame_ = Solid.of(extrude_mesh(glass, -0.06, 0.06))
    left = frame_
    panes: list[tuple[str, tuple, list]] = []

    def cutout(outlines, z=0.2):
        return Solid.union_all([Solid.of(_flat(o, -z, z)) for o in outlines])

    def poly(*pts):
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
        return list(pts) if area > 0 else list(pts[::-1])

    def limb(x0, y0, x1, y1, r0, r1=None):
        r1 = r0 if r1 is None else r1
        d = np.array([x1 - x0, y1 - y0], dtype=float)
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        a, b = np.array([x0, y0]), np.array([x1, y1])
        return poly(tuple(a - n * r0), tuple(b - n * r1), tuple(b + n * r1), tuple(a + n * r0))

    # the knight, then what is round him; each takes its glass out of what is left
    panes += [
        ("GlassGold", (255, 206, 80), [_disc(0, 7.15, 1.75, 30)]),  # (halo; the head is cut from it first)
    ]
    figure = [
        ("GlassInk", (40, 40, 56), [_disc(-0.32, 7.3, 0.11, 10), _disc(0.32, 7.3, 0.11, 10), _disc(0, 6.72, 0.13, 10)]),
        ("GlassSilver", (206, 216, 232), [_disc(0, 7.05, 0.8, 24)]),
        ("GlassRose", (240, 150, 150), [_disc(-0.85, 7.85, 0.32, 16), _disc(0.85, 7.85, 0.32, 16)]),
        ("GlassSteel", (150, 164, 192), [_disc(-0.85, 7.85, 0.55, 20), _disc(0.85, 7.85, 0.55, 20)]),
        ("GlassCheese", (255, 190, 50), [poly((-0.42, 4.35), (0.42, 4.35), (0.42, 5.0))]),
        ("GlassRed", (214, 40, 52), [poly((-1.0, 5.95), (1.0, 5.95), (0.85, 3.9), (1.35, 2.5), (-1.35, 2.5), (-0.85, 3.9))]),
        ("GlassWhite", (244, 246, 250), [poly((2.0, 7.0), (2.7, 7.0), (2.55, 8.7), (2.15, 8.7)), limb(2.35, 8.7, 2.35, 9.0, 0.16)]),
        ("GlassSteel", (150, 164, 192), [limb(0.85, 5.6, 1.7, 5.4, 0.34, 0.27), limb(1.65, 5.35, 2.3, 6.95, 0.27, 0.2), limb(-0.85, 5.6, -1.75, 4.7, 0.34, 0.27), limb(-1.75, 4.75, -1.95, 3.7, 0.27, 0.2), limb(-0.6, 2.55, -0.7, 1.35, 0.42, 0.3), limb(0.6, 2.55, 0.7, 1.35, 0.42, 0.3)]),
        ("GlassBlue", (52, 96, 190), [poly((-3.0, 4.4), (-1.6, 4.4), (-1.6, 3.2), (-2.3, 2.0), (-3.0, 3.2))]),
        ("GlassGreen", (70, 150, 80), [poly((-4.4, 0.4), (4.4, 0.4), (4.4, 1.3), (2.2, 1.7), (0, 1.35), (-2.4, 1.75), (-4.4, 1.35))]),
    ]
    for name, colour, outlines in figure + panes:
        shape = cutout(outlines)
        piece = left & shape
        left = left - cutout(outlines)
        if not piece.empty():
            s.mesh(name, colour, piece.mesh())
    # rays of sky behind, in three blues
    c = np.array([0.0, 7.15])
    n = 18
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        ray = poly(tuple(c), tuple(c + 14 * np.array([math.cos(a0), math.sin(a0)])), tuple(c + 14 * np.array([math.cos(a1), math.sin(a1)])))
        name, colour = (("SkyA", (74, 132, 214)), ("SkyB", (40, 84, 170)), ("SkyC", (120, 176, 226)))[k % 3]
        piece = left & cutout([ray])
        if not piece.empty():
            s.mesh(name, colour, piece.mesh())
    # leading
    lead = []

    def came(pts, r=0.1):
        lead.append(sweep_mesh([(x, y, 0) for x, y in pts], r, 6, 1))

    def loop(o, r=0.1):
        came([*o, o[0]], r)

    for _, _, outlines in figure[3:] + panes + figure[1:2]:
        for o in outlines:
            loop([(min(4.3, max(-4.3, x)), max(0.55, y)) for x, y in o])
    for k in range(n):
        a = 2 * math.pi * k / n
        d = np.array([math.cos(a), math.sin(a)])
        r1 = 1.75
        lo, hi = r1, 14.0
        poly_ = np.array(glass)
        for _ in range(28):  # out to the arch
            mid = (lo + hi) / 2
            q = c + d * mid
            inside = False
            j = len(poly_) - 1
            for i in range(len(poly_)):
                if (poly_[i][1] > q[1]) != (poly_[j][1] > q[1]) and q[0] < (poly_[j][0] - poly_[i][0]) * (q[1] - poly_[i][1]) / (poly_[j][1] - poly_[i][1]) + poly_[i][0]:
                    inside = not inside
                j = i
            lo, hi = (mid, hi) if inside else (lo, mid)
        if d[1] < -0.55:
            continue  # behind the knight
        came([tuple(c + d * r1), tuple(c + d * lo)])
    for y in (3.4, 5.6, 9.2):
        lead.append(sweep_mesh([(-4.3 if y < 6 else -2.2, y, 0.09), (4.3 if y < 6 else 2.2, y, 0.09)], 0.06, 6, 1))
    s.mesh("Lead", (48, 48, 56), merge(lead))
    return s


# ------------------------------------------------------------------ overhead


def hammer_beam() -> Sculpt:
    """An oak roof truss spanning 45 along X under a flat ceiling (y = 0 is the ceiling): a tie
    beam, posts and curved braces off stone corbels, with a carved mouse at each hammer's end."""
    s = Sculpt()
    half = 22.5
    s.box("Oak", OAK_DARK, (0, -0.45, 0), (half, 0.45, 0.42), 0.04)
    for sx in (-1, 1):
        s.box("Oak", OAK_DARK, (sx * (half - 0.35), -3.0, 0), (0.35, 2.6, 0.38), 0.04)
        s.box("Oak", OAK, (sx * (half - 2.9), -3.1, 0), (2.9, 0.34, 0.36), 0.05)
        s.box("Oak", OAK_DARK, (sx * (half - 5.4), -1.9, 0), (0.28, 1.1, 0.3), 0.04)
        for x0, y0, x1, y1 in ((half - 0.6, -6.2, half - 5.2, -3.4), (half - 5.7, -3.1, half - 10.6, -0.85)):
            bend = [(sx * x0, y0, 0), (sx * (x0 * 0.75 + x1 * 0.25 - 0.0), y0 + (y1 - y0) * 0.55, 0), (sx * (x0 * 0.4 + x1 * 0.6), y0 + (y1 - y0) * 0.86, 0), (sx * x1, y1, 0)]
            s.mesh("OakLight", OAK_LIGHT, band_mesh([vec(p) for p in bend], 0.5, 0.5, (0, 0, 1), samples=5))
        prof = [(0, 0), (1.3, 0), (1.3, -0.4), (0.95, -0.7), (0.7, -1.5), (0, -2.0)]
        o = [(sx * (half - a), -5.5 + b) for a, b in prof]
        s.mesh("Stone", (170, 164, 154), extrude_mesh(o if sx < 0 else o[::-1], -0.6, 0.6))
        c = vec(sx * (half - 5.95), -3.1, 0)
        mouse = blend([ellipsoid(c, (0.42, 0.45, 0.42)), round_cone(c + vec(-sx * 0.2, -0.05, 0), c + vec(-sx * 0.75, -0.14, 0), 0.26, 0.1)] + [ellipsoid(c + vec(sx * 0.1, 0.45, e * 0.4), (0.12, 0.32, 0.32)) for e in (-1, 1)], 0.08)
        s.add("Gold", GOLD, mouse, h=0.055, tol=0.014, tris=600, reflectance=SHINE)
    s.lathe("Gold", GOLD, [(0, -0.3), (0.5, -0.12), (0.75, 0), (0, 0)], at=(0, -0.9, 0), segments=20, reflectance=SHINE)
    return s


def candle_wheel() -> Sculpt:
    """A cartwheel hung on four chains with twelve candles round the rim: the origin is on the
    ceiling, the wheel 5.5 below it and 6.4 across. Anchor: Light."""
    s = Sculpt()
    y = -5.5
    s.lathe("Iron", IRON, [(0, -0.35), (0.3, -0.3), (0.45, -0.06), (0.45, 0), (0, 0)], segments=16)
    s.lathe("Oak", OAK_DARK, [(2.75, y - 0.2), (3.15, y - 0.2), (3.15, y + 0.16), (2.75, y + 0.16), (2.75, y - 0.2)], segments=40)
    s.lathe("Iron", IRON, [(3.14, y - 0.13), (3.2, y - 0.13), (3.2, y + 0.09), (3.14, y + 0.09)], segments=40)
    s.lathe("Oak", OAK_DARK, [(0, y - 0.3), (0.45, y - 0.26), (0.5, y), (0.42, y + 0.24), (0, y + 0.28)], segments=18)
    for k in range(6):
        s.box("Oak", OAK_DARK, rot_y(60 * k) @ vec(1.6, y - 0.02, 0), (1.25, 0.1, 0.13), 0.02, rot_y(60 * k))
    links = []
    for k in range(4):
        a = rot_y(90 * k + 45) @ vec(2.95, y + 0.16, 0)
        b = vec(0, -0.3, 0)
        d = b - a
        L = float(np.linalg.norm(d))
        n = 11
        A = _along(a, b)
        for j in range(n):
            c = a + d * ((j + 0.5) / n)
            half = L / n * 0.62
            ring = [c + A @ rot_y(90 * (j % 2)) @ vec(0.075 * math.cos(q), half * math.sin(q), 0) for q in np.linspace(0, 2 * math.pi, 7)]
            links.append(sweep_mesh(ring, 0.028, 4, 1))
    s.mesh("Iron", IRON, merge(links))
    flames = []
    for k in range(12):
        p = rot_y(30 * k + 15) @ vec(2.95, y + 0.16, 0)
        s.lathe("Iron", IRON, [(0, 0), (0.2, 0), (0.3, 0.1), (0.3, 0.14), (0.16, 0.08), (0, 0.08)], at=p, segments=12)
        tall = 0.62 + 0.14 * ((k * 5) % 3)
        s.lathe("Candle", (248, 238, 208), [(0, 0.05), (0.13, 0.05), (0.13, tall - 0.03), (0.1, tall), (0, tall - 0.03)], at=p, segments=10)
        c = p + vec(0, tall + 0.2, 0)
        flames.append(lathe_mesh([(0, -0.17), (0.08, -0.08), (0.085, 0.0), (0.04, 0.16), (0, 0.3)], 8, None, c, 60.0))
    s.mesh("Flame", FLAME, merge(flames), material="Neon")
    s.anchor("Light", (0, y + 1.0, 0), size=(0.4, 0.4))
    return s


def pillory() -> Sculpt:
    """Stocks for cheese thieves: an oak frame 5 wide and 5.6 tall with three holes, a padlock and
    a rotten tomato. You stand behind it (+Z)."""
    s = Sculpt()
    s.box("Oak", OAK_DARK, (0, 0.2, 0), (2.7, 0.2, 1.5), 0.05)
    for sx in (-1, 1):
        s.box("Oak", OAK, (sx * 2.2, 2.9, 0), (0.24, 2.6, 0.26), 0.05)
        s.box("Oak", OAK, (sx * 2.2, 0.9, 0.7), (0.16, 0.9, 0.16), 0.03, rot_x(-38))
    holes = [_disc(0, 0, 0.62, 28), _disc(-1.35, 0, 0.3, 18), _disc(1.35, 0, 0.3, 18)]
    board = Solid.of(extrude_mesh([(-2.45, -0.85), (2.45, -0.85), (2.45, 0.85), (-2.45, 0.85)], -0.18, 0.18))
    board = board - Solid.union_all([Solid.of(extrude_mesh(h, -0.4, 0.4)) for h in holes])
    board = board - Solid.of(extrude_mesh([(-3, -0.02), (3, -0.02), (3, 0.02), (-3, 0.02)], -0.4, 0.4))
    s.mesh("OakLight", OAK_LIGHT, _moved(board.mesh(), np.eye(3), (0, 4.3, -0.36)))
    for sx in (-1, 1):
        for y in (3.75, 4.85):
            s.box("Iron", IRON, (sx * 2.2, y, -0.56), (0.28, 0.1, 0.04), 0.0)
            s.mesh("Iron", IRON, sphere_mesh((sx * 2.2, y, -0.6), 0.08, tol=0.03))
    s.box("Gold", GOLD, (2.62, 4.15, -0.4), (0.2, 0.24, 0.12), 0.05, reflectance=SHINE)
    s.mesh("Iron", IRON, sweep_mesh([(2.5, 4.35, -0.4), (2.5, 4.62, -0.4), (2.74, 4.62, -0.4), (2.74, 4.35, -0.4)], 0.04, 6, 4))
    s.box("Board", (236, 222, 186), (0, 5.55, -0.36), (1.75, 0.32, 0.06), 0.02)
    s.anchor("Sign", (0, 5.55, -0.425), size=(3.3, 0.54))
    for p, r in (((0.9, 3.72, -0.6), 0.2), ((-0.6, 4.98, -0.58), 0.15)):
        s.add("Tomato", (206, 52, 40), displace(ellipsoid(p, (r * 1.4, r * 1.3, r * 0.5)), bumps(5, 2), 0.05), h=0.035, tris=300)
    s.add("Tomato", (206, 52, 40), ellipsoid((1.5, 0.58, -0.9), (0.24, 0.2, 0.24)), h=0.03, tris=300)
    s.add("Leaf", (86, 140, 60), ellipsoid((1.5, 0.78, -0.9), (0.16, 0.03, 0.16)), h=0.02, tris=120)
    return s


MODELS = {
    "MouseKnight": knight,
    "Jouster": jouster,
    "RoundCheeseTable": cheese_table,
    "GothicChair": gothic_chair,
    "CheddarThrone": throne,
    "Trebucheese": trebuchet,
    "ShieldTrophy": shield_trophy,
    "WeaponRack": weapon_rack,
    "StainedGlass": stained_glass,
    "HammerBeam": hammer_beam,
    "CandleWheel": candle_wheel,
    "Pillory": pillory,
}
