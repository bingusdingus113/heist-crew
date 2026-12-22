"""The Night Owl Diner on the street: its chrome-and-enamel front wrapping round a rounded
corner (a stainless skirt with speed lines, a red band between chrome strips, a sill, a long
run of lit windows with chrome mullions, counter stools and pendant lamps inside, a header, a
red fascia with a pink neon tube and a chrome cap), a stainless door with a porthole under a
rounded canopy; and its roof sign, with a sleepy owl perched on it holding a mug of coffee.

The front's model sits on the diner's front wall at its middle, on the ground (the street
toward -Z, the west side toward +X), wrapping the box the game builds for the diner's body:
30.2 wide, 22 deep, 11 high."""

from __future__ import annotations

import math

import numpy as np

from csg import extrude_mesh, frame_mesh, rounded_rect
from mesher import Mesh, lathe_mesh
from model import Sculpt
from palette import BLACK, CHROME, NAVY, ORANGE, WARM_LIGHT, WHITE
from props_facade import _profile_run
from props_staff import _rod
from sdf import blend, capsule, ellipsoid, half_space, intersect, round_cone, rot_x, rot_z, sphere

FRONT = rot_x(-90)  # turns a lathe's +Y toward -Z
FLAT = rot_x(90)  # lays an (x, y) outline flat with y toward +Z, extruded down
CREAM = (244, 236, 220)
DINER_RED = (200, 40, 48)
STEEL_SKIRT = (176, 182, 192)
COUNTER = (92, 40, 36)
SEAT_RED = (214, 52, 60)
PENDANT = (40, 92, 80)
SIGN_BACK = (30, 24, 36)
NEON_PINK = (255, 120, 170)

W2, DEPTH, RC = 15.1, 22.0, 2.2  # half width, depth, the front corner's radius
AX, AZ = W2 - RC, RC  # the corner's axis
DOOR_X, DOOR_HW, DOOR_H = -12.5, 1.6, 7.0
WIN_X0, WIN_Z1 = -8.4, 18.0  # where the front window run starts, and the side run ends

# the bands, as closed loops of (out from the body's face, y)
SKIRT = [(-0.02, -0.3), (0.55, -0.3), (0.55, 0.25), (0.6, 0.3), (0.6, 0.36), (0.55, 0.41), (0.55, 0.6), (0.6, 0.65), (0.6, 0.71), (0.55, 0.76), (0.55, 0.98), (-0.02, 0.98)]
STRIP_LOW = [(-0.02, 0.96), (0.6, 0.96), (0.64, 1.0), (0.64, 1.08), (0.6, 1.12), (-0.02, 1.12)]
RED_BAND = [(-0.02, 1.1), (0.58, 1.1), (0.6, 1.14), (0.6, 2.56), (0.58, 2.6), (-0.02, 2.6)]
STRIP_MID = [(0.5, 1.8), (0.63, 1.81), (0.65, 1.85), (0.63, 1.89), (0.5, 1.9)]
SILL = [(-0.02, 2.58), (0.62, 2.58), (0.66, 2.62), (0.66, 2.75), (0.78, 2.8), (0.85, 2.88), (0.85, 3.0), (0.76, 3.12), (0.4, 3.16), (-0.02, 3.16)]
WIN_BOTTOM = [(-0.02, 3.14), (0.62, 3.14), (0.66, 3.2), (0.66, 3.32), (0.6, 3.36), (-0.02, 3.36)]
WIN_TOP = [(-0.02, 7.84), (0.6, 7.84), (0.66, 7.88), (0.66, 8.0), (0.62, 8.06), (-0.02, 8.06)]
GLOW = [(-0.02, 3.3), (0.03, 3.3), (0.03, 7.9), (-0.02, 7.9)]
COUNTER_FRONT = [(0.02, 3.34), (0.14, 3.34), (0.16, 3.4), (0.16, 4.3), (0.2, 4.36), (0.2, 4.42), (0.02, 4.42)]
PANEL = [(-0.02, 3.14), (0.56, 3.14), (0.56, 8.06), (-0.02, 8.06)]  # plain wall where there is no window
HEADER = [(-0.02, 8.04), (0.66, 8.04), (0.78, 8.1), (0.82, 8.2), (0.82, 8.4), (0.74, 8.5), (-0.02, 8.5)]
CREAM_BAND = [(-0.02, 8.48), (0.56, 8.48), (0.56, 9.28), (-0.02, 9.28)]
FASCIA = [(-0.02, 9.25), (1.0, 9.25), (1.15, 9.35), (1.24, 9.6), (1.24, 10.7), (1.18, 10.95), (-0.02, 10.95)]
CAP = [(-0.02, 10.92), (1.26, 10.92), (1.34, 10.98), (1.34, 11.12), (1.26, 11.2), (0.3, 11.2), (0.3, 11.45), (0.24, 11.5), (-0.02, 11.5)]
NEON = [(1.28 + 0.07 * math.cos(a), 10.1 + 0.07 * math.sin(a)) for a in np.linspace(-math.pi / 2, 1.5 * math.pi, 9)[:-1]]

