"""The museum's front portico above its columns: a full classical entablature (architrave with
two fasciae, a frieze for the museum's name, a cornice with dentils) wrapping round both sides,
a coffered ceiling over the porch, and the pediment: tympanum, raking cornices mitred at the
apex, a lead roof with a ridge roll and plinths for acroteria. Also the uplights at the column
feet."""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, extrude_mesh
from mesher import Mesh, box_mesh, merge
from model import Sculpt
from palette import BLACK
from props_staff import _rod
from sdf import rot_y, rot_z

STONE = (226, 214, 190)
STONE_DARK = (196, 184, 160)
STONE_SHADE = (208, 196, 172)
LEAD = (104, 114, 128)
ALONG_X = rot_y(90)  # an outline drawn in (out, y) carried along x; out becomes -z

# the entablature's front profile: (out from the frieze's face, y up from the column tops)
ENTABLATURE = [
    (-1.0, 0.0), (0.0, 0.0), (0.0, 0.35), (0.08, 0.35), (0.08, 0.75), (0.13, 0.76), (0.16, 0.8),
    (0.16, 0.9), (0.0, 0.9), (0.0, 2.0), (0.05, 2.02), (0.12, 2.08), (0.17, 2.14), (0.2, 2.2),
    (0.2, 2.45), (0.88, 2.45), (0.88, 2.8), (0.94, 2.8), (0.94, 2.85), (0.99, 2.87), (1.04, 2.92),
    (1.07, 2.98), (1.1, 3.04), (1.14, 3.08), (1.18, 3.1), (-1.0, 3.1),
]
# the raking cornice: (out from the tympanum, up from the slope)
RAKING = [
    (-1.0, 0.0), (0.0, 0.0), (0.04, 0.03), (0.12, 0.1), (0.2, 0.16), (0.24, 0.2), (0.88, 0.2),
    (0.88, 0.52), (0.94, 0.52), (0.94, 0.56), (1.0, 0.6), (1.06, 0.66), (1.12, 0.72), (1.18, 0.76),
    (-1.0, 0.76),
]


def _flip_x(m: Mesh) -> Mesh:
    v = m.verts.copy()
    v[:, 0] = -v[:, 0]
    n = m.normals.copy()
    n[:, 0] = -n[:, 0]
    return Mesh(v, m.faces[:, ::-1].copy(), n)


def _wrapped_run(profile, hx: float, zf: float, zb: float) -> Solid:
    """A moulding run along the front at z = zf (out toward -z) from side to side, turning back
    along both sides (out toward +-x) to z = zb, mitred at the two front corners."""
    reach = max(p[0] for p in profile) + 0.5
    front = Solid.of(extrude_mesh(profile, -hx - reach, hx + reach, R=ALONG_X, t=(0, 0, zf), crease_deg=30.0))
    pieces = []
    L = 40.0
    for sx in (-1, 1):
        cut = Solid.of(box_mesh((sx * (hx + L / math.sqrt(2)), 0.0, zf + L / math.sqrt(2)), (L, 12.0, L), 0.0, R=rot_y(-45 if sx > 0 else -135)))
        front = front - cut
        side = extrude_mesh(profile, zf - reach, zb, crease_deg=30.0)
        v = side.verts.copy()
        v[:, 0] = hx + v[:, 0]
        side = Mesh(v, side.faces, side.normals)
        if sx < 0:
            side = _flip_x(side)
        pieces.append(Solid.of(side) & cut)
    return Solid.union_all([front] + pieces)


