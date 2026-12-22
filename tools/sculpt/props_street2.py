"""More street and skyline pieces: the locked plank gates across the alleys between the shops,
and the steel rig round the rooftop billboards (truss posts, kickers, a grated catwalk with a
railing, a lipped frame round the board and gooseneck lamps)."""

from __future__ import annotations

import numpy as np

from csg import extrude_mesh, frame_mesh, rounded_rect
from mesher import Mesh, box_mesh
from model import Sculpt
from palette import BRASS, CHARCOAL, RED, STEEL, WARM_LIGHT, WHITE
from props_staff import _rod, _towards
from sdf import rot_x

FRONT = rot_x(-90)  # turns a lathe's +Y toward -Z
IRON = (44, 44, 50)
PLANK_A = (118, 74, 46)
PLANK_B = (100, 62, 40)
JAMB = (84, 54, 36)
STRIPE_YELLOW = (230, 190, 50)


def _moved(mesh: Mesh, t) -> Mesh:
    return Mesh(mesh.verts + np.asarray(t, dtype=mesh.verts.dtype), mesh.faces, mesh.normals)


def _box(c, half) -> Mesh:
    return box_mesh(np.asarray(c, dtype=np.float64), np.asarray(half, dtype=np.float64), 0.0, None, 0.01)


# ---------------------------------------------------------------------------------------------
# Alley gates
# ---------------------------------------------------------------------------------------------


def alley_gate(width: float, height: float = 6.6):
    def build() -> Sculpt:
        """A tall locked plank gate filling an alley `width` wide (the origin on the ground at
        its middle, the street toward -Z): timber jambs against the walls, pointed planks in
        two tones, iron strap hinges with bolts, a ring pull, a hasp with a padlock, anti-climb
        spikes on an iron rail along the top and an enamel plate (anchor Sign)."""
        s = Sculpt()
        hw = width / 2
        jw = 0.24
        for sx in (-1, 1):
            s.box("Jambs", JAMB, (sx * (hw - jw / 2), height / 2, 0.04), (jw / 2, height / 2, 0.2), 0.03, tol=0.01)
        inner = width - 2 * jw
        n = max(3, round(inner / 0.55))
        pw = inner / n
        for k in range(n):
            x0 = -hw + jw + k * pw + 0.015
            x1 = x0 + pw - 0.03
            top = height - 0.42 + (0.06 if k % 2 else 0.0)
            outline = [(x0, 0.08), (x1, 0.08), (x1, top), ((x0 + x1) / 2, top + 0.2), (x0, top)]
            s.mesh("PlanksA" if k % 2 == 0 else "PlanksB", PLANK_A if k % 2 == 0 else PLANK_B, extrude_mesh(outline, -0.07, 0.07))
        # the ledges behind, and the iron rail with its spikes on top
        for y in (1.0, height - 1.5):
            s.box("PlanksB", PLANK_B, (0.0, y, 0.13), (hw - jw, 0.22, 0.06), 0.02, tol=0.01)
        s.box("Iron", IRON, (0.0, height - 0.06, 0.0), (hw, 0.07, 0.07), 0.02, tol=0.01, material="Metal")
        count = max(4, round(width / 0.32))
        for k in range(count):
            x = -hw + (k + 0.5) * width / count
            s.lathe("Iron", IRON, [(0, 0), (0.05, 0), (0.035, 0.1), (0, 0.36)], at=(x, height - 0.01, 0.0), segments=4, material="Metal")
        # strap hinges on the left (seen from the street: +x), bolted
        for y in (1.0, height - 1.5):
            strap = [(hw - jw + 0.05, y - 0.09), (hw - jw - 1.5, y - 0.06), (hw - jw - 1.62, y), (hw - jw - 1.5, y + 0.06), (hw - jw + 0.05, y + 0.09)]
            s.mesh("Iron", IRON, extrude_mesh(strap, -0.1, -0.07), material="Metal")
            s.mesh("Iron", IRON, _rod((hw - jw + 0.02, y - 0.16, -0.1), (hw - jw + 0.02, y + 0.16, -0.1), 0.05, 6), material="Metal")
            for dx in (0.25, 0.75, 1.3):
                s.lathe("Iron", IRON, [(0, 0), (0.035, 0), (0.028, 0.02), (0, 0.03)], at=(hw - jw - dx, y, -0.1), R=FRONT, segments=5, material="Metal")
        # a ring pull, and a hasp with a padlock on the latch side
        lx = -hw + jw + 0.5
        s.lathe("Iron", IRON, [(0, 0), (0.09, 0), (0.07, 0.04), (0, 0.05)], at=(lx, 3.4, -0.07), R=FRONT, segments=8, material="Metal")
        s.ring("Iron", IRON, (lx, 3.22, -0.14), 0.17, 0.025, R=rot_x(90), tol=0.006)
        s.mesh("Iron", IRON, extrude_mesh(rounded_rect(0.1, 0.32, 0.04, 2, lx, 2.7), -0.1, -0.07), material="Metal")
        s.box("Padlock", BRASS, (lx, 2.38, -0.17), (0.13, 0.11, 0.06), 0.03, tol=0.006, material="Metal")
        s.ring("Padlock", (200, 204, 212), (lx, 2.49, -0.17), 0.075, 0.02, R=FRONT, arc=(0, 180), tol=0.004)
        # an enamel plate
        plate = rounded_rect(0.75, 0.3, 0.06, 3, -0.3, 4.4)
        s.mesh("Plate", WHITE, extrude_mesh(plate, -0.1, -0.07))
        s.mesh("PlateRim", RED, extrude_mesh(rounded_rect(0.75, 0.3, 0.06, 3, -0.3, 4.4), -0.105, -0.095, holes=[rounded_rect(0.69, 0.24, 0.04, 3, -0.3, 4.4)]))
        s.anchor("Sign", (-0.3, 4.4, -0.11), size=(1.3, 0.46))
        return s

    return build