_SIDE = np.array([[0.0, 0.0, -1.0], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0]])  # a front run turned to run along +z, facing +x


def _front_run(profile, x0: float, x1: float) -> Mesh:
    """A band along the front, from x0 to x1."""
    return _profile_run(profile, x0, x1)


def _side_run(profile, z0: float, z1: float) -> Mesh:
    """A band along the west side (x = W2), from z0 to z1."""
    m = _profile_run(profile, z0, z1)
    v = m.verts.astype(np.float64) @ _SIDE.T + np.array([W2, 0.0, 0.0])
    n = m.normals.astype(np.float64) @ _SIDE.T
    return Mesh(v.astype(np.float32), m.faces, n.astype(np.float32))


def _corner(profile, a0: float = -90.0, a1: float = 0.0, segments: int = 10) -> Mesh:
    """A band turned round the front corner, from the front (-90) to the side (0)."""
    prof = [(RC + o, y) for o, y in profile]
    prof = prof + [prof[0]]
    return lathe_mesh(prof, segments, None, (AX, 0.0, AZ), 30.0, arc=(a0, a1))


def _band(s: Sculpt, part: str, color, profile, fronts, sides, corner=True, material="SmoothPlastic"):
    for x0, x1 in fronts:
        s.mesh(part, color, _front_run(profile, x0, x1), material=material)
    for z0, z1 in sides:
        s.mesh(part, color, _side_run(profile, z0, z1), material=material)
    if corner:
        s.mesh(part, color, _corner(profile), material=material)


def _along(t: float):
    """A spot along the window run's path (front, corner, side) by distance t from the
    front run's start: its (x, z) on the body's face, and the way out from it."""
    front = AX - WIN_X0
    arc = RC * math.pi / 2
    if t <= front:
        return np.array([WIN_X0 + t, 0.0]), np.array([0.0, -1.0])
    if t <= front + arc:
        a = -math.pi / 2 + (t - front) / RC
        out = np.array([math.cos(a), math.sin(a)])
        return np.array([AX, AZ]) + RC * out, out
    return np.array([W2, AZ + (t - front - arc)]), np.array([1.0, 0.0])


