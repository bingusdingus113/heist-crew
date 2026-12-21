"""Odds and ends found all over the map, sculpted: wooden crates, pallets and potted plants.

Every model stands on y = 0 and faces -Z.
"""

from __future__ import annotations

import math

import numpy as np

from csg import sheet_mesh
from model import Sculpt
from palette import BARK, BRICK, BRICK_DARK, LEAF, LEAF_DARK, LEAF_LIGHT, WOOD, WOOD_DARK, WOOD_LIGHT
from sdf import fillet, normalize, rot_x, rot_y, rot_z

PLANK_B = (202, 154, 100)
SOIL = (84, 58, 40)


# ------------------------------------------------------------------ crates and pallets


def crate() -> Sculpt:
    """A wooden crate, 4 studs a side (the game scales it): planks with dark gaps between them,
    a frame of battens round every edge and a diagonal brace on each side. Stencilled words
    go on the front and back (anchors StencilFront and StencilBack)."""
    s = Sculpt()
    S, t = 4.0, 0.3
    h = S / 2
    s.box("Inside", WOOD_DARK, (0, h, 0), (h - 0.1, h - 0.1, h - 0.1), 0.0)
    # planks: four rows on each side, three on the lid, in two shades
    n, gap, inset = 4, 0.07, 0.05
    ph = (S - 2 * t - (n - 1) * gap) / n
    for k in range(n):
        y = t + ph / 2 + k * (ph + gap)
        part, col = ("Planks", WOOD_LIGHT) if k % 2 == 0 else ("PlanksB", PLANK_B)
        for z in (-1, 1):
            s.box(part, col, (0, y, z * (h - inset - 0.06)), (h - t, ph / 2, 0.06), 0.0)
        for x in (-1, 1):
            s.box(part, col, (x * (h - inset - 0.06), y, 0), (0.06, ph / 2, h - t), 0.0)
    lid_w = (S - 2 * t - 2 * gap) / 3
    for k in range(3):
        x = -h + t + lid_w / 2 + k * (lid_w + gap)
        part, col = ("Planks", WOOD_LIGHT) if k % 2 == 0 else ("PlanksB", PLANK_B)
        s.box(part, col, (x, S - inset - 0.06, 0), (lid_w / 2, 0.06, h - t), 0.0)
    # the frame: corner posts and rails round the top and bottom
    for x in (-1, 1):
        for z in (-1, 1):
            s.box("Battens", WOOD, (x * (h - t / 2), h, z * (h - t / 2)), (t / 2, h, t / 2), 0.035, tol=0.012)
    for y in (t / 2, S - t / 2):
        for z in (-1, 1):
            s.box("Battens", WOOD, (0, y, z * (h - t / 2)), (h - t, t / 2, t / 2), 0.035, tol=0.012)
        for x in (-1, 1):
            s.box("Battens", WOOD, (x * (h - t / 2), y, 0), (t / 2, t / 2, h - t), 0.035, tol=0.012)
    # a brace corner to corner on each side
    diag = math.hypot(S - 2 * t, S - 2 * t)
    for x in (-1, 1):
        s.box("Battens", WOOD, (x * (h - 0.06), h, 0), (0.06, t / 2, diag / 2 - 0.12), 0.03, R=rot_x(45), tol=0.012)
    # nail heads on the corner posts
    for x in (-1, 1):
        for z in (-1, 1):
            for y in (t / 2, S - t / 2):
                c = (x * (h - t / 2), y, z * (h + 0.002))
                s.lathe("Nails", (70, 66, 64), [(0, 0), (0.045, 0), (0.045, 0.015), (0, 0.025)], at=c, R=rot_x(-90 * z), segments=8)
    s.anchor("StencilFront", (0, S * 0.58, -(h - inset - 0.12) - 0.012), look=(0, 0, -1), size=(S * 0.62, S * 0.3))
    s.anchor("StencilBack", (0, S * 0.58, (h - inset - 0.12) + 0.012), look=(0, 0, 1), size=(S * 0.62, S * 0.3))
    return s