# ---------------------------------------------------------------------------------------------
# The billboard rig
# ---------------------------------------------------------------------------------------------

BOARD_W, BOARD_H, BOARD_Y = 26.0, 10.0, 5.0  # the board (a part in the game), 0.4 thick, its bottom at y 5


def billboard_rig() -> Sculpt:
    """The steelwork round a 26 by 10 rooftop billboard (the origin on the roof under the board's
    middle, the board in z -0.2..0.2 from y 5 to 15, its face toward -Z): a lipped frame round
    the board, girts behind it, two posts with kickers and cross braces to the roof, a grated
    catwalk with a railing along its foot, and three gooseneck lamps (part Lenses glows)."""
    s = Sculpt()
    hx, hy = BOARD_W / 2, BOARD_H / 2
    cy = BOARD_Y + hy
    lip = [(-0.08, 0.26), (-0.08, -0.27), (-0.02, -0.33), (0.4, -0.33), (0.46, -0.27), (0.46, 0.26), (-0.08, 0.26)]
    s.mesh("Steel", STEEL, _moved(frame_mesh(hx, hy, lip), (0.0, cy, 0.0)), material="Metal")
    # girts behind the board and the bottom beam the catwalk hangs from
    for y in (BOARD_Y + 0.25, cy, BOARD_Y + BOARD_H - 1.2):
        s.box("Frame", CHARCOAL, (0.0, y, 0.42), (hx - 0.3, 0.2, 0.2), 0.02, tol=0.01)
    px = BOARD_W / 3
    for x in (-px, px):
        s.box("Frame", CHARCOAL, (x, (BOARD_Y + BOARD_H + 0.3) / 2, 0.92), (0.3, (BOARD_Y + BOARD_H + 0.3) / 2, 0.3), 0.03, tol=0.01)
        s.box("Frame", CHARCOAL, (x, 0.05, 0.92), (0.55, 0.05, 0.55), 0.0)
        # a kicker back to the roof, with its foot plate
        s.mesh("Frame", CHARCOAL, _rod((x, cy + 1.0, 1.1), (x, 0.15, 7.0), 0.17, 6))
        s.box("Frame", CHARCOAL, (x, 0.05, 7.0), (0.45, 0.05, 0.45), 0.0)
    # cross bracing between the posts, under the board
    for a, b in (((-px, 0.4, 0.92), (px, BOARD_Y - 0.1, 0.92)), ((px, 0.4, 0.92), (-px, BOARD_Y - 0.1, 0.92))):
        s.mesh("Frame", CHARCOAL, _rod(a, b, 0.08, 6))
    s.box("Frame", CHARCOAL, (0.0, 0.4, 0.92), (px, 0.08, 0.08), 0.0)
    # the catwalk: bearing bars along, cross bars, side angles, brackets and a railing
    deck_y, z0, z1 = BOARD_Y - 0.25, -0.25, -2.0
    for k in range(8):
        z = z0 - 0.05 - k * (abs(z1 - z0) - 0.1) / 7
        s.box("Grate", (118, 122, 130), (0.0, deck_y, z), (hx, 0.06, 0.018), 0.0, material="Metal")
    for k in range(27):
        x = -hx + k * BOARD_W / 26
        s.box("Grate", (118, 122, 130), (x, deck_y - 0.03, (z0 + z1) / 2), (0.02, 0.03, abs(z1 - z0) / 2), 0.0, material="Metal")
    for z in (z0, z1):
        s.box("Frame", CHARCOAL, (0.0, deck_y - 0.04, z), (hx, 0.1, 0.04), 0.0)
    for x in (-hx + 0.4, -px, 0.0, px, hx - 0.4):
        s.mesh("Frame", CHARCOAL, _rod((x, deck_y - 0.1, z1 + 0.1), (x, BOARD_Y + 0.05, 0.3), 0.07, 5))
    rail_z = z1 + 0.05
    for k in range(9):
        x = -hx + 0.1 + k * (BOARD_W - 0.2) / 8
        s.mesh("Rail", STRIPE_YELLOW, _rod((x, deck_y, rail_z), (x, deck_y + 1.15, rail_z), 0.05, 6))
    for y in (deck_y + 0.6, deck_y + 1.15):
        s.mesh("Rail", STRIPE_YELLOW, _rod((-hx + 0.1, y, rail_z), (hx - 0.1, y, rail_z), 0.05, 6))
    # gooseneck lamps over the top, leaning out to light the face
    for x in (-px, 0.0, px):
        top = BOARD_Y + BOARD_H + 0.3
        path = [(x, top - 0.6, 0.45), (x, top + 0.5, 0.4), (x, top + 1.1, 0.0), (x, top + 1.3, -0.8), (x, top + 1.2, -1.6)]
        s.rope("Frame", CHARCOAL, path, 0.09, sides=6, samples=3)
        head = (x, top + 1.05, -1.8)
        d = np.array([0.0, -0.75, 1.0])
        R = _towards(-d)
        s.lathe("Frame", CHARCOAL, [(0, 0.24), (0.2, 0.22), (0.5, -0.04), (0.66, -0.06), (0.62, 0.0), (0.28, 0.3), (0, 0.3)], at=head, R=R, segments=10)
        s.lathe("Lenses", WARM_LIGHT, [(0, -0.02), (0.5, -0.02), (0.5, 0.02), (0, 0.04)], at=tuple(np.asarray(head) + 0.03 * d / np.linalg.norm(d)), R=R, segments=10, material="Neon")
    return s


MODELS = {
    "AlleyGate3": alley_gate(3.0),
    "AlleyGate4": alley_gate(4.0),
    "AlleyGate5": alley_gate(5.0),
    "AlleyGate6": alley_gate(6.0),
    "BillboardRig": billboard_rig,
}
