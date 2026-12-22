"""More of the gift shop, sculpted: the bin of plush Garys, the T-shirt slatwall, the cheese
photo standee, the fuse box behind the counter, the chilled-cheese fridge and the sign hanging
over the middle of the shop. Every model faces -Z."""

from __future__ import annotations

import math

import numpy as np
from shapely.affinity import scale as shp_scale
from shapely.geometry import Point, Polygon

from csg import extrude_mesh, frame_mesh, rounded_prism, rounded_rect
from mesher import Mesh, Part, Piece
from model import Sculpt
from palette import BLACK, CHEESE, CHEESE_LIGHT, CHROME, IVORY, NAVY, PINK, RED, RED_DARK, RIND, STEEL, STRIPE, WAX, WHITE, WOOD_DARK, WOOD_LIGHT
from props_merch import wedge_parts
from props_staff import _rod
from sdf import blend, capsule, ellipsoid, place, rot_x, rot_y, rot_z, sphere

FRONT = rot_x(-90)  # turns a lathe's +Y toward -Z
SHIRT = (158, 190, 228)
PANTS = (40, 48, 82)
CAP = (34, 42, 74)
SKIN = (236, 188, 150)
HAIR = (102, 66, 40)
GOLD = (240, 190, 70)
FRIDGE = (70, 150, 170)
CABINET = (120, 126, 136)


def _include(s: Sculpt, other: Sculpt, R, t):
    """Copies every part of another sculpt into s, turned by R and moved to t."""
    R = np.asarray(R, dtype=np.float64)
    t = np.asarray(t, dtype=np.float64)
    for name, p in other.parts.items():
        q = s.parts.get(name)
        if q is None:
            q = Part(name, p.color, p.material, [], p.reflectance, p.transparency)
            s.parts[name] = q
        for piece in p.pieces:
            if piece.mesh is not None:
                m = piece.mesh
                v = (m.verts.astype(np.float64) @ R.T + t).astype(m.verts.dtype)
                n = (m.normals.astype(np.float64) @ R.T).astype(m.normals.dtype)
                q.pieces.append(Piece(None, mesh=Mesh(v, m.faces, n)))
            else:
                if piece.frame is not None:
                    R0, t0 = piece.frame
                    frame = (R @ np.asarray(R0, dtype=np.float64), R @ np.asarray(t0, dtype=np.float64) + t)
                else:
                    frame = (R, t)
                q.pieces.append(Piece(place(piece.shape, R, t), piece.h, piece.tris, piece.density, frame, piece.tol))


def _plate(outline, z0: float, z1: float, holes=()) -> Mesh:
    return extrude_mesh(outline, z0, z1, holes=holes)


def _coords(poly) -> list:
    return list(poly.exterior.coords)[:-1]


# ---------------------------------------------------------------------------------------------
# The bin of plush Garys
# ---------------------------------------------------------------------------------------------


def plush_gary() -> Sculpt:
    """A soft toy of Gary the guard, sitting (feet at y = 0, facing -Z, about 1.4 tall): a
    round blue shirt, navy trousers, a big head with button eyes, a round nose and a thin
    moustache, and his navy cap with a gold badge."""
    s = Sculpt()
    body = ellipsoid((0, 0.5, 0), (0.36, 0.36, 0.31))
    belly = ellipsoid((0, 0.44, -0.08), (0.3, 0.28, 0.26))
    arms = [capsule((sx * 0.28, 0.66, -0.02), (sx * 0.47, 0.4, -0.15), 0.1) for sx in (-1, 1)]
    s.add("PlushShirt", SHIRT, blend([body, belly] + arms, 0.06), h=0.025, tris=420)
    hips = ellipsoid((0, 0.24, 0.02), (0.3, 0.17, 0.26))
    legs = [capsule((sx * 0.16, 0.16, -0.05), (sx * 0.2, 0.11, -0.36), 0.12) for sx in (-1, 1)]
    s.add("PlushPants", PANTS, blend([hips] + legs, 0.05), h=0.025, tris=260)
    for sx in (-1, 1):
        s.add("PlushShoes", BLACK, ellipsoid((sx * 0.21, 0.1, -0.47), (0.1, 0.085, 0.12)), h=0.02, tris=50)
    head = sphere((0, 1.02, -0.02), 0.3)
    nose = sphere((0, 0.97, -0.32), 0.07)
    ears = [ellipsoid((sx * 0.3, 1.0, 0.0), (0.06, 0.09, 0.05)) for sx in (-1, 1)]
    hands = [sphere((sx * 0.5, 0.36, -0.18), 0.085) for sx in (-1, 1)]
    s.add("PlushSkin", SKIN, blend([head, nose] + ears, 0.03), h=0.022, tris=300)
    for hnd in hands:
        s.add("PlushSkin", SKIN, hnd, h=0.02, tris=40)
    s.add("PlushCap", CAP, ellipsoid((0, 1.21, 0.01), (0.31, 0.15, 0.31)), h=0.022, tris=140)
    s.add("PlushCap", CAP, ellipsoid((0, 1.15, -0.27), (0.2, 0.035, 0.13), R=rot_x(-12)), h=0.012, tris=60)
    s.add("PlushBadge", GOLD, sphere((0, 1.25, -0.29), 0.045), h=0.012, tris=24)
    for sx in (-1, 1):
        s.add("PlushEyes", BLACK, sphere((sx * 0.1, 1.06, -0.27), 0.045), h=0.012, tris=24)
        s.add("PlushHair", HAIR, ellipsoid((sx * 0.075, 0.9, -0.3), (0.085, 0.028, 0.03), R=rot_z(sx * 14)), h=0.01, tris=30)
    return s


