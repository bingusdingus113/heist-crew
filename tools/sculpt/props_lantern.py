"""The Hall's glass lantern: a Victorian iron-and-glass roof over the opening in the Hall's
ceiling. A lined curb, moulded eaves with gutters, heavy rafters every 8 studs and slim glazing
bars between them, purlins, a ridge crested with little cheese wedges and finials at both ends,
glazed gables with a round window, and decorative iron trusses under the glass that read from
the Hall floor. The glass is its own model so it can skip shadows (moonlight falls through)."""

from __future__ import annotations

import math

import numpy as np

from csg import extrude_mesh
from mesher import box_mesh, lathe_mesh, merge, sweep_mesh
from model import Sculpt
from palette import CHEESE, RIND
from props_staff import _rod
from sdf import rot_x, rot_y

IRON = (232, 234, 238)  # painted white, as the old lantern was
IRON_DARK = (196, 200, 208)
MEMBRANE = (78, 82, 90)
CAPPING = (176, 180, 188)
GLASS = (170, 210, 235)

W, HALF, RISE = 64.0, 16.0, 5.5  # the opening's length (x), half its depth (z), the roof's rise
EAVE_Y = 0.42  # where the glass starts over each eave
RIDGE_Y = RISE
ALONG_X_AXIS = np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]])  # turns a lathe's +Y axis to +X


def _slope_frame(side: int):
    """For the north (side -1) or south (side 1) slope: a point on the glass at the eave, the
    unit vector up the slope, its length, and the rotation that lays a box's local z along it."""
    p0 = np.array([0.0, EAVE_Y, side * HALF])
    p1 = np.array([0.0, RIDGE_Y, 0.0])
    d = p1 - p0
    L = float(np.linalg.norm(d))
    u = d / L
    angle = math.degrees(math.atan2(RIDGE_Y - EAVE_Y, HALF))
    # rot_x(+angle) tips local +z upward; the north slope runs toward +z, the south toward -z
    R = rot_x(-angle) if side < 0 else rot_x(angle) @ rot_y(180)
    return p0, u, L, R


