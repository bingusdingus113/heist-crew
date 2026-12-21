"""The Vault and its corridor, sculpted: the Grand Gouda on its cushion and plinth, the laser
posts round it, the placard, the round vault door, safety deposit boxes, gold-wrapped cheddar,
the cash table and the alarm beacons.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise.
"""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, band_mesh, circle, extrude_mesh, frame_mesh, rounded_prism, rounded_rect, sheet_mesh
from mesher import box_mesh, loft_mesh
from model import Sculpt
from palette import BLACK, BRASS, CHARCOAL, CHROME, CREAM, NAVY, RED, STEEL, STRIPE, WHITE
from props_gallery import GOLD, GOLD_DARK, VELVET
from props_merch import wedge_parts
from sdf import blend, cut, ellipsoid, fillet, rot_x, rot_y, rot_z, round_box, sphere

GOUDA_WAX = (236, 164, 36)
GOUDA_WAX_DARK = (214, 140, 30)
LABEL = (250, 240, 214)
MARBLE_DARK = (60, 64, 76)
STEEL_DARK = (86, 92, 104)
CASH = (96, 170, 96)
BOX_DOOR = (200, 166, 88)
BOX_PANEL_A = (214, 182, 104)
BOX_PANEL_B = (188, 154, 80)
CASH_DARK = (70, 140, 76)
LASER = (255, 40, 40)
WAX_RED = (190, 30, 36)


def _oriented_sheet(P, thickness: float, closed_u: bool, facing):
    """sheet_mesh, flipped if need be so its front faces `facing`."""
    mesh = sheet_mesh(P, thickness=thickness, closed_u=closed_u)
    n = mesh.normals[: P.shape[0] * P.shape[1]].mean(axis=0)
    if float(n @ np.asarray(facing, dtype=np.float64)) < 0:
        mesh = sheet_mesh(P, thickness=thickness, closed_u=closed_u, flip=True)
    return mesh


# ------------------------------------------------------------------ the Grand Gouda


WHEEL_R, FACE_R, HALF_T, DOME = 4.6, 3.7, 1.62, 0.16
WHEEL_Y = 5.35  # the wheel's centre, above the cushion's underside


def _face_depth(r: float) -> float:
    """How far the gently domed face stands out from the wheel's middle plane at radius r."""
    return HALF_T + DOME * (1 - min(1.0, (r / FACE_R) ** 2))