def plush_bin() -> Sculpt:
    """A red bin with a rolled white rim, heaped with plush Garys, and a price sign on a stick
    stuck in among them (anchors PriceFront and PriceBack, the sign's two faces)."""
    s = Sculpt()
    wall = [(0.0, 0.0), (1.24, 0.0), (1.3, 0.05), (1.4, 2.0), (1.32, 2.0), (1.22, 0.12), (0.0, 0.12)]
    s.lathe("Bin", RED, wall, segments=40)
    s.ring("BinRim", WHITE, (0, 2.04, 0), 1.37, 0.08, tol=0.01)
    for y in (0.55, 1.45):
        r = 1.3 + 0.1 * (y / 2.0)
        s.ring("BinRim", WHITE, (0, y, 0), r + 0.005, 0.045, tol=0.01)
    s.lathe("Fill", PANTS, [(0.0, 1.5), (1.33, 1.5), (1.25, 1.75), (0.7, 1.95), (0.0, 2.0)], segments=24)
    spots = [
        ((0.0, 1.75, 0.05), 0.0, 8.0, 0.0),
        ((0.45, 1.68, -0.42), 30.0, -20.0, 10.0),
        ((-0.48, 1.7, -0.33), -35.0, 22.0, -8.0),
        ((0.38, 1.68, 0.46), 160.0, 14.0, 0.0),
        ((-0.46, 1.66, 0.42), -150.0, -18.0, 6.0),
        ((0.08, 2.4, -0.22), 15.0, -28.0, -14.0),
    ]
    toy = plush_gary()
    for (x, y, z), yaw, tilt, roll in spots:
        R = rot_y(yaw) @ rot_x(tilt) @ rot_z(roll)
        _include(s, toy, R, (x, y, z))
    # the price sign: a stick stuck in the heap, a white card with a red border
    sx, sz = 0.95, 0.45
    s.mesh("Stick", WOOD_DARK, _rod((sx, 1.6, sz), (sx, 5.0, sz), 0.06, 8))
    card = rounded_rect(1.2, 0.65, 0.15, 6, 0.0, 0.0)
    m = _plate(card, -0.03, 0.03)
    m.verts[:] += np.array([sx, 5.5, sz - 0.1], dtype=np.float32)
    s.mesh("Card", WHITE, m)
    border = rounded_rect(1.2, 0.65, 0.15, 6, 0.0, 0.0)
    inner = rounded_rect(1.08, 0.53, 0.1, 6, 0.0, 0.0)
    for zf in (-1, 1):
        m = _plate(border, -0.012, 0.0, holes=[inner[::-1]]) if zf < 0 else _plate(border, 0.0, 0.012, holes=[inner[::-1]])
        m.verts[:] += np.array([sx, 5.5, sz - 0.1 + zf * 0.03], dtype=np.float32)
        s.mesh("CardBorder", RED, m)
    s.anchor("PriceFront", (sx, 5.5, sz - 0.1 - 0.045), size=(2.1, 1.1))
    s.anchor("PriceBack", (sx, 5.5, sz - 0.1 + 0.045), look=(0, 0, 1), size=(2.1, 1.1))
    return s


