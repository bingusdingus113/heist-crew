"""Signs and posters for any size: a moulded picture frame with a gilt bead (for posters) and a
sign board with rounded corners, a rounded edge and an inlaid line (for wall signs), each in
nine slices, plus the green EXIT sign and the gift shop's ceiling light panel.

The sliced kits come as corner pieces, placed as they are and turned about Z for each corner,
and edge runs one stud long, stretched to length in the game (their section is the same all
along them, so stretching keeps their shading). The flat middle is an ordinary part, which
carries the text. Every piece hangs on a wall at z = 0 with its face toward -Z."""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, extrude_mesh, frame_mesh, rounded_rect
from mesher import Mesh, box_mesh
from model import Sculpt
from palette import BRASS, CHEESE, CHROME, NAVY, WARM_LIGHT, WHITE, WOOD_DARK
from props_facade import _profile_run
from sdf import blend, capsule, rot_x, sphere

FRONT = rot_x(-90)  # turns a lathe's +Y toward -Z
EXIT_GREEN = (40, 200, 90)


def _moved(mesh: Mesh, t) -> Mesh:
    return Mesh(mesh.verts + np.asarray(t, dtype=mesh.verts.dtype), mesh.faces, mesh.normals)


def _box(c, half) -> Solid:
    return Solid.of(box_mesh(np.asarray(c, dtype=np.float64), np.asarray(half, dtype=np.float64), 0.0, None, 0.01))


# ---------------------------------------------------------------------------------------------
# The picture frame (posters): the opening's edge at offset 0, the frame 0.3 wide and 0.205 deep
# ---------------------------------------------------------------------------------------------

BEAD = [(0.0, 0.005), (0.0, -0.1), (0.012, -0.128), (0.035, -0.145), (0.06, -0.14), (0.078, -0.12), (0.078, 0.005), (0.0, 0.005)]
FRAME = [
    (0.072, 0.005), (0.072, -0.12), (0.09, -0.158), (0.115, -0.178), (0.14, -0.176), (0.158, -0.16),
    (0.18, -0.156), (0.205, -0.17), (0.235, -0.198), (0.262, -0.205), (0.284, -0.19), (0.297, -0.155),
    (0.3, -0.09), (0.3, 0.005), (0.072, 0.005),
]
_OPEN = 2.0  # the half size of the opening the slices are cut from


def _frame_slice(profile, corner: bool) -> Mesh:
    """One slice of a picture frame round a 2*_OPEN square opening: its top-right corner (the
    opening's corner moved to the origin) or a 1-long run of its top side (the opening's edge on
    y = 0, centred on x = 0)."""
    ring = Solid.of(frame_mesh(_OPEN, _OPEN, profile))
    if corner:
        keep = _box((_OPEN + 1.0, _OPEN + 1.0, 0.0), (1.0, 1.0, 1.0))
        return _moved((ring & keep).mesh(), (-_OPEN, -_OPEN, 0.0))
    keep = _box((0.0, _OPEN + 1.0, 0.0), (0.5, 1.0, 1.0))
    return _moved((ring & keep).mesh(), (0.0, -_OPEN, 0.0))


def poster_piece(corner: bool):
    def build() -> Sculpt:
        """A slice of the posters' picture frame (see the module notes): a wide moulding with a
        cove and a rounded outer edge (part Frame) and a gilt bead round the opening (part Bead),
        mitred at the corner. The card sits in the opening, 0.05 behind the bead."""
        s = Sculpt()
        s.mesh("Frame", WOOD_DARK, _frame_slice(FRAME, corner))
        s.mesh("Bead", BRASS, _frame_slice(BEAD, corner))
        return s

    return build


# ---------------------------------------------------------------------------------------------
# The sign board (wall signs): 0.16 thick, its corners rounded 0.22 round, a line inlaid near
# the edge
# ---------------------------------------------------------------------------------------------

RC = 0.22  # the corner radius, and the width of the sliced band round the middle
THICK = 0.16
EDGE = 0.05  # the rounding of the face's edge
LINE = (RC - 0.1, RC - 0.06, 0.014)  # the inlaid line: from, to (out from the band's inner edge), height


def _band_profile():
    """The board's band in (v out from the middle part's edge, depth from the wall), round from
    the wall at the middle's edge, out to the edge, round the rounded edge and back over the face."""
    pts = [(0.0, 0.0), (RC, 0.0), (RC, THICK - EDGE)]
    for k in range(1, 6):
        a = math.radians(90.0 * k / 6)
        pts.append((RC - EDGE + EDGE * math.cos(a), THICK - EDGE + EDGE * math.sin(a)))
    pts += [(RC - EDGE, THICK), (0.0, THICK)]
    return pts


def _line_profile():
    v0, v1, h = LINE
    return [(v0, THICK - 0.006), (v1, THICK - 0.006), (v1, THICK + h - 0.004), (v1 - 0.006, THICK + h), (v0 + 0.006, THICK + h), (v0, THICK + h - 0.004), (v0, THICK - 0.006)]