def grand_gouda() -> Sculpt:
    """THE GRAND GOUDA: a giant waxed wheel standing on its edge on a tufted velvet cushion,
    with a scalloped paper label, a prize rosette and a little gold crown worn at an angle.
    Its origin is the underside of the cushion; its label faces -Z (anchor Label)."""
    s = Sculpt()
    # the wheel: domed faces and a fat rounded rim, turned about Z
    prof = []
    for k in range(9):
        r = FACE_R * k / 8
        prof.append((r, -_face_depth(r)))
    for k in range(1, 18):
        a = math.radians(-90 + 180 * k / 18)
        prof.append((FACE_R + (WHEEL_R - FACE_R) * math.cos(a) ** 0.8, HALF_T * math.sin(a)))
    for k in range(8, -1, -1):
        r = FACE_R * k / 8
        prof.append((r, _face_depth(r)))
    centre = np.array([0.0, WHEEL_Y, 0.0])
    s.lathe("Wax", GOUDA_WAX, prof, at=tuple(centre), R=rot_x(-90), segments=48, crease=50.0, reflectance=0.06)

    # the label: a scalloped paper round following the dome of the front face
    rows, cols = 7, 96
    P = np.zeros((rows, cols, 3))
    for j in range(cols):
        th = 2 * math.pi * j / cols
        edge = 2.25 + 0.07 * math.cos(16 * th)
        for i in range(rows):
            r = edge * i / (rows - 1)
            P[i, j] = centre + np.array([r * math.cos(th), r * math.sin(th), -(_face_depth(r) + 0.012)])
    s.mesh("Label", LABEL, _oriented_sheet(P, 0.01, True, (0, 0, -1)))
    # a gold ring printed round the label's edge
    ring = []
    for j in range(cols):
        th = 2 * math.pi * j / cols
        row = []
        for rr in (1.95, 2.05):
            row.append(centre + np.array([rr * math.cos(th), rr * math.sin(th), -(_face_depth(rr) + 0.026)]))
        ring.append(row)
    s.mesh("Print", GOLD_DARK, _oriented_sheet(np.transpose(np.array(ring), (1, 0, 2)), 0.008, True, (0, 0, -1)))
    s.anchor("Label", tuple(centre + np.array([0.0, 0.3, -(_face_depth(0.0) + 0.04)])), size=(3.3, 1.9))

    # a prize rosette pinned low on the face: pleated navy ring, gold button, two tails. Every
    # point is laid onto the domed face, so nothing sinks into the wax.
    def on_face(x: float, y: float, lift: float) -> np.ndarray:
        return centre + np.array([x, y, -(_face_depth(math.hypot(x, y)) + lift)])

    rx, ry = 1.9, -2.05
    rows, cols = 4, 64
    P = np.zeros((rows, cols, 3))
    for j in range(cols):
        th = 2 * math.pi * j / cols
        for i in range(rows):
            f = i / (rows - 1)
            r = 0.3 + 0.48 * f
            P[i, j] = on_face(rx + r * math.cos(th), ry + r * math.sin(th), 0.025 + 0.06 * (0.5 + 0.5 * math.cos(12 * th)) * f)
    s.mesh("Rosette", NAVY, _oriented_sheet(P, 0.02, True, (0, 0, -1)))
    s.lathe("Button", GOLD, fillet([(0, 0), (0.34, 0), (0.33, 0.06), (0.2, 0.12), (0, 0.13)], [0, 0.02, 0.04, 0.04, 0], 3), at=tuple(on_face(rx, ry, 0.05)), R=rot_x(-90), segments=20, reflectance=0.2)
    for side in (-1, 1):
        tail = [tuple(on_face(rx + 0.12 * side, ry - 0.25, 0.045)), tuple(on_face(rx + 0.3 * side, ry - 0.85, 0.03)), tuple(on_face(rx + 0.42 * side, ry - 1.35, 0.03))]
        s.mesh("Rosette", NAVY, band_mesh(tail, 0.3, 0.02, (0, 0, -1), samples=3))

    # the crown, sitting jauntily on top
    lean = rot_z(-13)
    base = centre + 4.38 * np.array([math.sin(math.radians(7.5)), math.cos(math.radians(7.5)), 0.0])
    band = [(0.7, 0.0), (0.82, 0.0), (0.86, 0.06), (0.84, 0.46), (0.88, 0.52), (0.84, 0.58), (0.7, 0.58), (0.7, 0.0)]
    s.lathe("Crown", GOLD, band, at=tuple(base), R=lean, segments=32, crease=40.0, reflectance=0.3)
    s.lathe("CrownVelvet", VELVET, fillet([(0, 0.2), (0.72, 0.2), (0.72, 0.5), (0.55, 0.85), (0, 0.95)], [0, 0, 0.05, 0.2, 0], 4), at=tuple(base), R=lean, segments=24)
    for k in range(5):
        a = 2 * math.pi * k / 5
        p = lean @ np.array([0.8 * math.cos(a), 0.56, 0.8 * math.sin(a)]) + base
        s.lathe("Crown", GOLD, [(0, 0), (0.17, 0), (0.0, 0.6)], at=tuple(p), R=lean, segments=8, reflectance=0.3)
        s.lathe("Crown", GOLD, [(0, -0.1), (0.07, -0.07), (0.1, 0), (0.07, 0.07), (0, 0.1)], at=tuple(lean @ np.array([0.8 * math.cos(a), 1.2, 0.8 * math.sin(a)]) + base), segments=8, reflectance=0.3)
        b = a + math.pi / 5
        g = lean @ np.array([0.87 * math.cos(b), 0.29, 0.87 * math.sin(b)]) + base
        s.lathe("Jewels", RED if k % 2 == 0 else (60, 120, 220), [(0, -0.11), (0.1, -0.05), (0.1, 0.05), (0, 0.11)], at=tuple(g), R=lean @ rot_y(180 - math.degrees(b)) @ rot_z(90), segments=6, reflectance=0.3)

    # the tufted velvet cushion, with gold piping, buttons and corner tassels
    pillow = blend([round_box((0, 0.38, 0), (2.7, 0.38, 1.9), 0.34), ellipsoid((0, 0.5, 0), (2.5, 0.42, 1.72))], 0.25)
    tufts = [(x, z) for x in (-1.3, 0.0, 1.3) for z in (-0.8, 0.8)]
    for x, z in tufts:
        pillow = cut(pillow, sphere((x, 1.06, z), 0.2), 0.08)
    s.add("Cushion", VELVET, pillow, h=0.05, tris=2400)
    loop = [(x, 0.42, z) for x, z in rounded_rect(2.71, 1.91, 0.36, 4)]
    s.rope("Piping", GOLD, loop + [loop[0]], 0.05, sides=6, samples=1, caps=False, reflectance=0.2)
    for x, z in tufts:
        s.lathe("Piping", GOLD, [(0, -0.07), (0.08, -0.04), (0.09, 0), (0.07, 0.04), (0, 0.06)], at=(x, 0.82, z), segments=8, reflectance=0.2)
    for x in (-1, 1):
        for z in (-1, 1):
            c = np.array([x * 2.62, 0.42, z * 1.82])
            foot = np.array([x * 2.88, 0.0, z * 2.08])
            s.rope("Tassels", GOLD, [tuple(c), tuple(foot + np.array([0, 0.3, 0]))], 0.04, sides=5, samples=1)
            s.lathe("Tassels", GOLD, [(0, 0.0), (0.16, 0.0), (0.12, 0.08), (0.08, 0.22), (0.1, 0.27), (0, 0.32)], at=tuple(foot), segments=10, reflectance=0.15)
    return s


