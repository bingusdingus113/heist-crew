"""The Rotunda at the heart of the east wing: the domed ceiling with its copper roof, the balcony
round the well, two curved stairs, marble columns, arched doorways, the floor's inlaid star and
the centrepiece, a bronze mouse carrying the world on its shoulders (the world is a cheese).

Coordinates as everywhere in tools/sculpt: y up, the model faces -Z, studs. The dome, balcony,
stairs and floor are modelled round the well's centre, with the room's floor (or, for the dome,
its ceiling) at y = 0. Angles are counted from +X round to -Z, as in Layout.RotundaStair.
"""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, band_mesh, circle, extrude_mesh, sheet_mesh, sphere_mesh
from kit import exit_point, on_surface, region
from mesher import Mesh, lathe_mesh, merge
from model import Sculpt
from palette import CHEESE, RED_DARK
from sdf import blend, cut, cylinder, ellipsoid, fillet, rot_x, rot_y, round_cone, sphere, tube, union, vec

MARBLE = (244, 238, 226)
MARBLE_DARK = (206, 198, 184)
ROSE = (164, 82, 70)  # the columns' red marble
GREEN_STONE = (52, 104, 92)
GOLD = (222, 178, 70)
BRONZE = (150, 104, 62)
BRONZE_LIGHT = (196, 146, 84)
COPPER = (104, 168, 148)  # old copper, gone green
COPPER_DARK = (76, 134, 118)
STONE = (226, 214, 190)
STONE_DARK = (190, 178, 154)
SKY_BLUE = (108, 150, 190)
SWISS = (255, 214, 96)
FONDUE = (255, 196, 50)
GLOW = (255, 226, 160)

PLAN = rot_x(-90)  # an outline drawn on the ground plan: (x, -z) points, extruded up

WELL = 22.0
RISE = 17.0  # from the floor to the balcony
INNER, OUTER, FOOT, TOP, TREADS = 15.4, 21.6, 165.0, 105.0, 16
HALF_X, HALF_Z = 31.5, 27.5  # the room, from the well's centre to its walls


def at(r: float, deg: float, y: float = 0.0):
    a = math.radians(deg)
    return vec(r * math.cos(a), y, -r * math.sin(a))


def arc(r: float, a0: float, a1: float, n: int):
    """Points on the ground plan for an outline: (x, -z)."""
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]


def plan(outline, y0: float, y1: float, holes=()) -> Mesh:
    return extrude_mesh(outline, y0, y1, holes, R=PLAN)


def sector(r0: float, r1: float, a0: float, a1: float, n: int = 4):
    return arc(r1, a0, a1, n) + arc(r0, a1, a0, n)


# a slim turned baluster, 2.5 tall
_BALUSTER = [(0, 0), (0.17, 0), (0.17, 0.12), (0.09, 0.2), (0.15, 0.62), (0.07, 1.3), (0.06, 1.9), (0.12, 2.05), (0.07, 2.2), (0.11, 2.5), (0, 2.5)]


def _balusters(spots, segments: int = 8) -> list[Mesh]:
    return [lathe_mesh(_BALUSTER, segments, None, p, 50.0) for p in spots]


# ------------------------------------------------------------------ columns


def rotunda_column(height: float):
    def build() -> Sculpt:
        """A polished red marble column on a white base, with a gilded capital of curling leaves."""
        s = Sculpt()
        H = height
        s.box("Plinth", GREEN_STONE, (0, 0.3, 0), (1.35, 0.3, 1.35), 0.05)
        base = [(0, 0.6), (1.28, 0.6), (1.34, 0.78), (1.24, 0.98), (1.08, 1.04), (1.05, 1.14), (1.13, 1.24), (1.06, 1.36), (0.98, 1.4), (0.98, 1.5), (0, 1.5)]
        s.lathe("Marble", MARBLE, fillet(base, [0, 0.04, 0.1, 0.06, 0.03, 0.04, 0.05, 0.03, 0.02, 0, 0], 3), tol=0.02)
        y1 = H - 1.95
        shaft = [(0.96, 1.5), (0.96, 1.5 + (y1 - 1.5) * 0.4), (0.92, 1.5 + (y1 - 1.5) * 0.75), (0.84, y1)]
        s.lathe("Shaft", ROSE, shaft, segments=28, reflectance=0.08)
        s.lathe("Gold", GOLD, fillet([(0.8, y1 - 0.06), (0.93, y1 - 0.06), (0.98, y1 + 0.04), (0.93, y1 + 0.14), (0.84, y1 + 0.14)], [0, 0.02, 0.05, 0.02, 0], 3), segments=28, reflectance=0.25)
        bell = [(0.84, y1 + 0.1), (0.84, y1 + 0.5), (0.92, y1 + 1.0), (1.14, y1 + 1.3), (1.2, y1 + 1.4), (0, y1 + 1.4)]
        s.lathe("Gold", GOLD, bell, segments=24, reflectance=0.25)
        # two rows of leaves, each curling over at its tip
        for row, (n, y, tall, out) in enumerate(((8, y1 + 0.14, 0.62, 0.3), (8, y1 + 0.42, 0.78, 0.42))):
            for k in range(n):
                a = 360 / n * (k + 0.5 * row)
                pts = [at(0.88, a, y), at(0.93, a, y + tall * 0.55), at(1.02 + out * 0.4, a, y + tall * 0.95), at(1.0 + out, a, y + tall), at(1.02 + out, a, y + tall * 0.82)]
                radial = at(1, a)
                ups = [radial, radial, radial * 0.5 + vec(0, 0.8, 0), vec(0, 1, 0), radial]
                s.mesh("Leaves", GOLD, band_mesh(pts, 0.46 if row == 0 else 0.4, 0.06, ups, samples=3), reflectance=0.25)
        # scrolls under the corners of the abacus
        for k in range(4):
            c = at(1.36, 45 + 90 * k, y1 + 1.22)
            d = at(1, 135 + 90 * k)
            s.cyl("Leaves", GOLD, c - d * 0.09, c + d * 0.09, 0.2, 0.03, tol=0.02, reflectance=0.25)
        s.box("Marble", MARBLE, (0, H - 0.44, 0), (1.3, 0.1, 1.3), 0.06)
        s.box("Marble", MARBLE, (0, H - 0.17, 0), (1.42, 0.17, 1.42), 0.05)
        return s

    return build


