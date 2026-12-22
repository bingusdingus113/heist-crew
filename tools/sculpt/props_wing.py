"""The east wing's shared architecture: round-headed windows, the giant pilasters of its front, the
glass entrance doors, and the ironwork of the Hall of Giants (roof arches, gallery railings,
columns and stair, hanging lamps).

Coordinates as everywhere in tools/sculpt: y up, the model faces -Z, studs.
"""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, band_mesh, extrude_mesh, frame_mesh, rounded_rect, sphere_mesh
from mesher import Mesh
from model import Sculpt
from palette import CHEESE, WOOD_DARK
from sdf import fillet, rot_x, rot_y, vec

STONE = (226, 214, 190)
STONE_DARK = (196, 184, 160)
CREAM = (250, 246, 236)
GOLD = (222, 178, 70)
IRON = (46, 74, 70)
IRON_DARK = (34, 54, 52)
GLASS = (150, 186, 220)
MARBLE = (244, 238, 226)
GLOBE = (255, 236, 196)

EDGE_ON = rot_y(90)


def _arch_curve(hw: float, spring: float, n: int = 25):
    return [(hw * math.cos(a), spring + hw * math.sin(a)) for a in np.linspace(0, math.pi, n)]


def _arched(hw: float, y0: float, spring: float, n: int = 25):
    return [(-hw, y0), (hw, y0)] + _arch_curve(hw, spring, n)