def gouda_plinth() -> Sculpt:
    """The Grand Gouda's round plinth: dark marble in two tiers with gold bands, and on top
    a hazard-striped pressure plate (its top at y = 1.35)."""
    s = Sculpt()
    prof = fillet([(0, 0), (5.8, 0), (5.8, 0.35), (5.62, 0.45), (5.4, 0.45), (5.4, 1.1), (5.3, 1.2), (0, 1.2)], [0, 0.03, 0.05, 0.03, 0.02, 0.05, 0.03, 0], 2)
    s.lathe("Marble", MARBLE_DARK, prof, segments=64, crease=40.0, reflectance=0.08)
    s.ring("Gold", GOLD, (0, 0.46, 0), 5.44, 0.06, tol=0.02, reflectance=0.25)
    s.ring("Gold", GOLD, (0, 1.17, 0), 5.3, 0.05, tol=0.02, reflectance=0.25)
    s.lathe("Gold", GOLD, [(4.5, 1.2), (4.66, 1.2), (4.66, 1.215), (4.5, 1.215), (4.5, 1.2)], segments=64, reflectance=0.25)
    plate = Solid.of(box_mesh(np.array([0.0, 1.275, 0.0]), np.array([3.0, 0.075, 2.2]), 0.03, tol=0.02))
    stripes = []
    for i in range(-6, 7):
        stripes.append(Solid.of(box_mesh(np.array([i * 0.85, 1.275, 0.0]), np.array([0.25, 0.2, 4.0]), 0.0, R=rot_y(40))))
    stripes = Solid.union_all(stripes)
    s.mesh("Plate", CHARCOAL, (plate - stripes).mesh())
    s.mesh("Stripes", STRIPE, (plate & stripes).mesh())
    return s