def pallet() -> Sculpt:
    """A shipping pallet: seven deck boards on three stringers, three boards underneath."""
    s = Sculpt()
    for x in (-1.8, 0.0, 1.8):
        s.box("Stringers", WOOD, (x, 0.29, 0), (0.25, 0.19, 2.2), 0.03, tol=0.012)
    for k in range(7):
        z = -1.95 + k * 0.65
        part, col = ("Boards", WOOD_LIGHT) if k % 2 == 0 else ("BoardsB", PLANK_B)
        s.box(part, col, (0, 0.54, z), (2.2, 0.06, 0.25), 0.02, tol=0.02)
    for z in (-1.95, 0.0, 1.95):
        s.box("Boards", WOOD_LIGHT, (0, 0.05, z), (2.2, 0.05, 0.25), 0.02, tol=0.02)
    return s


# ------------------------------------------------------------------ plants


def leaf_sheet(base, direction, up, length: float, width: float, droop: float = 0.25, fold: float = 0.18, nu: int = 8, nv: int = 5, thick: float = 0.014):
    """An oval leaf from `base` out along `direction`, its face toward `up`: folded a little along
    the middle and drooping toward the tip. A thin closed sheet, so it reads from both sides."""
    d = normalize(np.asarray(direction, dtype=np.float64))
    side = np.cross(np.asarray(up, dtype=np.float64), d)
    side /= np.linalg.norm(side)
    n = np.cross(d, side)
    b = np.asarray(base, dtype=np.float64)
    P = np.zeros((nu, nv, 3))
    for i, u in enumerate(np.linspace(0, 1, nu)):
        w = width * 0.5 * math.sin(math.pi * u**0.8) * (1.0 - 0.12 * u)
        for j, v in enumerate(np.linspace(-1, 1, nv)):
            P[i, j] = b + d * (u * length) + side * (v * w) + n * (fold * abs(v) * w * 2 - droop * length * u * u)
    return sheet_mesh(P, thickness=thick, closed_u=False)


def potted_plant() -> Sculpt:
    """A big leafy plant in a terracotta pot with a rolled rim."""
    s = Sculpt()
    pot = fillet([(0, 0), (0.72, 0), (0.95, 1.55), (1.0, 1.55), (1.04, 1.6), (1.04, 1.9), (0.92, 1.9), (0.9, 1.8), (0, 1.8)], [0, 0.06, 0.03, 0.02, 0.04, 0.04, 0.02, 0.02, 0], 3)
    s.lathe("Pot", BRICK, pot, tol=0.01)
    s.lathe("Rim", BRICK_DARK, [(0.955, 1.42), (0.985, 1.42), (0.995, 1.48), (0.97, 1.5)], tol=0.01)
    s.lathe("Soil", SOIL, [(0, 1.8), (0.92, 1.8), (0.9, 1.84), (0.5, 1.88), (0, 1.89)], tol=0.012)
    rng = np.random.default_rng(12)
    count = 21
    for k in range(count):
        az = 2 * math.pi * k / count + rng.uniform(-0.18, 0.18)
        tall = k % 3 == 0
        el = math.radians(rng.uniform(62, 78) if tall else rng.uniform(35, 55))
        out = np.array([math.cos(az), 0.0, math.sin(az)])
        start = np.array([0.0, 1.86, 0.0]) + out * 0.12
        stem_len = rng.uniform(0.9, 1.3) if tall else rng.uniform(0.5, 0.8)
        stem_dir = out * math.cos(el) + np.array([0, 1.0, 0]) * math.sin(el)
        mid = start + stem_dir * stem_len * 0.55 + np.array([0, 0.05, 0])
        tip = start + stem_dir * stem_len
        s.rope("Stems", LEAF_DARK, [tuple(start), tuple(mid), tuple(tip)], [0.035, 0.03, 0.025], sides=5, samples=3, caps=False)
        # the leaf carries on outward, tipping over
        leaf_dir = normalize(out * 1.0 + np.array([0, 0.55 if tall else 0.25, 0]))
        part, col = [("Leaves", LEAF), ("LeavesDark", LEAF_DARK), ("LeavesLight", LEAF_LIGHT)][k % 3]
        L = rng.uniform(1.1, 1.5)
        s.mesh(part, col, leaf_sheet(tip, leaf_dir, (0, 1, 0), L, L * rng.uniform(0.48, 0.58), droop=rng.uniform(0.18, 0.32)))
    return s


MODELS = {
    "Crate": crate,
    "Pallet": pallet,
    "PottedPlant": potted_plant,
}
