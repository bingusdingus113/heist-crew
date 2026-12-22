"""The far skyline round the town (Backdrop.luau): blocks of flats and offices seen past the
town's roofs. Each kind is a block with a crown and a string course, a grid of dark windows on
its front and sides with a sill band under each floor, and a few windows lit (warm, or the blue
of a television). Backdrop stretches the kind nearest in proportion to each block's size. Also
a rooftop plant room with louvre bands, for blocks that step back near the top.

The origin is the middle of the block's front at ground level; the front faces -Z and the block
runs back to z = DEPTH. Parts Body and Trim are recoloured per block."""

from __future__ import annotations

import math
import random

from model import Sculpt

DEPTH = 30.0
BODY = (82, 88, 112)
TRIM = (62, 66, 84)
GLASS = (30, 36, 54)
WARM = (255, 204, 130)
COOL = (140, 180, 250)
LOUVRE = (44, 46, 56)

# kind -> (width, height), the blocks' sizes running from about 20 to 58 wide and 30 to 96 tall
KINDS = {"A": (24, 36), "B": (24, 72), "C": (36, 50), "D": (36, 88), "E": (50, 40), "F": (50, 70)}


def far_tower(w: float, h: float, seed: int):
    def build() -> Sculpt:
        s = Sculpt()
        rng = random.Random(seed)
        s.box("Body", BODY, (0.0, h / 2 - 1, DEPTH / 2), (w / 2, h / 2, DEPTH / 2), 0.0)
        s.box("Trim", TRIM, (0.0, h - 0.2, DEPTH / 2), (w / 2 + 0.5, 0.8, DEPTH / 2 + 0.5), 0.0)
        s.box("Trim", TRIM, (0.0, h - 2.6, DEPTH / 2), (w / 2 + 0.25, 0.25, DEPTH / 2 + 0.25), 0.0)
        y0, y1 = 5.5, h - 3.5
        rows = max(1, math.floor((y1 - y0) / 7))
        pitch = (y1 - y0) / rows
        cols = max(1, math.floor((w - 4) / 5))
        px = (w - 4) / cols
        side_cols = math.floor((DEPTH - 4) / 5)
        pz = (DEPTH - 4) / side_cols

        def window(c, half):
            roll = rng.random()
            if roll < 0.06:
                s.box("LitWarm", WARM, c, half, 0.0, material="Neon")
            elif roll < 0.085:
                s.box("LitCool", COOL, c, half, 0.0, material="Neon")
            else:
                s.box("Glass", GLASS, c, half, 0.0, material="Glass", reflectance=0.25)

        for r in range(rows):
            y = y0 + pitch * (r + 0.5)
            hy = min(1.9, pitch * 0.3)
            # a sill band under the floor's windows, round the front and both sides
            sill = y - hy - 0.12
            s.box("Trim", TRIM, (0.0, sill, -0.1), (w / 2 - 0.6, 0.1, 0.1), 0.0)
            for sx in (-1, 1):
                s.box("Trim", TRIM, (sx * (w / 2 + 0.1), sill, DEPTH / 2), (0.1, 0.1, DEPTH / 2 - 0.6), 0.0)
            for c in range(cols):
                window((-w / 2 + 2 + px * (c + 0.5), y, -0.06), (1.3, hy, 0.06))
            for sx in (-1, 1):
                for c in range(side_cols):
                    window((sx * (w / 2 + 0.06), y, 2 + pz * (c + 0.5)), (0.06, hy, 1.3))
        return s

    return build


def far_plant_room() -> Sculpt:
    """A plant room for a block's roof, 20 wide, 10 tall and 18 deep (its front's foot at the
    origin): three louvre bands round its front and sides and a cap slab (to y 10.5)."""
    s = Sculpt()
    w, h, d = 20.0, 10.0, 18.0
    s.box("Body", BODY, (0.0, h / 2, d / 2), (w / 2, h / 2, d / 2), 0.0)
    s.box("Trim", TRIM, (0.0, h + 0.25, d / 2), (w / 2 + 0.3, 0.25, d / 2 + 0.3), 0.0)
    for y in (3.0, 5.0, 7.0):
        s.box("Louvre", LOUVRE, (0.0, y, -0.05), (w / 2 - 1.2, 0.6, 0.06), 0.0)
        for sx in (-1, 1):
            s.box("Louvre", LOUVRE, (sx * (w / 2 + 0.05), y, d / 2), (0.06, 0.6, d / 2 - 1.2), 0.0)
    return s


MODELS = {f"FarTower{k}": far_tower(float(w), float(h), 900 + i) for i, (k, (w, h)) in enumerate(KINDS.items())}
MODELS["FarPlantRoom"] = far_plant_room