def portico_top(hx: float = 18.0, depth: float = 11.5, pitch: float = 20.0) -> Sculpt:
    """Everything above the portico's columns (the origin on the Hall's front wall at the height
    of the column tops, the portico reaching out to z = -depth, the street toward -Z). Anchors:
    Frieze (the museum's name), Apex, EaveL and EaveR (for acroteria)."""
    s = Sculpt()
    D = depth
    # the block of the entablature, with a coffered ceiling behind the column line
    body = Solid.of(box_mesh((0, 1.425, -D / 2), (hx, 1.425, D / 2), 0.0))
    cuts = []
    for z in (-7.0, -4.4, -1.8):
        x = -hx + 1.6
        while x <= hx - 1.5:
            cuts.append(Solid.of(box_mesh((x, 0.0, z), (1.0, 0.16, 1.0), 0.0)))
            cuts.append(Solid.of(box_mesh((x, 0.0, z), (0.7, 0.3, 0.7), 0.0)))
            x += 2.6
    body = body - Solid.union_all(cuts)
    s.mesh("Stone", STONE, body.mesh())
    # the moulded entablature, wrapped round the front and both sides
    s.mesh("Stone", STONE, _wrapped_run(ENTABLATURE, hx, -D, -0.02).mesh())
    # dentils under the corona
    teeth = []
    x = -hx + 0.25
    while x <= hx - 0.2:
        teeth.append(box_mesh((x, 2.325, -D - 0.29), (0.1, 0.12, 0.09), 0.0))
        x += 0.42
    for sx in (-1, 1):
        z = -D + 0.25
        while z <= -0.4:
            teeth.append(box_mesh((sx * (hx + 0.29), 2.325, z), (0.09, 0.12, 0.1), 0.0))
            z += 0.42
    s.mesh("Dentils", STONE_DARK, merge(teeth))
    # the pediment: tympanum, raking cornices and the roof
    a = math.radians(pitch)
    base = 2.85
    apex = base + hx * math.tan(a)
    ridge_y = apex + 0.76 / math.cos(a)  # where the two roof planes meet
    eave_y = ridge_y - hx * math.tan(a)
    gable = [(-hx, base), (hx, base), (hx, eave_y), (0.0, ridge_y), (-hx, eave_y)]
    s.mesh("Tympanum", STONE_SHADE, extrude_mesh(gable, -D, 0.0))
    run = (hx + 2.0) / math.cos(a)
    left = extrude_mesh(RAKING, -run, 0.0, R=rot_z(math.degrees(a)) @ ALONG_X, t=(0.0, apex, -D), crease_deg=30.0)
    keep_l = Solid.of(box_mesh((-(hx + 1.18) / 2, 8.0, -D), ((hx + 1.18) / 2, 8.0 - base, 3.0), 0.0))
    keep_r = Solid.of(box_mesh(((hx + 1.18) / 2, 8.0, -D), ((hx + 1.18) / 2, 8.0 - base, 3.0), 0.0))
    raking = (Solid.of(left) & keep_l) + (Solid.of(_flip_x(left)) & keep_r)
    s.mesh("Stone", STONE, raking.mesh())
    # the lead roof: a slab down each side from the ridge, past the cornice at the eaves
    ridge = np.array([0.0, ridge_y, 0.0])
    slope_len = (hx + 1.3) / math.cos(a)
    roofs = []
    for sx in (-1, 1):
        u = np.array([sx * math.cos(a), -math.sin(a), 0.0])  # down the slope
        n = np.array([sx * math.sin(a), math.cos(a), 0.0])  # out of the roof
        c = ridge + u * slope_len / 2 + n * 0.07 + np.array([0.0, 0.0, -(D + 1.2) / 2])
        roofs.append(box_mesh(tuple(c), (slope_len / 2, 0.07, (D + 1.2) / 2), 0.0, R=rot_z(-sx * math.degrees(a))))
    s.mesh("Roof", LEAD, merge(roofs))
    s.mesh("Roof", LEAD, _rod((0.0, ridge[1] + 0.1, -D - 1.25), (0.0, ridge[1] + 0.1, 0.0), 0.16, 10))
    # lead rolls running down the roof every few studs
    rolls = []
    for sx in (-1, 1):
        u = np.array([sx * math.cos(a), -math.sin(a), 0.0])
        n = np.array([sx * math.sin(a), math.cos(a), 0.0])
        for z in np.arange(-D + 0.8, -0.2, 2.2):
            p0 = ridge + n * 0.14 + np.array([0.0, 0.0, z])
            p1 = p0 + u * (slope_len - 0.2)
            rolls.append(_rod(tuple(p0), tuple(p1), 0.05, 6))
    s.mesh("Roof", LEAD, merge(rolls))
    # plinths for acroteria at the apex and over the two front corners
    top_apex = (0.0, ridge[1] - 0.1, -D - 0.4)
    s.box("Plinths", STONE, (0.0, top_apex[1] + 0.45, -D - 0.4), (0.6, 0.5, 0.6), 0.03, tol=0.01)
    s.box("Plinths", STONE_DARK, (0.0, top_apex[1] + 0.99, -D - 0.4), (0.68, 0.06, 0.68), 0.02, tol=0.01)
    for sx in (-1, 1):
        x = sx * (hx + 0.3)
        s.box("Plinths", STONE, (x, 3.1 + 0.6, -D - 0.45), (0.55, 0.6, 0.55), 0.03, tol=0.01)
        s.box("Plinths", STONE_DARK, (x, 3.1 + 1.24, -D - 0.45), (0.62, 0.05, 0.62), 0.02, tol=0.01)
    s.anchor("Frieze", (0.0, 1.45, -D - 0.015), size=(2 * hx - 3.0, 0.9))
    s.anchor("Apex", (0.0, top_apex[1] + 1.05, -D - 0.4))
    s.anchor("EaveL", (-(hx + 0.3), 3.1 + 1.29, -D - 0.45))
    s.anchor("EaveR", (hx + 0.3, 3.1 + 1.29, -D - 0.45))
    return s


def uplight() -> Sculpt:
    """A floor uplight in front of a column (its foot at the origin, tipped toward -Z where the
    column stands): a squat black drum on a swivel bracket with a glowing lens (part Lens; anchor
    Lens looks along the beam)."""
    s = Sculpt()
    s.box("Housing", BLACK, (0, 0.03, 0), (0.32, 0.03, 0.26), 0.02, tol=0.01)
    for sx in (-1, 1):
        s.box("Housing", BLACK, (sx * 0.36, 0.2, 0), (0.025, 0.17, 0.08), 0.01, tol=0.01)
    tilt = np.array([[1, 0, 0], [0, math.cos(math.radians(-14)), -math.sin(math.radians(-14))], [0, math.sin(math.radians(-14)), math.cos(math.radians(-14))]])
    s.lathe("Housing", BLACK, [(0, 0), (0.3, 0), (0.33, 0.06), (0.33, 0.3), (0.3, 0.32), (0, 0.32)], at=(0, 0.08, 0), R=tilt, segments=16)
    s.lathe("Lens", (255, 236, 190), [(0, 0), (0.26, 0), (0.24, 0.03), (0, 0.035)], at=tuple(np.array([0, 0.08, 0]) + tilt @ np.array([0, 0.32, 0])), R=tilt, segments=16)
    s.style("Lens", material="Neon")
    s.anchor("Lens", tuple(np.array([0, 0.08, 0]) + tilt @ np.array([0, 0.36, 0])), look=tuple(tilt @ np.array([0, 1.0, 0])), up=tuple(tilt @ np.array([0, 0, 1.0])))
    return s


MODELS = {
    "PorticoTop": portico_top,
    "Uplight": uplight,
}
