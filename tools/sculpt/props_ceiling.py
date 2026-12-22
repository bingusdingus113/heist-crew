"""The Hall of Cheeses' ceiling (Rooms/Hall.luau): the entablature carried on each row of
columns (three-fascia architrave, a darker frieze, a dentilled cornice with a gilded bead), the
moulded cross beams and coffer beams, and coffered panels between them with gilded rosettes on
blue-grey grounds.

The beams have their origin in the middle of their underside; a coffer bay has its origin in the
middle of the ceiling it hangs from. Beams named ...Run are 1 long along Z, to be stretched."""

from __future__ import annotations

import numpy as np

from csg import extrude_mesh, frame_mesh
from mesher import box_mesh, lathe_mesh
from model import Sculpt
from props_hall import GOLD, MARBLE, MARBLE_DARK
from props_staff import _rod
from props_townhall import _turned
from sdf import rot_x, rot_y

CREAM = (246, 240, 228)
GROUND = (150, 176, 204)  # the coffers' blue grounds
EDGE_ON = rot_y(90)  # an outline in (out from the middle, up) carried along X
DOWN = rot_x(-90)  # a frame laid flat on the ceiling, its face toward the floor
H = 2.2  # the beams over the columns, from their underside up to the ceiling
ROW_LENGTH = 109.0  # wall to wall


def _mirror(half):
    """A beam's whole cross-section from its right half, (out, up) from the bottom middle."""
    right = [p for p in half if p[0] > 0]
    return [(-u, v) for (u, v) in reversed(right)] + right


def hall_entablature() -> Sculpt:
    """The entablature over a row of columns, wall to wall along X: a soffit, three stepped
    fasciae and a taenia with a gilded bead, a darker frieze, a bed moulding with dentils, the
    corona and a cyma up into the ceiling, alike on both faces."""
    s = Sculpt()
    half = [
        (1.52, 0.0), (1.52, 0.05), (1.56, 0.08), (1.56, 0.42), (1.62, 0.45), (1.62, 0.78),
        (1.68, 0.81), (1.68, 1.08), (1.74, 1.1), (1.78, 1.14), (1.78, 1.2), (1.66, 1.22),
        (1.66, 1.66), (1.76, 1.68), (1.8, 1.72), (1.8, 1.9), (2.06, 1.9), (2.1, 1.93),
        (2.1, 2.06), (2.16, 2.08), (2.24, 2.14), (2.3, H),
    ]
    L = ROW_LENGTH / 2
    s.mesh("Marble", MARBLE, extrude_mesh(_mirror(half), -L, L, R=EDGE_ON))
    for side in (-1, 1):
        # the frieze, a darker band proud of the recess left for it
        s.box("Frieze", MARBLE_DARK, (0.0, 1.44, side * 1.68), (L, 0.22, 0.02), 0.0)
        # the gilded bead on the taenia
        s.mesh("Gold", GOLD, _rod((-L, 1.17, side * 1.79), (L, 1.17, side * 1.79), 0.04, 8), reflectance=0.2)
        # dentils under the corona
        x = -L + 0.17
        while x < L - 0.1:
            s.box("Marble", MARBLE, (x, 1.81, side * 1.89), (0.08, 0.09, 0.09), 0.0)
            x += 0.34
    return s


def cross_beam_run() -> Sculpt:
    """A beam across the Hall between the two rows of columns (1 long along Z): a soffit, two
    fasciae, a plain face and a cyma up into the ceiling."""
    s = Sculpt()
    half = [
        (0.88, 0.0), (0.88, 0.04), (0.92, 0.07), (0.92, 0.5), (0.97, 0.53), (0.97, 0.95),
        (1.02, 0.98), (1.02, 1.5), (1.06, 1.54), (1.1, 1.62), (1.1, 1.86), (1.16, 1.92),
        (1.22, 2.04), (1.27, H),
    ]
    s.mesh("Marble", MARBLE, extrude_mesh(_mirror(half), -0.5, 0.5))
    for side in (-1, 1):
        s.box("Gold", GOLD, (side * 1.035, 1.52, 0.0), (0.02, 0.025, 0.5), 0.0, reflectance=0.2)
    return s


def coffer_beam_run() -> Sculpt:
    """A coffer beam from a row of columns out to a wall (1 long along Z, 1.2 deep): a soffit,
    a fillet each side and an ovolo up into the ceiling."""
    s = Sculpt()
    half = [(0.6, 0.0), (0.64, 0.03), (0.64, 0.55), (0.7, 0.6), (0.7, 0.82), (0.78, 0.9), (0.88, 1.02), (0.96, 1.2)]
    s.mesh("Marble", MARBLE, extrude_mesh(_mirror(half), -0.5, 0.5))
    return s


def coffer_bay(width: float, depth: float, cols: int, rows: int):
    """A width-by-depth patch of ceiling (X by Z) divided into cols by rows coffers: each a
    stepped moulded frame round a sunk blue-grey ground with a gilded rosette in its middle."""

    def build() -> Sculpt:
        s = Sculpt()
        cw, cd = width / cols, depth / rows
        rib = 0.35  # half a rib between two coffers
        prof = [(0.0, -0.02), (0.0, -0.1), (0.05, -0.14), (0.1, -0.14), (0.1, -0.22), (0.16, -0.28), (0.22, -0.3), (0.22, -0.4), (0.25, -0.46), (0.27, -0.5), (rib, -0.5)]
        frame = frame_mesh(cw / 2 - rib, cd / 2 - rib, prof)
        rosette = [(0.0, 0.0), (0.42, 0.0), (0.42, 0.03), (0.34, 0.06), (0.37, 0.09), (0.26, 0.12), (0.18, 0.13), (0.2, 0.17), (0.1, 0.2), (0.0, 0.22)]
        for i in range(cols):
            for j in range(rows):
                x = -width / 2 + (i + 0.5) * cw
                z = -depth / 2 + (j + 0.5) * cd
                s.mesh("Frame", CREAM, _turned(frame, DOWN, (x, 0.0, z)))
                s.mesh("Ground", GROUND, box_mesh(np.array([x, -0.012, z]), np.array([cw / 2 - rib + 0.02, 0.01, cd / 2 - rib + 0.02]), 0.0))
                s.mesh("Gold", GOLD, lathe_mesh(rosette, 10, rot_x(180), np.array([x, -0.02, z]), 40.0), reflectance=0.2)
        return s

    return build


# The coffer bays, by (width, depth, columns, rows): see Hall.luau for where each goes.
BAYS = {
    "CofferBayA": (12.24, 8.9, 3, 2),
    "CofferBayB": (14.08, 8.9, 3, 2),
    "CofferBayC": (18.08, 8.9, 5, 2),
    "CofferBayD": (10.24, 8.9, 2, 2),
    "CofferBayE": (11.95, 27.4, 3, 7),
    "CofferBayF": (7.5, 27.4, 2, 7),
    "CofferBayG": (9.95, 27.4, 3, 7),
}

MODELS = {
    "HallEntablature": hall_entablature,
    "HallCrossBeamRun": cross_beam_run,
    "HallCofferBeamRun": coffer_beam_run,
    **{name: coffer_bay(*spec) for name, spec in BAYS.items()},
}