def laser_post() -> Sculpt:
    """A laser post: a heavy foot, a charcoal shaft with glowing red rings where the beams leave
    it (y = 1.2 and 2.6), and a red lens on top."""
    s = Sculpt()
    prof = fillet([(0, 0), (0.44, 0), (0.44, 0.09), (0.3, 0.17), (0.16, 0.26), (0.16, 3.08), (0.25, 3.12), (0.27, 3.46), (0.21, 3.52), (0, 3.52)], [0, 0.02, 0.03, 0.06, 0.04, 0.03, 0.02, 0.03, 0.02, 0], 2)
    s.lathe("Post", CHARCOAL, prof, segments=16, reflectance=0.1)
    for y in (1.2, 2.6):
        s.lathe("Post", BLACK, fillet([(0.15, y - 0.16), (0.23, y - 0.16), (0.23, y + 0.16), (0.15, y + 0.16), (0.15, y - 0.16)], [0, 0.03, 0.03, 0, 0], 2), segments=16)
        s.ring("Glow", LASER, (0, y, 0), 0.235, 0.035, tol=0.02)
    s.lathe("Glow", LASER, fillet([(0, 3.5), (0.17, 3.5), (0.15, 3.62), (0, 3.7)], [0, 0.02, 0.05, 0], 3), segments=12)
    s.style("Glow", material="Neon")
    return s


def gouda_placard() -> Sculpt:
    """The Grand Gouda's placard: a navy card in a gilt frame on a brass lectern post, tipped
    back to be read (anchor Card)."""
    s = Sculpt()
    s.lathe("Brass", GOLD, fillet([(0, 0), (0.55, 0), (0.55, 0.06), (0.36, 0.14), (0.12, 0.26), (0.08, 0.34), (0.08, 2.6), (0.14, 2.66), (0.14, 2.76), (0, 2.76)], [0, 0.02, 0.02, 0.06, 0.04, 0.02, 0.02, 0.02, 0.01, 0], 2), segments=20, reflectance=0.25)
    tilt = rot_x(20)
    c = np.array([0.0, 3.25, 0.0])
    s.box("Brass", GOLD, (0, 2.9, 0.1), (0.5, 0.14, 0.14), 0.04, tol=0.01, reflectance=0.25)
    s.mesh("Card", NAVY, box_mesh(c, np.array([1.7, 0.9, 0.05]), 0.02, R=tilt, tol=0.01))
    frame = frame_mesh(1.62, 0.82, [(0.0, -0.06), (0.0, -0.09), (0.04, -0.12), (0.1, -0.12), (0.14, -0.09), (0.14, 0.04)])
    s.mesh("Frame", GOLD, _placed(frame, tilt, c), reflectance=0.25)
    look = tilt @ np.array([0.0, 0.0, -1.0])
    s.anchor("Card", tuple(c + look * 0.07), look=tuple(look), up=tuple(tilt @ np.array([0.0, 1.0, 0.0])), size=(3.1, 1.5))
    return s


# ------------------------------------------------------------------ the vault door


def _gear_outline(r_root: float, r_tip: float, teeth: int):
    pts = []
    for k in range(teeth):
        a0 = 2 * math.pi * k / teeth
        p = 2 * math.pi / teeth
        for r, f in ((r_root, 0.0), (r_tip, 0.22), (r_tip, 0.48), (r_root, 0.7)):
            pts.append((r * math.cos(a0 + f * p), r * math.sin(a0 + f * p)))
    return pts


