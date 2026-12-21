"""The roof catwalk from the Stinky Room's skylight to the Vault's: yellow safety railings with
toe boards, a steel stair up onto the Vault roof, and the warning sign by the Vault skylight."""

from __future__ import annotations

import numpy as np

from csg import extrude_mesh
from mesher import box_mesh, merge
from model import Sculpt
from palette import BLACK, CHARCOAL, STEEL, STRIPE
from props_staff import _rod
from sdf import rot_y

GALV = (168, 172, 178)


def safety_rail_bay() -> Sculpt:
    """One bay of safety railing between two posts 3 apart (along z, centred on the origin, the
    walkway at y = 0): a top rail at 3.1, a knee rail at 1.6 and a toe board. The game stretches
    it along z and puts posts (SafetyRailPost) at its ends."""
    s = Sculpt()
    for y, r in ((3.1, 0.09), (1.6, 0.075)):
        s.mesh("Rail", STRIPE, _rod((0, y, -1.5), (0, y, 1.5), r, 12))
    s.box("ToeBoard", STRIPE, (0, 0.28, 0), (0.025, 0.25, 1.36), 0.01, tol=0.01)
    return s


def safety_rail_post() -> Sculpt:
    """A safety railing post (standing on the walkway at the origin), 3.2 tall: a tube on a
    bolted base plate, with a cap and clamp collars where the rails meet it."""
    s = Sculpt()
    s.mesh("Rail", STRIPE, _rod((0, 0.05, 0), (0, 3.12, 0), 0.1, 12))
    s.lathe("Rail", STRIPE, [(0, 0), (0.12, 0), (0.12, 0.06), (0.09, 0.12), (0, 0.13)], at=(0, 3.12, 0), segments=12)
    for y in (1.6, 3.1):
        s.lathe("Collars", STRIPE, [(0.0, -0.09), (0.135, -0.09), (0.135, 0.09), (0.0, 0.09)], at=(0, y, 0), segments=12)
    s.box("Plate", GALV, (0, 0.025, 0), (0.24, 0.025, 0.24), 0.01, tol=0.01)
    bolts = [box_mesh((sx * 0.17, 0.06, sz * 0.17), (0.03, 0.012, 0.03), 0.0) for sx in (-1, 1) for sz in (-1, 1)]
    s.mesh("Plate", GALV, merge(bolts))
    return s


def catwalk_stair(steps: int = 8, run: float = 0.8, rise: float = 0.4375, width: float = 2.4) -> Sculpt:
    """A steel stair going up toward +X (its foot's middle at the origin on the lower deck):
    open treads with anti-slip ribs on two sloped channel stringers, and yellow handrails on
    both sides."""
    s = Sculpt()
    hz = width / 2
    for i in range(1, steps + 1):
        x = (i - 0.5) * run
        y = i * rise
        s.box("Treads", STEEL, (x, y - 0.06, 0), (run / 2 - 0.02, 0.06, hz - 0.02), 0.015, tol=0.01, material="Metal")
        ribs = [box_mesh((x - run / 2 + 0.12 + k * 0.14, y + 0.006, 0), (0.025, 0.012, hz - 0.12), 0.0) for k in range(5)]
        s.mesh("Treads", STEEL, merge(ribs), material="Metal")
        s.box("Nosing", STRIPE, (x + run / 2 - 0.05, y + 0.002, 0), (0.04, 0.01, hz - 0.1), 0.0)
    # the stringers: channels along the slope, from the lower deck to the top; the walking
    # line runs through the treads' nosings
    L = steps * run
    H = steps * rise
    slope = H / L
    for sz in (-1, 1):
        z = sz * (hz + 0.08)
        side = [(0.0, 0.1), (L, H + 0.1), (L, H - 0.45), (0.0, -0.45)]
        s.mesh("Stringers", CHARCOAL, extrude_mesh(_ccw(side), z - 0.07, z + 0.07))
        s.box("Stringers", GALV, (0.12, -0.03, z), (0.2, 0.03, 0.16), 0.01, tol=0.01)
        # handrails: posts at the foot, the middle and the top, a top rail and a knee rail
        zr = z + sz * 0.16
        posts = [0.3, L / 2, L - 0.3]
        for px in posts:
            y = px * slope
            s.mesh("Rail", STRIPE, _rod((px, y - 0.35, zr), (px, y + 3.15, zr), 0.08, 10))
            s.box("Rail", STRIPE, (px, y - 0.2, z + sz * 0.1), (0.07, 0.1, 0.04), 0.0)
        for dy, r in ((3.1, 0.085), (1.6, 0.07)):
            a = (posts[0] - 0.35, (posts[0] - 0.35) * slope + dy, zr)
            b = (posts[-1] + 0.35, (posts[-1] + 0.35) * slope + dy, zr)
            s.mesh("Rail", STRIPE, _rod(a, b, r, 10))
    return s


def _ccw(outline):
    pts = np.asarray(outline, dtype=float)
    area = 0.5 * np.sum(pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1])
    return [tuple(p) for p in (pts if area > 0 else pts[::-1])]


def warn_sign() -> Sculpt:
    """A warning sign on a post (standing on the roof at the origin), its face toward +Z: a
    round post on a weighted base, and a yellow sign 2.6 by 1.6 with a rolled edge, held on by
    two clamps (anchor Sign on its face)."""
    s = Sculpt()
    s.mesh("Post", CHARCOAL, _rod((0, 0.2, 0), (0, 4.5, 0), 0.075, 10))
    s.lathe("Post", CHARCOAL, [(0, 4.5), (0.09, 4.5), (0.09, 4.56), (0, 4.58)], segments=10)
    s.lathe("Base", BLACK, [(0, 0), (0.62, 0), (0.62, 0.12), (0.5, 0.2), (0.14, 0.24), (0, 0.24)], segments=16, crease=30.0)
    s.box("Sign", STRIPE, (0, 3.6, 0.13), (1.3, 0.8, 0.02), 0.02, tol=0.01)
    s.mesh("Edge", (214, 168, 34), _frame_edge(1.3, 0.8, 0.13))
    ring = [(-1.18, -0.68), (1.18, -0.68), (1.18, 0.68), (-1.18, 0.68)]
    hole = [(-1.08, -0.58), (-1.08, 0.58), (1.08, 0.58), (1.08, -0.58)]
    s.mesh("Border", BLACK, extrude_mesh(ring, -0.153, -0.149, holes=[hole], R=rot_y(180), t=(0, 3.6, 0)))
    for y in (3.2, 4.0):
        s.lathe("Clamps", GALV, [(0.0, -0.05), (0.105, -0.05), (0.105, 0.05), (0.0, 0.05)], at=(0, y, 0), segments=10)
        s.box("Clamps", GALV, (0, y, 0.09), (0.06, 0.04, 0.04), 0.0)
    s.anchor("Sign", (0, 3.6, 0.157), look=(0, 0, 1), size=(2.1, 1.1))
    return s


def _frame_edge(hx: float, hy: float, z: float):
    """A rolled lip round a sign's edge."""
    pts = [(-hx, -hy, z), (hx, -hy, z), (hx, hy, z), (-hx, hy, z), (-hx, -hy, z)]
    rods = [_rod(pts[i], pts[i + 1], 0.045, 6) for i in range(4)]
    return merge(rods)


MODELS = {
    "SafetyRailBay": safety_rail_bay,
    "SafetyRailPost": safety_rail_post,
    "CatwalkStair": catwalk_stair,
    "WarnSign": warn_sign,
}