def diner_front() -> Sculpt:
    """The Night Owl Diner's front and west side (see the module notes)."""
    s = Sculpt()
    full_front = [(-W2, AX)]
    door_split = [(-W2, DOOR_X - DOOR_HW), (DOOR_X + DOOR_HW, AX)]
    full_side = [(AZ, DEPTH)]
    # the corner's core, filling the rounded corner the body's box leaves out
    core = [(0.0, -0.3), (RC, -0.3), (RC, 11.2), (0.0, 11.2), (0.0, -0.3)]
    s.mesh("Cream", CREAM, lathe_mesh(core, 10, None, (AX, 0.0, AZ), 30.0, arc=(-90, 0)))
    # below the windows: cut by the door
    _band(s, "Skirt", STEEL_SKIRT, SKIRT, door_split, full_side, material="Metal")
    _band(s, "Chrome", CHROME, STRIP_LOW, door_split, full_side, material="Metal")
    _band(s, "Red", DINER_RED, RED_BAND, door_split, full_side)
    _band(s, "Chrome", CHROME, STRIP_MID, door_split, full_side, material="Metal")
    _band(s, "Chrome", CHROME, SILL, door_split, full_side, material="Metal")
    # the window zone: lit windows from WIN_X0 round to WIN_Z1, plain wall either side of them
    win_front, win_side = [(WIN_X0, AX)], [(AZ, WIN_Z1)]
    _band(s, "Chrome", CHROME, WIN_BOTTOM, win_front, win_side, material="Metal")
    _band(s, "Chrome", CHROME, WIN_TOP, win_front, win_side, material="Metal")
    _band(s, "Glow", WARM_LIGHT, GLOW, win_front, win_side, material="Neon")
    _band(s, "Counter", COUNTER, COUNTER_FRONT, win_front, win_side)
    _band(s, "Cream", CREAM, PANEL, [(-W2, DOOR_X - DOOR_HW), (DOOR_X + DOOR_HW, WIN_X0)], [(WIN_Z1, DEPTH)], corner=False)
    over_door = [(-0.02, DOOR_H), (0.56, DOOR_H), (0.56, 8.06), (-0.02, 8.06)]
    s.mesh("Cream", CREAM, _front_run(over_door, DOOR_X - DOOR_HW, DOOR_X + DOOR_HW))
    # above: the header, a cream band, the fascia with its neon tube, the cap
    _band(s, "Chrome", CHROME, HEADER, full_front, full_side, material="Metal")
    _band(s, "Cream", CREAM, CREAM_BAND, full_front, full_side)
    _band(s, "Red", DINER_RED, FASCIA, full_front, full_side)
    _band(s, "Neon", NEON_PINK, NEON, full_front, full_side, material="Neon")
    _band(s, "Chrome", CHROME, CAP, full_front, full_side, material="Metal")
    # mullions, stools and pendant lamps along the window run
    run = (AX - WIN_X0) + RC * math.pi / 2 + (WIN_Z1 - AZ)
    mullions = 18
    for k in range(mullions + 1):
        t = k * run / mullions
        p, out = _along(t)
        tangent = np.array([out[1], -out[0]])  # keeps the box's turn a rotation
        R = np.array([[tangent[0], 0.0, out[0]], [0.0, 1.0, 0.0], [tangent[1], 0.0, out[1]]])
        c = (p[0] + out[0] * 0.5, 5.6, p[1] + out[1] * 0.5)
        s.box("Chrome", CHROME, c, (0.1, 2.3, 0.16), 0.03, R=R, tol=0.01, material="Metal")
    for k in range(int(run / 1.4)):
        t = (k + 0.5) * run / int(run / 1.4)
        p, out = _along(t)
        foot = (p[0] + out[0] * 0.34, p[1] + out[1] * 0.34)
        s.mesh("Stools", CHROME, _rod((foot[0], 3.36, foot[1]), (foot[0], 4.55, foot[1]), 0.05, 5), material="Metal")
        s.lathe("Seats", SEAT_RED, [(0, 0), (0.24, 0), (0.26, 0.06), (0.24, 0.12), (0, 0.13)], at=(foot[0], 4.55, foot[1]), segments=10)
    for k in range(int(run / 2.8)):
        t = (k + 0.5) * run / int(run / 2.8)
        p, out = _along(t)
        c = (p[0] + out[0] * 0.3, p[1] + out[1] * 0.3)
        s.mesh("Pendants", BLACK, _rod((c[0], 7.3, c[1]), (c[0], 7.9, c[1]), 0.02, 4))
        s.lathe("Pendants", PENDANT, [(0, 0.3), (0.06, 0.3), (0.2, 0.18), (0.27, 0.0), (0.24, 0.0), (0.0, 0.2)], at=(c[0], 7.0, c[1]), segments=10)
        s.lathe("Bulbs", WARM_LIGHT, [(0, -0.02), (0.1, 0.02), (0.1, 0.06), (0, 0.08)], at=(c[0], 7.0, c[1]), segments=8, material="Neon")
    # the door: a stainless leaf with a porthole in a chrome frame, and a canopy over it
    s.box("Door", STEEL_SKIRT, (DOOR_X, DOOR_H / 2, -0.16), (DOOR_HW - 0.12, DOOR_H / 2 - 0.06, 0.06), 0.02, tol=0.01, material="Metal")
    s.mesh("Chrome", CHROME, _moved(frame_mesh(DOOR_HW - 0.12, DOOR_H / 2, [(-0.02, -0.02), (-0.02, -0.26), (0.06, -0.3), (0.14, -0.3), (0.14, -0.02), (-0.02, -0.02)]), (DOOR_X, DOOR_H / 2, 0.0)), material="Metal")
    s.ring("Chrome", CHROME, (DOOR_X, 5.0, -0.24), 0.5, 0.07, R=rot_x(90), tol=0.006)
    s.lathe("Glow", WARM_LIGHT, [(0, 0), (0.5, 0), (0.5, 0.02), (0, 0.02)], at=(DOOR_X, 5.0, -0.225), R=FRONT, segments=16, material="Neon")
    s.box("Chrome", CHROME, (DOOR_X + 0.9, 3.6, -0.25), (0.12, 0.5, 0.03), 0.02, tol=0.006, material="Metal")
    s.box("Chrome", CHROME, (DOOR_X, 0.45, -0.24), (DOOR_HW - 0.3, 0.35, 0.02), 0.0, material="Metal")
    canopy = rounded_rect(2.6, 1.3, 0.9, 5, DOOR_X, -1.3)
    s.mesh("Chrome", CHROME, extrude_mesh(canopy, -8.36, -8.06, R=FLAT), material="Metal")
    s.mesh("Red", DINER_RED, extrude_mesh(rounded_rect(2.62, 1.32, 0.92, 5, DOOR_X, -1.3), -8.22, -8.16, R=FLAT))
    for sx in (-1, 1):
        s.mesh("Chrome", CHROME, _rod((DOOR_X + sx * 2.2, 8.36, -2.3), (DOOR_X + sx * 2.2, 10.0, -0.9), 0.04, 5), material="Metal")
    s.lathe("Bulbs", WARM_LIGHT, [(0, 0), (0.3, 0), (0.3, 0.03), (0, 0.05)], at=(DOOR_X, 8.08, -1.4), R=rot_x(180), segments=12, material="Neon")
    # two little window signs, each hung on a dark board between two mullions
    for name, k in (("OpenSign", 6), ("PieSign", 2)):
        p, _ = _along((k + 0.5) * run / mullions)
        x = float(p[0])
        s.box("SignBoards", SIGN_BACK, (x, 6.2, -0.4), (0.92, 0.42, 0.02), 0.02, tol=0.006)
        for sx in (-0.7, 0.7):
            s.mesh("Pendants", BLACK, _rod((x + sx, 6.6, -0.4), (x + sx, 7.95, -0.4), 0.012, 4))
        s.anchor(name, (x, 6.2, -0.425), size=(1.8, 0.8))
    return s