# ---------------------------------------------------------------------------------------------
# The T-shirt slatwall
# ---------------------------------------------------------------------------------------------

TEE = [(-0.9, -1.25), (0.9, -1.25), (0.93, 0.25), (1.36, 0.02), (1.6, 0.44), (1.0, 0.86), (0.33, 1.02), (0.2, 0.9), (0.0, 0.86), (-0.2, 0.9), (-0.33, 1.02), (-1.0, 0.86), (-1.6, 0.44), (-1.36, 0.02), (-0.93, 0.25)]
SHIRTS = (((250, 250, 246), (220, 220, 214)), ((38, 52, 92), (28, 38, 70)), ((255, 202, 58), (226, 170, 40)))


def _profile_x(outline, x0: float, x1: float) -> Mesh:
    """An outline in (out from the wall, y) carried along x from x0 to x1 (out becomes -z)."""
    return extrude_mesh(outline, x0, x1, R=rot_y(90), crease_deg=30.0)


def shirt_wall() -> Sculpt:
    """Souvenir T-shirts on a slatwall (the origin at the slatwall's middle on the wall's face,
    out toward -Z): a grooved slatwall in an aluminium edge, a red header sign with a yellow
    border (anchor Header) and three shirts on wire hangers hooked over faceout arms, each with
    a collar and hems (anchors Print1 to Print3 on their chests)."""
    s = Sculpt()
    hx, hy = 4.8, 2.3
    prof = [(0.0, -hy), (0.1, -hy)]
    y = -hy + 0.3
    while y < hy - 0.2:
        prof += [(0.1, y - 0.05), (0.05, y - 0.05), (0.05, y + 0.05), (0.1, y + 0.05)]
        y += 0.46
    prof += [(0.1, hy), (0.0, hy)]
    s.mesh("Slatwall", WOOD_LIGHT, _profile_x(prof, -hx, hx))
    for yy in (-hy - 0.03, hy + 0.03):
        s.box("Edge", CHROME, (0, yy, -0.065), (hx + 0.06, 0.035, 0.065), 0.01, tol=0.01, material="Metal")
    for xx in (-hx - 0.03, hx + 0.03):
        s.box("Edge", CHROME, (xx, 0, -0.065), (0.035, hy + 0.06, 0.065), 0.01, tol=0.01, material="Metal")
    # the header sign above it
    sign = rounded_rect(3.2, 0.55, 0.18, 6, 0.0, 2.95)
    s.mesh("Header", RED_DARK, _plate(sign, -0.12, 0.0))
    s.mesh("HeaderBorder", CHEESE, _moved_frame(3.0, 0.38, 2.95))
    s.anchor("Header", (0, 2.95, -0.135), size=(5.8, 0.62))
    for k, x in enumerate((-3.2, 0.0, 3.2)):
        colour, trim = SHIRTS[k]
        zc = -0.38
        cy = -0.3
        tee = [(x + px, cy + py) for px, py in TEE]
        s.mesh(f"Shirt{k + 1}", colour, rounded_prism(tee, zc - 0.04, zc + 0.04, 0.03, segments=6).mesh())
        neck = [(x + 0.33, cy + 1.02), (x + 0.2, cy + 0.9), (x, cy + 0.86), (x - 0.2, cy + 0.9), (x - 0.33, cy + 1.02)]
        s.rope(f"Trim{k + 1}", trim, [(px, py, zc - 0.035) for px, py in neck], 0.05, sides=6, samples=3)
        for sxx in (-1, 1):
            s.rope(f"Trim{k + 1}", trim, [(x + sxx * 1.36, cy + 0.02, zc - 0.04), (x + sxx * 1.6, cy + 0.44, zc - 0.04)], 0.035, sides=5, samples=1)
        s.rope(f"Trim{k + 1}", trim, [(x - 0.88, cy - 1.2, zc - 0.04), (x + 0.88, cy - 1.2, zc - 0.04)], 0.03, sides=5, samples=1)
        # the hanger and its faceout arm
        hook_top = cy + 1.48
        wire = [(x - 1.05, cy + 0.82, zc + 0.02), (x - 0.5, cy + 1.02, zc + 0.02), (x, cy + 1.18, zc + 0.02), (x + 0.5, cy + 1.02, zc + 0.02), (x + 1.05, cy + 0.82, zc + 0.02)]
        s.rope("Hangers", CHROME, wire, 0.025, sides=5, samples=3)
        hook = [(x, cy + 1.18, zc + 0.02), (x, cy + 1.36, zc + 0.02), (x + 0.04, hook_top, zc + 0.1), (x + 0.02, hook_top + 0.06, zc + 0.22), (x, hook_top - 0.04, zc + 0.3)]
        s.rope("Hangers", CHROME, hook, 0.022, sides=5, samples=3)
        s.mesh("Hangers", CHROME, _rod((x, hook_top - 0.06, -0.1), (x, hook_top - 0.02, zc - 0.2), 0.035, 6))
        s.anchor(f"Print{k + 1}", (x, cy + 0.05, zc - 0.045), size=(1.55, 1.25))
    return s