# ------------------------------------------------------------------ the balcony


def balcony() -> Sculpt:
    """The balcony's floor: the room's rectangle with the round well cut out and a landing reaching
    in on the north side. Its top is at y = 17, its underside at y = 16."""
    s = Sculpt()
    rect = [(-HALF_X, -HALF_Z), (HALF_X, -HALF_Z), (HALF_X, HALF_Z), (-HALF_X, HALF_Z)]
    well = arc(WELL, TOP - 360, 180 - TOP, 88) + arc(INNER, 180 - TOP, TOP, 12)
    s.mesh("Floor", MARBLE, plan(rect, RISE - 1, RISE, [well]), reflectance=0.04)
    # inlays in the floor: a red band round the well with gold edges
    lift = RISE + 0.02
    for name, colour, r0, r1 in (("Band", RED_DARK, 22.95, 24.15), ("Gold", GOLD, 22.8, 22.95), ("Gold", GOLD, 24.15, 24.3)):
        s.mesh(name, colour, plan(arc(r1, 0, 360, 97)[:-1], RISE - 0.02, lift, [arc(r0, 0, 360, 97)[:-1]]))
    # a moulded fascia round the edge (over the floor's cut edge), and round the landing
    prof = [(0.0, RISE + 0.06), (-0.22, RISE + 0.06), (-0.34, RISE - 0.06), (-0.28, RISE - 0.24), (-0.1, RISE - 0.3), (-0.1, RISE - 0.95), (-0.24, RISE - 1.05), (-0.2, RISE - 1.25), (0.05, RISE - 1.3), (0.6, RISE - 1.3), (0.6, RISE - 0.98)]
    for r, a0, a1, segs in ((WELL, TOP, 540 - TOP, 92), (INNER, 180 - TOP, TOP, 12)):
        ring = [(r + dr, y) for dr, y in prof]
        s.lathe("Fascia", MARBLE_DARK, ring, segments=segs, arc=(-a1, -a0))
    # gilt roundels along the fascia
    for k in range(66):
        a = TOP + 330 * (k + 0.5) / 66
        s.mesh("Gold", GOLD, sphere_mesh(at(WELL - 0.1, a, RISE - 0.62), 0.17, tol=0.03))
    # a flat ring moulding on the underside, and square coffers' edges out to the corners
    s.mesh("Fascia", MARBLE_DARK, plan(arc(26.2, 0, 360, 97)[:-1], RISE - 1.14, RISE - 0.98, [arc(25.7, 0, 360, 97)[:-1]]))
    return s


def _rail(s: Sculpt, r: float, a0: float, a1: float, y: float, piers: bool = True):
    """A marble handrail on gold balusters round part of a circle, a pier at its start."""
    n = max(1, round(math.radians(a1 - a0) * r / 0.95))
    s.lathe("Marble", MARBLE, [(r - 0.26, y), (r + 0.26, y), (r + 0.26, y + 0.22), (r - 0.26, y + 0.22), (r - 0.26, y)], segments=max(3, n), arc=(-a1, -a0))
    top = fillet([(r - 0.2, y + 2.7), (r + 0.2, y + 2.7), (r + 0.34, y + 2.8), (r + 0.34, y + 2.98), (r + 0.2, y + 3.08), (r - 0.2, y + 3.08), (r - 0.34, y + 2.98), (r - 0.34, y + 2.8), (r - 0.2, y + 2.7)], [0, 0.03, 0.03, 0.05, 0.05, 0.05, 0.05, 0.03, 0], 2)
    s.lathe("Marble", MARBLE, top, segments=max(3, n), arc=(-a1, -a0))
    step = (a1 - a0) / n
    first = 1 if piers else 0
    s.mesh("Gold", GOLD, merge(_balusters([at(r, a0 + step * (k + (0 if piers else 0.5)), y + 0.22) for k in range(first, n)])), reflectance=0.2)
    if piers:
        R = rot_y(a0)
        c = at(r, a0, y)
        s.box("Marble", MARBLE, c + vec(0, 1.5, 0), (0.42, 1.5, 0.42), 0.05, R)
        s.box("Pier", MARBLE_DARK, c + vec(0, 0.2, 0), (0.5, 0.2, 0.5), 0.05, R)
        s.box("Pier", MARBLE_DARK, c + vec(0, 3.12, 0), (0.52, 0.12, 0.52), 0.05, R)


def balcony_rail() -> Sculpt:
    """One bay of the balcony's balustrade, 15 degrees of the well's edge from its pier at angle 0
    (on +X) round to 15 (toward -Z). Its foot is at y = 0; copies are turned round the well."""
    s = Sculpt()
    _rail(s, WELL + 0.4, 0, 15, 0)
    return s


def landing_rail() -> Sculpt:
    """The balustrade along the landing's inner edge, from one stair to the other."""
    s = Sculpt()
    _rail(s, INNER + 0.4, 180 - TOP, TOP, 0)
    R = rot_y(TOP)
    c = at(INNER + 0.4, TOP)
    s.box("Marble", MARBLE, c + vec(0, 1.5, 0), (0.42, 1.5, 0.42), 0.05, R)
    s.box("Pier", MARBLE_DARK, c + vec(0, 0.2, 0), (0.5, 0.2, 0.5), 0.05, R)
    s.box("Pier", MARBLE_DARK, c + vec(0, 3.12, 0), (0.52, 0.12, 0.52), 0.05, R)
    return s


# ------------------------------------------------------------------ the curved stairs