def _bar(s: Sculpt, part: str, color, x0, x1, y0, y1, z0, z1):
    s.mesh(part, color, extrude_mesh([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1))


# ------------------------------------------------------------------ windows


def arched_window(w: float, h: float, cols: int, row_h: float):
    def build() -> Sculpt:
        """A round-headed window for an opening w by h in a wall 1 thick. The origin is the
        opening's bottom middle on the wall's centre line, the room toward -Z. Joinery with a
        fanlight, a painted casing inside, a carved stone surround, keystone and sill outside."""
        s = Sculpt()
        hw = w / 2
        spring = h - hw
        # fill the opening's square corners
        for sx in (1, -1):
            pts = [(sx * x, y) for x, y in _arch_curve(hw, spring)[:13]] + [(0, h + 0.02), (sx * (hw + 0.02), h + 0.02)]
            s.mesh("Stone", STONE, extrude_mesh(pts, 0.0, 0.52))
            s.mesh("Casing", CREAM, extrude_mesh(pts, -0.52, 0.0))
        # the frame and its bars
        t = 0.2 + 0.01 * w
        s.mesh("Frame", WOOD_DARK, extrude_mesh(_arched(hw + 0.01, -0.01, spring), -0.22, 0.22, [_arched(hw - t, t, spring)]))
        b = 0.05 + 0.006 * w
        for k in range(1, cols):
            x = -hw + w * k / cols
            _bar(s, "Frame", WOOD_DARK, x - b, x + b, t, spring + 0.02, -0.12, 0.12)
        rows = max(2, round(spring / row_h))
        for k in range(1, rows):
            y = spring * k / rows
            thick = b * (1.7 if k == rows // 2 else 1.0)
            _bar(s, "Frame", WOOD_DARK, -hw + t, hw - t, y - thick, y + thick, -0.12, 0.12)
        _bar(s, "Frame", WOOD_DARK, -hw + t, hw - t, spring - 0.14, spring + 0.14, -0.2, 0.2)
        # the fanlight: a hub, a half ring and radiating bars
        hub = hw * 0.24
        s.mesh("Frame", WOOD_DARK, extrude_mesh([(-hub, spring + 0.1), (hub, spring + 0.1)] + [(hub * math.cos(a), spring + 0.1 + hub * math.sin(a)) for a in np.linspace(0, math.pi, 11)], -0.16, 0.16))
        mid = hw * 0.62
        ring = [((mid + b) * math.cos(a), spring + (mid + b) * math.sin(a)) for a in np.linspace(0, math.pi, 21)] + [((mid - b) * math.cos(a), spring + (mid - b) * math.sin(a)) for a in np.linspace(math.pi, 0, 21)]
        s.mesh("Frame", WOOD_DARK, extrude_mesh(ring, -0.11, 0.11))
        spokes = 6 if w < 7 else 8
        for k in range(1, spokes):
            a = math.pi * k / spokes
            d, n = vec(math.cos(a), math.sin(a), 0), vec(-math.sin(a), math.cos(a), 0)
            p, q = d * hub * 0.9 + vec(0, spring, 0), d * (hw - t * 0.5) + vec(0, spring, 0)
            pts = [p + n * b, q + n * b, q - n * b, p - n * b]
            s.mesh("Frame", WOOD_DARK, extrude_mesh([(float(v[0]), float(v[1])) for v in pts], -0.11, 0.11))
        s.mesh("Glass", GLASS, extrude_mesh(_arched(hw - t * 0.5, t * 0.5, spring), -0.03, 0.03), material="Glass")
        s.style("Glass", transparency=0.5)
        # mouldings round the arch: stone outside, painted inside
        k = 0.8 + 0.03 * w
        prof = [(hw - 0.1, 0.0), (hw - 0.1, 0.62), (hw + 0.16 * k, 0.66), (hw + 0.2 * k, 0.76), (hw + 0.62 * k, 0.76), (hw + 0.7 * k, 0.9), (hw + 0.92 * k, 0.9), (hw + 1.0 * k, 0.5)]
        for part, colour, sign, deep in (("Dressing", STONE_DARK, 1, 1.0), ("Casing", CREAM, -1, 0.8)):
            pr = [(r, 0.5 + (z - 0.5) * deep if z > 0.5 else z) for r, z in prof]
            # rot_x(90) carries the lathe's +y to +z
            pr = [(r, sign * z) for r, z in pr]
            s.lathe(part, colour, pr if sign < 0 else pr[::-1], at=(0, spring, 0), R=rot_x(90), segments=24, arc=(180, 360))
            for sx in (-1, 1):
                outline = [(sx * r, z) for r, z in pr] + [(sx * (hw - 0.1), 0.0)]
                s.mesh(part, colour, _post(outline[:-1] + [(sx * (hw + 0.5), 0.0)], 0.0, spring))
            c = vec(0, h + 0.36 * k, sign * 0.78)
            s.mesh(part, colour, extrude_mesh([(-0.3 * k, -0.62 * k), (0.3 * k, -0.62 * k), (0.48 * k, 0.62 * k), (-0.48 * k, 0.62 * k)], -0.24, 0.24, t=c))
        # sills
        s.box("Dressing", STONE_DARK, (0, -0.2, 0.72), (hw + 1.1 * k, 0.22, 0.42), 0.08)
        for sx in (-1, 1):
            s.box("Dressing", STONE_DARK, (sx * (hw + 0.45 * k), -0.62, 0.62), (0.28, 0.26, 0.2), 0.08)
        s.box("Casing", CREAM, (0, -0.12, -0.68), (hw + 0.95 * k, 0.13, 0.34), 0.06)
        return s

    return build


def _post(outline, y0: float, y1: float) -> Mesh:
    """An (x, z) section carried straight up from y0 to y1."""
    return extrude_mesh([(x, -z) for x, z in outline], y0, y1, R=rot_x(-90), crease_deg=25.0)


# ------------------------------------------------------------------ the front


def wing_pilaster(height: float = 29.4):
    def build() -> Sculpt:
        """A giant flat pilaster for the wing's outside, on the wall's face (z = 0)."""
        s = Sculpt()
        H = height
        s.box("Dark", STONE_DARK, (0, 0.8, -0.35), (1.6, 0.8, 0.5), 0.06)
        s.box("Stone", STONE, (0, 1.78, -0.28), (1.42, 0.2, 0.42), 0.12)
        s.box("Stone", STONE, (0, 2.1, -0.24), (1.3, 0.14, 0.36), 0.08)
        # a fluted shaft
        pts = [(1.15, 0.05), (1.15, -0.42)]
        n = 5
        for k in range(n):
            c = 0.86 - 1.72 * k / (n - 1)
            pts += [(c + 0.13 * math.cos(a), -0.42 + 0.11 * math.sin(a)) for a in np.linspace(0, math.pi, 5)]
        pts += [(-1.15, -0.42), (-1.15, 0.05)]
        s.mesh("Stone", STONE, _post(pts, 2.2, H - 2.6))
        s.box("Stone", STONE, (0, H - 2.5, -0.26), (1.28, 0.16, 0.34), 0.08)
        # a capital: a cheese wedge between two scrolls, under a stepped cap
        s.box("Stone", STONE, (0, H - 1.7, -0.22), (1.2, 0.7, 0.3), 0.05)
        for sx in (-1, 1):
            s.cyl("Dark", STONE_DARK, (sx * 1.05, H - 1.35, -0.66), (sx * 1.05, H - 1.35, 0.0), 0.44, 0.05, tol=0.02)
            s.cyl("Stone", STONE, (sx * 1.05, H - 1.35, -0.74), (sx * 1.05, H - 1.35, -0.6), 0.2, 0.04, tol=0.02)
        wedge = Solid.of(extrude_mesh([(-0.5, H - 2.2), (0.5, H - 2.2), (0.5, H - 1.35)], -0.68, -0.45))
        wedge = wedge - Solid.of(sphere_mesh((0.22, H - 1.95, -0.7), 0.16, tol=0.02))
        s.mesh("Dark", STONE_DARK, wedge.mesh())
        s.box("Stone", STONE, (0, H - 0.7, -0.35), (1.5, 0.2, 0.5), 0.06)
        s.box("Dark", STONE_DARK, (0, H - 0.25, -0.42), (1.7, 0.25, 0.6), 0.06)
        return s

    return build


def wing_doors() -> Sculpt:
    """The Rotunda's glass front doors, filling an opening 10 wide and 12 tall in a wall 1 thick
    (the street toward -Z): a bronze frame, two leaves with long brass pulls, side lights and a
    glazed transom, under a stone hood on brackets outside."""
    s = Sculpt()
    W, H, D = 10.0, 12.0, 8.6
    s.mesh("Frame", WOOD_DARK, extrude_mesh([(-W / 2 - 0.02, 0), (W / 2 + 0.02, 0), (W / 2 + 0.02, H + 0.02), (-W / 2 - 0.02, H + 0.02)], -0.3, 0.3, [[(-W / 2 + 0.3, 0.12), (W / 2 - 0.3, 0.12), (W / 2 - 0.3, H - 0.3), (-W / 2 + 0.3, H - 0.3)]]))
    _bar(s, "Frame", WOOD_DARK, -W / 2 + 0.2, W / 2 - 0.2, D, D + 0.36, -0.26, 0.26)
    for x in (-3.1, 3.1):
        _bar(s, "Frame", WOOD_DARK, x - 0.14, x + 0.14, 0.1, H - 0.2, -0.24, 0.24)
    # transom: a fan of bars
    for k in range(1, 8):
        x = -2.96 + 5.92 * k / 8
        _bar(s, "Gold", GOLD, x - 0.04, x + 0.04, D + 0.3, H - 0.25, -0.08, 0.08)
    for sx in (-1, 1):
        # leaves
        c = sx * 1.49
        s.mesh("Leaf", (92, 58, 38), extrude_mesh(rounded_rect(1.44, D / 2 - 0.12, 0.04, 2, c, D / 2 + 0.05), -0.16, 0.16, [rounded_rect(1.16, 2.85, 0.1, 3, c, 5.2)]))
        s.box("Gold", GOLD, (c, 0.62, -0.18), (1.34, 0.4, 0.03), 0.02, reflectance=0.25)
        s.box("Leaf", (92, 58, 38), (c, 1.72, -0.17), (1.0, 0.42, 0.05), 0.04)
        for z in (-0.42, 0.42):
            s.cyl("Gold", GOLD, (sx * 0.42, 3.1, z), (sx * 0.42, 6.4, z), 0.075, 0.03, tol=0.015, reflectance=0.25)
            for y in (3.4, 6.1):
                s.cyl("Gold", GOLD, (sx * 0.42, y, 0), (sx * 0.42, y, z), 0.05, 0.0, tol=0.02, reflectance=0.25)
        # side lights with a cheese-hole pattern of rings
        x = sx * 3.98
        for k in range(5):
            s.ring("Gold", GOLD, (x, 1.6 + 1.45 * k, 0), 0.56 - 0.1 * (k % 2), 0.05, R=rot_x(90), tol=0.02, reflectance=0.2)
    s.mesh("Glass", GLASS, extrude_mesh([(-W / 2 + 0.25, 0.1), (W / 2 - 0.25, 0.1), (W / 2 - 0.25, H - 0.25), (-W / 2 + 0.25, H - 0.25)], -0.03, 0.03), material="Glass")
    s.style("Glass", transparency=0.55)
    # outside: architrave, hood and brackets
    prof = [(-0.05, -0.4), (-0.05, -0.72), (0.2, -0.76), (0.26, -0.9), (0.7, -0.9), (0.78, -1.02), (1.0, -1.02), (1.05, -0.45), (-0.05, -0.4)]
    ring = frame_mesh(W / 2, (H + 4) / 2, prof)
    ring = Mesh(ring.verts + np.array([0, (H - 4) / 2, 0], dtype=np.float32), ring.faces, ring.normals)
    below = Solid.of(extrude_mesh([(-9, -9), (9, -9), (9, 0), (-9, 0)], -3, 3))
    s.mesh("Dressing", STONE_DARK, (Solid.of(ring) - below).mesh())
    hood = [(-0.4, 0), (-1.2, 0.0), (-1.35, 0.25), (-1.9, 0.45), (-2.0, 0.8), (-2.2, 0.95), (-2.2, 1.25), (-0.4, 1.6)]
    s.mesh("Dressing", STONE_DARK, extrude_mesh([(-z, y) for z, y in hood], -W / 2 - 1.8, W / 2 + 1.8, R=EDGE_ON, t=(0, H + 1.7, 0)))
    for sx in (-1, 1):
        c = [(0.4, -2.6), (0.7, -2.5), (0.85, -1.7), (1.15, -0.9), (1.7, -0.35), (1.8, 0.02), (0.4, 0.02)]
        s.mesh("Dressing", STONE_DARK, extrude_mesh(c, -0.32, 0.32, R=EDGE_ON, t=(sx * (W / 2 + 0.95), H + 1.7, 0)))
    s.box("Dressing", STONE_DARK, (0, H + 1.2, -0.8), (W / 2 - 0.2, 0.42, 0.2), 0.06)
    s.box("Dressing", STONE_DARK, (0, 0.06, 0), (W / 2, 0.07, 0.62), 0.03)
    s.anchor("Name", (0, H + 1.2, -1.02), size=(W - 1.0, 0.8))
    s.anchor("Transom", (0, D + 1.95, -0.1), size=(5.6, 2.4))
    return s


# ------------------------------------------------------------------ the Hall of Giants' ironwork

SPAN = 55.0


def roof_arch() -> Sculpt:
    """An iron arch across the Hall of Giants, 55 long along Z: two curved chords, latticed
    between, springing from stone corbels on the walls. y = 0 is the ceiling."""
    s = Sculpt()
    half = SPAN / 2

    def curve(rise_low: float, z: float) -> float:
        u = z / half
        return -0.5 - rise_low * (1 - math.sqrt(max(0.0, 1 - (u * 0.985) ** 2)))

    zs = np.linspace(-half, half, 33)
    top = [vec(0, curve(2.5, z), z) for z in zs]
    low = [vec(0, curve(4.0, z) - 1.15, z) for z in zs]
    for pts, wide in ((top, 0.7), (low, 0.9)):
        s.mesh("Iron", IRON, band_mesh(pts, wide, 0.24, (0, 1, 0), samples=1))
        s.mesh("Iron", IRON, band_mesh(pts, 0.14, 0.62, (0, 1, 0), samples=1))
    for k in range(32):
        a, b = (top[k], low[k + 1]) if k % 2 == 0 else (low[k], top[k + 1])
        s.cyl("Web", IRON_DARK, a, b, 0.09, 0.0, tol=0.05)
        if k % 2 == 1:
            s.mesh("Gold", GOLD, sphere_mesh(low[k], 0.26, tol=0.05), reflectance=0.2)
            s.cyl("Web", IRON_DARK, top[k], low[k], 0.07, 0.0, tol=0.05)
    for sz in (-1, 1):
        prof = [(0, 0), (1.9, 0), (1.9, -0.5), (1.5, -0.8), (1.2, -1.8), (0.6, -2.7), (0, -3.0)]
        y = float(low[0][1]) + 0.1
        s.mesh("Corbel", CREAM, extrude_mesh([(-sz * a, b) for a, b in prof], -0.75, 0.75, R=EDGE_ON @ np.diag([-1.0, 1.0, -1.0]).astype(np.float32), t=(0, y, sz * half)))
    return s


def gallery_rail(length: float = 8.0) -> Sculpt:
    """One bay of cast-iron gallery railing along X, 8 long and 3.2 high: a pattern of rings and
    little cheese wedges between two rails, under a brass handrail; a post at its left end."""
    s = Sculpt()
    L = length
    s.box("Iron", IRON, (0, 0.28, 0), (L / 2, 0.09, 0.12), 0.0)
    s.box("Iron", IRON, (0, 2.55, 0), (L / 2, 0.07, 0.1), 0.0)
    s.cyl("Gold", GOLD, (-L / 2, 3.0, 0), (L / 2, 3.0, 0), 0.17, 0.0, tol=0.015, reflectance=0.22)
    s.box("Iron", IRON, (-L / 2, 1.5, 0), (0.16, 1.5, 0.16), 0.03)
    s.mesh("Gold", GOLD, sphere_mesh((-L / 2, 3.28, 0), 0.26, tol=0.03), reflectance=0.22)
    n = 5
    for k in range(n):
        x = -L / 2 + L * (k + 0.5) / n
        s.ring("Iron", IRON, (x, 1.42, 0), 0.68, 0.07, R=rot_x(90), tol=0.04)
        s.mesh("Gold", CHEESE, extrude_mesh([(x - 0.42, 1.12), (x + 0.42, 1.12), (x + 0.42, 1.76)], -0.07, 0.07))
        for sy in (-1, 1):
            s.cyl("Iron", IRON, (x, 1.42 + sy * 0.7, 0), (x, 1.42 + sy * 1.12, 0), 0.06, 0.0, tol=0.04)
        if k:
            s.cyl("Iron", IRON, (x - L / n / 2, 0.3, 0), (x - L / n / 2, 2.98, 0), 0.07, 0.0, tol=0.04)
    return s


def gallery_column() -> Sculpt:
    """A slim fluted iron column holding up the gallery's edge, 15.4 tall, with scrolled brackets
    either side (along X) and one back toward the wall (+Z is the room, -Z the wall)."""
    s = Sculpt()
    H = 15.4
    base = [(0, 0), (0.85, 0), (0.85, 0.5), (0.6, 0.62), (0.55, 1.1), (0.62, 1.2), (0.5, 1.32), (0, 1.32)]
    s.lathe("Iron", IRON, fillet(base, [0, 0.04, 0.05, 0.05, 0.05, 0.04, 0.05, 0], 2), segments=16)
    sec = []
    for k in range(48):
        a = 2 * math.pi * k / 48
        r = 0.4 - 0.045 * (0.5 - 0.5 * math.cos(12 * a))
        sec.append((r * math.cos(a), -r * math.sin(a)))
    s.loft("Iron", IRON, sec, [(1.3, 1.0), (H - 2.4, 0.86)], caps=(False, False))
    s.lathe("Gold", GOLD, [(0.3, H - 2.5), (0.48, H - 2.45), (0.5, H - 2.25), (0.36, H - 2.15)], segments=16, reflectance=0.2)
    s.lathe("Iron", IRON, [(0.34, H - 2.2), (0.34, H - 1.0), (0.62, H - 0.4), (0.7, H - 0.3), (0.7, H), (0, H)], segments=16)
    for d in (vec(1, 0, 0), vec(-1, 0, 0), vec(0, 0, -1)):
        reach = 3.0 if abs(d[0]) > 0 else 4.0
        pts = [d * 0.3 + vec(0, H - 3.4, 0), d * (reach * 0.4) + vec(0, H - 2.4, 0), d * (reach * 0.8) + vec(0, H - 0.9, 0), d * reach + vec(0, H - 0.15, 0)]
        side = vec(0, 0, 1) if abs(d[0]) > 0 else vec(1, 0, 0)
        s.mesh("Iron", IRON, band_mesh(pts, 0.34, 0.14, np.cross(side, d) if d @ vec(1, 0, 0) >= 0 else np.cross(d, side), samples=5))
        c = d * (reach * 0.38) + vec(0, H - 1.05, 0)
        s.ring("Iron", IRON, c, 0.62, 0.08, R=rot_x(90) if abs(d[0]) > 0 else rot_y(90) @ rot_x(90), tol=0.03)
        s.box("Iron", IRON, d * (reach / 2) + vec(0, H - 0.12, 0), (reach / 2, 0.1, 0.2) if abs(d[0]) > 0 else (0.2, 0.1, reach / 2), 0.0)
    return s


STAIR_RUN, STAIR_RISE, STAIR_WIDE, STAIR_STEPS = 25.5, 17.0, 6.5, 16


def gallery_stair() -> Sculpt:
    """The iron stair at the end of the gallery: it starts at the gallery's edge (the origin, the
    top step's nose, middle of its width) and comes down toward +Z."""
    s = Sculpt()
    n = STAIR_STEPS
    run, rise = STAIR_RUN / n, STAIR_RISE / (n + 1)
    hw = STAIR_WIDE / 2
    for k in range(n):
        y = -rise * (k + 1)
        z = run * (k + 0.5)
        s.box("Tread", (112, 74, 50), (0, y - 0.1, z), (hw - 0.3, 0.1, run / 2 + 0.12), 0.05)
        s.box("Iron", IRON, (0, y - 0.32, z + run / 2 + 0.04), (hw - 0.3, 0.13, 0.05), 0.0)
        s.box("Gold", GOLD, (0, y - 0.02, z + run / 2 + 0.06), (hw - 0.4, 0.035, 0.05), 0.0, reflectance=0.2)
    slope = -STAIR_RISE * n / (n + 1) / STAIR_RUN
    for sx in (-1, 1):
        x = sx * (hw - 0.17)
        string = [(0, 0.35 - rise), (STAIR_RUN, 0.35 - rise + slope * STAIR_RUN), (STAIR_RUN + 0.35, -STAIR_RISE), (STAIR_RUN - 0.9, -STAIR_RISE), (-0.0, -rise - 1.25)]
        s.mesh("Iron", IRON, extrude_mesh([(-z, y) for z, y in string], -0.14, 0.14, R=EDGE_ON, t=(x, 0, 0)))
        rail = [vec(x, 3.0 - rise + slope * z, z) for z in (0.1, STAIR_RUN)]
        s.cyl("Gold", GOLD, rail[0], rail[1], 0.17, 0.0, tol=0.015, reflectance=0.22)
        for k in range(n):
            for f in (0.25, 0.75):
                z = run * (k + f)
                y = -rise + slope * z
                s.cyl("Iron", IRON, (x, y + 0.2, z), (x, y + 2.95, z), 0.065, 0.0, tol=0.04)
            if k % 2 == 0:
                z = run * (k + 1)
                s.ring("Iron", IRON, (x, -rise + slope * z + 1.6, z), 0.42, 0.06, R=rot_y(90) @ rot_x(90), tol=0.04)
        for z, y0 in ((0.05, -rise + 0.2), (STAIR_RUN + 0.1, -STAIR_RISE)):
            top = 3.3 - rise + slope * min(z, STAIR_RUN)
            s.box("Iron", IRON, (x, (y0 + top) / 2, z), (0.2, (top - y0) / 2, 0.2), 0.04)
            s.mesh("Gold", GOLD, sphere_mesh((x, top + 0.24, z), 0.3, tol=0.03), reflectance=0.22)
    return s


def pendant_lamp() -> Sculpt:
    """Three opal globes on a brass ring, hung on a long rod: the origin is on the ceiling, the
    globes 9 below it."""
    s = Sculpt()
    s.lathe("Gold", GOLD, [(0, -0.5), (0.18, -0.5), (0.3, -0.2), (0.62, -0.08), (0.62, 0), (0, 0)], segments=16, reflectance=0.22)
    s.cyl("Gold", GOLD, (0, -8.0, 0), (0, -0.3, 0), 0.07, 0.0, tol=0.02, reflectance=0.22)
    s.lathe("Gold", GOLD, [(0, -8.7), (0.12, -8.6), (0.34, -8.2), (0.2, -7.7), (0.1, -7.3), (0, -7.3)], segments=14, reflectance=0.22)
    s.ring("Gold", GOLD, (0, -8.0, 0), 1.7, 0.07, tol=0.02, reflectance=0.22)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        d = vec(math.cos(a), 0, math.sin(a))
        c = d * 1.7 + vec(0, -9.0, 0)
        s.rope("Gold", GOLD, [vec(0, -7.6, 0), d * 0.9 + vec(0, -7.2, 0), d * 1.65 + vec(0, -7.8, 0), d * 1.7 + vec(0, -8.3, 0)], 0.06, sides=6, samples=3, reflectance=0.22)
        s.lathe("Gold", GOLD, [(0, 0.62), (0.36, 0.56), (0.4, 0.7), (0.15, 0.85), (0, 0.85)], at=c, segments=14, reflectance=0.22)
        s.mesh("Globe", GLOBE, sphere_mesh(c, 0.72, tol=0.015), material="Neon")
    s.anchor("Lamp", (0, -9.0, 0), size=(0.4, 0.4))
    return s


MODELS = {
    "WingWindow": arched_window(5, 12, 2, 2.4),
    "WingWindowUpper": arched_window(5, 8, 2, 2.6),
    "GiantsWindow": arched_window(9, 22, 4, 3.4),
    "WingPilaster": wing_pilaster(),
    "WingDoors": wing_doors,
    "GiantsArch": roof_arch,
    "GalleryRail": gallery_rail,
    "GalleryColumn": gallery_column,
    "GalleryStair": gallery_stair,
    "GlobePendant": pendant_lamp,
}