def _moved_frame(hx: float, hy: float, cy: float) -> Mesh:
    m = frame_mesh(hx, hy, [(-0.02, -0.11), (0.0, -0.15), (0.08, -0.15), (0.1, -0.11)])
    return Mesh(m.verts + np.array([0.0, cy, 0.0], dtype=m.verts.dtype), m.faces, m.normals)


# ---------------------------------------------------------------------------------------------
# The photo standee
# ---------------------------------------------------------------------------------------------


def _glove(c, up, out) -> list:
    """A cartoon glove: a puffy palm, a thumb and three fat fingers, and a rolled cuff."""
    c = np.asarray(c, dtype=float)
    up = np.asarray(up, dtype=float) / np.linalg.norm(up)
    out = np.asarray(out, dtype=float) / np.linalg.norm(out)
    side = np.cross(up, out)
    shapes = [ellipsoid(tuple(c), (0.24, 0.24, 0.16))]
    for k in (-1, 0, 1):
        a = c + up * 0.2 + side * (k * 0.12)
        b = a + up * 0.2 + side * (k * 0.05)
        shapes.append(capsule(tuple(a), tuple(b), 0.075))
    t0 = c + side * 0.2
    shapes.append(capsule(tuple(t0), tuple(t0 + side * 0.12 + up * 0.1), 0.07))
    return shapes