def stair(side: int):
    def build() -> Sculpt:
        """A curved marble stair from the floor to the balcony's landing: side = 1 is the west one
        (foot at 165 degrees), -1 its mirror image on the east."""
        s = Sculpt()

        def ang(t: float) -> float:
            """The angle t of the way up (0 at the foot, 1 at the landing)."""
            a = FOOT + (TOP - FOOT) * t
            return a if side > 0 else 180 - a

        step_rise = RISE / (TREADS + 1)
        treads, carpets, rods = [], [], []
        for k in range(TREADS):
            y = step_rise * (k + 1)
            a, b = ang(k / TREADS), ang((k + 1) / TREADS)
            over = ang((k - 0.12) / TREADS)  # each tread's nosing reaches out over the step below
            lo, hi = sorted((over, b))
            treads.append(plan(sector(INNER + 0.3, OUTER - 0.3, lo, hi, 3), y - 0.18, y))
            lo, hi = sorted((a, b))
            treads.append(plan(sector(INNER + 0.3, OUTER - 0.3, lo, hi, 3), y - step_rise - 0.02, y - 0.1))
            fore = ang((k - 0.16) / TREADS)
            lo, hi = sorted((fore, b))
            carpets.append(plan(sector(INNER + 1.5, OUTER - 1.5, lo, hi, 3), y - 0.2, y + 0.04))
            fore = ang((k - 0.04) / TREADS)
            lo, hi = sorted((fore, b))
            carpets.append(plan(sector(INNER + 1.5, OUTER - 1.5, lo, hi, 3), y - step_rise, y - 0.1))
            # a brass rod holds the carpet in the angle of each step
            rods.append((at(INNER + 1.3, fore, y - step_rise + 0.09), at(OUTER - 1.3, fore, y - step_rise + 0.09)))
        s.mesh("Treads", MARBLE, merge(treads), reflectance=0.04)
        s.mesh("Carpet", RED_DARK, merge(carpets), material="SmoothPlastic")
        for p, q in rods:
            s.cyl("Gold", GOLD, p, q, 0.05, 0.0, tol=0.03, reflectance=0.25)

        # stringers down both sides, and the smooth sloping underside between them
        cols = np.linspace(0, 1.0, 25)

        def line(t: float) -> float:
            return RISE * TREADS / (TREADS + 1) * t + step_rise

        def low(t: float) -> float:
            return max(0.0, line(t) - 2.35)

        for r0, r1 in ((INNER, INNER + 0.42), (OUTER - 0.42, OUTER)):
            for r, flip in ((r0, side < 0), (r1, side > 0)):
                P = [[at(r, ang(t), low(t)) for t in cols], [at(r, ang(t), line(t) + 0.45) for t in cols]]
                s.mesh("Stringer", MARBLE_DARK, sheet_mesh(P, 0.0, closed_u=False, flip=flip))
            P = [[at(r0, ang(t), line(t) + 0.45) for t in cols], [at(r1, ang(t), line(t) + 0.45) for t in cols]]
            s.mesh("Stringer", MARBLE_DARK, _facing(sheet_mesh(P, 0.0, closed_u=False), (0, 1, 0)))
            foot = [at(r0, ang(0)), at(r1, ang(0)), at(r1, ang(0), line(0) + 0.45), at(r0, ang(0), line(0) + 0.45)]
            s.mesh("Stringer", MARBLE_DARK, _quad(foot, at(1, ang(-0.5)) - at(1, ang(0))))
        P = [[at(INNER + 0.2, ang(t), low(t) + 0.12) for t in cols], [at(OUTER - 0.2, ang(t), low(t) + 0.12) for t in cols]]
        s.mesh("Soffit", MARBLE, _facing(sheet_mesh(P, 0.0, closed_u=False), (0, -1, 0)))

        # balusters on both stringers, a handrail over them
        spots = []
        for r in (INNER + 0.21, OUTER - 0.21):
            n = 24 if r < 18 else 32
            for k in range(n):
                t = (k + 0.7) / (n + 0.2)
                spots.append(at(r, ang(t), line(t) + 0.42))
            rail = [at(r, ang(t), line(t) + 0.42 + 2.5) for t in np.linspace(0.0, 1.0, 14)]
            s.rope("Rail", GOLD, rail, 0.17, sides=8, samples=2, reflectance=0.2)
        s.mesh("Gold", GOLD, merge(_balusters(spots, 7)), reflectance=0.2)
        # the newel posts at the foot
        for r in (INNER + 0.21, OUTER - 0.21):
            c = at(r, ang(-0.012))
            R = rot_y(ang(0))
            s.box("Newel", GREEN_STONE, c + vec(0, 0.25, 0), (0.62, 0.25, 0.62), 0.05, R)
            s.box("Newel", GREEN_STONE, c + vec(0, 2.0, 0), (0.46, 1.6, 0.46), 0.05, R)
            s.box("Newel", GREEN_STONE, c + vec(0, 3.72, 0), (0.6, 0.14, 0.6), 0.05, R)
        s.anchor("NewelInner", at(INNER + 0.21, ang(-0.012), 3.86), look=at(1, ang(-0.5)) - at(1, ang(0.0)))
        s.anchor("NewelOuter", at(OUTER - 0.21, ang(-0.012), 3.86), look=at(1, ang(-0.5)) - at(1, ang(0.0)))
        return s

    return build


def _facing(m: Mesh, d) -> Mesh:
    """An open sheet turned so its front looks along d."""
    d = np.asarray(d, dtype=np.float64)
    if float((m.normals @ d).sum()) < 0:
        return Mesh(m.verts, m.faces[:, ::-1].copy(), -m.normals)
    return m


def _quad(points, normal) -> Mesh:
    V = np.asarray(points, dtype=np.float32)
    n = np.asarray(normal, dtype=np.float64)
    n = n / np.linalg.norm(n)
    f = np.array([(0, 1, 2), (0, 2, 3)], dtype=np.int64)
    if float(np.cross(V[1] - V[0], V[2] - V[0]) @ n) < 0:
        f = f[:, ::-1].copy()
    return Mesh(V, f, np.tile(n.astype(np.float32), (4, 1)))


