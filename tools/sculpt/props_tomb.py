"""The Tomb of Tutancamembert: the pharaoh's golden coffin, his mummy (awake), sphinxes, painted
lotus columns, wall reliefs, a pyramid of cheese, obelisks, jars, treasure, braziers and a sky of
gold stars.

Coordinates as everywhere in tools/sculpt: y up, the model faces -Z, studs. Things that hang on a
wall have their back at z = 0.
"""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, band_mesh, extrude_mesh, sheet_mesh, sphere_mesh
from kit import exit_point, hand, on_surface, region
from mesher import Mesh, Piece, lathe_mesh, merge, mesh_piece, split_mesh, sweep_mesh
from model import Sculpt
from palette import CHEESE, RIND
from sdf import (
    blend,
    bumps,
    cut,
    displace,
    ellipsoid,
    fillet,
    half_space,
    intersect,
    rot_x,
    rot_y,
    rot_z,
    round_box,
    round_cone,
    sphere,
    union,
    vec,
)

GOLD = (232, 184, 66)
GOLD_DARK = (186, 136, 44)
LAPIS = (38, 84, 160)
TURQ = (62, 168, 172)
OXBLOOD = (168, 58, 44)
SANDSTONE = (224, 186, 126)
SANDSTONE_DARK = (190, 146, 90)
LINEN = (240, 230, 206)
SKIN = (176, 108, 64)
DARK = (44, 34, 34)
FLAME = (255, 168, 48)
SHINE = 0.16

PLAN = rot_x(-90)


def _flat(outline, z0: float, z1: float, holes=()) -> Mesh:
    """A flat shape on a wall: the outline is (x, y), its face toward -Z at z0."""
    return extrude_mesh(outline, z0, z1, holes)