def photo_board() -> Sculpt:
    """A cartoon cheese to put your face through (the origin on the floor under the board,
    the board's face toward -Z): a cheese slice with a rind border, Swiss holes and a ringed
    face hole, rosy cheeks, a red bow tie, one arm waving in a white glove and the other on
    its hip, legs in red shoes, a ribbon banner (anchor Banner) and a plywood back on a stand."""
    s = Sculpt()
    shape = Polygon([(-2.5, 1.6), (2.5, 1.6), (2.5, 7.4), (-2.5, 9.0)]).buffer(-0.35, join_style=1).buffer(0.35, resolution=6)
    face = shp_scale(Point(0.0, 4.95).buffer(1.0, resolution=16), 0.85, 0.72)
    swiss = [(-1.55, 2.75, 0.42), (1.45, 2.4, 0.3), (1.6, 6.15, 0.36), (-1.65, 7.1, 0.3), (0.45, 7.25, 0.24), (-0.55, 2.3, 0.2), (1.85, 4.2, 0.2), (-1.9, 4.6, 0.16)]
    holes = [face] + [Point(x, y).buffer(r, resolution=10) for x, y, r in swiss]
    board = shape
    for h in holes:
        board = board.difference(h)
    hole_rings = [list(i.coords)[:-1] for i in board.interiors]
    out = _coords(board)
    s.mesh("Board", CHEESE, _plate(out, 0.0, 0.25, holes=hole_rings))
    s.mesh("Back", WOOD_LIGHT, _plate(out, 0.25, 0.28, holes=hole_rings))
    rim = shape.difference(shape.buffer(-0.2))
    s.mesh("Rind", RIND, _plate(_coords(rim), -0.04, 0.0, holes=[list(i.coords)[:-1] for i in rim.interiors]))
    ring = face.buffer(0.14).difference(face)
    s.mesh("Rind", RIND, _plate(_coords(ring), -0.05, 0.0, holes=[list(i.coords)[:-1] for i in ring.interiors]))
    for sx in (-1, 1):
        cheek = shp_scale(Point(sx * 1.3, 4.45).buffer(1.0, resolution=10), 0.3, 0.19)
        s.mesh("Cheeks", PINK, _plate(_coords(cheek), -0.02, 0.0))
    # the bow tie
    for sx in (-1, 1):
        wing = [(0.0, 3.7), (sx * 0.62, 3.4), (sx * 0.7, 3.7), (sx * 0.62, 4.0)]
        if sx < 0:
            wing = wing[::-1]
        s.mesh("Bow", RED, rounded_prism(wing, -0.12, -0.02, 0.03, segments=4).mesh())
    s.box("Bow", RED, (0.0, 3.7, -0.1), (0.13, 0.15, 0.07), 0.04, tol=0.01)
    # arms and gloves
    s.rope("Limbs", BLACK, [(-2.35, 5.5, -0.1), (-3.0, 5.75, -0.18), (-3.45, 6.4, -0.22), (-3.55, 6.95, -0.22)], 0.11, sides=8, samples=4)
    s.rope("Limbs", BLACK, [(2.35, 4.6, -0.1), (3.05, 4.25, -0.16), (3.0, 3.55, -0.16), (2.55, 3.35, -0.12)], 0.11, sides=8, samples=4)
    s.add("Gloves", WHITE, blend(_glove((-3.6, 7.15, -0.22), (-0.15, 1, 0), (0, 0, -1)), 0.05), h=0.02, tris=360)
    s.add("Gloves", WHITE, ellipsoid((2.45, 3.35, -0.14), (0.22, 0.22, 0.17)), h=0.02, tris=120)
    for c, R in (((-3.5, 6.8, -0.22), rot_z(10)), ((2.65, 3.38, -0.13), rot_z(80))):
        s.ring("Gloves", WHITE, c, 0.15, 0.05, R=R, tol=0.01)
    # legs and shoes
    for sx in (-1, 1):
        s.rope("Limbs", BLACK, [(sx * 0.9, 1.75, -0.08), (sx * 0.95, 1.0, -0.2), (sx * 1.0, 0.3, -0.32)], 0.11, sides=8, samples=3)
        shoe = blend([ellipsoid((sx * 1.08, 0.2, -0.5), (0.3, 0.2, 0.42)), ellipsoid((sx * 1.0, 0.3, -0.3), (0.2, 0.18, 0.2))], 0.05)
        s.add("Shoes", RED_DARK, shoe, h=0.02, tris=260)
    # the ribbon banner across the top, tilted with the slice's slope, its tails folded back
    tilt = -13.0
    R = rot_z(tilt)
    cx, cy = 0.0, 8.0
    band = rounded_rect(2.2, 0.5, 0.06, 4, 0.0, 0.0)
    m = _plate(band, -0.2, -0.12)
    m = Mesh((m.verts.astype(np.float64) @ R.T + np.array([cx, cy, 0.0])).astype(np.float32), m.faces, (m.normals.astype(np.float64) @ R.T).astype(np.float32))
    s.mesh("Banner", RED_DARK, m)
    for sx in (-1, 1):
        tail = [(sx * 2.05, -0.4), (sx * 2.85, -0.4), (sx * 2.6, -0.05), (sx * 2.85, 0.3), (sx * 2.05, 0.3)]
        if sx < 0:
            tail = tail[::-1]
        t = _plate(tail, -0.1, -0.04)
        t = Mesh((t.verts.astype(np.float64) @ R.T + np.array([cx, cy - 0.12, 0.0])).astype(np.float32), t.faces, (t.normals.astype(np.float64) @ R.T).astype(np.float32))
        s.mesh("BannerTails", RED, t)
    up = R @ np.array([0.0, 1.0, 0.0])
    s.anchor("Banner", (cx, cy, -0.215), up=tuple(up), size=(4.1, 0.85))
    # the stand behind it
    for x in (-1.8, 1.8):
        s.box("Stand", WOOD_DARK, (x, 0.15, 0.25), (0.2, 0.15, 0.95), 0.03, tol=0.01)
        s.mesh("Stand", WOOD_DARK, _rod((x, 2.6, 0.32), (x, 0.3, 1.1), 0.09, 6))
        s.box("Stand", WOOD_DARK, (x, 1.75, 0.36), (0.12, 1.45, 0.08), 0.02, tol=0.01)
    return s


# ---------------------------------------------------------------------------------------------
# The fuse box
# ---------------------------------------------------------------------------------------------