def newel_mouse() -> Sculpt:
    """A gilded mouse sitting up on a newel post, holding a round glass lamp over its head."""
    s = Sculpt()
    body = blend(
        [
            ellipsoid((0, 0.55, 0.05), (0.5, 0.56, 0.48)),
            ellipsoid((0, 1.1, -0.02), (0.36, 0.42, 0.34)),
            ellipsoid((0, 1.68, -0.08), (0.36, 0.33, 0.36)),
            round_cone((0, 1.62, -0.25), (0, 1.54, -0.62), 0.22, 0.09),
        ],
        0.12,
    )
    limbs = [
        round_cone((sx * 0.3, 1.25, -0.1), (sx * 0.52, 1.75, -0.12), 0.13, 0.1) for sx in (-1, 1)
    ] + [round_cone((sx * 0.52, 1.75, -0.12), (sx * 0.3, 2.28, -0.04), 0.1, 0.09) for sx in (-1, 1)]
    feet = [ellipsoid((sx * 0.3, 0.1, -0.38), (0.17, 0.11, 0.3)) for sx in (-1, 1)]
    ears = [cut(ellipsoid((sx * 0.36, 1.98, 0.02), (0.27, 0.29, 0.08)), ellipsoid((sx * 0.37, 1.98, -0.08), (0.18, 0.2, 0.09)), 0.02) for sx in (-1, 1)]
    tail = tube([(0, 0.25, 0.42), (0.35, 0.12, 0.62), (0.62, 0.1, 0.3), (0.62, 0.08, -0.15)], [0.09, 0.07, 0.05, 0.03])
    s.add("Mouse", GOLD, blend([body, *limbs, *feet, *ears, tail], 0.05), h=0.03, tol=0.008, tris=5200, reflectance=0.18)
    s.add("Nose", (70, 44, 30), sphere((0, 1.56, -0.71), 0.075), h=0.02, tris=120)
    for sx in (-1, 1):
        s.add("Nose", (70, 44, 30), sphere((sx * 0.17, 1.78, -0.38), 0.055), h=0.015, tris=90)
    s.lathe("Mouse", GOLD, [(0, 2.24), (0.34, 2.28), (0.38, 2.36), (0.26, 2.42), (0, 2.42)], segments=16, reflectance=0.18)
    s.mesh("Lamp", (255, 236, 190), sphere_mesh((0, 2.92, 0), 0.56, tol=0.012), material="Neon")
    s.lathe("Mouse", GOLD, [(0, 3.44), (0.2, 3.42), (0.1, 3.52), (0.05, 3.7), (0, 3.74)], segments=10, reflectance=0.18)
    s.anchor("Lamp", (0, 2.92, 0), size=(0.4, 0.4))
    return s


# ------------------------------------------------------------------ the dome


def _dome_profile(r: float, y0: float, rise: float, top_r: float, n: int):
    """Quarter-ellipse from (r, y0) up to the oculus (top_r, about y0 + rise)."""
    a1 = math.acos(top_r / r)
    return [(r * math.cos(a), y0 + rise * math.sin(a)) for a in np.linspace(0, a1, n)]


def _dome_point(r: float, y0: float, rise: float, a: float, deg: float):
    """A point on the dome's shell: a is its height angle, deg its compass angle."""
    return at(r * math.cos(a), deg, y0 + rise * math.sin(a))


def dome_inside() -> Sculpt:
    """What you see looking up: a drum of windows, then sixteen ribs and four rings over a sky-blue
    dome dotted with gold stars, up to a glass eye. The room's ceiling is at y = 0."""
    s = Sculpt()
    R = WELL
    q = R + 0.42  # the roof's square opening
    square = [(-q, -q), (q, -q), (q, q), (-q, q)]
    s.mesh("Cream", MARBLE, plan(square, 0.0, 0.5, [arc(R + 0.12, 0, 360, 97)[:-1]]))
    s.mesh("Lead", (70, 72, 80), plan(square, 0.5, 0.92, [arc(R + 0.12, 0, 360, 97)[:-1]]))
    # the entablature under the drum
    lip = [(R + 4.1, -0.02), (R + 4.1, -0.3), (R + 3.8, -0.55), (R + 3.8, -0.95), (R + 3.6, -1.15), (R - 0.1, -1.15), (R - 0.1, -0.5), (R - 0.35, -0.3), (R - 0.35, 0.05), (R, 0.2)]
    s.lathe("Trim", (250, 246, 236), lip[::-1], segments=96)
    # the drum's inside face
    s.lathe("Cream", MARBLE, [(R, 5.6), (R, 0.1)], segments=96)
    for k in range(16):
        a = 22.5 * (k + 0.5)
        c = at(R - 0.02, a, 2.75)
        F = rot_y(a + 90)  # local -Z looks at the middle
        s.mesh("Window", GLOW, extrude_mesh(_arched(1.15, 1.1, 0.9), -0.06, 0.0, R=F, t=c), material="Neon")
        s.mesh("Trim", (250, 246, 236), extrude_mesh(_arched(1.5, 1.35, 0.9), -0.3, 0.05, [_arched(1.12, 1.07, 0.9)], R=F, t=c))
        s.mesh("Trim", (250, 246, 236), extrude_mesh([(-0.05, -1.1), (0.05, -1.1), (0.05, 2.0), (-0.05, 2.0)], -0.16, 0, R=F, t=c))
        s.mesh("Trim", (250, 246, 236), extrude_mesh([(-1.12, 0.35), (1.12, 0.35), (1.12, 0.45), (-1.12, 0.45)], -0.16, 0, R=F, t=c))
        s.box("Trim", (250, 246, 236), at(R - 0.22, 22.5 * k, 2.7), (0.6, 2.4, 0.24), 0.05, F @ rot_y(-11.25))
    s.lathe("Gold", GOLD, fillet([(R - 0.02, 5.0), (R - 0.5, 5.05), (R - 0.7, 5.35), (R - 0.9, 5.4), (R - 0.9, 5.65), (R, 5.75)], [0, 0.05, 0.1, 0.03, 0.03, 0], 3)[::-1], segments=96, reflectance=0.2)
    # the dome itself
    y0, rise, eye = 5.6, 16.0, 3.4
    top = math.acos(eye / R)
    inner = _dome_profile(R, y0, rise, eye, 18)
    s.lathe("Sky", SKY_BLUE, inner[::-1], segments=64)
    ribs, rings = 16, 4
    for k in range(ribs):
        deg = 360 / ribs * k
        pts = [_dome_point(R - 0.12, y0, rise - 0.1, a, deg) for a in np.linspace(0, top, 9)]
        ups = [-(at(1, deg) * math.cos(a) + vec(0, math.sin(a), 0)) for a in np.linspace(0, top, 9)]
        s.mesh("Rib", (250, 246, 236), band_mesh(pts, 0.95, 0.42, ups, samples=3))
        s.mesh("Gold", GOLD, band_mesh([p + u * 0.24 for p, u in zip(pts, ups)], 0.22, 0.1, ups, samples=3), reflectance=0.2)
    levels = [top * f for f in (0.27, 0.5, 0.71, 0.88)]
    for a in levels[:rings]:
        r, y = R * math.cos(a), y0 + rise * math.sin(a)
        n = vec(-math.cos(a), -math.sin(a), 0)
        t = vec(-math.sin(a), math.cos(a), 0)
        w, d = 0.42 if a < 1.1 else 0.3, 0.3
        prof = [(r + t[0] * w, y + t[1] * w), (r + t[0] * w + n[0] * d, y + t[1] * w + n[1] * d), (r - t[0] * w + n[0] * d, y - t[1] * w + n[1] * d), (r - t[0] * w, y - t[1] * w)]
        s.lathe("Rib", (250, 246, 236), prof, segments=64)
    # a gold star in every coffer
    edges = [0.0] + levels
    for j in range(4):
        a = (edges[j] + edges[j + 1]) / 2
        size = (0.92, 0.78, 0.6, 0.42)[j]
        for k in range(ribs):
            deg = 360 / ribs * (k + 0.5)
            p = _dome_point(R - 0.14, y0, rise - 0.1, a, deg)
            normal = -(at(1, deg) * math.cos(a) + vec(0, math.sin(a), 0))
            up = vec(0, math.cos(a), 0) - at(1, deg) * math.sin(a)
            right = np.cross(up, normal)
            F = np.stack([right, up, normal], axis=1)
            s.mesh("Gold", GOLD, extrude_mesh(_star(size), -0.05, 0.09, R=F, t=p), reflectance=0.2)
    # the glass eye at the top
    ytop = y0 + rise * math.sin(top)
    s.lathe("Gold", GOLD, [(eye + 0.35, ytop - 0.2), (eye + 0.2, ytop - 0.55), (eye - 0.25, ytop - 0.55), (eye - 0.3, ytop + 0.4), (eye, ytop + 0.4)][::-1], segments=32, reflectance=0.2)
    s.mesh("Eye", (190, 214, 250), plan(arc(eye, 0, 360, 33)[:-1], ytop + 0.3, ytop + 0.36), material="Neon")
    for k in range(4):
        d = at(eye - 0.1, 45 * k, 0)
        s.cyl("Gold", GOLD, vec(0, ytop + 0.26, 0) - d, vec(0, ytop + 0.26, 0) + d, 0.07, 0.0, tol=0.02, reflectance=0.2)
    s.anchor("Eye", (0, ytop, 0), look=(0, -1, 0), up=(0, 0, -1), size=(2, 2))
    return s