def vault_door() -> Sculpt:
    """The round vault door, 13.2 across and 2.6 thick. Its origin is the disc's centre and,
    unlike the other models, its FRONT faces +Z: stepped rings, twelve locking bolts round the
    rim, a six-spoke wheel, a combination dial and a brass maker's plate (anchor Nameplate). The
    back shows the bolt bars and gears."""
    s = Sculpt()
    turn = rot_x(90)  # lathe profiles run up +Z: their "top" is the door's front
    disc = fillet([(0, -1.3), (6.25, -1.3), (6.6, -0.95), (6.6, 0.95), (6.4, 1.3), (0, 1.3)], [0, 0.05, 0.06, 0.06, 0.05, 0], 3)
    s.lathe("Steel", STEEL, disc, R=turn, segments=64, crease=40.0, reflectance=0.12)
    s.lathe("Chrome", CHROME, fillet([(5.15, 1.25), (5.8, 1.25), (5.8, 1.4), (5.72, 1.5), (5.23, 1.5), (5.15, 1.4), (5.15, 1.25)], [0, 0, 0.03, 0.03, 0.03, 0.03, 0], 2), R=turn, segments=64, crease=40.0, reflectance=0.3)
    s.lathe("StepDark", STEEL_DARK, fillet([(0, 1.25), (4.8, 1.25), (4.8, 1.38), (4.68, 1.48), (0, 1.48)], [0, 0, 0.03, 0.05, 0], 2), R=turn, segments=64, crease=40.0, reflectance=0.1)
    # twelve locking bolts standing out of the rim
    for k in range(12):
        a = math.radians(k * 30 + 15)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        s.cyl("Chrome", CHROME, tuple(d * 6.1), tuple(d * 7.35), 0.36, r=0.1, tol=0.02, reflectance=0.3)
    # the wheel: a hub with six spokes and round knobs
    s.lathe("Chrome", CHROME, fillet([(0, 1.45), (1.0, 1.45), (1.0, 1.8), (0.82, 1.98), (0.45, 2.08), (0, 2.12)], [0, 0, 0.06, 0.1, 0.08, 0], 3), R=turn, segments=28, reflectance=0.3)
    for k in range(6):
        a = math.radians(k * 60 + 30)
        d = np.array([math.cos(a), math.sin(a), 0.0])
        s.cyl("Chrome", CHROME, tuple(d * 0.7 + np.array([0, 0, 1.9])), tuple(d * 2.8 + np.array([0, 0, 1.9])), 0.15, r=0.0, tol=0.02, reflectance=0.3)
        s.lathe("Chrome", CHROME, [(0, -0.32), (0.22, -0.23), (0.32, 0), (0.22, 0.23), (0, 0.32)], at=tuple(d * 2.9 + np.array([0, 0, 1.9])), segments=12, reflectance=0.3)
    # the combination dial, up and to the left
    dc = np.array([3.95 * math.cos(math.radians(135)), 3.95 * math.sin(math.radians(135)), 1.48])
    s.lathe("Chrome", CHROME, fillet([(0, 0), (0.66, 0), (0.66, 0.1), (0.6, 0.16), (0, 0.16)], [0, 0, 0.03, 0.02, 0], 2), at=tuple(dc), R=turn, segments=24, reflectance=0.3)
    s.lathe("Dial", BLACK, fillet([(0, 0.16), (0.56, 0.16), (0.56, 0.26), (0.46, 0.32), (0, 0.33)], [0, 0, 0.03, 0.03, 0], 2), at=tuple(dc), R=turn, segments=24)
    s.lathe("Chrome", CHROME, fillet([(0, 0.3), (0.16, 0.3), (0.16, 0.5), (0, 0.52)], [0, 0, 0.04, 0], 2), at=tuple(dc), R=turn, segments=12, reflectance=0.3)
    for k in range(20):
        a = 2 * math.pi * k / 20
        long = k % 5 == 0
        c = dc + np.array([0.47 * math.cos(a), 0.47 * math.sin(a), 0.3])
        s.box("Ticks", WHITE, tuple(c), (0.012, 0.07 if long else 0.04, 0.008), 0.0, R=rot_z(math.degrees(a) - 90))
    s.mesh("Ticks", WHITE, extrude_mesh([(-0.08, 0.0), (0.08, 0.0), (0.0, -0.13)], 1.64, 1.66, t=(dc[0], dc[1] + 0.72, 0.0)))
    # the maker's plate, under the wheel
    s.box("Plate", GOLD, (0, -3.85, 1.52), (1.7, 0.33, 0.05), 0.03, tol=0.01, reflectance=0.25)
    s.anchor("Nameplate", (0, -3.85, 1.58), look=(0, 0, 1), size=(3.25, 0.6))
    # the back: a mechanism plate, three bolt bars out to the rim, and gears
    s.mesh("BackPlate", STEEL_DARK, rounded_prism(rounded_rect(4.0, 4.0, 0.6, 6), -1.55, -1.25, 0.06, segments=6).mesh())
    for y in (-2.4, 0.0, 2.4):
        half = math.sqrt(6.1 ** 2 - y ** 2)
        s.cyl("Chrome", CHROME, (-half, y, -1.72), (half, y, -1.72), 0.24, r=0.06, tol=0.02, reflectance=0.3)
    for (x, y, r) in ((-2.2, 1.2, 1.05), (2.2, -1.2, 1.05), (0.0, 0.0, 0.75)):
        gear = extrude_mesh(_gear_outline(r - 0.14, r + 0.08, 14 if r > 1 else 10), -2.15, -1.88, holes=[circle(0, 0, 0.18, 12)], t=(x, y, 0.0))
        s.mesh("Gears", BRASS, gear, reflectance=0.2)
        s.cyl("Chrome", CHROME, (x, y, -1.55), (x, y, -2.25), 0.16, r=0.04, tol=0.02, reflectance=0.3)
    # hinge arms reaching from the rim into the wall
    for y in (-3.6, 3.6):
        s.box("Hinge", STEEL_DARK, (6.4, y, 0.0), (1.1, 0.5, 0.6), 0.1, tol=0.02, reflectance=0.1)
    return s


