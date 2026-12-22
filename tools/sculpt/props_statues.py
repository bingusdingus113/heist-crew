"""A pair of stone mice guarding the museum's front steps (Exterior.luau), each sitting up on a
moulded pedestal and clutching a gilded cheese wedge to its chest, head turned toward the steps,
tail curled round its feet. The pedestal's front has a raised panel for a name (anchor Plaque).

The origin is the middle of the pedestal's foot; the statue faces -Z. `turn` is +1 for the mouse
whose head turns toward +X (the viewer's left), -1 for its mirror twin."""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, extrude_mesh, frame_mesh, sphere_mesh
from model import Sculpt
from palette import BRASS
from props_townhall import _turned
from sdf import blend, cut, ellipsoid, round_cone, sphere, tube

STONE = (224, 218, 206)
STONE_DARK = (198, 190, 176)
TOP = 3.6  # the pedestal's top, where the mouse sits


def _pedestal(s: Sculpt):
    s.box("Pedestal", STONE_DARK, (0.0, 0.25, 0.0), (1.7, 0.25, 1.7), 0.04)
    s.box("Pedestal", STONE_DARK, (0.0, 0.65, 0.0), (1.55, 0.15, 1.55), 0.14)
    s.box("Pedestal", STONE, (0.0, 1.9, 0.0), (1.35, 1.1, 1.35), 0.03)
    s.box("Pedestal", STONE_DARK, (0.0, 3.12, 0.0), (1.5, 0.12, 1.5), 0.1)
    s.box("Pedestal", STONE_DARK, (0.0, 3.42, 0.0), (1.7, 0.18, 1.7), 0.05)
    # a raised panel in a beaded frame on the front, for the name
    s.box("Pedestal", STONE, (0.0, 1.9, -1.37), (0.98, 0.62, 0.03), 0.01)
    bead = [(0.0, -0.02), (0.0, -0.07), (0.05, -0.1), (0.1, -0.07), (0.1, 0.0)]
    s.mesh("Pedestal", STONE, _turned(frame_mesh(0.98, 0.62, bead), np.eye(3), (0.0, 1.9, -1.35)))
    s.anchor("Plaque", (0.0, 1.9, -1.41), size=(1.8, 1.0))


def mouse_statue(turn: int):
    def build() -> Sculpt:
        s = Sculpt()
        _pedestal(s)
        y0 = TOP
        th = math.radians(18.0 * turn)
        pivot = np.array([0.0, 0.0, -0.2])

        def p(x, y, z):
            return (x, y0 + y, z)

        def hp(x, y, z):
            """A point on the head, turned about the neck."""
            dx, dz = x - pivot[0], z - pivot[2]
            # turning toward +X: the face (-Z) swings to +X
            rx = dx * math.cos(th) - dz * math.sin(th)
            rz = dx * math.sin(th) + dz * math.cos(th)
            return (pivot[0] + rx, y0 + y, pivot[2] + rz)

        body = blend(
            [
                ellipsoid(p(0.0, 1.15, 0.25), (1.12, 1.15, 1.22)),
                ellipsoid(p(0.0, 2.2, 0.05), (0.8, 0.95, 0.74)),
                ellipsoid(p(0.82, 0.78, 0.35), (0.5, 0.66, 0.95)),
                ellipsoid(p(-0.82, 0.78, 0.35), (0.5, 0.66, 0.95)),
            ],
            0.35,
        )
        feet = [ellipsoid(p(sx * 0.68, 0.14, -0.72), (0.28, 0.15, 0.6)) for sx in (-1, 1)]
        head = blend(
            [
                ellipsoid(hp(0.0, 3.25, -0.35), (0.62, 0.58, 0.66)),
                round_cone(hp(0.0, 3.16, -0.72), hp(0.0, 3.0, -1.45), 0.42, 0.13),
                sphere(hp(0.0, 3.0, -1.55), 0.14),
            ],
            0.2,
        )
        ears = []
        for sx in (-1, 1):
            c = np.array(hp(sx * 0.56, 3.86, -0.12))
            ear = ellipsoid(tuple(c), (0.56, 0.56, 0.2))
            hollow = ellipsoid(tuple(c + np.array([-math.sin(th) * 0.16, 0.0, -math.cos(th) * 0.16])), (0.4, 0.4, 0.12))
            ears.append(cut(ear, hollow, 0.08))
        # eyes: little bulges with a drilled pupil, as old statues have
        eyes = []
        for sx in (-1, 1):
            eye = sphere(hp(sx * 0.27, 3.42, -0.84), 0.12)
            pupil = sphere(hp(sx * 0.27, 3.43, -0.97), 0.045)
            eyes.append(cut(eye, pupil, 0.015))
        # arms to the paws, which clutch the wedge's lower corners from in front
        paws = [(-0.48, 1.78, -1.22), (0.36, 1.8, -1.22)]
        arms = []
        for sx, (px, py, pz) in zip((-1, 1), paws):
            arms.append(round_cone(p(sx * 0.55, 2.62, -0.15), p(px, py, pz + 0.1), 0.21, 0.15))
            arms.append(sphere(p(px, py, pz), 0.17))
        tail_side = -turn
        tail_pts = [(0.0, 0.42, 1.32), (0.8, 0.14, 1.32), (1.36, 0.11, 0.5), (1.27, 0.11, -0.5), (0.82, 0.11, -1.12), (0.22, 0.12, -1.38)]
        tail = tube([p(tail_side * x, y, z) for x, y, z in tail_pts], [0.17, 0.14, 0.12, 0.1, 0.08, 0.06], samples=6)
        upper = blend([body, head], 0.32)
        mouse = blend([upper, blend(feet, 0.08), blend(ears, 0.02), blend(eyes, 0.01), blend(arms, 0.08), tail], 0.1)
        s.add("Stone", STONE, mouse, h=0.03, tris=11000)
        # the gilded wedge, holes and all, held up against the chest
        wedge = [(-0.5, 1.72), (0.55, 1.72), (-0.5, 2.52)]
        solid = Solid.of(extrude_mesh([(x, y0 + y) for x, y in wedge], -1.2, -0.76))
        holes = [(-0.22, 1.98, -1.2, 0.13), (0.05, 1.9, -1.2, 0.09), (-0.36, 2.28, -1.2, 0.08), (0.02, 2.05, -0.76, 0.1)]
        cutters = Solid.union_all([Solid.of(sphere_mesh((x, y0 + y, z), r, tol=0.01)) for x, y, z, r in holes])
        s.mesh("Gold", BRASS, (solid - cutters).mesh(), "Metal", 0.3)
        return s

    return build


MODELS = {
    "MouseStatueL": mouse_statue(1),
    "MouseStatueR": mouse_statue(-1),
}