def _arched(hw: float, y0: float, y1: float, n: int = 10):
    """A round-headed window outline: hw half wide, from -y0 up to y1 where the arch springs."""
    return [(-hw, -y0), (hw, -y0)] + [(hw * math.cos(a), y1 + hw * math.sin(a)) for a in np.linspace(0, math.pi, n)]


def _star(r: float, points: int = 5, inner: float = 0.42):
    out = []
    for k in range(points * 2):
        a = math.pi / 2 + math.pi * k / points
        q = r if k % 2 == 0 else r * inner
        out.append((q * math.cos(a), q * math.sin(a)))
    return out


def dome_outside() -> Sculpt:
    """The dome on the roof: a stone drum with sixteen lit windows, a ribbed dome of old green
    copper, and a lantern with a golden cheese on top. The roof's surface is at y = 0.9."""
    s = Sculpt()
    R = WELL + 2.2
    s.lathe("Stone", STONE, [(R + 0.7, 0.8), (R + 0.7, 1.7), (R + 0.3, 1.95), (R, 2.0), (R, 6.6)], segments=96)
    corn = [(R - 0.1, 6.5), (R + 0.35, 6.6), (R + 0.45, 6.95), (R + 1.0, 7.25), (R + 1.05, 7.6), (R + 0.6, 7.75), (R - 0.6, 8.2)]
    s.lathe("Stone", STONE, corn, segments=96, crease=25)
    for k in range(16):
        a = 22.5 * (k + 0.5)
        F = rot_y(a - 90)  # local -Z looks outward
        c = at(R + 0.02, a, 3.9)
        s.mesh("Window", GLOW, extrude_mesh(_arched(1.25, 1.2, 0.9), -0.05, 0.0, R=F, t=c), material="Neon")
        s.mesh("Trim", STONE_DARK, extrude_mesh(_arched(1.65, 1.5, 0.9), -0.32, 0.1, [_arched(1.22, 1.17, 0.9)], R=F, t=c))
        s.mesh("Trim", STONE_DARK, extrude_mesh([(-0.06, -1.2), (0.06, -1.2), (0.06, 2.1), (-0.06, 2.1)], -0.16, 0, R=F, t=c))
        s.mesh("Trim", STONE_DARK, extrude_mesh([(-1.2, 0.3), (1.2, 0.3), (1.2, 0.42), (-1.2, 0.42)], -0.16, 0, R=F, t=c))
        F2 = rot_y(22.5 * k - 90)
        s.box("Stone", STONE, at(R + 0.2, 22.5 * k, 4.2), (0.75, 2.4, 0.35), 0.06, F2)
        s.box("Trim", STONE_DARK, at(R + 0.25, 22.5 * k, 6.3), (0.95, 0.28, 0.5), 0.05, F2)
    # copper: shallow scales between raised ribs
    y0, rise, eye, Rc = 8.0, 17.5, 3.9, WELL + 1.5
    top = math.acos(eye / Rc)
    s.lathe("Copper", COPPER, _dome_profile(Rc, y0, rise, eye, 20), segments=64)
    for k in range(16):
        deg = 22.5 * k
        angs = np.linspace(0.02, top, 9)
        pts = [_dome_point(Rc + 0.12, y0, rise + 0.1, a, deg) for a in angs]
        ups = [at(1, deg) * math.cos(a) + vec(0, math.sin(a), 0) for a in angs]
        s.mesh("CopperDark", COPPER_DARK, band_mesh(pts, 0.8, 0.44, ups, samples=3))
    for f in (0.16, 0.32, 0.48, 0.64, 0.8):
        a = top * f
        r, y = Rc * math.cos(a), y0 + rise * math.sin(a)
        s.ring("CopperDark", COPPER_DARK, (0, y, 0), r, 0.12, tol=0.03)
    # little round windows low on the dome, on every other panel
    for k in range(8):
        deg = 45 * k + 11.25
        a = top * 0.25
        p = _dome_point(Rc, y0, rise, a, deg)
        out = at(1, deg)
        q = p + out * 0.9 + vec(0, 0.15, 0)
        s.cyl("CopperDark", COPPER_DARK, p - out * 1.4, q, 1.25, 0.05, tol=0.03)
        s.cyl("Window", GLOW, q - out * 0.05, q + out * 0.04, 0.88, 0.0, tol=0.03, material="Neon")
        s.ring("Gold", GOLD, q + out * 0.02, 0.98, 0.12, R=rot_y(deg - 90) @ rot_x(90), tol=0.03, reflectance=0.2)
    # the lantern: eight little columns under a gold cap
    yl = y0 + rise * math.sin(top)
    s.lathe("Stone", STONE, [(0, yl - 0.4), (4.5, yl - 0.4), (4.6, yl + 0.2), (4.3, yl + 0.6), (3.9, yl + 0.7), (0, yl + 0.7)], segments=40)
    for k in range(8):
        p = at(3.1, 45 * k + 22.5, yl + 0.7)
        s.lathe("Stone", STONE, [(0, 0), (0.46, 0), (0.46, 0.25), (0.3, 0.35), (0.27, 3.6), (0.4, 3.75), (0.48, 4.0), (0, 4.0)], at=p, segments=10)
    s.cyl("Lamp", (255, 236, 190), (0, yl + 0.7, 0), (0, yl + 4.7, 0), 1.7, 0.0, tol=0.03, material="Neon")
    cap = [(0, yl + 4.7), (3.9, yl + 4.7), (4.0, yl + 5.1), (3.6, yl + 5.35), (3.3, yl + 6.4), (2.4, yl + 7.6), (1.2, yl + 8.4), (0.7, yl + 9.0), (0.5, yl + 9.7), (0, yl + 9.7)]
    s.lathe("Copper", COPPER, fillet(cap, [0, 0.1, 0.1, 0.1, 0.5, 0.5, 0.4, 0.2, 0.1, 0], 3), segments=40)
    s.mesh("Gold", GOLD, sphere_mesh((0, yl + 10.1, 0), 0.7, tol=0.02), reflectance=0.25)
    # a golden wedge of cheese with holes, turning with the wind
    wedge = Solid.of(extrude_mesh([(-2.3, 0), (2.3, 0), (2.3, 2.5)], -0.55, 0.55, t=(0, yl + 11.0, 0)))
    for x, y, r in ((1.5, 1.2, 0.42), (0.4, 0.55, 0.3), (1.75, 0.35, 0.22), (-0.8, 0.35, 0.2)):
        for z in (-0.6, 0.6):
            wedge = wedge - Solid.of(sphere_mesh((x, yl + 11.0 + y, z), r, tol=0.02))
    s.mesh("Gold", GOLD, wedge.mesh(), reflectance=0.25)
    s.cyl("Gold", GOLD, (0, yl + 10.5, 0), (0, yl + 11.1, 0), 0.16, 0.0, tol=0.02, reflectance=0.25)
    s.anchor("Lamp", (0, yl + 2.7, 0), size=(1, 1))
    return s