# ------------------------------------------------------------------ deposit boxes


def deposit_column(open_row: int):
    """One column of safety deposit boxes on a wall (origin on the wall, bottom centre, facing
    -Z): seven brass doors, 2 x 1.5 each, with raised panels (PanelsA and PanelsB alternate, so
    neighbouring columns can swap them for a checkerboard) and two keyholes each. When
    open_row is 1 to 7, that box's drawer is pulled out, with Cash (odd rows) or cheese inside."""

    def build() -> Sculpt:
        s = Sculpt()
        w, h = 2.0, 1.5
        for r in range(7):
            cy = 0.3 + h / 2 + r * h
            if r + 1 == open_row:
                # the empty slot and the drawer, pulled out 1.1
                s.box("Inside", BLACK, (0, cy, -0.32), (w / 2 - 0.08, h / 2 - 0.08, 0.02), 0.0)
                tray = Solid.of(box_mesh(np.array([0.0, cy - 0.12, -1.0]), np.array([0.82, 0.5, 0.95]), 0.0))
                hollow = Solid.of(box_mesh(np.array([0.0, cy + 0.0, -1.0]), np.array([0.76, 0.5, 0.89]), 0.0))
                s.mesh("Drawer", STEEL, (tray - hollow).mesh(), reflectance=0.15)
                z0, z1 = -2.13, -1.95
                s.mesh("Doors", BOX_DOOR, extrude_mesh(rounded_rect(w / 2 - 0.08, h / 2 - 0.08, 0.05, 2, 0.0, cy), z0, z1))
                s.mesh("PanelsA" if r % 2 == 0 else "PanelsB", BOX_PANEL_A if r % 2 == 0 else BOX_PANEL_B, extrude_mesh(rounded_rect(w / 2 - 0.2, h / 2 - 0.2, 0.04, 2, 0.0, cy), z0 - 0.05, z0 + 0.01))
                floor = cy - 0.5
                if open_row % 2 == 1:
                    for k, x in enumerate((-0.35, 0.3)):
                        s.box("Cash", CASH, (x, floor + 0.13, -1.0 + 0.1 * k), (0.28, 0.12, 0.5), 0.02, R=rot_y(8 * (k - 0.5)), tol=0.02)
                        s.box("Band", CREAM, (x, floor + 0.13, -1.0 + 0.1 * k), (0.29, 0.125, 0.1), 0.0, R=rot_y(8 * (k - 0.5)))
                else:
                    cheese, rind = wedge_parts(0.55, 0.36, seed=open_row, holes=4, at=(0.0, floor + 0.01, -1.0), yaw=25)
                    s.mesh("Cheese", (255, 202, 58), cheese)
                    s.mesh("Rind", (232, 150, 38), rind)
                continue
            z0, z1 = -0.5, -0.3
            s.mesh("Doors", BOX_DOOR, extrude_mesh(rounded_rect(w / 2 - 0.08, h / 2 - 0.08, 0.05, 2, 0.0, cy), z0, z1))
            s.mesh("PanelsA" if r % 2 == 0 else "PanelsB", BOX_PANEL_A if r % 2 == 0 else BOX_PANEL_B, extrude_mesh(rounded_rect(w / 2 - 0.2, h / 2 - 0.2, 0.04, 2, 0.0, cy), z0 - 0.05, z0 + 0.01))
            for kx in (-0.42, 0.42):
                s.mesh("Keyholes", BLACK, extrude_mesh(circle(kx, cy - 0.2, 0.07, 6), z0 - 0.07, z0 - 0.04))
        s.style("Doors", reflectance=0.15)
        return s

    return build