def sign_piece(corner: bool):
    def build() -> Sculpt:
        """A slice of the wall signs' board (see the module notes): the board (part Board) and
        its inlaid line (part Line), either the quarter-round corner (the middle part's corner at
        the origin, the board out to RC in x and y) or a 1-long run of the top band (the middle
        part's edge on y = 0, the board out to y = RC)."""
        s = Sculpt()
        band, line = _band_profile(), _line_profile()
        if corner:
            s.lathe("Board", NAVY, band, R=FRONT, segments=8, arc=(0, 90), crease=40.0)
            s.lathe("Line", CHEESE, line, R=FRONT, segments=8, arc=(0, 90), crease=40.0)
        else:
            s.mesh("Board", NAVY, _profile_run([(d, v) for v, d in band], -0.5, 0.5))
            s.mesh("Line", CHEESE, _profile_run([(d, v) for v, d in line], -0.5, 0.5))
        return s

    return build


# ---------------------------------------------------------------------------------------------
# The EXIT sign and the ceiling light panel
# ---------------------------------------------------------------------------------------------


def exit_sign() -> Sculpt:
    """A lit EXIT sign, 3.2 by 1.2 (the origin on the wall at its middle, face toward -Z): a
    white case with rounded edges, a glowing green face (part Face), and in white on the face's
    left (seen from the front) a figure running into an open door; mounting screws; anchors
    Text (for EXIT, on the right) and Light."""
    s = Sculpt()
    s.mesh("Case", WHITE, extrude_mesh(rounded_rect(1.6, 0.6, 0.12, 4), -0.3, 0.0, crease_deg=40.0))
    lip = extrude_mesh(rounded_rect(1.6, 0.6, 0.12, 4), -0.36, -0.29, holes=[rounded_rect(1.47, 0.47, 0.04, 3)], crease_deg=40.0)
    s.mesh("Case", WHITE, lip)
    s.mesh("Face", EXIT_GREEN, extrude_mesh(rounded_rect(1.475, 0.475, 0.04, 3), -0.35, -0.29), material="Neon")
    # an open door with a figure running out of it, raised white on the face
    door = [(0.0, -0.345), (0.0, -0.385), (0.05, -0.385), (0.05, -0.345), (0.0, -0.345)]
    s.mesh("Figure", WHITE, _moved(frame_mesh(0.15, 0.3, door), (1.15, -0.02, 0.0)))
    fx, fy, z = 0.76, -0.02, -0.37  # running toward +x, which is the left seen from the front
    body = blend(
        [
            sphere((fx + 0.07, fy + 0.27, z), 0.075),
            capsule((fx + 0.03, fy + 0.15, z), (fx - 0.04, fy - 0.05, z), 0.05),
            capsule((fx + 0.02, fy + 0.12, z), (fx + 0.15, fy + 0.02, z), 0.03),
            capsule((fx + 0.15, fy + 0.02, z), (fx + 0.24, fy + 0.08, z), 0.03),
            capsule((fx + 0.02, fy + 0.12, z), (fx - 0.12, fy + 0.06, z), 0.03),
            capsule((fx - 0.12, fy + 0.06, z), (fx - 0.2, fy - 0.04, z), 0.03),
            capsule((fx - 0.04, fy - 0.05, z), (fx + 0.1, fy - 0.15, z), 0.035),
            capsule((fx + 0.1, fy - 0.15, z), (fx + 0.12, fy - 0.3, z), 0.035),
            capsule((fx - 0.04, fy - 0.05, z), (fx - 0.12, fy - 0.2, z), 0.035),
            capsule((fx - 0.12, fy - 0.2, z), (fx - 0.26, fy - 0.27, z), 0.035),
        ],
        0.02,
    )
    s.add("Figure", WHITE, body, h=0.012, tris=900)
    for x in (-1.52, 1.52):
        s.lathe("Screws", CHROME, [(0, 0), (0.03, 0), (0.025, 0.012), (0, 0.016)], at=(x, 0.0, -0.36), R=FRONT, segments=6)
    s.anchor("Text", (-0.48, -0.01, -0.37), size=(1.75, 0.7))
    s.anchor("Light", (0.0, 0.0, -0.6))
    return s


def ceiling_panel() -> Sculpt:
    """A recessed ceiling light panel 4.6 by 2.6 (the origin on the ceiling at its middle, the
    lit face toward -Z): a moulded chrome bezel, a warm glowing diffuser (part Diffuser) and a
    grid of thin chrome louvres across it."""
    s = Sculpt()
    bezel = [(-0.02, 0.005), (-0.02, -0.06), (0.03, -0.1), (0.2, -0.11), (0.27, -0.09), (0.3, -0.04), (0.3, 0.005), (-0.02, 0.005)]
    s.mesh("Bezel", CHROME, frame_mesh(2.0, 1.0, bezel), material="Metal")
    s.mesh("Diffuser", WARM_LIGHT, extrude_mesh(rounded_rect(2.0, 1.0, 0.02, 2), -0.05, 0.0), material="Neon")
    for k in range(1, 4):
        x = -2.0 + k * 1.0
        s.box("Louvres", CHROME, (x, 0.0, -0.07), (0.018, 1.0, 0.02), 0.0, material="Metal")
    s.box("Louvres", CHROME, (0.0, 0.0, -0.07), (2.0, 0.018, 0.02), 0.0, material="Metal")
    return s


MODELS = {
    "PosterCorner": poster_piece(True),
    "PosterEdge": poster_piece(False),
    "SignCorner": sign_piece(True),
    "SignEdge": sign_piece(False),
    "ExitSign": exit_sign,
    "CeilingPanel": ceiling_panel,
}