def fuse_box() -> Sculpt:
    """The museum's fuse box (the origin at the cabinet's middle on the wall, front -Z): a grey
    steel cabinet with a door, louvres, hinges, a T-handle with a keyhole, a yellow lightning
    warning triangle, a status lamp (anchor Lamp; part Lamp glows) and a label plate (anchor
    Label), and three conduits climbing 11.6 into the ceiling with couplings and straps."""
    s = Sculpt()
    s.box("Cabinet", CABINET, (0, 0, -0.4), (1.5, 2.0, 0.4), 0.06, tol=0.01, material="Metal")
    s.box("Door", (140, 146, 156), (0, 0, -0.81), (1.38, 1.88, 0.025), 0.02, tol=0.01, material="Metal")
    for k in range(3):
        y = -1.78 + k * 0.15
        s.box("Louvres", (70, 74, 82), (0.0, y, -0.85), (0.8, 0.035, 0.03), 0.01, R=rot_x(35), tol=0.01)
    for y in (-1.3, 1.3):
        s.mesh("Hinges", STEEL, _rod((-1.42, y - 0.25, -0.83), (-1.42, y + 0.25, -0.83), 0.05, 8))
    s.lathe("Handle", CHROME, [(0, 0), (0.13, 0), (0.13, 0.05), (0.08, 0.09), (0, 0.09)], at=(1.05, -0.3, -0.835), R=FRONT, segments=12)
    s.box("Handle", CHROME, (1.05, -0.3, -0.96), (0.06, 0.3, 0.04), 0.02, tol=0.006, material="Metal")
    s.box("Keyhole", BLACK, (1.05, -0.55, -0.84), (0.02, 0.05, 0.006), 0.0)
    # the warning triangle and its lightning bolt
    tri = [(-0.62, 0.55), (0.62, 0.55), (0.0, 1.6)]
    s.mesh("Warning", STRIPE, rounded_prism(tri, -0.87, -0.835, 0.012, segments=3).mesh())
    inner = Polygon(tri).buffer(-0.09, join_style=2)
    outer = Polygon(tri).buffer(-0.03, join_style=2)
    border = outer.difference(inner)
    s.mesh("WarningInk", BLACK, _plate(_coords(border), -0.88, -0.86, holes=[list(i.coords)[:-1] for i in border.interiors]))
    bolt = [(0.06, 1.3), (-0.14, 0.98), (-0.01, 0.98), (-0.1, 0.7), (0.15, 1.06), (0.02, 1.06), (0.12, 1.3)]
    s.mesh("WarningInk", BLACK, _plate(bolt[::-1], -0.88, -0.86))
    # the status lamp and the label plate
    s.lathe("Bezel", CHROME, [(0, 0), (0.2, 0), (0.2, 0.04), (0.15, 0.07), (0, 0.07)], at=(-0.95, 1.55, -0.835), R=FRONT, segments=14)
    s.lathe("Lamp", (80, 255, 120), [(0, 0), (0.13, 0), (0.12, 0.06), (0.07, 0.11), (0, 0.12)], at=(-0.95, 1.55, -0.9), R=FRONT, segments=14)
    s.style("Lamp", material="Neon")
    s.anchor("Lamp", (-0.95, 1.55, -1.0))
    s.box("Plate", WHITE, (-0.1, -1.0, -0.85), (0.85, 0.22, 0.012), 0.02, tol=0.006)
    for x in (-0.85, 0.65):
        s.lathe("Screws", CHROME, [(0, 0), (0.04, 0), (0.03, 0.02), (0, 0.025)], at=(x, -1.0, -0.86), R=FRONT, segments=6)
    s.anchor("Label", (-0.1, -1.0, -0.865), size=(1.35, 0.36))
    # the conduits up to the ceiling
    for x in (-0.8, 0.0, 0.8):
        s.mesh("Conduits", STEEL, _rod((x, 2.0, -0.28), (x, 11.6, -0.28), 0.12, 10), material="Metal")
        s.lathe("Conduits", STEEL, [(0, 0), (0.18, 0), (0.18, 0.12), (0, 0.12)], at=(x, 2.0, -0.28), segments=10)
        for y in (5.0, 8.4):
            s.lathe("Conduits", STEEL, [(0.0, 0.0), (0.15, 0.0), (0.15, 0.22), (0.0, 0.22)], at=(x, y, -0.28), segments=10)
    for y in (3.4, 6.7, 10.0):
        s.box("Straps", (100, 104, 112), (0, y, -0.42), (1.05, 0.08, 0.025), 0.01, tol=0.006)
        for x in (-1.05, 1.05):
            s.lathe("Screws", CHROME, [(0, 0), (0.04, 0), (0.03, 0.02), (0, 0.025)], at=(x, y, -0.445), R=FRONT, segments=6)
    return s