# ------------------------------------------------------------------ treasure


def gold_stack() -> Sculpt:
    """A pyramid of gold-wrapped cheddar bars (4, 3, 2, 1 to a row, two rows deep) for a pallet
    to carry (they start at y = 0.6, the pallet's top), crowned with a gold wedge, and a paper
    tag stapled to the pallet's front (anchor Tag)."""
    s = Sculpt()
    rng = np.random.default_rng(11)
    section = rounded_rect(0.9, 0.45, 0.07, 3)
    for layer in range(4):
        count = 4 - layer
        for i in range(count):
            for j in range(2):
                x = (i - (count - 1) / 2) * 1.9 + rng.uniform(-0.05, 0.05)
                z = (j - 0.5) * (1.0 if layer % 2 == 0 else 0.92) + rng.uniform(-0.03, 0.03)
                bar = loft_mesh(section, [(0.0, 1.0), (0.68, 0.82)], R=rot_y(rng.uniform(-3, 3)), t=(x, 0.6 + layer * 0.7, z))
                s.mesh("Gold", GOLD, bar)
    cheese, rind = wedge_parts(1.25, 0.7, seed=3, holes=5, at=(0.0, 0.6 + 4 * 0.7, 0.0), yaw=55)
    s.mesh("Gold", GOLD, cheese)
    s.mesh("Gold", GOLD, rind)
    s.style("Gold", material="Foil", reflectance=0.3)
    s.box("Tag", CREAM, (0, 0.3, -2.215), (0.95, 0.2, 0.01), 0.0)
    s.anchor("Tag", (0, 0.3, -2.23), size=(1.85, 0.36))
    return s