def _disc(x, y, r, n=20):
    return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def _oval(x, y, rx, ry, n=22):
    return [(x + rx * math.cos(a), y + ry * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]


def _rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _limb(x0, y0, x1, y1, r0, r1=None):
    r1 = r0 if r1 is None else r1
    d = np.array([x1 - x0, y1 - y0], dtype=float)
    n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
    a, b = np.array([x0, y0]), np.array([x1, y1])
    return [tuple(a - n * r0), tuple(b - n * r1), tuple(b + n * r1), tuple(a + n * r0)]


def _fuse(outlines, z0, z1) -> Mesh:
    return Solid.union_all([Solid.of(_flat(o, z0, z1)) for o in outlines]).mesh()


# ------------------------------------------------------------------ hieroglyphs


def glyph(kind: str) -> list:
    """Outlines (some with holes) of one hieroglyph in a unit square, as (outline, holes)."""
    if kind == "mouse":
        return [(_disc(-0.05, -0.12, 0.3), []), (_disc(-0.3, 0.26, 0.17, 14), []), (_disc(0.2, 0.26, 0.17, 14), []), (_limb(-0.2, -0.2, -0.5, -0.3, 0.14, 0.05), [])]
    if kind == "wedge":
        return [([(-0.48, -0.3), (0.45, -0.3), (0.45, 0.34)], [_disc(0.22, -0.02, 0.1, 10), _disc(-0.05, -0.16, 0.07, 10)])]
    if kind == "eye":
        lid = [(-0.5, 0.02), (-0.2, 0.26), (0.15, 0.26), (0.5, 0.02), (0.15, -0.16), (-0.2, -0.16)]
        inner = [(-0.36, 0.03), (-0.15, 0.17), (0.12, 0.17), (0.34, 0.03), (0.12, -0.07), (-0.15, -0.07)]
        return [(lid, [inner]), (_disc(-0.02, 0.05, 0.1, 12), []), (_limb(0.0, -0.14, 0.05, -0.5, 0.05), []), (_limb(0.18, -0.14, 0.45, -0.42, 0.05), []), (_limb(-0.45, 0.32, 0.45, 0.36, 0.045), [])]
    if kind == "ankh":
        return [(_oval(0, 0.24, 0.2, 0.26, 18), [_oval(0, 0.24, 0.1, 0.16, 14)]), (_rect(-0.07, -0.5, 0.07, 0.02), []), (_rect(-0.36, -0.14, 0.36, 0.0), [])]
    if kind == "wave":
        out = []
        for y in (-0.25, 0.0, 0.25):
            top = [(-0.48 + 0.16 * k, y + (0.1 if k % 2 else 0.0) + 0.05) for k in range(7)]
            low = [(x, yy - 0.09) for x, yy in reversed(top)]
            out.append((low[::-1] + top[::-1], []))
        return out
    if kind == "sun":
        return [(_disc(0, 0, 0.42, 22), [_disc(0, 0, 0.28, 18)]), (_disc(0, 0, 0.13, 12), [])]
    if kind == "bird":
        body = [(-0.42, 0.3), (-0.22, 0.42), (-0.05, 0.3), (0.05, 0.05), (0.46, -0.3), (0.2, -0.26), (-0.05, -0.24), (-0.26, -0.05), (-0.26, 0.2)]
        return [(body[::-1], []), (_limb(-0.04, -0.22, -0.04, -0.48, 0.035), []), (_limb(0.1, -0.22, 0.1, -0.48, 0.035), []), (_limb(-0.16, -0.47, 0.2, -0.47, 0.03), [])]
    # "loaf"
    return [([(-0.42, -0.2), (0.42, -0.2), (0.36, 0.08), (0.16, 0.24), (-0.16, 0.24), (-0.36, 0.08)], [])]


GLYPHS = ("mouse", "eye", "wedge", "ankh", "wave", "sun", "bird", "loaf")


def _glyph_meshes(kind: str, x: float, y: float, size: float, z0: float, z1: float, R=None, t=(0, 0, 0)) -> list[Mesh]:
    out = []
    for outline, holes in glyph(kind):
        o = [(x + size * a, y + size * b) for a, b in outline]
        h = [[(x + size * a, y + size * b) for a, b in hole] for hole in holes]
        out.append(extrude_mesh(o, z0, z1, h, R=R, t=t))
    return out


def _glyph_column(s: Sculpt, x: float, y0: float, y1: float, size: float, z0: float, z1: float, rng, colours, bias: int = 0):
    """A column of glyphs running down from y1 to y0."""
    n = int((y1 - y0) / (size * 1.22))
    for k in range(n):
        kind = GLYPHS[(k * 3 + bias) % len(GLYPHS)]
        name, colour = colours[(k + bias) % len(colours)]
        y = y1 - (k + 0.5) * (y1 - y0) / n
        s.mesh(name, colour, merge(_glyph_meshes(kind, x, y, size, z0, z1)))


def _slices(m: Mesh, coord, edges) -> list[Mesh]:
    """Cuts a mesh at rising values of a coordinate and returns the strips in order: painted bands
    that meet exactly, with triangles added only along the cuts."""
    out = []
    for e in edges:
        below, m = split_mesh(m, lambda p, e=e: coord(p) - e)
        out.append(below)
    return [*out, m]


PAINTS = (("Lapis", LAPIS), ("Oxblood", OXBLOOD), ("Turquoise", TURQ), ("Gold", GOLD))


# ------------------------------------------------------------------ the golden coffin


def pharaoh_coffin() -> Sculpt:
    """Tutancamembert's inner coffin, standing on its foot, 12.4 tall and 4.8 wide: solid gold (it
    says), a mouse's face under a striped headcloth, arms crossed over a crook and a cheese fork,
    feathered bands of lapis and oxblood down to the feet."""
    s = Sculpt()
    body = blend(
        [
            ellipsoid((0, 6.5, 0.1), (2.3, 1.7, 1.25)),
            ellipsoid((0, 4.2, 0.1), (1.85, 3.2, 1.12)),
            ellipsoid((0, 2.0, 0.05), (1.35, 1.8, 1.0)),
            ellipsoid((0, 1.0, -0.45), (1.22, 0.85, 1.15)),
        ],
        0.55,
    )
    body = intersect(body, half_space((0, 0.45, 0), (0, -1, 0)))
    # painted bands: a broad collar round the neck, feather bands from the hips down
    neck = vec(0, 8.4, -0.2)

    def ringed(p):
        d = np.linalg.norm((p - neck) * vec(0.92, 1.0, 1.0), axis=1)
        return d

    whole = mesh_piece(Piece(body, 0.08, 5000, 40.0, None, 0.016))

    def collar(p):  # inside the collar: under 2.55 from the neck, above the arms
        return np.maximum(ringed(p) - 2.6, 5.3 - p[:, 1])

    chest, rest = split_mesh(whole, collar)

    def height(p):
        return p[:, 1]

    gold, paint = [], {"Lapis": [], "Oxblood": []}
    # (each strip runs up to its edge: gold ground, a lapis band, gold, an oxblood line ...)
    for piece, coord, strips in (
        (chest, ringed, [(1.43, ""), (1.67, "Lapis"), (1.84, ""), (1.98, "Oxblood"), (2.15, ""), (2.39, "Lapis"), (2.47, ""), (9.0, "Oxblood")]),
        (rest, height, [(1.57, ""), (1.73, "Oxblood"), (1.82, ""), (2.08, "Lapis"), (2.7, ""), (2.86, "Oxblood"), (2.97, ""), (3.23, "Lapis"), (3.9, ""), (4.06, "Oxblood"), (4.17, ""), (4.43, "Lapis"), (99.0, "")]),
    ):
        for strip, (_, name) in zip(_slices(piece, coord, [e for e, _ in strips[:-1]]), strips):
            (paint[name] if name else gold).append(strip)
    s.mesh("Lapis", LAPIS, merge(paint["Lapis"]))
    s.mesh("Oxblood", OXBLOOD, merge(paint["Oxblood"]))
    s.mesh("GoldBody", GOLD, merge(gold), reflectance=SHINE)
    # a strip of writing down the front
    writing = on_surface(body, region(lambda p: np.maximum(np.abs(p[:, 0]) - 0.36, np.abs(p[:, 1] - 2.9) - 1.5), (-0.4, 1.3, -3), (0.4, 4.5, 0)), 0.035, 0.05)
    s.add("Turquoise", TURQ, writing, h=0.045, tol=0.01, tris=900)
    for k, kind in enumerate(("eye", "wedge", "mouse", "ankh")):
        y = 4.0 - 0.72 * k
        z = float(exit_point(body, (0, y, 0), (0, 0, -1), 3.0, 0.01)[2])
        s.mesh("GoldRelief", GOLD_DARK, merge(_glyph_meshes(kind, 0, y, 0.52, z - 0.075, z + 0.1)), reflectance=SHINE)

    # head and headcloth
    head = blend(
        [
            ellipsoid((0, 9.75, -0.25), (1.05, 1.12, 0.95)),
            ellipsoid((0, 9.25, -0.75), (0.8, 0.62, 0.7)),
            round_cone((0, 9.42, -1.1), (0, 9.3, -1.78), 0.46, 0.26),
        ],
        0.3,
    )
    s.add("Face", GOLD, head, h=0.045, tol=0.008, tris=2600, reflectance=SHINE)
    cloth = blend(
        [
            ellipsoid((0, 9.95, 0.1), (1.38, 1.3, 1.05)),
            ellipsoid((0, 9.0, 0.25), (1.95, 1.35, 0.85)),
            round_box((1.28, 7.75, -0.75), (0.42, 0.95, 0.24), 0.2, rot_y(-14)),
            round_box((-1.28, 7.75, -0.75), (0.42, 0.95, 0.24), 0.2, rot_y(14)),
            ellipsoid((1.42, 8.7, -0.35), (0.5, 0.75, 0.55)),
            ellipsoid((-1.42, 8.7, -0.35), (0.5, 0.75, 0.55)),
        ],
        0.22,
    )
    opening = blend([ellipsoid((0, 9.6, -1.3), (0.98, 0.94, 1.0)), ellipsoid((0, 8.5, -1.45), (0.86, 1.4, 0.9))], 0.2)
    cloth = cut(cloth, opening, 0.08)

    def drape(p):  # stripes fan from the brow and run level down the lappets
        a = np.degrees(np.arctan2(np.abs(p[:, 0]), p[:, 1] - 9.0))
        t = np.clip((9.0 - p[:, 1]) / 0.5, 0, 1)
        return (1 - t) * (a / 14.0) + t * (90 / 14.0 + (9.0 - p[:, 1]) / 0.3)

    piece = mesh_piece(Piece(cloth, 0.055, 6500, 40.0, None, 0.01))
    strips = _slices(piece, drape, np.arange(0.5, 15.5))
    stripes, plain = merge(strips[0::2]), merge(strips[1::2])
    s.mesh("GoldCloth", GOLD, stripes, reflectance=SHINE)
    s.mesh("Lapis", LAPIS, plain)
    brow = [(1.02 * math.cos(a), 10.28 + 0.3 * math.sin(a) ** 2, -0.35 - 0.98 * math.sin(a)) for a in np.linspace(0.05, math.pi - 0.05, 9)]
    s.mesh("GoldBright", (255, 214, 96), sweep_mesh(brow, 0.13, 8, 3), reflectance=0.22)
    # a wedge of cheese where the cobra would be
    s.mesh("Cheese", CHEESE, extrude_mesh([(-0.42, 0), (0.42, 0), (0.42, 0.62)], -0.16, 0.16, [_disc(0.2, 0.2, 0.1, 10)], R=rot_x(8), t=(0, 10.68, -1.32)))
    # round ears, in gold with lapis linings
    for sx in (-1, 1):
        R = rot_y(-sx * 14)
        s.add("Gold", GOLD, ellipsoid((sx * 1.62, 11.15, 0.0), (1.05, 1.08, 0.24), R), h=0.055, tol=0.012, tris=900)
        s.add("Oxblood", OXBLOOD, ellipsoid((sx * 1.66, 11.12, -0.15), (0.78, 0.8, 0.17), R), h=0.05, tol=0.012, tris=600)
        # painted eyes with a long line of kohl
        e = exit_point(head, (sx * 0.42, 9.82, -0.4), (sx * 0.28, 0.0, -1.0), 3.0, 0.005)
        s.add("White", (250, 248, 240), ellipsoid(e, (0.27, 0.17, 0.1), rot_y(-sx * 22)), h=0.022, tol=0.005, tris=260)
        s.mesh("Kohl", DARK, sphere_mesh(vec(*e) + vec(0, 0, -0.06), 0.115, tol=0.01))
        lid = [vec(*e) + vec(-sx * 0.3, -0.03, -0.03), vec(*e) + vec(0, 0.18, -0.08), vec(*e) + vec(sx * 0.3, 0.02, 0.08), vec(*e) + vec(sx * 0.62, 0.0, 0.36)]
        s.mesh("Kohl", DARK, sweep_mesh(lid, [0.035, 0.05, 0.05, 0.03], 6, 4))
        brow2 = [vec(*e) + vec(-sx * 0.28, 0.24, -0.02), vec(*e) + vec(sx * 0.05, 0.38, 0.0), vec(*e) + vec(sx * 0.5, 0.24, 0.24)]
        s.mesh("Lapis", LAPIS, sweep_mesh(brow2, 0.045, 6, 4))
        for f in (-1, 0, 1):
            s.mesh("Kohl", DARK, sweep_mesh([(sx * 0.22, 9.32 + 0.05 * f, -1.62), (sx * 0.8, 9.36 + 0.16 * f, -1.75), (sx * 1.25, 9.34 + 0.26 * f, -1.55)], 0.018, 5, 3))
    s.add("Kohl", DARK, ellipsoid((0, 9.38, -2.03), (0.15, 0.12, 0.11)), h=0.02, tris=220)
    # the plaited beard
    s.mesh("Lapis", LAPIS, sweep_mesh([(0, 8.92, -1.35), (0, 8.35, -1.52), (0, 7.75, -1.72), (0, 7.52, -1.95)], [0.16, 0.2, 0.24, 0.15], 10, 4))
    for y, z, r in ((8.62, -1.44, 0.2), (8.28, -1.54, 0.225), (7.94, -1.65, 0.245)):
        s.ring("GoldBright", (255, 214, 96), (0, y, z), r, 0.035, R=rot_x(-14), tol=0.02, reflectance=0.22)

    # crossed arms, a crook and a cheese fork
    arms = []
    for sx in (-1, 1):
        elbow, wrist = vec(sx * 1.72, 5.75, -0.85), vec(-sx * 0.42, 6.72, -1.5 - (0.12 if sx > 0 else 0))
        arms += [round_cone((sx * 2.0, 7.05, -0.2), elbow, 0.48, 0.42), round_cone(elbow, wrist, 0.42, 0.3)]
        s.add("Gold", GOLD, hand(wrist, (-sx * 0.86, 0.5, -0.1), (0, 0.1, -1.0), "L" if sx > 0 else "R", curl=62.0, thumb=35.0, chub=2.1), h=0.045, tol=0.01, tris=900)
        d = (wrist - elbow) / np.linalg.norm(wrist - elbow)
        c = wrist - d * 0.32
        s.mesh("Lapis", LAPIS, sweep_mesh([c - d * 0.1, c + d * 0.1], 0.36, 14, 1))
        s.mesh("GoldBright", (255, 214, 96), sweep_mesh([c - d * 0.22, c - d * 0.14], 0.38, 14, 1), reflectance=0.22)
    s.add("Gold", GOLD, blend(arms, 0.12), h=0.055, tol=0.012, tris=2200)
    crook = [(-0.95, 5.35, -1.5), (-0.55, 6.9, -1.9), (0.1, 8.6, -1.95), (0.35, 9.0, -1.95), (0.75, 9.05, -1.9)]
    crook = [(-0.35, 5.2, -1.42), (-0.8, 6.8, -1.92), (-1.25, 8.3, -1.6), (-1.52, 8.95, -1.45), (-1.95, 8.98, -1.3), (-2.05, 8.5, -1.25)]
    s.mesh("GoldBright", (255, 214, 96), sweep_mesh(crook, 0.12, 9, 5), reflectance=0.22)
    fork = vec(0.35, 5.2, -1.42), vec(0.82, 6.8, -1.98), vec(1.3, 8.35, -1.62)
    s.mesh("GoldBright", (255, 214, 96), sweep_mesh(fork, 0.12, 9, 5), reflectance=0.22)
    d = vec(0.3, 1.0, 0.18)
    d = d / np.linalg.norm(d)
    side = vec(1, -0.3, 0)
    side = side / np.linalg.norm(side)
    base = fork[2]
    s.mesh("GoldBright", (255, 214, 96), sweep_mesh([base - side * 0.32, base, base + side * 0.32], 0.1, 8, 2), reflectance=0.22)
    for f in (-0.32, 0.0, 0.32):
        s.mesh("GoldBright", (255, 214, 96), sweep_mesh([base + side * f, base + side * f + d * 0.4, base + side * f + d * 0.85], [0.09, 0.08, 0.03], 7, 2), reflectance=0.22)
    # the foot block
    s.box("GoldBright", (255, 214, 96), (0, 0.27, -0.25), (1.75, 0.27, 1.6), 0.1, reflectance=0.22)
    return s


# ------------------------------------------------------------------ the mummy


def mummy() -> Sculpt:
    """A painted wooden coffin box standing upright, its lid leaning beside it, and the mummy of a
    mouse inside, who has just been woken up. 9.5 tall, 8 wide with the lid."""
    s = Sculpt()

    def coffin_outline(k=1.0, dy=0.0):
        pts = [(-1.25, 0.0), (1.25, 0.0), (1.5, 1.2), (1.75, 3.6), (2.3, 6.0), (2.1, 6.9), (1.35, 7.4), (1.35, 8.4), (0.8, 9.2), (-0.8, 9.2), (-1.35, 8.4), (-1.35, 7.4), (-2.1, 6.9), (-2.3, 6.0), (-1.75, 3.6), (-1.5, 1.2)]
        return [(x * k, dy + 4.6 + (y - 4.6) * (1 - (1 - k) * 0.55)) for x, y in pts]

    s.mesh("Wood", (156, 104, 62), _flat(coffin_outline(), -0.9, 1.1, [coffin_outline(0.86)]))
    s.mesh("Wood", (156, 104, 62), _flat(coffin_outline(0.98), 0.9, 1.15))
    s.mesh("Inside", (92, 54, 40), _flat(coffin_outline(0.88), 0.8, 0.92))
    s.mesh("Lapis", LAPIS, _flat(coffin_outline(0.985), -0.98, -0.88, [coffin_outline(0.93)]))
    s.mesh("Gold", GOLD, _flat(coffin_outline(0.925), -1.0, -0.88, [coffin_outline(0.885)]), reflectance=SHINE)
    # the lid, leaning against the box
    R = rot_y(-28) @ rot_z(9)
    T = vec(3.7, 0.0, -0.9)

    def lid(m: Mesh) -> Mesh:
        return Mesh((m.verts @ R.T + T).astype(np.float32), m.faces, (m.normals @ R.T).astype(np.float32))

    s.mesh("Wood", (156, 104, 62), lid(_flat(coffin_outline(), 0.0, 0.35)))
    s.mesh("Oxblood", OXBLOOD, lid(_flat(coffin_outline(0.95), -0.05, 0.02)))
    s.mesh("Gold", GOLD, lid(_flat(coffin_outline(0.86), -0.1, 0.0, [coffin_outline(0.8)])), reflectance=SHINE)
    face = [_oval(0, 7.95, 0.72, 0.8), _disc(-0.85, 8.75, 0.42), _disc(0.85, 8.75, 0.42), _limb(0, 7.7, 0, 7.2, 0.3, 0.12)]
    s.mesh("Gold", GOLD, lid(_fuse(face, -0.16, 0.0)), reflectance=SHINE)
    for sx in (-1, 1):
        s.mesh("Kohl", DARK, lid(_flat(_oval(sx * 0.32, 8.12, 0.2, 0.09, 12), -0.2, -0.1)))
    for k, kind in enumerate(("sun", "bird", "wedge", "eye", "ankh", "mouse")):
        s.mesh("Gold", GOLD, lid(merge(_glyph_meshes(kind, 0, 6.2 - 0.95 * k, 0.78, -0.12, 0.0))), reflectance=SHINE)
    # the mummy itself
    core = blend(
        [
            ellipsoid((0, 7.0, 0.0), (0.98, 0.95, 0.85)),
            round_cone((0, 6.75, -0.6), (0, 6.6, -1.35), 0.48, 0.26),
            ellipsoid((0, 4.7, 0.05), (1.2, 1.5, 0.72)),
            round_cone((-0.5, 3.6, 0.05), (-0.48, 0.65, 0.0), 0.56, 0.4),
            round_cone((0.5, 3.6, 0.05), (0.48, 0.65, 0.0), 0.56, 0.4),
            ellipsoid((-0.48, 0.55, -0.3), (0.42, 0.34, 0.68)),
            ellipsoid((0.48, 0.55, -0.3), (0.42, 0.34, 0.68)),
        ],
        0.22,
    )
    slope = bumps(0.7, 9)

    def wrap(p):
        """Bandage turns: ridges round the body, tilted this way and that."""
        t = p[:, 1] * 2.6 + 0.55 * p[:, 0] + 0.5 * slope(p) + 0.6 * np.sin(p[:, 1] * 0.9)
        return np.abs(np.mod(t, 1.0) - 0.5) * 2

    from sdf import Shape

    wound = Shape(lambda p: core.f(p) - 0.07 * np.clip(wrap(p) * 2.4, 0, 1), core.lo - 0.1, core.hi + 0.1)
    slit = ellipsoid((0, 7.18, -0.85), (0.78, 0.24, 0.55))
    wound = cut(wound, slit, 0.05)
    s.add("Linen", LINEN, wound, h=0.045, tol=0.009, tris=9500)
    s.add("Shadow", DARK, ellipsoid((0, 7.1, -0.05), (0.84, 0.6, 0.72)), h=0.06, tris=300)
    for sx in (-1, 1):
        s.add("Linen", LINEN, displace(ellipsoid((sx * 0.64, 7.98, 0.05), (0.48, 0.56, 0.18), rot_z(sx * 16)), bumps(3.0, 3), 0.05), h=0.05, tol=0.01, tris=700)
        s.mesh("White", (252, 252, 248), sphere_mesh((sx * 0.33, 7.18, -0.72), 0.23, tol=0.008))
        s.mesh("Kohl", DARK, sphere_mesh((sx * 0.31, 7.16, -0.9), 0.09, tol=0.01))
    # one arm waving, one holding a wedge
    arm = [round_cone((-1.0, 5.6, -0.1), (-1.72, 5.0, -0.95), 0.36, 0.3), round_cone((-1.72, 5.0, -0.95), (-1.95, 6.35, -1.45), 0.3, 0.24)]
    arm2 = [round_cone((1.0, 5.6, -0.1), (1.35, 4.5, -0.75), 0.36, 0.3), round_cone((1.35, 4.5, -0.75), (0.55, 4.5, -1.5), 0.3, 0.24)]
    both = blend([*arm], 0.08), blend([*arm2], 0.08)
    for a in both:
        s.add("Linen", LINEN, Shape(lambda p, a=a: a.f(p) - 0.055 * np.clip(wrap(p) * 2.4, 0, 1), a.lo - 0.1, a.hi + 0.1), h=0.04, tol=0.009, tris=1100)
    s.add("Linen", LINEN, hand((-1.95, 6.4, -1.45), (-0.15, 1, -0.1), (0, 0.1, 1), "R", curl=8.0, thumb=30.0, spread=12.0, chub=1.7), h=0.035, tol=0.008, tris=900)
    s.add("Linen", LINEN, hand((0.55, 4.5, -1.52), (-0.9, 0.05, -0.4), (0, 1, 0), "L", curl=45.0, thumb=30.0, chub=1.7), h=0.035, tol=0.008, tris=900)
    s.mesh("Cheese", CHEESE, extrude_mesh([(-0.75, 0), (0.45, 0), (0.45, 0.6)], -0.3, 0.3, R=rot_y(20), t=(0.0, 4.35, -1.85)))
    # loose ends
    for pts in ([(-1.9, 5.2, -1.0), (-2.2, 4.4, -1.2), (-2.05, 3.5, -1.35), (-2.35, 2.8, -1.2)], [(0.5, 0.9, -0.6), (1.0, 0.35, -1.3), (1.7, 0.1, -1.9), (2.4, 0.08, -1.7)], [(0.7, 7.9, -0.4), (1.3, 7.3, -1.0), (1.45, 6.5, -1.1)]):
        s.mesh("Linen", LINEN, band_mesh([vec(p) for p in pts], 0.3, 0.045, (0, 1, 0.2) if pts[1][1] < 1 else (0, 0, -1), samples=5))
    return s


# ------------------------------------------------------------------ sphinx, obelisk, pyramid


def sphinx() -> Sculpt:
    """A mouse-headed sphinx lying on a plinth, 12 long, 5 wide and 7.4 tall, its paws and face
    toward -Z. Its nose is, of course, missing."""
    s = Sculpt()
    s.box("StoneDark", SANDSTONE_DARK, (0, 0.55, 0), (2.5, 0.55, 6.0), 0.08)
    s.box("StoneDark", SANDSTONE_DARK, (0, 1.2, 0), (2.25, 0.12, 5.75), 0.05)
    for k in range(9):
        z = -4.8 + 1.2 * k
        for sx in (-1, 1):
            kind = GLYPHS[(k * 3 + (sx > 0)) % 8]
            name, colour = PAINTS[(k + (sx > 0)) % 4]
            s.mesh(name, colour, merge(_glyph_meshes(kind, 0, 0, 0.72, -0.06, 0.06, R=rot_y(-sx * 90), t=(sx * 2.5, 0.55, z))))
    y0 = 1.3
    body = blend(
        [
            ellipsoid((0, y0 + 1.35, 1.8), (1.6, 1.45, 3.4)),
            ellipsoid((0, y0 + 1.7, -1.4), (1.45, 1.75, 1.5)),
            ellipsoid((-1.35, y0 + 0.95, 3.6), (0.85, 1.05, 1.5)),
            ellipsoid((1.35, y0 + 0.95, 3.6), (0.85, 1.05, 1.5)),
        ],
        0.5,
    )
    for sx in (-1, 1):
        body = blend([body, round_cone((sx * 1.2, y0 + 0.5, -1.0), (sx * 1.2, y0 + 0.42, -4.6), 0.55, 0.48), ellipsoid((sx * 1.2, y0 + 0.42, -4.75), (0.6, 0.45, 0.75)), round_cone((sx * 1.75, y0 + 0.35, 3.2), (sx * 1.8, y0 + 0.35, 1.8), 0.42, 0.4)], 0.25)
    toes = [ellipsoid((sx * 1.2 + f, y0 + 0.36, -5.35), (0.17, 0.3, 0.28)) for sx in (-1, 1) for f in (-0.36, 0.0, 0.36)]
    body = blend([body, *toes], 0.08)
    body = intersect(body, half_space((0, y0, 0), (0, -1, 0)))
    grain = bumps(0.9, 5)
    from sdf import Shape

    weathered = Shape(lambda p: body.f(p) + 0.03 * np.abs(np.sin(p[:, 1] * 5.2 + grain(p) * 1.5)), body.lo, body.hi)
    s.add("Stone", SANDSTONE, weathered, h=0.1, tol=0.02, tris=7000)
    s.mesh("Stone", SANDSTONE, sweep_mesh([(0, y0 + 1.6, 5.1), (0.9, y0 + 0.9, 5.7), (2.0, y0 + 0.35, 5.2), (2.25, y0 + 0.28, 3.9), (1.9, y0 + 0.3, 2.9)], [0.24, 0.22, 0.19, 0.16, 0.12], 9, 5))
    # head in its cloth
    hy = y0 + 4.0
    head = blend([ellipsoid((0, hy, -2.2), (1.05, 1.08, 0.98)), ellipsoid((0, hy - 0.45, -2.75), (0.78, 0.6, 0.66)), round_cone((0, hy - 0.35, -3.0), (0, hy - 0.45, -3.55), 0.46, 0.34)], 0.3)
    head = cut(head, sphere((0.12, hy - 0.3, -3.95), 0.3), 0.04)
    head = cut(head, displace(sphere((0.1, hy - 0.38, -3.86), 0.22), bumps(5, 1), 0.08), 0.02)
    s.add("Stone", SANDSTONE, head, h=0.05, tol=0.01, tris=2200)
    cloth = blend(
        [ellipsoid((0, hy + 0.15, -1.85), (1.36, 1.25, 1.05)), ellipsoid((0, hy - 0.9, -1.55), (1.85, 1.35, 0.82))]
        + [round_box((sx * 1.2, hy - 1.95, -2.35), (0.42, 0.85, 0.26), 0.2) for sx in (-1, 1)]
        + [ellipsoid((sx * 1.35, hy - 1.0, -2.0), (0.5, 0.75, 0.55)) for sx in (-1, 1)],
        0.22,
    )
    cloth = cut(cloth, blend([ellipsoid((0, hy, -3.2), (0.97, 0.94, 1.05)), ellipsoid((0, hy - 1.2, -3.2), (0.84, 1.3, 0.95))], 0.2), 0.08)

    def drape(p):
        a = np.degrees(np.arctan2(np.abs(p[:, 0]), p[:, 1] - (hy - 0.7)))
        t = np.clip((hy - 0.7 - p[:, 1]) / 0.5, 0, 1)
        return (1 - t) * (a / 15.0) + t * (6.0 + (hy - 0.7 - p[:, 1]) / 0.27)

    strips = _slices(mesh_piece(Piece(cloth, 0.065, 3600, 40.0, None, 0.014)), drape, np.arange(0.5, 15.5))
    s.mesh("Stone", SANDSTONE, merge(strips[0::2]))
    s.mesh("Turquoise", TURQ, merge(strips[1::2]))
    for sx in (-1, 1):
        s.add("Stone", SANDSTONE, ellipsoid((sx * 1.5, hy + 1.35, -1.75), (0.95, 0.98, 0.26), rot_y(-sx * 12)), h=0.07, tol=0.016, tris=700)
        s.add("StoneDark", SANDSTONE_DARK, ellipsoid((sx * 1.53, hy + 1.33, -1.93), (0.7, 0.72, 0.18), rot_y(-sx * 12)), h=0.07, tol=0.016, tris=420)
        e = exit_point(head, (sx * 0.4, hy + 0.12, -2.4), (sx * 0.28, 0, -1), 3.0, 0.005)
        s.add("StoneDark", SANDSTONE_DARK, ellipsoid(e, (0.27, 0.17, 0.08), rot_y(-sx * 20)), h=0.03, tris=200)
        s.mesh("Lapis", LAPIS, sweep_mesh([vec(*e) + vec(-sx * 0.3, 0.02, -0.02), vec(*e) + vec(0, 0.2, -0.06), vec(*e) + vec(sx * 0.32, 0.04, 0.1), vec(*e) + vec(sx * 0.6, 0.02, 0.32)], 0.045, 6, 4))
    s.mesh("Gold", GOLD, sweep_mesh([(1.0 * math.cos(q), hy + 0.55 + 0.25 * math.sin(q) ** 2, -2.3 - 0.98 * math.sin(q)) for q in np.linspace(0.1, math.pi - 0.1, 9)], 0.11, 8, 3), reflectance=SHINE)
    # sand drifted against the plinth
    drift = union(ellipsoid((-2.6, 0, 3.4), (1.3, 0.75, 2.6)), ellipsoid((2.4, 0, -4.6), (1.5, 0.6, 1.9)))
    s.add("Sand", (232, 202, 148), intersect(displace(drift, bumps(0.8, 3), 0.1), half_space((0, 0, 0), (0, -1, 0))), h=0.13, tol=0.03, tris=700)
    return s


def obelisk() -> Sculpt:
    """A painted obelisk 13.4 tall with a gilded tip, glyphs down all four sides."""
    s = Sculpt()
    s.box("StoneDark", SANDSTONE_DARK, (0, 0.4, 0), (1.55, 0.4, 1.55), 0.06)
    s.box("StoneDark", SANDSTONE_DARK, (0, 1.05, 0), (1.25, 0.28, 1.25), 0.05)

    def square(h):
        return [(-h, -h), (h, -h), (h, h), (-h, h)]

    def frustum(h0, y0, h1, y1):
        v = [(x, y0, z) for x, z in square(h0)] + [(x, y1, z) for x, z in square(h1)]
        return _hull(v)

    s.mesh("Stone", SANDSTONE, frustum(1.0, 1.3, 0.72, 11.6))
    s.mesh("Gold", GOLD, _hull([(x, 11.6, z) for x, z in square(0.78)] + [(0, 13.4, 0)]), reflectance=SHINE)
    s.box("Lapis", LAPIS, (0, 11.55, 0), (0.8, 0.1, 0.8), 0.02)
    s.box("Oxblood", OXBLOOD, (0, 1.5, 0), (1.02, 0.12, 1.02), 0.02)
    lean = math.degrees(math.atan2(0.28, 10.3))
    for side in range(4):
        for k in range(8):
            y = 10.7 - 1.15 * k
            half = 1.0 + (0.72 - 1.0) * (y - 1.3) / 10.3
            R = rot_y(90 * side) @ rot_x(-lean)
            c = rot_y(90 * side) @ vec(0, y, -half)
            name, colour = PAINTS[(k + side) % 3]
            s.mesh(name, colour, merge(_glyph_meshes(GLYPHS[(k * 3 + side * 2) % 8], 0, 0, 0.92, -0.05, 0.05, R=R, t=c)))
    return s


def _hull(points) -> Mesh:
    """The flat-shaded convex hull of a few points."""
    from scipy.spatial import ConvexHull

    P = np.asarray(points, dtype=np.float64)
    hull = ConvexHull(P)
    verts, norms, faces = [], [], []
    for tri, eq in zip(hull.simplices, hull.equations):
        n = eq[:3]
        a, b, d = P[tri]
        if np.dot(np.cross(b - a, d - a), n) < 0:
            b, d = d, b
        i = len(verts)
        verts += [a, b, d]
        norms += [n] * 3
        faces.append((i, i + 1, i + 2))
    return Mesh(np.asarray(verts, dtype=np.float32), np.asarray(faces, dtype=np.int64), np.asarray(norms, dtype=np.float32))


def cheese_pyramid() -> Sculpt:
    """The Great Pyramid of Cheeza: seven courses of cheese blocks, 10 across and 7.6 tall, a gold
    capstone, a doorway with a ramp (front), and a corner where somebody has had a nibble."""
    s = Sculpt()
    s.box("StoneDark", SANDSTONE_DARK, (0, 0.2, 0), (5.6, 0.2, 5.6), 0.06)
    rng = np.random.default_rng(2560)
    tones = (("CheeseA", (255, 206, 84)), ("CheeseB", (244, 186, 64)), ("CheeseC", (255, 220, 122)))
    out = {n: [] for n, _ in tones}
    rows, h = 7, 0.92
    for r in range(rows):
        half = 5.0 - r * 0.68
        n = max(2, int(round(half * 2 / 1.7)))
        w = 2 * half / n
        y = 0.4 + r * h
        for side in range(4):
            R = rot_y(90 * side)
            for k in range(n):
                x = -half + (k + (0.0 if r % 2 else 0.5)) * w
                if r % 2 and k == 0:
                    x += 0.0
                x0, x1 = max(-half, x - w / 2), min(half, x + w / 2)
                if x1 - x0 < 0.25:
                    continue
                if side == 0 and r < 2 and abs((x0 + x1) / 2) < 1.0:
                    continue  # the doorway
                if side == 1 and k >= n - 1 and 1 <= r <= 3:
                    continue  # the nibbled corner
                if side == 2 and k == 0 and 1 <= r <= 3:
                    continue
                c = R @ vec((x0 + x1) / 2, y + h / 2, -half + 0.5 + rng.uniform(-0.04, 0.04))
                name = tones[int(rng.integers(3))][0]
                block = extrude_mesh(_rect(-(x1 - x0) / 2 + 0.03, -h / 2 + 0.02, (x1 - x0) / 2 - 0.03, h / 2 - 0.02), -0.5, 0.5, R=R, t=c)
                if rng.random() < 0.4:
                    solid = Solid.of(block)
                    for _ in range(int(rng.integers(1, 3))):
                        q = R @ vec(rng.uniform(x0 + 0.3, x1 - 0.3), y + rng.uniform(0.25, h - 0.25), -half - 0.02)
                        solid = solid - Solid.of(sphere_mesh(q, float(rng.uniform(0.13, 0.24)), tol=0.05))
                    block = solid.mesh()
                out[name].append(block)
        s.box("Core", (222, 160, 48), (0, y + h / 2 - 0.02, 0), (half - 0.62, h / 2 + 0.02, half - 0.62), 0.0)
    for name, colour in tones:
        s.mesh(name, colour, merge(out[name]))
    top = 0.4 + rows * h
    b = 0.62
    s.mesh("Gold", GOLD, _hull([(x, top, z) for x, z in ((-b, -b), (b, -b), (b, b), (-b, b))] + [(0, top + 0.95, 0)]), reflectance=SHINE)
    # the doorway, dark inside, with a stone frame and a ramp
    s.box("Shadow", DARK, (0, 1.25, -4.15), (0.85, 0.9, 0.3), 0.0)
    for sx in (-1, 1):
        s.box("StoneDark", SANDSTONE_DARK, (sx * 1.0, 1.35, -4.75), (0.22, 0.95, 0.5), 0.05)
    s.box("StoneDark", SANDSTONE_DARK, (0, 2.45, -4.75), (1.45, 0.22, 0.55), 0.05)
    s.mesh("Gold", GOLD, merge(_glyph_meshes("eye", 0, 2.45, 0.5, -5.36, -5.28)), reflectance=SHINE)
    # crumbs from the nibble, and the culprit's tooth marks
    for _ in range(9):
        q = vec(rng.uniform(4.2, 5.4), 0.45, rng.uniform(3.6, 5.4)) if rng.random() < 0.5 else vec(rng.uniform(3.4, 5.4), 0.45, rng.uniform(4.2, 5.4))
        s.box("CheeseA", tones[0][1], q, (rng.uniform(0.08, 0.2),) * 3, 0.03, rot_y(rng.uniform(0, 90)) @ rot_x(rng.uniform(0, 60)), tol=0.05)
    return s


# ------------------------------------------------------------------ columns, portal, reliefs, sky


def lotus_column() -> Sculpt:
    """A painted column 16 tall with a closed-lotus capital, bands of colour and rings of glyphs."""
    s = Sculpt()
    s.lathe("StoneDark", SANDSTONE_DARK, fillet([(0, 0), (1.85, 0), (1.85, 0.45), (1.7, 0.6), (0, 0.6)], [0, 0.08, 0.1, 0.08, 0], 3), segments=32)
    s.lathe("Stone", SANDSTONE, [(1.05, 0.6), (1.32, 1.2), (1.4, 2.2), (1.36, 6.0), (1.22, 11.4)], segments=32, tol=0.01)
    # leaves painted round the foot
    n = 12
    for k in range(n):
        a = 360 / n * k
        for (w, h, name, colour, off) in ((0.33, 1.5, "Lapis", LAPIS, 0.03), (0.2, 1.05, "Turquoise", TURQ, 0.07)):
            P = []
            for v in np.linspace(0, 1, 7):
                y = 0.62 + h * v
                half = w * math.sqrt(max(0.0, 1 - v**2.2)) + 0.002
                r = float(np.interp(y, [0.6, 1.2, 2.2, 6], [1.05, 1.32, 1.4, 1.36])) + off
                P.append([rot_y(a) @ vec(u * half, y, -math.sqrt(max(r * r - (u * half) ** 2, 0.01))) for u in (-1, 0, 1)])
            s.mesh(name, colour, sheet_mesh(np.array(P), 0.0, closed_u=False, flip=True))

    def band(y, h, name, colour, bulge=0.05):
        r = float(np.interp(y, [2.2, 6.0, 11.4], [1.4, 1.36, 1.22])) + bulge
        s.lathe(name, colour, [(r - 0.12, y - h), (r, y - h + 0.03), (r, y + h - 0.03), (r - 0.12, y + h)], segments=32, reflectance=SHINE if name == "Gold" else 0.0)

    for y, h, name, colour in ((3.0, 0.1, "Gold", GOLD), (3.3, 0.16, "Oxblood", OXBLOOD), (3.6, 0.1, "Gold", GOLD), (6.3, 0.1, "Gold", GOLD), (6.6, 0.16, "Lapis", LAPIS), (6.9, 0.1, "Gold", GOLD), (9.6, 0.1, "Gold", GOLD), (9.9, 0.16, "Oxblood", OXBLOOD), (10.2, 0.1, "Gold", GOLD)):
        band(y, h, name, colour)
    for ring, y in enumerate((4.95, 8.25)):
        for k in range(8):
            a = 45 * k + 22.5 * ring
            r = float(np.interp(y, [2.2, 6.0, 11.4], [1.4, 1.36, 1.22]))
            name, colour = PAINTS[(k + ring) % 3]
            s.mesh(name, colour, merge(_glyph_meshes(GLYPHS[(k * 3 + ring * 2) % 8], 0, 0, 0.86, -0.1, 0.12, R=rot_y(a), t=rot_y(a) @ vec(0, y, -r + 0.04))))
    # binding, bud and block
    for k in range(5):
        name, colour = (("Gold", GOLD), ("Turquoise", TURQ))[k % 2]
        s.lathe(name, colour, [(1.14, 11.35 + 0.17 * k), (1.32, 11.37 + 0.17 * k), (1.32, 11.5 + 0.17 * k), (1.14, 11.52 + 0.17 * k)], segments=32)
    s.lathe("Stone", SANDSTONE, [(1.18, 12.2), (1.75, 12.7), (1.95, 13.3), (1.8, 14.2), (1.5, 14.95), (1.45, 15.1)], segments=32, tol=0.01)
    for k in range(8):
        a = 45 * k
        for (w, y0, y1, name, colour, off, turn) in ((0.62, 12.25, 15.0, "Turquoise", TURQ, 0.05, 0), (0.34, 12.25, 14.3, "Gold", GOLD, 0.09, 0), (0.24, 12.25, 14.2, "Oxblood", OXBLOOD, 0.05, 22.5)):
            P = []
            for v in np.linspace(0, 1, 9):
                y = y0 + (y1 - y0) * v
                r = float(np.interp(y, [12.2, 12.7, 13.3, 14.2, 14.95], [1.18, 1.75, 1.95, 1.8, 1.5])) + off
                half = w * math.sin(math.pi * min(1.0, 0.16 + 0.84 * v)) ** 0.8 + 0.002
                P.append([rot_y(a + turn) @ vec(u * half, y, -math.sqrt(max(r * r - (u * half) ** 2, 0.01))) for u in (-1, -0.5, 0, 0.5, 1)])
            s.mesh(name, colour, sheet_mesh(np.array(P), 0.0, closed_u=False, flip=True))
    s.box("Stone", SANDSTONE, (0, 15.5, 0), (1.45, 0.45, 1.45), 0.04)
    for side in range(4):
        s.mesh("Lapis", LAPIS, merge(_glyph_meshes(("mouse", "eye")[side % 2], 0, 15.5, 0.72, -1.5, -1.4, R=rot_y(90 * side))))
    return s


def tomb_portal() -> Sculpt:
    """A temple gateway round a doorway 10 wide and 12 tall: sloping jambs written over with
    glyphs, a flaring cornice, and a winged cheese for a sun. Back at z = 0, facing -Z."""
    s = Sculpt()
    for sx in (-1, 1):
        jamb = [(sx * 5.0, 0), (sx * 7.3, 0), (sx * 6.75, 12.6), (sx * 5.0, 12.6)]
        s.mesh("Stone", SANDSTONE, _flat(jamb if sx > 0 else jamb[::-1], -0.7, 0))
        s.box("StoneDark", SANDSTONE_DARK, (sx * 6.15, 0.45, -0.42), (1.22, 0.45, 0.45), 0.04)
        for col, x in enumerate((5.55, 6.3)):
            _glyph_column(s, sx * x, 1.1, 12.2, 0.72, -0.77, -0.68, None, PAINTS, bias=col * 3 + (sx > 0) * 2)
        s.mesh("Lapis", LAPIS, _flat(_rect(sx * 5.92 - 0.04, 1.0, sx * 5.92 + 0.04, 12.4), -0.74, -0.68))
    # lintel with the winged cheese
    s.mesh("Stone", SANDSTONE, _flat([(-6.75, 12.0), (6.75, 12.0), (6.68, 13.9), (-6.68, 13.9)], -0.72, 0))
    s.lathe("Cheese", CHEESE, [(0, -0.2), (0.72, -0.2), (0.82, -0.1), (0.82, 0.12), (0, 0.12)], at=(0, 13.0, -0.76), R=rot_x(90), segments=26)
    for x, y, r in ((-0.25, 13.2, 0.16), (0.3, 12.85, 0.2), (0.15, 13.4, 0.1)):
        s.mesh("Rind", RIND, _flat(_disc(x, y, r, 14), -0.985, -0.9))
    for sx in (-1, 1):
        for row, (name, colour, y, h, reach) in enumerate((("Lapis", LAPIS, 13.35, 0.24, 5.6), ("Gold", GOLD, 13.02, 0.2, 5.0), ("Oxblood", OXBLOOD, 12.72, 0.18, 4.2))):
            n = 9 - row
            for k in range(n):
                x0 = 0.95 + (reach - 0.95) * k / n
                x1 = 0.95 + (reach - 0.95) * (k + 1) / n - 0.06
                droop = 0.05 * k
                o = [(sx * x0, y - h - droop), (sx * x1, y - h * 0.4 - droop * 1.1), (sx * x1, y + h - droop * 0.6), (sx * x0, y + h - droop * 0.5)]
                s.mesh(name, colour, _flat(o if sx > 0 else o[::-1], -0.8 - 0.02 * row, -0.7), reflectance=SHINE if name == "Gold" else 0.0)
    # a round moulding, then the flaring cornice with painted leaves
    s.cyl("Gold", GOLD, (-6.95, 14.05, -0.5), (6.95, 14.05, -0.5), 0.24, 0.05, tol=0.02, reflectance=SHINE)
    P = []
    for v in np.linspace(0, 1, 8):
        a = v * math.pi / 2
        y, z, x = 14.2 + 1.35 * math.sin(a), -0.5 - 0.85 * (1 - math.cos(a)), 6.8 + 0.7 * (1 - math.cos(a))
        P.append([vec(-x, y, 0), vec(-x, y, z), vec(x, y, z), vec(x, y, 0)])
    faces = []
    for col in range(3):
        strip = np.array([[row[col], row[col + 1]] for row in P])
        faces.append(sheet_mesh(strip, 0.0, closed_u=False, flip=True))
    s.mesh("Stone", SANDSTONE, merge(faces))
    s.box("Stone", SANDSTONE, (0, 15.68, -0.68), (7.5, 0.14, 0.68), 0.03)
    n = 26
    for k in range(n):
        x = -6.5 + 13.0 * k / (n - 1)
        name, colour = (("Lapis", LAPIS), ("Turquoise", TURQ), ("Oxblood", OXBLOOD))[k % 3]
        rows = []
        for v in np.linspace(0.02, 0.96, 6):
            a = v * math.pi / 2
            w = 0.19 * (0.75 + 0.35 * v) * (1.0 if v < 0.9 else 0.45)
            y, z = 14.2 + 1.35 * math.sin(a), -0.53 - 0.85 * (1 - math.cos(a))
            rows.append([vec(x * (1 + 0.1 * v) - w, y, z), vec(x * (1 + 0.1 * v) + w, y, z)])
        s.mesh(name, colour, sheet_mesh(np.array(rows), 0.0, closed_u=False, flip=True))
    return s


def _egyptian_mouse(s: Sculpt, x: float, y: float, h: float, way: int, item: str, kilt=LINEN, z=-0.3):
    """A mouse in the old style, head in profile, shoulders square on, walking toward `way`
    (+1: toward +X), h tall, its feet at (x, y)."""
    k = h / 5.0

    def p(px, py):
        return (x + way * px * k, y + py * k)

    def limb(ax, ay, bx, by, r0, r1=None):
        a, b = p(ax, ay), p(bx, by)
        return _limb(a[0], a[1], b[0], b[1], r0 * k, None if r1 is None else r1 * k)

    def disc(px, py, r, n=16):
        c = p(px, py)
        return _disc(c[0], c[1], r * k, n)

    skin = [
        limb(-0.35, 1.7, -0.7, 0.15, 0.2, 0.14), limb(-0.72, 0.1, -0.2, 0.1, 0.1),  # back leg
        limb(0.3, 1.7, 0.62, 0.15, 0.2, 0.14), limb(0.6, 0.1, 1.15, 0.1, 0.1),  # front leg
        [p(-0.62, 3.35), p(0.62, 3.35), p(0.36, 2.2), p(-0.36, 2.2)] if way > 0 else [p(0.62, 3.35), p(-0.62, 3.35), p(-0.36, 2.2), p(0.36, 2.2)],
        limb(0, 3.2, 0.02, 3.7, 0.18), disc(0.06, 4.05, 0.46), limb(0.2, 3.98, 0.95, 3.82, 0.32, 0.09), disc(-0.2, 4.62, 0.36),
    ]
    fore = {"offer": [limb(0.55, 3.2, 0.95, 2.6, 0.13), limb(0.95, 2.6, 1.55, 3.0, 0.13, 0.1), limb(-0.55, 3.2, -0.2, 2.65, 0.13), limb(-0.2, 2.65, 1.45, 2.85, 0.12, 0.1)],
            "staff": [limb(0.55, 3.2, 0.95, 2.6, 0.13), limb(0.95, 2.6, 1.4, 3.1, 0.13, 0.1), limb(-0.55, 3.2, -0.85, 2.5, 0.13), limb(-0.85, 2.5, -0.75, 1.75, 0.12, 0.1)],
            "carry": [limb(0.55, 3.2, 0.9, 3.9, 0.13), limb(0.9, 3.9, 0.55, 5.0, 0.12, 0.1), limb(-0.55, 3.2, -0.95, 3.9, 0.13), limb(-0.95, 3.9, -0.55, 5.0, 0.12, 0.1)]}[item]
    s.mesh("Skin", SKIN, _fuse([o if way > 0 else o[::-1] for o in skin + fore], z, z + 0.16))
    tail = [vec(*p(-0.4, 1.95), z + 0.08), vec(*p(-1.0, 1.5), z + 0.08), vec(*p(-1.15, 0.9), z + 0.08), vec(*p(-1.5, 0.75), z + 0.08)]
    s.mesh("Skin", SKIN, sweep_mesh(tail, 0.05 * k + 0.02, 5, 4))
    skirt = [p(-0.42, 2.3), p(-0.62, 1.3), p(0.75, 1.15), p(0.42, 2.3)]
    s.mesh("Linen" if kilt == LINEN else "Turquoise", kilt, _flat(skirt if way > 0 else skirt[::-1], z - 0.05, z + 0.12))
    collar = [p(-0.6, 3.36), p(-0.4, 3.0), p(0.4, 3.0), p(0.6, 3.36)]
    s.mesh("Gold", GOLD, _flat(collar if way > 0 else collar[::-1], z - 0.05, z + 0.12), reflectance=SHINE)
    s.mesh("Gold", GOLD, _flat([q for q in (limb(-0.45, 2.3, 0.45, 2.3, 0.09) if way > 0 else limb(-0.45, 2.3, 0.45, 2.3, 0.09)[::-1])], z - 0.07, z + 0.1), reflectance=SHINE)
    s.mesh("Kohl", DARK, _flat(_disc(*p(0.3, 4.14), 0.08 * k, 10), z - 0.04, z + 0.1))
    s.mesh("Kohl", DARK, _flat(_disc(*p(0.98, 3.82), 0.08 * k, 10), z - 0.04, z + 0.1))
    s.mesh("Oxblood", OXBLOOD, _flat(_disc(*p(-0.2, 4.62), 0.2 * k, 14), z - 0.04, z + 0.1))
    if item == "offer":
        c = p(1.75, 3.05)
        o = [(c[0] - 0.6 * k, c[1]), (c[0] + 0.6 * k, c[1]), (c[0] + 0.6 * k * way, c[1] + 0.8 * k)]
        s.mesh("Cheese", CHEESE, _flat(o, z - 0.08, z + 0.12))
        s.mesh("Rind", RIND, _flat(_disc(c[0] + 0.3 * k * way, c[1] + 0.24 * k, 0.12 * k, 10), z - 0.1, z))
    elif item == "staff":
        a, b = p(1.4, 0.1), p(1.4, 4.6)
        s.mesh("Gold", GOLD, _flat(_rect(min(a[0], b[0]) - 0.07 * k, a[1], max(a[0], b[0]) + 0.07 * k, b[1]), z - 0.06, z + 0.06), reflectance=SHINE)
        s.mesh("Gold", GOLD, merge([extrude_mesh([(b[0] + 0.55 * k * u, b[1] + 0.35 * k + 0.55 * k * v) for u, v in o], z - 0.06, z + 0.06) for o, _ in glyph("mouse")]), reflectance=SHINE)
    else:
        c = p(0.0, 5.35)
        s.mesh("Cheese", CHEESE, _flat(_oval(c[0], c[1], 1.0 * k, 0.4 * k), z - 0.08, z + 0.12))
        for dx, dy in ((-0.4, 0.05), (0.25, -0.1), (0.55, 0.1)):
            s.mesh("Rind", RIND, _flat(_disc(c[0] + dx * k, c[1] + dy * k, 0.11 * k, 10), z - 0.1, z))


def _panel_frame(s: Sculpt, W: float, H: float):
    s.box("Stone", SANDSTONE, (0, H / 2, -0.12), (W / 2, H / 2, 0.12), 0.0)
    for i, (name, colour) in enumerate((("Lapis", LAPIS), ("Gold", GOLD), ("Oxblood", OXBLOOD))):
        a, b = 0.12 + 0.2 * i, 0.12 + 0.2 * (i + 1)
        outer = _rect(-W / 2 + a, a, W / 2 - a, H - a)
        inner = _rect(-W / 2 + b, b, W / 2 - b, H - b)
        s.mesh(name, colour, _flat(outer, -0.3, -0.2, [inner]), reflectance=SHINE if name == "Gold" else 0.0)


def relief_procession() -> Sculpt:
    """A painted wall relief 14 by 10: servants file past with cheeses for the pharaoh, under a
    line of writing. Bottom at y = 0, back at z = 0."""
    s = Sculpt()
    W, H = 14.0, 10.0
    _panel_frame(s, W, H)
    for k in range(13):
        name, colour = PAINTS[k % 3]
        s.mesh(name, colour, merge(_glyph_meshes(GLYPHS[(k * 3) % 8], -5.7 + 0.95 * k, 8.55, 0.72, -0.3, -0.2)))
    s.mesh("Lapis", LAPIS, _flat(_rect(-W / 2 + 0.75, 7.85, W / 2 - 0.75, 7.98), -0.3, -0.2))
    s.mesh("Oxblood", OXBLOOD, _flat(_rect(-W / 2 + 0.75, 0.95, W / 2 - 0.75, 1.2), -0.32, -0.2))
    for x, item, kilt in ((4.6, "staff", TURQ), (1.7, "carry", LINEN), (-1.4, "offer", LINEN), (-4.7, "carry", LINEN)):
        _egyptian_mouse(s, x, 1.2, 5.6 if item != "carry" else 5.1, -1, item, kilt)
    return s


def relief_weighing() -> Sculpt:
    """A painted wall relief 14 by 10: the heart of the departed is weighed against a cheese (the
    cheese wins) while the judge looks on. Bottom at y = 0, back at z = 0."""
    s = Sculpt()
    W, H = 14.0, 10.0
    _panel_frame(s, W, H)
    for k in range(13):
        name, colour = PAINTS[(k + 1) % 3]
        s.mesh(name, colour, merge(_glyph_meshes(GLYPHS[(k * 5 + 2) % 8], -5.7 + 0.95 * k, 8.55, 0.72, -0.3, -0.2)))
    s.mesh("Lapis", LAPIS, _flat(_rect(-W / 2 + 0.75, 7.85, W / 2 - 0.75, 7.98), -0.3, -0.2))
    s.mesh("Oxblood", OXBLOOD, _flat(_rect(-W / 2 + 0.75, 0.95, W / 2 - 0.75, 1.2), -0.32, -0.2))
    _egyptian_mouse(s, 4.9, 1.2, 5.6, -1, "staff", TURQ)
    _egyptian_mouse(s, -4.9, 1.2, 5.6, 1, "offer")
    # the scales, tipping toward the cheese
    s.mesh("Gold", GOLD, _fuse([_rect(-0.12, 1.2, 0.12, 6.9), _rect(-0.8, 1.2, 0.8, 1.5), _disc(0, 7.05, 0.28), _limb(-2.1, 5.9, 2.1, 6.7, 0.1)], -0.34, -0.2), reflectance=SHINE)
    for x, y in ((-2.05, 5.9), (2.05, 6.7)):
        s.mesh("Gold", GOLD, _fuse([_limb(x, y, x - 0.7, y - 2.0, 0.04), _limb(x, y, x + 0.7, y - 2.0, 0.04), [(x - 0.9, y - 2.0), (x - 0.55, y - 2.35), (x + 0.55, y - 2.35), (x + 0.9, y - 2.0)]], -0.33, -0.2), reflectance=SHINE)
    s.mesh("Cheese", CHEESE, _flat([(-2.75, 3.9), (-1.35, 3.9), (-1.35, 4.75)], -0.36, -0.2))
    heart = _fuse([_disc(1.85, 5.15, 0.26), _disc(2.25, 5.15, 0.26), [(1.62, 5.08), (2.05, 4.7), (2.48, 5.08), (2.05, 5.3)]], -0.36, -0.2)
    s.mesh("Oxblood", OXBLOOD, heart)
    return s


def star_ceiling() -> Sculpt:
    """A 12 by 12 tile of painted night sky for the ceiling: gold five-pointed stars standing just
    proud of it. y = 0 is the ceiling; the stars face down."""
    s = Sculpt()
    out = []
    for i in range(4):
        for j in range(4):
            x, z = -4.5 + 3 * i + (0.75 if j % 2 else -0.75) * 0.5, -4.5 + 3 * j
            r = 0.52 if (i * 3 + j) % 4 else 0.74
            pts = []
            for k in range(10):
                a = math.radians(90 + 36 * k)
                q = r if k % 2 == 0 else r * 0.36
                pts.append((x + q * math.cos(a), z + q * math.sin(a)))
            out.append(extrude_mesh(pts, 0.0, 0.07, R=rot_x(90)))
    s.mesh("Gold", GOLD, merge(out), reflectance=SHINE)
    return s


# ------------------------------------------------------------------ smaller treasures


def canopic_jars() -> Sculpt:
    """Four canopic jars on a stone bench, 8 long and 5.4 tall, lids carved as a mouse, a cat, a
    cow and a very small one shaped like an olive."""
    s = Sculpt()
    s.box("StoneDark", SANDSTONE_DARK, (0, 0.75, 0), (3.9, 0.15, 1.1), 0.05)
    s.box("StoneDark", SANDSTONE_DARK, (0, 1.75, 0), (4.1, 0.2, 1.25), 0.06)
    s.box("Stone", SANDSTONE, (0, 0.95, 0), (3.6, 0.7, 0.9), 0.04)
    for k in range(7):
        name, colour = PAINTS[k % 3]
        s.mesh(name, colour, merge(_glyph_meshes(GLYPHS[(k * 3 + 1) % 8], -2.94 + 0.98 * k, 1.15, 0.6, -0.97, -0.88)))
    for i, x in enumerate((-2.85, -0.95, 0.95, 2.85)):
        k = 0.62 if i == 3 else 1.0
        y0 = 1.95
        prof = [(0, 0), (0.42, 0), (0.46, 0.1), (0.74, 1.1), (0.72, 1.55), (0.5, 1.85), (0.5, 1.95), (0, 1.95)]
        s.lathe("Alabaster", (238, 222, 190), [(r * k, y * k) for r, y in prof], at=(x, y0, 0), segments=26)
        for y, name, colour in ((0.42, "Gold", GOLD), (1.62, "Lapis", LAPIS)):
            r = float(np.interp(y, [0.1, 1.1, 1.55, 1.85], [0.46, 0.74, 0.72, 0.5])) + 0.02
            s.ring(name, colour, (x, y0 + y * k, 0), r * k, 0.05 * k, tol=0.012, reflectance=SHINE if name == "Gold" else 0.0)
        s.mesh("Oxblood", OXBLOOD, merge(_glyph_meshes(("mouse", "eye", "loaf", "sun")[i], x, y0 + 1.05 * k, 0.5 * k, -0.79 * k, -0.6 * k)))
        c = vec(x, y0 + 1.95 * k, 0)
        if i == 3:
            s.add("Olive", (128, 150, 62), ellipsoid(c + vec(0, 0.32, 0), (0.4, 0.42, 0.4)), h=0.03, tris=400)
            s.mesh("Oxblood", OXBLOOD, sphere_mesh(c + vec(0, 0.7, 0), 0.11, tol=0.015))
            continue
        head = [ellipsoid(c + vec(0, 0.5, 0), (0.52, 0.52, 0.5))]
        if i == 0:
            head += [round_cone(c + vec(0, 0.42, -0.3), c + vec(0, 0.36, -0.75), 0.27, 0.13)] + [ellipsoid(c + vec(sx * 0.52, 1.0, 0.05), (0.36, 0.36, 0.11)) for sx in (-1, 1)]
        elif i == 1:
            head += [ellipsoid(c + vec(0, 0.36, -0.38), (0.28, 0.2, 0.2))] + [round_cone(c + vec(sx * 0.32, 0.8, 0), c + vec(sx * 0.4, 1.22, 0.02), 0.2, 0.04) for sx in (-1, 1)]
        else:
            head += [ellipsoid(c + vec(0, 0.28, -0.42), (0.36, 0.27, 0.3))] + [round_cone(c + vec(sx * 0.35, 0.85, 0), c + vec(sx * 0.62, 1.25, 0), 0.12, 0.03) for sx in (-1, 1)] + [ellipsoid(c + vec(sx * 0.66, 0.66, 0), (0.28, 0.13, 0.1)) for sx in (-1, 1)]
        shape = blend(head, 0.09)
        s.add("Alabaster", (238, 222, 190), shape, h=0.035, tol=0.008, tris=900)
        for sx in (-1, 1):
            e = exit_point(shape, c + vec(sx * 0.2, 0.6, -0.1), (sx * 0.3, 0.05, -1), 2.0, 0.005)
            s.mesh("Kohl", DARK, sphere_mesh(e, 0.07, tol=0.012))
    return s


def treasure() -> Sculpt:
    """A heap of grave goods 9 across and 5 tall: gold coins and cheese ingots, an open chest, a
    crown, goblets, a gold cat (terrified) and a rubber duck."""
    s = Sculpt()
    rng = np.random.default_rng(1922)
    mound = blend([ellipsoid((0, 0, 0.4), (3.9, 1.9, 2.4)), ellipsoid((-1.6, 0, -0.6), (2.4, 1.2, 1.9)), ellipsoid((1.8, 0, -0.4), (2.2, 1.0, 1.8))], 0.6)
    mound = intersect(mound, half_space((0, 0, 0), (0, -1, 0)))
    s.add("GoldHeap", (214, 164, 54), displace(mound, bumps(4.2, 8), 0.2), h=0.09, tol=0.03, tris=3000, reflectance=0.08)
    coins = []
    for _ in range(330):
        x, z = rng.uniform(-3.8, 3.8), rng.uniform(-2.4, 2.4)
        y = 0.0
        for yy in np.arange(2.3, 0, -0.06):
            if float(mound.f(np.array([[x, yy, z]], dtype=np.float32))[0]) < 0:
                y = yy
                break
        if y == 0.0 and rng.random() < 0.6:
            continue
        R = rot_y(rng.uniform(0, 360)) @ rot_x(rng.uniform(-38, 38))
        coins.append(lathe_mesh([(0, -0.03), (0.2, -0.03), (0.2, 0.03), (0, 0.03)], 8, R, (x, y + 0.05, z), 40.0))
    s.mesh("Gold", GOLD, merge(coins), reflectance=SHINE)
    # the chest
    R = rot_y(24)
    c = vec(-1.7, 1.35, 0.9)
    s.box("Wood", (150, 72, 48), c, (1.35, 0.75, 0.85), 0.05, R)
    for dx in (-1.1, 0.0, 1.1):
        s.box("Gold", GOLD, c + R @ vec(dx, 0, 0), (0.13, 0.79, 0.89), 0.02, R, reflectance=SHINE)
    s.box("Gold", GOLD, c + R @ vec(0, 0.72, 0), (1.4, 0.08, 0.9), 0.02, R, reflectance=SHINE)
    L = R @ rot_x(64)
    lid = [(0.9 * math.cos(a), 0.62 * math.sin(a)) for a in np.linspace(0, math.pi, 12)]
    s.mesh("Wood", (150, 72, 48), extrude_mesh(lid, -1.35, 1.35, R=L @ rot_y(90), t=c + R @ vec(0, 1.55, 1.0)))
    for dx in (-1.1, 0.0, 1.1):
        band = [(0.95 * math.cos(a), 0.68 * math.sin(a)) for a in np.linspace(0, math.pi, 12)]
        s.mesh("Gold", GOLD, extrude_mesh(band, dx - 0.13, dx + 0.13, R=L @ rot_y(90), t=c + R @ vec(0, 1.55, 1.0)), reflectance=SHINE)
    for k in range(5):
        q = c + R @ vec(-0.9 + 0.45 * k, 0.88 + 0.08 * (k % 2), -0.1 * (k % 2))
        s.mesh("Cheese", CHEESE, extrude_mesh([(-0.3, -0.12), (0.3, -0.12), (0.22, 0.16), (-0.22, 0.16)], -0.5, 0.5, R=R @ rot_y(rng.uniform(-15, 15)), t=q))
    # a crown
    q = vec(1.5, 1.75, 0.3)
    T = rot_z(-10) @ rot_x(-8)
    ring = [[T @ vec(0.62 * math.cos(a), 0.0 if j == 0 else (0.42 + (0.38 if k % 4 == 0 else (0.0 if k % 4 == 2 else 0.14))), 0.62 * math.sin(a)) * 1.0 + q for k, a in enumerate(np.linspace(0, 2 * math.pi, 32, endpoint=False))] for j in range(2)]
    s.mesh("GoldBright", (255, 214, 96), sheet_mesh(np.array(ring), 0.08, closed_u=True, flip=True), reflectance=0.22)
    for k in range(8):
        a = 2 * math.pi * k / 8
        s.mesh("Oxblood" if k % 2 else "Lapis", OXBLOOD if k % 2 else LAPIS, sphere_mesh(q + T @ vec(0.66 * math.cos(a), 0.84, 0.66 * math.sin(a)), 0.1, tol=0.02))
    # goblets
    cup = [(0, 0), (0.34, 0), (0.34, 0.06), (0.1, 0.16), (0.09, 0.5), (0.3, 0.72), (0.4, 1.2), (0.34, 1.2), (0.24, 0.78), (0, 0.7)]
    for p, tilt in (((3.0, 0.55, -1.0), rot_z(12)), ((0.2, 1.75, -0.9), rot_x(-14)), ((-3.4, 0.35, -1.0), rot_z(80) @ rot_x(30))):
        s.mesh("GoldBright", (255, 214, 96), lathe_mesh(cup, 16, tilt, p, 40.0), reflectance=0.22)
        s.mesh("Turquoise", TURQ, lathe_mesh([(0.36, 0.95), (0.4, 0.98), (0.41, 1.06), (0.37, 1.1)], 16, tilt, p, 40.0))
    # the gold cat, frightened
    k = vec(2.6, 1.0, 0.9)
    cat = blend(
        [ellipsoid(k + vec(0, 0.75, 0.1), (0.52, 0.8, 0.5)), ellipsoid(k + vec(0, 1.75, -0.1), (0.46, 0.42, 0.42)), ellipsoid(k + vec(0, 1.62, -0.42), (0.2, 0.14, 0.14))]
        + [round_cone(k + vec(sx * 0.28, 2.0, -0.05), k + vec(sx * 0.36, 2.42, 0.0), 0.16, 0.03) for sx in (-1, 1)]
        + [round_cone(k + vec(sx * 0.25, 0.7, -0.35), k + vec(sx * 0.22, 0.1, -0.5), 0.17, 0.14) for sx in (-1, 1)],
        0.1,
    )
    s.add("GoldBright", (255, 214, 96), cat, h=0.045, tol=0.01, tris=1500, reflectance=0.22)
    s.mesh("GoldBright", (255, 214, 96), sweep_mesh([k + vec(0, 0.3, 0.5), k + vec(0.5, 0.6, 0.85), k + vec(0.45, 1.5, 0.95), k + vec(0.6, 2.1, 0.85)], [0.12, 0.14, 0.17, 0.08], 8, 4), reflectance=0.22)
    for sx in (-1, 1):
        s.mesh("White", (252, 252, 248), sphere_mesh(k + vec(sx * 0.17, 1.85, -0.44), 0.13, tol=0.012))
        s.mesh("Kohl", DARK, sphere_mesh(k + vec(sx * 0.17, 1.85, -0.55), 0.05, tol=0.012))
    # the duck
    d = vec(0.9, 1.05, -1.65)
    duck = blend([ellipsoid(d + vec(0, 0.2, 0.1), (0.36, 0.3, 0.46)), ellipsoid(d + vec(0, 0.62, -0.16), (0.25, 0.25, 0.25)), round_cone(d + vec(0, 0.3, 0.45), d + vec(0, 0.52, 0.66), 0.14, 0.05)], 0.07)
    s.add("Duck", (255, 222, 60), duck, h=0.035, tol=0.008, tris=700)
    s.add("Beak", (240, 130, 40), ellipsoid(d + vec(0, 0.58, -0.44), (0.13, 0.06, 0.14)), h=0.02, tris=160)
    for sx in (-1, 1):
        s.mesh("Kohl", DARK, sphere_mesh(d + vec(sx * 0.12, 0.7, -0.36), 0.04, tol=0.012))
    return s


def brazier() -> Sculpt:
    """A tall bronze fire bowl on three lion-footed legs (mouse-footed, really), burning. 6.4 tall;
    the anchor is in the flame."""
    s = Sculpt()
    s.lathe("Bronze", (150, 104, 62), [(0, 3.35), (0.5, 3.4), (1.05, 3.75), (1.3, 4.3), (1.42, 4.34), (1.42, 4.5), (1.24, 4.5), (0.95, 3.95), (0, 3.7)], segments=30, reflectance=0.08)
    s.ring("Gold", GOLD, (0, 4.42, 0), 1.42, 0.09, tol=0.015, reflectance=SHINE)
    s.lathe("Embers", (120, 44, 26), [(1.15, 4.3), (0.7, 4.42), (0, 4.46)], segments=20)
    for k in range(3):
        a = 120 * k + 90
        R = rot_y(a)
        pts = [R @ vec(0.55, 3.6, 0), R @ vec(0.95, 2.4, 0), R @ vec(0.62, 1.1, 0), R @ vec(1.05, 0.2, 0)]
        s.mesh("Bronze", (150, 104, 62), sweep_mesh(pts, [0.17, 0.14, 0.12, 0.13], 9, 5), reflectance=0.08)
        s.add("Bronze", (150, 104, 62), blend([ellipsoid(R @ vec(1.15, 0.15, 0), (0.24, 0.15, 0.2), R)] + [ellipsoid(R @ vec(1.36, 0.1, f), (0.12, 0.09, 0.07), R) for f in (-0.13, 0, 0.13)], 0.04), h=0.03, tris=260)
    s.ring("Bronze", (150, 104, 62), (0, 1.35, 0), 0.68, 0.07, tol=0.02, reflectance=0.08)
    flame = []
    for x, z, h, r, lean in ((0, 0, 1.9, 0.46, 0.12), (0.5, 0.2, 1.25, 0.32, 0.22), (-0.45, 0.25, 1.35, 0.33, -0.2), (0.05, -0.5, 1.15, 0.31, -0.08)):
        flame.append(blend([sphere((x, 4.62, z), r), round_cone((x, 4.7, z), (x + lean, 4.55 + h, z), r * 0.85, 0.05)], 0.12))
    s.add("Flame", FLAME, blend(flame, 0.12), h=0.07, tol=0.016, tris=900, material="Neon")
    s.add("FlameCore", (255, 232, 140), blend([sphere((0, 4.75, -0.35), 0.34), round_cone((0, 4.8, -0.35), (0.06, 5.65, -0.42), 0.28, 0.05)], 0.1), h=0.06, tris=260, material="Neon")
    s.anchor("Flame", (0, 5.4, 0), size=(0.4, 0.4))
    return s


def dais() -> Sculpt:
    """Three shallow steps for the pharaoh, 15 wide, 9 deep and 1.5 high, a line of glyphs along
    the bottom riser and a lapis carpet of stars on top. Back edge at z = 4.5, front at -4.5."""
    s = Sculpt()
    for k in range(3):
        w, d = 7.5 - 0.75 * k, 4.5 - 0.75 * k
        s.box("StoneDark" if k % 2 else "Stone", SANDSTONE_DARK if k % 2 else SANDSTONE, (0, 0.25 + 0.5 * k, (4.5 - d)), (w, 0.25, d), 0.05)
        s.box("Gold", GOLD, (0, 0.5 * (k + 1) - 0.05, 4.5 - 2 * d - 0.01), (w - 0.05, 0.04, 0.05), 0.0, reflectance=SHINE)
    s.box("Lapis", LAPIS, (0, 1.515, 1.6), (5.6, 0.02, 2.5), 0.0)
    for k in range(15):
        name, colour = PAINTS[k % 3]
        s.mesh(name, colour, merge(_glyph_meshes(GLYPHS[(k * 3 + 1) % 8], -6.65 + 0.95 * k, 0.24, 0.36, -4.55, -4.48)))
    for x in np.arange(-4.8, 5, 1.6):
        pts = []
        for k in range(10):
            a = math.radians(90 + 36 * k)
            q = 0.4 if k % 2 == 0 else 0.15
            pts.append((x + q * math.cos(a), -(-0.3) + q * math.sin(a)))
        s.mesh("Gold", GOLD, extrude_mesh(pts, 0, 0.02, R=PLAN, t=(0, 1.535, 0)), reflectance=SHINE)
    return s


MODELS = {
    "PharaohCoffin": pharaoh_coffin,
    "MummyMouse": mummy,
    "MouseSphinx": sphinx,
    "Obelisk": obelisk,
    "CheesePyramid": cheese_pyramid,
    "LotusColumn": lotus_column,
    "TombPortal": tomb_portal,
    "ReliefProcession": relief_procession,
    "ReliefWeighing": relief_weighing,
    "StarCeiling": star_ceiling,
    "CanopicJars": canopic_jars,
    "TombTreasure": treasure,
    "Brazier": brazier,
    "TombDais": dais,
}