# ------------------------------------------------------------------ arched doorways


def arch_surround() -> Sculpt:
    """Turns a 12 x 13.5 opening in a wall 1 thick into a round arch: the corners filled in, a
    moulded ring and pilasters on both faces, and a gilded mouse's head for a keystone. Stands on
    y = 0, centred in the wall."""
    s = Sculpt()
    hw, spring, H = 6.0, 7.5, 13.5
    curve = [(hw * math.cos(a), spring + hw * math.sin(a)) for a in np.linspace(0, math.pi, 25)]
    for sx in (1, -1):
        pts = [(sx * x, y) for x, y in curve[:13]] + [(0, H + 0.02), (sx * (hw + 0.02), H + 0.02)]
        # (in two halves, each painted the colour of the room it faces)
        s.mesh("FillFront", (240, 232, 214), extrude_mesh(pts, -0.52, 0.0))
        s.mesh("FillBack", (240, 232, 214), extrude_mesh(pts, 0.0, 0.52))
    s.lathe("Trim", MARBLE, [(hw + 0.02, -0.6), (hw - 0.14, -0.6), (hw - 0.14, 0.6), (hw + 0.02, 0.6)], at=(0, spring, 0), R=rot_x(90), segments=24, arc=(180, 360))
    for z in (-1, 1):
        # the archivolt: three stepped bands
        band = [(hw - 0.14, 0.5), (hw - 0.14, 0.78), (hw + 0.28, 0.78), (hw + 0.34, 0.68), (hw + 0.62, 0.68), (hw + 0.7, 0.84), (hw + 0.98, 0.84), (hw + 1.05, 0.5)]
        prof = [(r, -z * y) for r, y in band]
        s.lathe("Trim", MARBLE, prof if z > 0 else prof[::-1], at=(0, spring, 0), R=rot_x(90), segments=24, arc=(180, 360))
        for sx in (-1, 1):
            x = sx * (hw + 0.45)
            s.box("Trim", MARBLE, (x, spring / 2, z * 0.62), (0.52, spring / 2, 0.16), 0.05)
            s.box("Base", GREEN_STONE, (x, 0.55, z * 0.66), (0.68, 0.55, 0.24), 0.05)
            s.box("Gold", GOLD, (x, spring + 0.02, z * 0.68), (0.72, 0.2, 0.28), 0.06, reflectance=0.2)
        c = vec(0, H + 0.05, z * 0.75)
        s.mesh("Trim", MARBLE, extrude_mesh([(-0.55, -0.9), (0.55, -0.9), (0.85, 1.15), (-0.85, 1.15)], -0.22, 0.22, t=c))
        fz = z * 0.98
        head = blend([ellipsoid((0, H + 0.1, fz), (0.5, 0.46, 0.36)), round_cone((0, H, fz + z * 0.1), (0, H - 0.14, fz + z * 0.52), 0.28, 0.1)], 0.08)
        ears = union(*[cut(ellipsoid((sx * 0.5, H + 0.62, fz), (0.38, 0.4, 0.1)), ellipsoid((sx * 0.5, H + 0.62, fz + z * 0.1), (0.26, 0.28, 0.1)), 0.02) for sx in (-1, 1)])
        s.add("Gold", GOLD, blend([head, ears], 0.05), h=0.045, tol=0.012, tris=1500, reflectance=0.2)
    return s