def cash_table() -> Sculpt:
    """A steel counting table piled with bundles of Cash, a money-counting machine, a lockbox on
    the shelf underneath and a card propped at the back (anchor Sign). 7 by 3.4; the top is at
    y = 3.4."""
    s = Sculpt()
    s.box("Steel", STEEL, (0, 3.3, 0), (3.5, 0.1, 1.7), 0.05, tol=0.01, reflectance=0.2)
    s.box("Steel", STEEL, (0, 3.02, 0), (3.3, 0.18, 1.5), 0.03, tol=0.01, reflectance=0.2)
    s.box("Steel", STEEL, (0, 0.62, 0), (3.25, 0.05, 1.45), 0.03, tol=0.01, reflectance=0.2)
    for x in (-3.2, 3.2):
        for z in (-1.4, 1.4):
            s.box("Legs", STEEL_DARK, (x, 1.6, z), (0.13, 1.6, 0.13), 0.04, tol=0.02, reflectance=0.15)
            s.lathe("Feet", BLACK, [(0, 0), (0.2, 0), (0.17, 0.08), (0, 0.09)], at=(x, 0.0, z), segments=8)
    # the lockbox on the shelf
    s.box("Lockbox", (70, 90, 120), (-1.6, 1.05, 0.1), (0.8, 0.38, 0.55), 0.06, tol=0.01)
    s.rope("LockboxHandle", CHROME, [(-1.95, 1.43, 0.1), (-1.95, 1.6, 0.1), (-1.25, 1.6, 0.1), (-1.25, 1.43, 0.1)], 0.04, sides=6, samples=2)
    s.box("LockboxHandle", CHROME, (-1.6, 1.1, -0.46), (0.12, 0.1, 0.02), 0.02, tol=0.02)
    # bundles of Cash, stacked one to three high
    rng = np.random.default_rng(5)
    for i in range(8):
        x = -2.9 + (i % 4) * 1.15
        z = -0.6 if i < 4 else 0.3
        for layer in range(int(rng.integers(1, 4))):
            R = rot_y(rng.uniform(-8, 8))
            c = (x, 3.55 + layer * 0.31, z)
            s.box("Cash", CASH, c, (0.55, 0.15, 0.27), 0.02, R=R, tol=0.03)
            s.box("Band", CREAM, c, (0.12, 0.155, 0.275), 0.0, R=R)
    # the counting machine, with a fan of notes in its hopper and a green readout
    mx = 2.35
    s.box("Machine", CHARCOAL, (mx, 3.85, 0.1), (0.75, 0.45, 0.6), 0.1, tol=0.01)
    s.box("Machine", CHARCOAL, (mx, 4.42, 0.45), (0.7, 0.14, 0.25), 0.06, R=rot_x(-25), tol=0.01)
    s.box("Readout", (90, 255, 140), (mx, 3.98, -0.5), (0.4, 0.12, 0.01), 0.0)
    s.style("Readout", material="Neon")
    for k in range(5):
        s.box("Notes", CASH_DARK if k % 2 else CASH, (mx + (k - 2) * 0.03, 4.55 + k * 0.012, 0.5 - k * 0.02), (0.5, 0.005, 0.25), 0.0, R=rot_x(-25) @ rot_y((k - 2) * 4))
    # the card at the back
    s.box("Card", CREAM, (-0.3, 4.15, 1.25), (1.3, 0.5, 0.02), 0.0, R=rot_x(15))
    s.box("Steel", STEEL_DARK, (-0.3, 3.7, 1.42), (0.3, 0.3, 0.03), 0.0, R=rot_x(-30))
    look = rot_x(15) @ np.array([0.0, 0.0, -1.0])
    s.anchor("Sign", tuple(np.array([-0.3, 4.15, 1.25]) + look * 0.03), look=tuple(look), up=tuple(rot_x(15) @ np.array([0.0, 1.0, 0.0])), size=(2.5, 0.95))
    return s


def alarm_beacon() -> Sculpt:
    """A red alarm beacon on a little bracket: a charcoal base, a ribbed red glass dome and a
    bulb inside. Its origin is under the base."""
    s = Sculpt()
    s.lathe("Base", CHARCOAL, fillet([(0, 0), (0.5, 0), (0.5, 0.2), (0.42, 0.26), (0, 0.26)], [0, 0.02, 0.04, 0.02, 0], 2), segments=16)
    s.lathe("Bulb", (255, 120, 90), [(0, 0.26), (0.14, 0.26), (0.16, 0.45), (0.1, 0.6), (0, 0.63)], segments=10)
    s.style("Bulb", material="Neon")
    dome = []
    for k in range(10):
        a = math.radians(90 * k / 9)
        dome.append((0.4 * math.cos(a), 0.26 + 0.12 + 0.5 * math.sin(a)))
    s.lathe("Dome", (220, 50, 40), [(0.42, 0.26), (0.42, 0.38)] + dome[1:] + [(0, dome[-1][1])], segments=20, reflectance=0.2)
    s.style("Dome", transparency=0.25)
    s.ring("Base", CHARCOAL, (0, 0.38, 0), 0.42, 0.03, tol=0.02)
    return s


def _placed(mesh, R, t):
    """A mesh turned by R and moved by t."""
    from mesher import Mesh

    R = np.asarray(R, dtype=np.float64)
    return Mesh((mesh.verts @ R.T + np.asarray(t)).astype(mesh.verts.dtype), mesh.faces, (mesh.normals @ R.T).astype(mesh.normals.dtype))


MODELS = {
    "GrandGouda": grand_gouda,
    "GoudaPlinth": gouda_plinth,
    "LaserPost": laser_post,
    "GoudaPlacard": gouda_placard,
    "VaultDoor": vault_door,
    "GoldStack": gold_stack,
    "CashTable": cash_table,
    "AlarmBeacon": alarm_beacon,
}
for _row in range(8):
    MODELS[f"DepositColumn{_row}"] = deposit_column(_row)