# ---------------------------------------------------------------------------------------------
# The chilled-cheese fridge
# ---------------------------------------------------------------------------------------------


def cheese_fridge() -> Sculpt:
    """A glass-doored fridge of chilled cheese snacks (the origin on the floor in the middle,
    front -Z): a teal cabinet lined white, a header (anchor Header), a vent grille, a glow strip
    (anchor Glow; part Glow lights up), three wire shelves of wedges, waxed mini wheels, string
    cheese and packs, and a chrome-framed glass door with a long handle."""
    s = Sculpt()
    W2, D2 = 2.1, 1.2
    s.box("Body", FRIDGE, (0, 3.5, 1.1), (W2, 3.5, 0.1), 0.03, tol=0.01)
    for sx in (-1, 1):
        s.box("Body", FRIDGE, (sx * (W2 - 0.1), 3.5, 0), (0.1, 3.5, D2), 0.04, tol=0.01)
    s.box("Body", FRIDGE, (0, 6.55, 0), (W2, 0.45, D2), 0.06, tol=0.01)
    s.box("Kick", (52, 56, 64), (0, 0.45, 0), (W2 - 0.2, 0.45, D2 - 0.05), 0.03, tol=0.01)
    for k in range(4):
        s.box("Vent", BLACK, (0, 0.25 + k * 0.16, -D2 + 0.02), (W2 - 0.5, 0.04, 0.03), 0.0)
    s.anchor("Header", (0, 6.55, -D2 - 0.005), size=(3.9, 0.7))
    # the white lining and the glow strip
    s.box("Lining", IVORY, (0, 3.5, 0.98), (W2 - 0.2, 2.6, 0.02), 0.0)
    for sx in (-1, 1):
        s.box("Lining", IVORY, (sx * (W2 - 0.22), 3.5, -0.05), (0.02, 2.6, D2 - 0.1), 0.0)
    s.box("Glow", (220, 240, 255), (0, 5.95, -0.75), (W2 - 0.35, 0.05, 0.1), 0.03, tol=0.006)
    s.style("Glow", material="Neon")
    s.anchor("Glow", (0, 5.9, -0.75), look=(0, -1, 0), up=(0, 0, -1))
    # wire shelves
    rng = np.random.default_rng(7)
    for row, y in enumerate((1.1, 2.75, 4.4)):
        x0, x1 = -W2 + 0.25, W2 - 0.25
        for z in (-0.95, 0.85):
            s.mesh("Shelves", CHROME, _rod((x0, y, z), (x1, y, z), 0.035, 6))
        for x in np.linspace(x0, x1, 9):
            s.mesh("Shelves", CHROME, _rod((x, y, -0.95), (x, y, 0.85), 0.02, 4))
        s.box("Tags", STRIPE, (x0 + 0.6 + row * 0.9, y - 0.06, -0.99), (0.18, 0.08, 0.01), 0.0)
        for k in range(4):
            x = -1.35 + k * 0.9
            z = -0.25 + (k % 2) * 0.35
            kind = (row + k) % 4
            base = (x, y + 0.035, z)
            if kind == 0:
                cheese, rind = wedge_parts(0.42, 0.34, seed=int(rng.integers(0, 99)), holes=4, at=(x, y + 0.035, z), yaw=float(rng.uniform(-40, 40)))
                s.mesh("Cheese", CHEESE, cheese)
                s.mesh("Rind", RIND, rind)
            elif kind == 1:
                for dz in (-0.25, 0.2):
                    s.lathe("Wax", WAX, [(0, 0), (0.3, 0), (0.32, 0.04), (0.32, 0.26), (0.3, 0.3), (0, 0.3)], at=(x, y + 0.035, z + dz), segments=16)
                    s.lathe("Label", IVORY, [(0, 0.3), (0.16, 0.3), (0.16, 0.312), (0, 0.312)], at=(x, y + 0.035, z + dz), segments=12)
            elif kind == 2:
                for dx in (-0.2, 0.0, 0.2):
                    s.mesh("StringCheese", IVORY, _rod((x + dx, base[1] + 0.07, z - 0.35), (x + dx, base[1] + 0.07, z + 0.3), 0.07, 8))
                s.box("Pack", RED, (x, base[1] + 0.08, z - 0.36), (0.3, 0.09, 0.02), 0.01, tol=0.006)
            else:
                s.box("Pack", CHEESE_LIGHT, (x, base[1] + 0.13, z), (0.36, 0.13, 0.27), 0.05, tol=0.01)
                s.box("Pack", RED, (x, base[1] + 0.13, z - 0.275), (0.22, 0.08, 0.008), 0.0)
    # the door: a chrome frame round a glass pane, and a long handle
    zf = -D2 - 0.06
    door = frame_mesh(W2 - 0.12, 2.65, [(-0.14, zf + 0.04), (-0.12, zf), (0.0, zf - 0.03), (0.1, zf), (0.12, zf + 0.04)])
    door.verts[:] += np.array([0, 3.5, 0], dtype=door.verts.dtype)
    s.mesh("DoorFrame", CHROME, door, material="Metal")
    s.box("DoorGlass", (190, 225, 240), (0, 3.5, zf + 0.02), (W2 - 0.2, 2.6, 0.015), 0.0)
    s.style("DoorGlass", transparency=0.6, material="Glass")
    s.mesh("Handle", CHROME, _rod((1.62, 2.5, zf - 0.22), (1.62, 4.7, zf - 0.22), 0.05, 8), material="Metal")
    for y in (2.7, 4.5):
        s.mesh("Handle", CHROME, _rod((1.62, y, zf), (1.62, y, zf - 0.22), 0.04, 6))
    return s