def mosaic() -> Sculpt:
    """Inlays in the floor round the centrepiece: rings, a sixteen-pointed star and small cheeses.
    They stand a hair above the floor at y = 0."""
    s = Sculpt()

    def ring(part, colour, r0, r1, y=0.03, n=96):
        s.mesh(part, colour, plan(arc(r1, 0, 360, n + 1)[:-1], -0.02, y, [arc(r0, 0, 360, n + 1)[:-1]]), reflectance=0.06)

    ring("Rose", ROSE, 14.2, 15.0)
    ring("Gold", GOLD, 14.0, 14.2)
    ring("Gold", GOLD, 15.0, 15.15)
    ring("Green", GREEN_STONE, 9.0, 13.9, 0.02)
    points = 16
    for k in range(points):
        a = 360 / points * k
        long = k % 2 == 0
        tip = 13.6 if long else 11.9
        half = 360 / points / 2
        left, right = at(9.05, a + half), at(9.05, a - half)
        p, c = at(tip, a), at(9.05, a)
        for part, colour, q in (("Cream", MARBLE, left), ("Gold", GOLD, right)):
            tri = [(p[0], -p[2]), (c[0], -c[2]), (q[0], -q[2])]
            s.mesh(part, colour, plan(tri, -0.02, 0.05 if long else 0.04), reflectance=0.06)
    for k in range(points):
        a = 360 / points * (k + 0.5)
        s.mesh("Cheese", CHEESE, plan([(x + at(12.9, a)[0], y - at(12.9, a)[2]) for x, y in circle(0, 0, 0.42, 16)], -0.02, 0.045))
    return s


# ------------------------------------------------------------------ the centrepiece