def hall_lantern() -> Sculpt:
    """The lantern's frame (the origin in the middle of the opening at the top of its curb, the
    ridge along x): everything but the glass."""
    s = Sculpt()
    hx = W / 2
    # the curb: membrane-dressed upstands with a capping, and a white lining facing the Hall
    walls, caps, lining = [], [], []
    for sz in (-1, 1):
        walls.append(box_mesh((0.0, -1.0, sz * (HALF + 0.5)), (hx + 1.0, 1.0, 0.5), 0.0))
        caps.append(box_mesh((0.0, 0.03, sz * (HALF + 0.5)), (hx + 1.05, 0.04, 0.56), 0.0))
        caps.append(box_mesh((0.0, -0.08, sz * (HALF + 1.04)), (hx + 1.05, 0.12, 0.025), 0.0))
        lining.append(box_mesh((0.0, -1.05, sz * (HALF - 0.05)), (hx, 1.05, 0.05), 0.0))
    for sx in (-1, 1):
        walls.append(box_mesh((sx * (hx + 0.5), -1.0, 0.0), (0.5, 1.0, HALF), 0.0))
        caps.append(box_mesh((sx * (hx + 0.5), 0.03, 0.0), (0.56, 0.04, HALF + 1.05), 0.0))
        caps.append(box_mesh((sx * (hx + 1.04), -0.08, 0.0), (0.025, 0.12, HALF + 1.05), 0.0))
        lining.append(box_mesh((sx * (hx - 0.05), -1.05, 0.0), (0.05, 1.05, HALF), 0.0))
    s.mesh("Curb", MEMBRANE, merge(walls))
    s.mesh("Capping", CAPPING, merge(caps))
    s.mesh("Lining", IRON, merge(lining))
    # moulded eaves with a gutter along both long sides
    eave = [(0.0, 0.0), (0.42, 0.0), (0.5, 0.06), (0.56, 0.16), (0.56, 0.32), (0.62, 0.38), (0.62, 0.46), (0.4, 0.46), (0.4, 0.34), (0.16, 0.3), (0.0, 0.42)]
    for sz in (-1, 1):
        m = extrude_mesh(eave, -hx - 0.3, hx + 0.3, R=rot_y(-90 if sz > 0 else 90), crease_deg=30.0)
        v = m.verts.copy()
        v[:, 2] += sz * (HALF - 0.3)
        s.mesh("Eaves", IRON, type(m)(v, m.faces, m.normals))
    # rafters: heavy ones every 8 studs, slim glazing bars every 2 between them, capped on top
    heavy, slim = [], []
    for side in (-1, 1):
        p0, u, L, R = _slope_frame(side)
        mid = p0 + u * L / 2
        n = np.cross(u, np.array([1.0, 0.0, 0.0])) * -side  # out of the glass
        if n[1] < 0:
            n = -n
        for k in range(-16, 17):
            x = k * 2.0
            if abs(x) > hx - 0.1:
                continue
            if k % 4 == 0:
                heavy.append(box_mesh(tuple(mid + np.array([x, 0, 0]) - n * 0.16), (0.16, 0.18, L / 2), 0.0, R=R))
                heavy.append(box_mesh(tuple(mid + np.array([x, 0, 0]) + n * 0.06), (0.2, 0.04, L / 2), 0.0, R=R))
            else:
                slim.append(box_mesh(tuple(mid + np.array([x, 0, 0]) - n * 0.08), (0.06, 0.1, L / 2), 0.0, R=R))
                slim.append(box_mesh(tuple(mid + np.array([x, 0, 0]) + n * 0.05), (0.1, 0.03, L / 2), 0.0, R=R))
        for f in (1 / 3, 2 / 3):
            c = p0 + u * L * f - n * 0.3
            heavy.append(box_mesh(tuple(c), (hx, 0.14, 0.12), 0.0, R=R))
    s.mesh("Rafters", IRON, merge(heavy))
    s.mesh("GlazingBars", IRON_DARK, merge(slim))
    # the ridge: a moulded beam, a roll on top, cheese-wedge cresting and two finials
    ridge = [(-0.35, -0.5), (0.35, -0.5), (0.35, -0.1), (0.42, 0.0), (0.3, 0.12), (-0.3, 0.12), (-0.42, 0.0), (-0.35, -0.1)]
    s.mesh("Ridge", IRON, extrude_mesh(ridge, -hx - 0.4, hx + 0.4, R=rot_y(90), t=(0.0, RIDGE_Y + 0.05, 0.0), crease_deg=30.0))
    s.mesh("Ridge", IRON, _rod((-hx - 0.4, RIDGE_Y + 0.22, 0.0), (hx + 0.4, RIDGE_Y + 0.22, 0.0), 0.1, 8))
    wedges, rinds = [], []
    x = -hx + 0.8
    while x < hx - 0.6:
        tri = [(-0.22, 0.0), (0.22, 0.0), (-0.22, 0.42)]
        wedges.append(extrude_mesh(tri, -0.12, 0.12, t=(x, RIDGE_Y + 0.3, 0.0)))
        rinds.append(box_mesh((x - 0.25, RIDGE_Y + 0.51, 0.0), (0.03, 0.21, 0.125), 0.0))
        x += 0.8
    s.mesh("Cresting", CHEESE, merge(wedges))
    s.mesh("Cresting", RIND, merge(rinds))
    spire = [(0.0, 0.0), (0.22, 0.0), (0.22, 0.12), (0.12, 0.2), (0.1, 0.5), (0.18, 0.62), (0.2, 0.74), (0.14, 0.86), (0.06, 0.9), (0.04, 1.3), (0.0, 1.42)]
    for sx in (-1, 1):
        s.mesh("Finials", IRON, lathe_mesh(spire, 12, None, np.array([sx * (hx + 0.2), RIDGE_Y + 0.17, 0.0]), 40.0))
        s.lathe("Finials", CHEESE, [(0, 0), (0.12, 0.02), (0.15, 0.12), (0.12, 0.24), (0, 0.27)], at=(sx * (hx + 0.2), RIDGE_Y + 0.75, 0.0), segments=10)
    # the gables: frame bars along the rakes, vertical bars, and a round window
    bars = []
    for sx in (-1, 1):
        xg = sx * hx
        for side in (-1, 1):
            a = np.array([xg, EAVE_Y, side * HALF])
            b = np.array([xg, RIDGE_Y, 0.0])
            bars.append(_rod(tuple(a), tuple(b), 0.14, 6))
        for z in np.arange(-HALF + 2.0, HALF - 1.0, 2.0):
            ytop = EAVE_Y + (RIDGE_Y - EAVE_Y) * (1 - abs(z) / HALF)
            if abs(z) < 2.2 and ytop > 2.0:
                bars.append(box_mesh((xg, (EAVE_Y + 0.9) / 2, z), (0.05, (0.9 - EAVE_Y) / 2 + 0.02, 0.05), 0.0))
                bars.append(box_mesh((xg, (3.9 + ytop) / 2, z), (0.05, (ytop - 3.9) / 2, 0.05), 0.0))
            else:
                bars.append(box_mesh((xg, (EAVE_Y + ytop) / 2, z), (0.05, (ytop - EAVE_Y) / 2, 0.05), 0.0))
        bars.append(box_mesh((xg, EAVE_Y, 0.0), (0.1, 0.1, HALF), 0.0))
        ring = [(1.5 + 0.12 * math.cos(t), 0.12 * math.sin(t)) for t in np.linspace(-math.pi, math.pi, 7)]
        bars.append(lathe_mesh(ring, 24, ALONG_X_AXIS, np.array([xg, 2.4, 0.0]), 80.0))
    s.mesh("Gables", IRON, merge(bars))
    # iron trusses under the heavy rafters, bearing on the curb: a tie rod, a king post up to the
    # ridge, and gently arched braces from the curb to the king post
    trusses = []
    tie_y, brace_top = -0.3, 3.6
    for k in range(-3, 4):
        x = k * 8.0
        trusses.append(_rod((x, tie_y, -HALF + 0.1), (x, tie_y, HALF - 0.1), 0.06, 6))
        trusses.append(_rod((x, tie_y, 0.0), (x, RIDGE_Y - 0.45, 0.0), 0.07, 6))
        for side in (-1, 1):
            pts = []
            for t in np.linspace(0.0, 1.0, 9):
                z = side * (HALF - 0.5) * (1 - t)
                y = tie_y + (brace_top - tie_y) * t + 0.3 * math.sin(t * math.pi)
                pts.append((x, y, z))
            trusses.append(sweep_mesh(pts, 0.08, 6, 3, True))
            # a ring where each brace meets the tie
            trusses.append(lathe_mesh([(0.16, -0.04), (0.24, -0.04), (0.24, 0.04), (0.16, 0.04), (0.16, -0.04)], 10, ALONG_X_AXIS, np.array([x, tie_y + 0.35, side * (HALF - 2.2)]), 80.0))
        trusses.append(lathe_mesh([(0.0, -0.1), (0.3, -0.1), (0.3, 0.1), (0.0, 0.1)], 12, ALONG_X_AXIS, np.array([x, brace_top + 0.1, 0.0]), 40.0))
    s.mesh("Trusses", IRON_DARK, merge(trusses))
    return s


def hall_lantern_glass() -> Sculpt:
    """The lantern's glass (same origin as HallLantern): the two slopes and the two gables."""
    s = Sculpt()
    hx = W / 2
    panes = []
    for side in (-1, 1):
        p0, u, L, R = _slope_frame(side)
        panes.append(box_mesh(tuple(p0 + u * L / 2), (hx, 0.04, L / 2), 0.0, R=R))
    for sx in (-1, 1):
        tri = [(-HALF, EAVE_Y), (HALF, EAVE_Y), (0.0, RIDGE_Y)]
        m = extrude_mesh(tri, -0.03, 0.03, R=rot_y(90), t=(sx * hx, 0.0, 0.0))
        panes.append(m)
    s.mesh("Glass", GLASS, merge(panes))
    s.style("Glass", transparency=0.62, material="Glass")
    return s


MODELS = {
    "HallLantern": hall_lantern,
    "HallLanternGlass": hall_lantern_glass,
}