def _moved(mesh: Mesh, t) -> Mesh:
    return Mesh(mesh.verts + np.asarray(t, dtype=mesh.verts.dtype), mesh.faces, mesh.normals)


def _dense(points, step: float = 0.4):
    """A closed outline with its long straight edges cut into short steps, so a smooth curve
    drawn through its points does not overshoot at the corners."""
    out = []
    for a, b in zip(points, points[1:] + points[:1]):
        n = max(1, int(math.ceil(math.dist(a, b) / step)))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    return out + out[:1]


# ---------------------------------------------------------------------------------------------
# The roof sign and its owl
# ---------------------------------------------------------------------------------------------

OWL_BROWN = (128, 90, 62)
OWL_DARK = (98, 66, 44)
OWL_CREAM = (232, 206, 164)


def owl(s: Sculpt, at, scale: float = 1.0):
    """A sleepy cartoon owl (its feet at `at`, facing -Z) holding a mug of coffee."""
    ox, oy, oz = at

    def p(x, y, z):
        return (ox + x * scale, oy + y * scale, oz + z * scale)

    k = scale
    body = blend(
        [
            ellipsoid(p(0, 1.2, 0.1), (1.0 * k, 1.2 * k, 0.92 * k)),
            ellipsoid(p(0, 2.5, 0.0), (1.02 * k, 0.84 * k, 0.88 * k)),
            round_cone(p(-0.52, 3.05, 0.1), p(-0.82, 3.62, 0.22), 0.22 * k, 0.05 * k),
            round_cone(p(0.52, 3.05, 0.1), p(0.82, 3.62, 0.22), 0.22 * k, 0.05 * k),
        ],
        0.25 * k,
    )
    s.add("OwlBody", OWL_BROWN, body, h=0.04 * k, tris=2600)
    wings = [ellipsoid(p(sx * 0.95, 1.3, 0.12), (0.3 * k, 0.95 * k, 0.7 * k), R=rot_z(sx * 10)) for sx in (-1, 1)]
    s.add("OwlWings", OWL_DARK, blend(wings, 0.05 * k), h=0.04 * k, tris=900)
    s.add("OwlCream", OWL_CREAM, ellipsoid(p(0, 1.05, -0.5), (0.72 * k, 0.85 * k, 0.45 * k)), h=0.04 * k, tris=600)
    face = blend([ellipsoid(p(sx * 0.42, 2.48, -0.6), (0.5 * k, 0.5 * k, 0.25 * k)) for sx in (-1, 1)], 0.1 * k)
    s.add("OwlCream", OWL_CREAM, face, h=0.03 * k, tris=700)
    eyes = [sphere(p(sx * 0.42, 2.5, -0.78), 0.3 * k) for sx in (-1, 1)]
    s.add("OwlEyes", (255, 206, 60), blend(eyes, 0.01), h=0.02 * k, tris=500, material="Neon")
    s.add("OwlPupils", BLACK, blend([sphere(p(sx * 0.4, 2.45, -1.0), 0.12 * k) for sx in (-1, 1)], 0.01), h=0.015 * k, tris=200)
    # heavy lids: it is very late
    lids = [intersect(sphere(p(sx * 0.42, 2.5, -0.79), 0.325 * k), half_space(p(0, 2.53, 0), (0.0, -1.0, -0.2))) for sx in (-1, 1)]
    s.add("OwlBody", OWL_BROWN, blend(lids, 0.01), h=0.02 * k, tris=500)
    s.add("OwlBeak", ORANGE, round_cone(p(0, 2.28, -0.78), p(0, 2.02, -0.98), 0.13 * k, 0.04 * k), h=0.015 * k, tris=200)
    toes = []
    for sx in (-1, 1):
        for dx in (-0.14, 0.0, 0.14):
            toes.append(capsule(p(sx * 0.42 + dx, 0.12, -0.25), p(sx * 0.42 + dx * 1.3, 0.02, -0.5), 0.07 * k))
            toes.append(capsule(p(sx * 0.42 + dx * 1.3, 0.02, -0.5), p(sx * 0.42 + dx * 1.3, -0.18, -0.6), 0.06 * k))
    s.add("OwlFeet", ORANGE, blend(toes, 0.04 * k), h=0.015 * k, tris=700)
    # a mug of coffee in its wing, steaming
    mx, my, mz = p(-0.95, 1.15, -0.62)
    s.lathe("Mug", WHITE, [(0, 0), (0.28 * k, 0), (0.3 * k, 0.04 * k), (0.3 * k, 0.55 * k), (0.25 * k, 0.55 * k), (0.25 * k, 0.12 * k), (0, 0.12 * k)], at=(mx, my, mz), segments=14)
    s.ring("Mug", WHITE, (mx - 0.32 * k, my + 0.28 * k, mz), 0.13 * k, 0.035 * k, R=rot_x(90), tol=0.006)
    s.lathe("Coffee", (70, 40, 24), [(0, 0), (0.25 * k, 0), (0.25 * k, 0.02), (0, 0.02)], at=(mx, my + 0.44 * k, mz), segments=12)
    for j, dx in enumerate((-0.08, 0.1)):
        path = [(mx + dx * k, my + (0.62 + 0.0) * k, mz), (mx + (dx + 0.08) * k, my + 0.82 * k, mz), (mx + (dx - 0.04) * k, my + 1.02 * k, mz), (mx + (dx + 0.06) * k, my + 1.2 * k, mz)]
        s.rope("Steam", (236, 240, 246), path, 0.035 * k, sides=6, samples=3)