# ---------------------------------------------------------------------------------------------
# The sign hanging over the shop
# ---------------------------------------------------------------------------------------------


def hanging_sign(drop: float = 2.95) -> Sculpt:
    """A navy sign hanging over the shop (the origin at its middle), its top arched, a yellow
    border on both faces (anchors Front, toward -Z, and Back), hung from two eyelets on cables
    with turnbuckles `drop` up to ceiling roses."""
    s = Sculpt()
    top = [(3.2 - 6.4 * k / 16, 0.72 + 0.28 * math.sin(math.pi * k / 16)) for k in range(17)]
    outline = [(-3.2, -0.85), (3.2, -0.85)] + top
    board = Polygon(outline).buffer(-0.12, join_style=1).buffer(0.12, resolution=6)
    out = _coords(board)
    s.mesh("Sign", NAVY, _plate(out, -0.1, 0.1))
    band = board.difference(board.buffer(-0.16))
    holes = [list(i.coords)[:-1] for i in band.interiors]
    s.mesh("Trim", CHEESE, _plate(_coords(band), -0.13, -0.1, holes=holes))
    s.mesh("Trim", CHEESE, _plate(_coords(band), 0.1, 0.13, holes=holes))
    for x in (-2.6, 2.6):
        y_top = 0.72 + 0.28 * math.sin(math.pi * (3.2 - x) / 6.4)
        s.ring("Eyelets", CHROME, (x, y_top + 0.12, 0.0), 0.1, 0.03, R=rot_x(90), tol=0.006)
        s.mesh("Cables", (60, 62, 70), _rod((x, y_top + 0.22, 0.0), (x, drop + 0.85, 0.0), 0.025, 6))
        s.lathe("Cables", (60, 62, 70), [(0, 0), (0.06, 0), (0.06, 0.3), (0, 0.3)], at=(x, y_top + 0.7, 0.0), segments=8)
        s.lathe("Roses", CHROME, [(0, 0), (0.16, 0), (0.16, 0.04), (0.1, 0.08), (0, 0.08)], at=(x, drop + 0.85, 0.0), R=rot_x(180), segments=12)
    s.anchor("Front", (0, 0.0, -0.135), size=(5.6, 1.4))
    s.anchor("Back", (0, 0.0, 0.135), look=(0, 0, 1), size=(5.6, 1.4))
    return s


MODELS = {
    "PlushBin": plush_bin,
    "ShirtWall": shirt_wall,
    "PhotoBoard": photo_board,
    "FuseBox": fuse_box,
    "CheeseFridge": cheese_fridge,
    "HangingSign": hanging_sign,
}