def atlas() -> Sculpt:
    """THE WORLD (IT'S A CHEESE): a bronze mouse on one knee, carrying a great holey globe of
    cheese ringed in gold, over a round basin fed by eight mouse heads spouting fondue."""
    s = Sculpt()
    # basin and pedestal
    rim = [(6.9, 0), (8.2, 0), (8.25, 0.35), (7.95, 0.5), (7.95, 1.25), (8.3, 1.45), (8.3, 1.75), (7.2, 1.75), (7.1, 1.55), (7.1, 0.2)]
    s.lathe("Marble", MARBLE, fillet(rim, [0, 0.05, 0.06, 0.06, 0.1, 0.06, 0.1, 0.1, 0.05, 0], 3), segments=64)
    s.lathe("Fondue", FONDUE, [(3.2, 1.3), (3.9, 1.34), (6.6, 1.3), (7.2, 1.24)][::-1], segments=48, reflectance=0.12)
    ped = [(0, 0), (4.2, 0), (4.2, 1.6), (3.7, 1.75), (3.5, 1.9), (3.5, 4.4), (3.7, 4.6), (4.0, 4.7), (4.0, 5.05), (3.8, 5.15), (0, 5.15)]
    s.lathe("Green", GREEN_STONE, fillet(ped, [0, 0, 0.05, 0.1, 0.1, 0.1, 0.08, 0.05, 0.05, 0.05, 0], 3), segments=48, reflectance=0.06)
    s.ring("Gold", GOLD, (0, 2.0, 0), 3.55, 0.12, tol=0.03, reflectance=0.25)
    for k in range(8):
        a = 45 * k + 22.5
        out, side = at(1, a), at(1, a + 90)
        c = at(3.5, a, 3.5)
        ears = [ellipsoid(c + side * (sx * 0.42) + vec(0, 0.42, 0) + out * 0.05, (0.1, 0.32, 0.3), rot_y(a)) for sx in (-1, 1)]
        head = blend([ellipsoid(c + out * 0.05, (0.36, 0.42, 0.46), rot_y(a)), round_cone(c + out * 0.2 + vec(0, -0.05, 0), c + out * 0.72 + vec(0, -0.18, 0), 0.25, 0.13), *ears], 0.06)
        s.add("Gold", GOLD, head, h=0.05, tol=0.015, tris=700, reflectance=0.25)
        spout = c + out * 0.8 + vec(0, -0.2, 0)
        s.rope("Fondue", FONDUE, [spout, spout + out * 0.7 + vec(0, 0.05, 0), spout + out * 1.35 + vec(0, -0.7, 0), spout + out * 1.62 + vec(0, -2.0, 0)], [0.1, 0.12, 0.13, 0.2], sides=8, samples=3, reflectance=0.12)
        s.ring("Fondue", FONDUE, spout + out * 1.62 + vec(0, -1.98, 0), 0.42, 0.06, tol=0.03, reflectance=0.12)

    # the mouse, kneeling; its feet stand on y = Y
    Y = 5.15
    y = lambda h: Y + h  # noqa: E731
    globe_c, globe_r = vec(0, y(11.3), 0.45), 4.5
    torso = blend(
        [
            ellipsoid((0, y(2.5), 0.45), (1.35, 1.25, 1.25)),
            ellipsoid((0, y(3.9), 0.15), (1.4, 1.3, 1.1)),
            ellipsoid((0, y(5.2), 0.05), (1.75, 1.05, 1.1)),
            ellipsoid((0, y(6.1), 0.25), (1.35, 0.8, 0.95)),
        ],
        0.4,
    )
    head = blend(
        [
            ellipsoid((0, y(6.35), -1.35), (1.0, 0.95, 1.0)),
            round_cone((0, y(6.1), -1.9), (0, y(5.55), -2.95), 0.62, 0.24),
            ellipsoid((0.42, y(5.95), -2.1), (0.42, 0.36, 0.4)),
            ellipsoid((-0.42, y(5.95), -2.1), (0.42, 0.36, 0.4)),
        ],
        0.25,
    )
    neck = round_cone((0, y(5.8), -0.1), (0, y(6.2), -1.0), 0.85, 0.75)
    ears = []
    for sx in (-1, 1):
        R = rot_y(-sx * 22)
        ears.append(cut(ellipsoid((sx * 1.35, y(7.0), -1.05), (0.95, 1.0, 0.22), R), ellipsoid((sx * 1.42, y(7.0), -1.3), (0.68, 0.74, 0.24), R), 0.05))
    arms = []
    for sx in (-1, 1):
        sh, el = (sx * 1.6, y(5.6), 0.05), (sx * 3.35, y(6.7), -0.3)
        hand = globe_c + np.array([sx * 0.9, 0.0, -0.34]) / math.hypot(0.9, 0.34) * globe_r + np.array([0, -0.9, 0])
        wr = (float(hand[0]) + sx * 0.12, float(hand[1]) - 0.7, float(hand[2]) - 0.1)
        arms += [round_cone(sh, el, 0.72, 0.5), round_cone(el, wr, 0.5, 0.34)]
        # an open hand, its fingers fanned out over the side of the globe
        palm = vec(wr[0] + sx * 0.05, wr[1] + 0.5, wr[2])
        arms.append(ellipsoid(palm, (0.24, 0.55, 0.52)))
        for fan in (-34, -11, 11, 34):
            d = vec(-sx * 0.16, math.cos(math.radians(fan)), math.sin(math.radians(fan)))
            q = palm + vec(0, 0.3, math.sin(math.radians(fan)) * 0.45)
            mid = q + d * 0.62
            arms += [round_cone(q, mid, 0.17, 0.16), round_cone(mid, mid + (d + vec(-sx * 0.22, 0, 0)) * 0.5, 0.16, 0.13)]
        thumb = palm + vec(-sx * 0.05, -0.15, -0.45)
        arms.append(round_cone(thumb, thumb + vec(-sx * 0.1, 0.35, -0.6), 0.17, 0.13))
    # west knee on the ground, east foot planted
    legs = [
        round_cone((-0.75, y(2.2), 0.3), (-1.25, y(0.75), -1.2), 0.95, 0.62),
        round_cone((-1.25, y(0.62), -1.2), (-1.2, y(0.5), 1.4), 0.55, 0.36),
        round_cone((-1.2, y(0.45), 1.5), (-1.2, y(0.32), 2.3), 0.36, 0.28),
        round_cone((0.75, y(2.3), 0.1), (1.25, y(3.0), -2.1), 0.95, 0.62),
        round_cone((1.25, y(2.9), -2.1), (1.25, y(0.6), -1.75), 0.6, 0.38),
        round_cone((1.25, y(0.35), -1.7), (1.3, y(0.25), -2.95), 0.38, 0.28),
    ]
    tail = tube([(0, y(1.9), 1.5), (0.6, y(0.9), 2.5), (1.9, y(0.28), 2.5), (2.9, y(0.2), 1.3), (2.95, y(0.2), 0.0)], [0.3, 0.24, 0.2, 0.15, 0.08])
    body = blend([torso, neck, head, *arms, *legs, tail], 0.22)
    body = blend([body, *ears], 0.1)
    s.add("Bronze", BRONZE, body, h=0.075, tol=0.018, tris=16000, reflectance=0.12)
    # a sash across the chest and a cloth round the hips
    cloth = cut(cut(blend([ellipsoid((0, y(2.35), 0.35), (1.62, 1.0, 1.55)), round_cone((0.75, y(2.2), 0.0), (1.15, y(2.75), -1.35), 1.1, 0.95), round_cone((-0.75, y(2.1), 0.2), (-1.1, y(1.35), -0.7), 1.12, 0.95)], 0.3), cylinder((0, y(4.6), 0), 4, 1.55)), cylinder((0, y(-0.6), 0), 4, 1.1))
    s.add("Cloth", BRONZE_LIGHT, cloth, h=0.075, tol=0.02, tris=3600, reflectance=0.12)
    chest = blend([torso, neck], 0.22)
    across = region(lambda p: np.abs((p[:, 0] - 0.1) * 0.8 - (p[:, 1] - y(4.6)) * 0.6) - 0.42, vec(-2.4, y(2.6), -2), vec(2.4, y(6.9), 2.4))
    s.add("Cloth", BRONZE_LIGHT, on_surface(chest, across, 0.13, 0.05, 0.05), h=0.07, tol=0.02, tris=2200, reflectance=0.12)
    nose = vec(0, y(5.52), -3.12)
    s.add("Dark", (60, 40, 30), ellipsoid(nose, (0.2, 0.16, 0.14)), h=0.03, tris=200)
    for sx in (-1, 1):
        p = exit_point(head, (sx * 0.45, y(6.45), -1.5), (sx * 0.35, 0.25, -1.0))
        s.add("Dark", (60, 40, 30), sphere(p, 0.13), h=0.025, tris=160)
        for k in range(3):
            q = vec(sx * 0.62, y(5.86 - 0.12 * k), -2.5)
            s.rope("Dark", (60, 40, 30), [q, q + vec(sx * 0.8, 0.12 - 0.14 * k, 0.1), q + vec(sx * 1.45, 0.02 - 0.26 * k, 0.35)], [0.03, 0.025, 0.012], sides=5, samples=3)
    # the world
    rng = np.random.default_rng(1902)
    holes = []
    for k in range(34):
        z = 1 - 2 * (k + 0.5) / 34
        a = k * 2.399963
        d = vec(math.sqrt(1 - z * z) * math.cos(a), z, math.sqrt(1 - z * z) * math.sin(a))
        r = float(rng.uniform(0.35, 0.95))
        holes.append(sphere(globe_c + d * (globe_r + r * 0.28), r))
    s.add("Cheese", SWISS, cut(sphere(globe_c, globe_r), union(*holes), 0.08), h=0.085, tol=0.018, tris=15000)
    s.ring("Gold", GOLD, globe_c, globe_r + 0.42, 0.17, R=rot_x(18), tol=0.03, reflectance=0.25)
    s.ring("Gold", GOLD, globe_c, globe_r + 0.72, 0.14, R=rot_y(20) @ rot_x(90), tol=0.03, reflectance=0.25)
    # a brass plaque on the pedestal, facing the Hall of Cheeses' arch
    s.box("Gold", GOLD, (0, 3.35, -3.52), (1.45, 0.62, 0.12), 0.05, reflectance=0.25)
    s.anchor("Plaque", (0, 3.35, -3.65), size=(2.7, 1.1))
    return s


MODELS = {
    "ColumnRotunda": rotunda_column(16.0),
    "ColumnGallery": rotunda_column(11.85),
    "RotundaBalcony": balcony,
    "RotundaRail": balcony_rail,
    "RotundaLandingRail": landing_rail,
    "RotundaStairWest": stair(1),
    "RotundaStairEast": stair(-1),
    "NewelMouse": newel_mouse,
    "RotundaDome": dome_inside,
    "RotundaDomeRoof": dome_outside,
    "ArchSurround": arch_surround,
    "RotundaMosaic": mosaic,
    "CheeseAtlas": atlas,
}