def diner_sign() -> Sculpt:
    """The Night Owl Diner's roof sign (the origin on the roof under the board's middle, its face
    toward -Z): a navy board with rounded ends in a chrome rim, a pink neon tube round it, a
    steel frame with braces back to the roof, and the owl on its top corner (anchor Text for the
    lettering)."""
    s = Sculpt()
    hx, hy, cy = 9.0, 2.1, 5.4
    s.mesh("Board", NAVY, extrude_mesh(rounded_rect(hx, hy, 1.0, 6, 0.0, cy), -0.25, 0.25))
    rim = extrude_mesh(rounded_rect(hx + 0.16, hy + 0.16, 1.12, 6, 0.0, cy), -0.32, 0.3, holes=[rounded_rect(hx, hy, 1.0, 6, 0.0, cy)])
    s.mesh("Chrome", CHROME, rim, material="Metal")
    loop = _dense(rounded_rect(hx - 0.35, hy - 0.35, 0.7, 5, 0.0, cy))
    s.rope("Neon", NEON_PINK, [(x, y, -0.3) for x, y in loop], 0.07, sides=6, samples=1, caps=False, material="Neon")
    for x in (-6.0, 6.0):
        s.box("Frame", (70, 74, 84), (x, (cy - hy) / 2, 0.55), (0.2, (cy - hy) / 2 + 0.1, 0.2), 0.02, tol=0.01)
        s.mesh("Frame", (70, 74, 84), _rod((x, cy - 0.5, 0.6), (x, 0.1, 3.6), 0.1, 5))
        s.box("Frame", (70, 74, 84), (x, 0.04, 0.55), (0.4, 0.04, 0.4), 0.0)
    s.box("Frame", (70, 74, 84), (0.0, cy, 0.42), (hx - 0.8, 0.14, 0.12), 0.0)
    owl(s, (-7.4, cy + hy + 0.15, 0.0))
    s.anchor("Text", (0.0, cy, -0.27), size=(15.0, 2.9))
    return s


MODELS = {
    "DinerFront": diner_front,
    "DinerSign": diner_sign,
}
