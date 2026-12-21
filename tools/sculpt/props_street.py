"""Outside the museum, sculpted: the getaway van, the cars parked along the street and the
town's only police car.

Every model stands on y = 0 and faces -Z unless its docstring says otherwise.
"""

from __future__ import annotations

import math

import numpy as np
from shapely.geometry import LineString, Polygon
from shapely.geometry import box as rect
from shapely.ops import unary_union

from csg import Solid, cylinder_mesh, extrude_mesh, rounded_prism, rounded_rect, sphere_mesh
from mesher import box_mesh, sweep_mesh
from model import Sculpt
from palette import BLACK, CHARCOAL, CHEESE, CHROME, ORANGE, RED, RIND, STEEL, WHITE
from props_gallery import GOLD
from props_merch import wedge_parts
from sdf import rot_x, rot_y, rot_z

VAN_PAINT = (250, 244, 228)
TYRE = (40, 40, 46)
GLASS_TINT = (120, 160, 190)
GLASS_DARK = (52, 62, 80)
SEAT = (150, 40, 44)
HEADLAMP = (255, 240, 205)
AMBER = (255, 160, 40)
TAIL = (230, 30, 36)
DICE = (240, 120, 160)

SIDE = rot_y(-90)  # a side-view outline (z, y) -> world (z, y); its depth runs along world -x


# ------------------------------------------------------------------ helpers


def _outline(poly):
    """The outer ring and holes of a shapely polygon (its biggest piece), as point lists."""
    if poly.geom_type != "Polygon":
        poly = max(poly.geoms, key=lambda g: g.area)
    ring = [tuple(p) for p in list(poly.exterior.coords)[:-1]]
    holes = [[tuple(p) for p in list(i.coords)[:-1]] for i in poly.interiors]
    return ring, holes


def _soft(points, r: float, quad: int = 4) -> Polygon:
    """A polygon with its corners rounded by r."""
    return Polygon(points).buffer(-r, join_style="mitre").buffer(r, quad_segs=quad)


def side_mesh(poly, x0: float, x1: float):
    """A side-view shape (shapely, in (z, y)) as a prism across world x from x0 to x1."""
    ring, holes = _outline(poly)
    return extrude_mesh(ring, -x1, -x0, holes=holes, R=SIDE)


def side_solid(poly, x0: float, x1: float) -> Solid:
    return Solid.of(side_mesh(poly, x0, x1))


def plate_frame(origin, right, up):
    """A rotation whose local x runs along `right`, y along `up` and z into the surface."""
    r = np.asarray(right, dtype=np.float64)
    u = np.asarray(up, dtype=np.float64)
    r /= np.linalg.norm(r)
    u /= np.linalg.norm(u)
    return np.stack([r, u, np.cross(r, u)], axis=1), np.asarray(origin, dtype=np.float64)


def ring_outline(hx, hy, r, grow, n=5, cx=0.0, cy=0.0):
    """A rounded-rectangle ring: (outline, [hole]) grown by `grow` round a hx-by-hy opening."""
    return rounded_rect(hx + grow, hy + grow, r + grow, n, cx, cy), [rounded_rect(hx, hy, r, n, cx, cy)]


def drip_band(z0: float, z1: float, top: float, base: float, seed: int, longest: float = 1.0) -> Polygon:
    """A band of melted cheese from `top` down to `base`, with drips hanging below it (in a
    side view, (z, y))."""
    rng = np.random.default_rng(seed)
    shapes = [rect(z0, base, z1, top)]
    z = z0 + rng.uniform(0.3, 0.6)
    while z < z1 - 0.4:
        w = rng.uniform(0.32, 0.6)
        length = rng.uniform(0.15, longest)
        shapes.append(LineString([(z, base + 0.1), (z, base - length + w / 2)]).buffer(w / 2, quad_segs=6))
        z += rng.uniform(0.6, 1.25)
    band = unary_union(shapes).buffer(0.14, quad_segs=5).buffer(-0.14, quad_segs=5)
    return band.intersection(rect(z0, base - 3, z1, top))


def tyre(s: Sculpt, centre, side: int, radius: float = 1.7, width: float = 1.15, rim_r: float = 1.02):
    """A chunky tyre with three tread grooves and a dished steel rim with five wheel nuts,
    turning about x; `side` is +1 for a wheel whose face looks along +x."""
    hw = width / 2
    R = rot_z(-90) if side > 0 else rot_z(90)  # the lathe's axis (y) -> world +x or -x
    prof = [(rim_r - 0.04, -hw + 0.08), (radius - 0.28, -hw), (radius - 0.08, -hw + 0.1), (radius, -hw + 0.3)]
    for g in (-0.22, 0.0, 0.22):  # tread grooves
        prof += [(radius, g - 0.07), (radius - 0.06, g - 0.04), (radius - 0.06, g + 0.04), (radius, g + 0.07)]
    prof += [(radius, hw - 0.3), (radius - 0.08, hw - 0.1), (radius - 0.28, hw), (rim_r - 0.04, hw - 0.08), (rim_r - 0.04, -hw + 0.08)]
    s.lathe("Tyres", TYRE, prof, at=tuple(centre), R=R, segments=40, crease=30.0)
    rim = [(0, -hw + 0.2), (rim_r, -hw + 0.2), (rim_r, hw - 0.14), (rim_r + 0.03, hw - 0.06), (rim_r - 0.05, hw - 0.02),
           (rim_r - 0.12, hw - 0.1), (rim_r * 0.62, hw - 0.2), (rim_r * 0.42, hw - 0.12), (rim_r * 0.36, hw + 0.02),
           (rim_r * 0.2, hw + 0.06), (0, hw + 0.07)]
    s.lathe("Rims", CHROME, rim, at=tuple(centre), R=R, segments=32, crease=30.0, reflectance=0.25)
    axis = np.array([float(side), 0.0, 0.0])
    up = np.array([0.0, 1.0, 0.0])
    fwd = np.cross(axis, up)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        p = np.asarray(centre) + axis * (hw - 0.14) + (up * math.cos(a) + fwd * math.sin(a)) * rim_r * 0.52
        s.lathe("Nuts", STEEL, [(0, 0), (0.08, 0), (0.08, 0.1), (0.05, 0.13), (0, 0.13)], at=tuple(p), R=R, segments=6, reflectance=0.2)


WEDGE_TIP = 0.16  # how tall the blunt tip of a cartoon wedge is


def cartoon_wedge(length: float, height: float, width: float, seed: int = 0, at=(0.0, 0.0, 0.0), holes: int = 12):
    """The classic cartoon cheese: a wedge standing on its base, its tip toward -Z and its
    sloping top rising to a rind at the back, with round holes bitten into both sides and the
    slope. Returns (cheese, rind) meshes, moved to `at` (the middle of the base)."""
    L, H, W = length, height, width
    outline = [(-L / 2, 0.0), (L / 2, 0.0), (L / 2, H), (-L / 2, WEDGE_TIP)]
    t = np.asarray(at, dtype=np.float64)
    wedge = rounded_prism(outline, -W / 2, W / 2, 0.1, R=SIDE, t=t, segments=10)
    rng = np.random.default_rng(seed)
    spheres = []
    for k in range(holes):
        r = rng.uniform(0.16, 0.42) * min(1.0, H / 2.5)
        z = rng.uniform(-L / 2 + 0.9, L / 2 - 0.35)
        top = WEDGE_TIP + (z + L / 2) / L * (H - WEDGE_TIP)
        if k % 4 == 3:  # a crater in the slope
            n = np.array([0.0, L, -(H - WEDGE_TIP)])
            n /= np.linalg.norm(n)
            x = rng.uniform(-W / 2 + 0.3, W / 2 - 0.3)
            c = np.array([x, top, z]) + n * r * 0.35
        else:
            sx = 1.0 if k % 2 == 0 else -1.0
            y = rng.uniform(0.3, max(0.35, top - 0.3))
            c = np.array([sx * (W / 2 + r * 0.35), y, z])
        spheres.append((tuple(c + t), r))
    bites = Solid.union_all([Solid.of(sphere_mesh(c, r, tol=0.006)) for c, r in spheres])
    back = Solid.of(box_mesh(t + np.array([0.0, H / 2, L / 2]), np.array([W, H, 0.14]), 0.0))
    return ((wedge - back) - bites).mesh(), ((wedge & back) - bites).mesh()


# ------------------------------------------------------------------ the getaway van

# the van's side view (z, y): a short nose and hood, a raked windscreen, then one long box
VAN_BODY = [(-7.2, 1.35), (-7.2, 3.9), (-6.85, 4.55), (-5.3, 4.8), (-4.05, 7.55), (-3.6, 8.05), (8.15, 8.05), (8.45, 7.7), (8.45, 1.35)]
VAN_HALF_W = 3.5
VAN_ROOF_SPLIT = 7.3  # the melted-cheese roof starts here
VAN_WHEELS = (-4.75, 4.9)
REAR_WIN_Y = 5.92
WHEEL_Y = 1.7


def _van_windscreen_frame():
    """The windscreen's plane: (R, centre, half length along the slope)."""
    d = np.array([0.0, VAN_BODY[3][1], VAN_BODY[3][0]])  # (x, y, z) at the bottom of the screen
    e = np.array([0.0, VAN_BODY[4][1], VAN_BODY[4][0]])
    u = np.array([0.0, e[1] - d[1], e[2] - d[2]])
    u /= np.linalg.norm(u)
    y0, y1 = 5.05, 7.18
    a = d + u * (y0 - d[1]) / u[1]
    b = d + u * (y1 - d[1]) / u[1]
    centre = np.array([0.0, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2])
    R, _ = plate_frame(centre, (1, 0, 0), u)
    return R, centre, float(np.linalg.norm(b - a)) / 2


def getaway_van() -> Sculpt:
    """The crew's getaway van: a chunky cream delivery van with a melted-cheese roof dripping
    down its sides, real windows with a cab inside (seats, steering wheel, fuzzy dice), round
    headlights, chrome wheels, and a giant cheese wedge strapped to the roof rack. About 16.6
    long, 7 wide (8.6 at the mirrors) and 10.6 tall to the top of the cheese. Anchors: SideR,
    SideL (the lettering), PlateFront, PlateBack, Sticker, HeadlightR, HeadlightL."""
    s = Sculpt()
    hw = VAN_HALF_W
    body = rounded_prism(VAN_BODY, -hw, hw, 0.45, R=SIDE, segments=20)

    # wheel arches, and the cab: a hollow behind the windscreen and the front side windows
    arches = Solid.union_all([Solid.of(cylinder_mesh((-5, WHEEL_Y, z), (5, WHEEL_Y, z), 2.1, segments=40)) for z in VAN_WHEELS])
    cab = side_solid(Polygon([(-5.0, 4.0), (-5.0, 4.55), (-3.82, 7.45), (-3.45, 7.72), (-0.6, 7.72), (-0.6, 4.0)]), -3.12, 3.12)
    Rw, cw, half_len = _van_windscreen_frame()
    screen_hole = rounded_rect(2.9, half_len, 0.35, 5)
    windscreen_cut = Solid.of(extrude_mesh(screen_hole, -0.8, 0.8, R=Rw, t=cw))
    quarter = _soft([(-4.6, 5.05), (-2.85, 5.05), (-2.85, 7.08), (-3.64, 7.08)], 0.22)
    door_win = _soft([(-2.35, 5.05), (-0.95, 5.05), (-0.95, 7.08), (-2.35, 7.08)], 0.22)
    side_cuts = []
    for sx in (-1, 1):
        x0, x1 = (2.95, 3.9) if sx > 0 else (-3.9, -2.95)
        for win in (quarter, door_win):
            side_cuts.append(side_solid(win, x0, x1))
    # the rear doors' windows are shallow recesses with dark glass
    rear_wins = [rounded_rect(1.12, 0.74, 0.25, 5, cx, REAR_WIN_Y) for cx in (-1.5, 1.5)]
    rear_cuts = [Solid.of(extrude_mesh(w, 8.32, 8.8)) for w in rear_wins]
    shell = body - Solid.union_all([arches, cab, windscreen_cut] + side_cuts + rear_cuts)

    # paint: cream below, melted cheese above
    roof_box = Solid.of(box_mesh(np.array([0.0, VAN_ROOF_SPLIT + 2.0, 0.6]), np.array([4.0, 2.0, 9.0]), 0.0))
    s.mesh("Paint", VAN_PAINT, (shell - roof_box).mesh())
    s.mesh("Cheese", CHEESE, (shell & roof_box).mesh())
    # the drips down each side
    drips = drip_band(-0.55, 7.98, 7.5, VAN_ROOF_SPLIT, seed=4, longest=1.05)
    drips_back = drip_band(-2.95, 2.95, 7.45, VAN_ROOF_SPLIT, seed=9, longest=0.42)
    for sx in (-1, 1):
        s.mesh("Cheese", CHEESE, side_mesh(drips, hw - 0.01, hw + 0.025) if sx > 0 else side_mesh(drips, -hw - 0.025, -hw + 0.01))
    ring, holes = _outline(drips_back)
    s.mesh("Cheese", CHEESE, extrude_mesh(ring, 8.44, 8.475, holes=holes))
    # a red pinstripe along each flank and across the back
    for sx in (-1, 1):
        stripe = rect(-2.5, 4.25, 8.0, 4.37)
        s.mesh("Stripe", RED, side_mesh(stripe, hw - 0.01, hw + 0.02) if sx > 0 else side_mesh(stripe, -hw - 0.02, -hw + 0.01))

    # glass: the windscreen and the cab's side windows are clear, the rear ones dark
    s.mesh("Glass", GLASS_TINT, extrude_mesh(rounded_rect(2.96, half_len + 0.06, 0.4, 5), 0.1, 0.13, R=Rw, t=cw))
    ring, holes = ring_outline(2.9, half_len, 0.35, 0.1)
    s.mesh("Seals", BLACK, extrude_mesh(ring, -0.03, 0.04, holes=holes, R=Rw, t=cw))
    for sx in (-1, 1):
        for win in (quarter, door_win):
            grown = win.buffer(0.06, quad_segs=4)
            seal = win.buffer(0.1, quad_segs=4).difference(win)
            if sx > 0:
                s.mesh("Glass", GLASS_TINT, side_mesh(grown, hw - 0.13, hw - 0.1))
                s.mesh("Seals", BLACK, side_mesh(seal, hw - 0.03, hw + 0.035))
            else:
                s.mesh("Glass", GLASS_TINT, side_mesh(grown, -hw + 0.1, -hw + 0.13))
                s.mesh("Seals", BLACK, side_mesh(seal, -hw - 0.035, -hw + 0.03))
    s.style("Glass", transparency=0.45, material="Glass", reflectance=0.2)
    for cx in (-1.5, 1.5):
        s.mesh("GlassDark", GLASS_DARK, extrude_mesh(rounded_rect(1.16, 0.78, 0.28, 5, cx, REAR_WIN_Y), 8.34, 8.37))
        ring, holes = ring_outline(1.12, 0.74, 0.25, 0.1, cx=cx, cy=REAR_WIN_Y)
        s.mesh("Seals", BLACK, extrude_mesh(ring, 8.42, 8.49, holes=holes))
    s.style("GlassDark", reflectance=0.35)

    # inside the cab
    s.box("Interior", CHARCOAL, (0, 4.55, -4.55), (3.06, 0.38, 0.45), 0.15, tol=0.01)  # dashboard
    s.box("Interior", CHARCOAL, (0, 4.03, -2.8), (3.08, 0.03, 2.2), 0.0)  # floor mat
    s.box("Interior", CHARCOAL, (0, 5.86, -0.64), (3.08, 1.86, 0.04), 0.0)  # bulkhead
    for gx in (-1.95, -1.15):
        s.cyl("Gauges", WHITE, (gx, 5.0, -4.25), (gx, 4.93, -4.14), 0.2, r=0.02, tol=0.01)
    wheel_c = np.array([-1.55, 5.5, -3.85])
    tilt = rot_x(60)
    s.ring("Interior", CHARCOAL, tuple(wheel_c), 0.6, 0.07, R=tilt, tol=0.01)
    axis = tilt @ np.array([0.0, 1.0, 0.0])
    s.cyl("Interior", CHARCOAL, tuple(wheel_c - axis * 0.95), tuple(wheel_c), 0.09, r=0.0, tol=0.02)
    for k in range(3):
        a = math.radians(90 + k * 120)
        spoke = tilt @ np.array([math.cos(a) * 0.56, 0.0, math.sin(a) * 0.56])
        s.cyl("Interior", CHARCOAL, tuple(wheel_c), tuple(wheel_c + spoke), 0.05, r=0.0, tol=0.02)
    for sx in (-1.55, 1.55):
        s.box("Seats", SEAT, (sx, 4.55, -2.1), (0.85, 0.28, 0.8), 0.18, tol=0.01)
        s.box("Seats", SEAT, (sx, 5.75, -1.35), (0.85, 1.05, 0.2), 0.18, R=rot_x(-12), tol=0.01)
        s.box("Seats", SEAT, (sx, 7.0, -1.2), (0.45, 0.25, 0.15), 0.1, R=rot_x(-12), tol=0.01)
        s.box("Interior", CHARCOAL, (sx, 4.15, -2.1), (0.6, 0.15, 0.6), 0.0)
    # fuzzy dice hanging from the top of the windscreen
    s.rope("Interior", BLACK, [(0.5, 7.35, -3.75), (0.5, 6.9, -3.75), (0.42, 6.6, -3.75)], 0.012, sides=4, samples=2)
    s.rope("Interior", BLACK, [(0.5, 6.9, -3.75), (0.62, 6.5, -3.75)], 0.012, sides=4, samples=1)
    s.box("Dice", DICE, (0.4, 6.45, -3.75), (0.14, 0.14, 0.14), 0.06, R=rot_y(20) @ rot_z(12), tol=0.01)
    s.box("Dice", DICE, (0.66, 6.34, -3.72), (0.14, 0.14, 0.14), 0.06, R=rot_y(-30) @ rot_x(15), tol=0.01)

    # wheels, arch lips and the underbody
    for z in VAN_WHEELS:
        for sx in (-1, 1):
            tyre(s, (sx * 2.98, WHEEL_Y, z), sx)
            lip = rot_z(-90) if sx > 0 else rot_z(90)
            s.ring("Stripe", RED, (sx * (hw - 0.02), WHEEL_Y, z), 2.18, 0.17, R=lip, tol=0.01, arc=(79.0, 281.0) if sx > 0 else (-101.0, 101.0))
    s.box("Underbody", BLACK, (0, 1.12, 0.6), (2.3, 0.3, 6.9), 0.05, tol=0.02)
    s.cyl("Chrome", CHROME, (2.0, 0.85, 7.3), (2.0, 0.85, 8.95), 0.17, r=0.03, tol=0.01, reflectance=0.3)
    s.cyl("Underbody", BLACK, (2.0, 0.85, 8.9), (2.0, 0.85, 8.97), 0.12, r=0.0, tol=0.01)

    # front: grille, round headlights, indicators, bumper, plate and a gold cheese on the hood
    zf = VAN_BODY[0][0]
    ring, holes = ring_outline(1.4, 0.6, 0.22, 0.13, cy=2.8)
    s.mesh("Chrome", CHROME, extrude_mesh(ring, zf - 0.09, zf + 0.05, holes=holes), reflectance=0.3)
    s.mesh("Grille", BLACK, extrude_mesh(rounded_rect(1.42, 0.62, 0.22, 5, 0.0, 2.8), zf - 0.03, zf + 0.05))
    for y in (2.4, 2.67, 2.94, 3.21):
        s.cyl("Chrome", CHROME, (-1.36, y, zf - 0.06), (1.36, y, zf - 0.06), 0.05, r=0.02, tol=0.01, reflectance=0.3)
    front = rot_x(-90)  # lathe "up" -> -Z
    for sx in (-1, 1):
        c = (sx * 2.35, 2.95, zf)
        s.lathe("Chrome", CHROME, [(0.47, -0.05), (0.64, -0.05), (0.66, 0.06), (0.6, 0.17), (0.5, 0.17), (0.47, 0.1), (0.47, -0.05)], at=c, R=front, segments=28, reflectance=0.3)
        s.lathe("Headlights", HEADLAMP, [(0, 0.0), (0.49, 0.0), (0.49, 0.07), (0.36, 0.15), (0, 0.17)], at=c, R=front, segments=28)
        s.anchor("HeadlightR" if sx > 0 else "HeadlightL", (sx * 2.35, 2.95, zf - 0.2), size=(0.9, 0.9))
        s.box("Indicators", AMBER, (sx * 2.35, 2.07, zf - 0.04), (0.34, 0.12, 0.06), 0.05, tol=0.01)
    s.style("Headlights", material="Neon")
    s.style("Indicators", material="Neon")
    s.box("Bumpers", CHARCOAL, (0, 1.5, zf - 0.22), (3.72, 0.38, 0.32), 0.22, tol=0.01)
    s.box("Plates", WHITE, (0, 1.5, zf - 0.56), (1.0, 0.28, 0.025), 0.02, tol=0.02)
    s.anchor("PlateFront", (0, 1.5, zf - 0.59), size=(1.9, 0.5))
    cheese, rind = wedge_parts(0.55, 0.26, seed=7, holes=3, at=(0.0, 4.6, -6.25), yaw=90)
    s.mesh("Gold", GOLD, cheese)
    s.mesh("Gold", GOLD, rind)
    s.style("Gold", material="Foil", reflectance=0.3)

    # mirrors on arms from the windscreen pillars
    for sx in (-1, 1):
        s.rope("Mirrors", CHARCOAL, [(sx * 3.4, 5.05, -4.95), (sx * 3.9, 5.2, -4.95), (sx * 4.2, 5.45, -4.95)], 0.07, sides=8, samples=3)
        s.box("Mirrors", CHARCOAL, (sx * 4.3, 5.85, -4.95), (0.13, 0.52, 0.34), 0.11, tol=0.01)
        s.box("Chrome", CHROME, (sx * 4.3, 5.85, -4.6), (0.09, 0.44, 0.02), 0.02, tol=0.02, reflectance=0.6)

    # doors: panel lines, handles and hinges
    seam = 0.035
    for sx in (-1, 1):
        x = sx * (hw + 0.005)
        door = rounded_rect(0.9, 2.82, 0.3, 4, -1.65, 4.43)
        pts = [(x, y, z) for (z, y) in door] + [(x, door[0][1], door[0][0])]
        s.mesh("Trim", CHARCOAL, sweep_mesh(pts, seam, sides=4, samples=1, caps=False))
        s.box("Chrome", CHROME, (sx * (hw + 0.02), 4.7, -1.05), (0.05, 0.09, 0.3), 0.04, tol=0.02, reflectance=0.3)
    zb = VAN_BODY[-1][0]
    back = rounded_rect(2.92, 2.85, 0.3, 4, 0.0, 4.62)
    s.mesh("Trim", CHARCOAL, sweep_mesh([(x, y, zb + 0.005) for (x, y) in back] + [(back[0][0], back[0][1], zb + 0.005)], seam, sides=4, samples=1, caps=False))
    s.cyl("Trim", CHARCOAL, (0, 1.78, zb + 0.005), (0, 7.47, zb + 0.005), seam, r=0.0, tol=0.02)
    for sx in (-1, 1):
        s.box("Chrome", CHROME, (sx * 0.36, 4.3, zb + 0.06), (0.07, 0.38, 0.06), 0.04, tol=0.02, reflectance=0.3)
        for y in (4.9, 6.9):
            s.box("Trim", CHARCOAL, (sx * 2.98, y, zb + 0.04), (0.12, 0.22, 0.05), 0.03, tol=0.02)
        # tail lights: red, amber and a white reversing light in a chrome surround
        tx = sx * 2.5
        s.box("Chrome", CHROME, (tx, 3.1, zb + 0.03), (0.32, 1.1, 0.04), 0.08, tol=0.01, reflectance=0.3)
        s.box("TailLights", TAIL, (tx, 3.55, zb + 0.07), (0.25, 0.58, 0.04), 0.06, tol=0.01)
        s.box("Indicators", AMBER, (tx, 2.6, zb + 0.07), (0.25, 0.27, 0.04), 0.06, tol=0.01)
        s.box("Reverse", WHITE, (tx, 2.18, zb + 0.07), (0.25, 0.1, 0.04), 0.04, tol=0.01)
    s.style("TailLights", material="Neon")
    s.box("Bumpers", CHARCOAL, (0, 1.55, zb + 0.22), (3.72, 0.4, 0.32), 0.2, tol=0.01)
    s.box("Steel", STEEL, (0, 1.97, zb + 0.3), (1.2, 0.04, 0.26), 0.02, tol=0.02, reflectance=0.15)
    for k in range(6):
        s.box("Steel", STEEL, (-1.0 + k * 0.4, 2.02, zb + 0.3), (0.05, 0.03, 0.24), 0.02, tol=0.02, reflectance=0.15)
    s.box("Plates", WHITE, (0, 1.55, zb + 0.56), (1.0, 0.28, 0.025), 0.02, tol=0.02)
    s.anchor("PlateBack", (0, 1.55, zb + 0.59), look=(0, 0, 1), size=(1.9, 0.5))
    s.box("Plates", WHITE, (-1.5, 4.75, zb + 0.03), (0.95, 0.42, 0.02), 0.05, tol=0.02)
    s.anchor("Sticker", (-1.5, 4.75, zb + 0.06), look=(0, 0, 1), size=(1.8, 0.8))

    # the lettering on the flanks
    s.anchor("SideR", (hw + 0.03, 5.3, 3.75), look=(1, 0, 0), size=(7.6, 2.0))
    s.anchor("SideL", (-hw - 0.03, 5.3, 3.75), look=(-1, 0, 0), size=(7.6, 2.0))

    # the roof rack and its giant cheese, strapped down
    for sx in (-1, 1):
        s.rope("Rack", CHARCOAL, [(sx * 2.6, 8.5, -2.7), (sx * 2.6, 8.5, 7.7)], 0.09, sides=8, samples=1)
        for z in (-2.5, 2.6, 7.5):
            s.box("Rack", CHARCOAL, (sx * 2.6, 8.25, z), (0.12, 0.25, 0.18), 0.04, tol=0.02)
    for z in (-1.4, 3.0, 7.0):
        s.rope("Rack", CHARCOAL, [(-2.6, 8.5, z), (2.6, 8.5, z)], 0.08, sides=8, samples=1)
    wz, wy, wl, wh, ww = 3.1, 8.6, 5.2, 2.5, 2.6
    cheese, rind = cartoon_wedge(wl, wh, ww, seed=11, at=(0.0, wy, wz))
    s.mesh("RoofCheese", CHEESE, cheese)
    s.mesh("RoofRind", RIND, rind)
    slope = math.degrees(math.atan2(wh - WEDGE_TIP, wl))
    for z in (2.0, 4.4):
        top = wy + WEDGE_TIP + (z - (wz - wl / 2)) / wl * (wh - WEDGE_TIP)
        s.box("Straps", ORANGE, (0, top + 0.02, z), (ww / 2 + 0.06, 0.03, 0.16), 0.0, R=rot_x(-slope))
        for sx in (-1, 1):
            s.box("Straps", ORANGE, (sx * (ww / 2 + 0.03), (wy - 0.12 + top) / 2, z), (0.03, (top - wy + 0.12) / 2, 0.16), 0.0)
        s.box("Steel", STEEL, (ww / 2 + 0.09, wy + 0.55, z), (0.07, 0.22, 0.21), 0.04, tol=0.02, reflectance=0.15)
    return s


# ------------------------------------------------------------------ parked cars

CAR_PAINT = (214, 90, 70)  # recoloured per car in the game (the Paint part)
POLICE_NAVY = (38, 52, 92)
CAR_LOWER = [(-5.45, 1.0), (-5.5, 2.95), (-5.15, 3.25), (4.95, 3.32), (5.5, 2.9), (5.45, 1.0)]
CAR_CABIN = [(-2.75, 2.9), (-1.05, 5.25), (3.5, 5.3), (4.65, 2.9)]
CAR_HALF_W, CAB_HALF_W = 2.7, 2.3
CAR_WHEELS = (-3.45, 3.4)
CAR_WHEEL_Y = 1.25
HEADLAMP_OFF = (226, 232, 238)
TAIL_OFF = (200, 40, 44)


def _slope_frame(p0, p1, y0: float, y1: float):
    """A window on the sloping face through the side-view points p0 -> p1 (z, y), from height
    y0 to y1: (R, centre, half length along the slope), R's local z pointing into the car."""
    a = np.array([0.0, p0[1], p0[0]])
    b = np.array([0.0, p1[1], p1[0]])
    u = b - a
    u /= np.linalg.norm(u)
    if u[1] < 0:
        u = -u
    lo = a + u * (y0 - a[1]) / u[1]
    hi = a + u * (y1 - a[1]) / u[1]
    R, _ = plate_frame(lo, (1, 0, 0), u)
    if R[:, 2] @ np.array([0.0, 1.0, 0.0]) > 0:  # make local z point into the car
        R = np.stack([-R[:, 0], R[:, 1], -R[:, 2]], axis=1)
    return R, (lo + hi) / 2, float(np.linalg.norm(hi - lo)) / 2


def hatchback(police: bool = False):
    """A little round-nosed hatchback parked along the street (its Paint part is recoloured per
    car): round headlights like eyes, a grinning grille, chrome bumpers and chunky wheels.
    11 long, 5.4 wide, 5.3 tall. Its lamps are off. Anchors PlateBack, PlateFront; the police
    car adds DoorR and DoorL (for POLICE), a light bar and a note on the roof (anchor Note)."""

    def build() -> Sculpt:
        s = Sculpt()
        lower = rounded_prism(CAR_LOWER, -CAR_HALF_W, CAR_HALF_W, 0.6, R=SIDE, segments=16)
        cabin = rounded_prism(CAR_CABIN, -CAB_HALF_W, CAB_HALF_W, 0.5, R=SIDE, segments=16)
        arches = Solid.union_all([Solid.of(cylinder_mesh((-4, CAR_WHEEL_Y, z), (4, CAR_WHEEL_Y, z), 1.55, segments=36)) for z in CAR_WHEELS])
        body = (lower + cabin) - arches

        # windows: shallow recesses with dark glass in them
        cuts, glass = [], []
        for p0, p1, hx, y0, y1 in ((CAR_CABIN[0], CAR_CABIN[1], 1.55, 3.5, 4.82), (CAR_CABIN[3], CAR_CABIN[2], 1.5, 3.55, 4.82)):
            R, c, hl = _slope_frame(p0, p1, y0, y1)
            hole = rounded_rect(hx, hl, 0.28, 5)
            cuts.append(Solid.of(extrude_mesh(hole, -0.6, 0.07, R=R, t=c)))
            glass.append(extrude_mesh(rounded_rect(hx + 0.04, hl + 0.04, 0.3, 5), 0.05, 0.08, R=R, t=c))
        front_win = _soft([(-1.62, 3.52), (0.92, 3.52), (0.92, 4.7), (-0.82, 4.7)], 0.18)
        back_win = _soft([(1.3, 3.52), (3.68, 3.52), (3.17, 4.7), (1.3, 4.7)], 0.18)
        for win in (front_win, back_win):
            for sx in (-1, 1):
                w = CAB_HALF_W
                if sx > 0:
                    cuts.append(side_solid(win, w - 0.07, w + 0.6))
                    glass.append(side_mesh(win.buffer(0.04, quad_segs=3), w - 0.09, w - 0.06))
                else:
                    cuts.append(side_solid(win, -w - 0.6, -w + 0.07))
                    glass.append(side_mesh(win.buffer(0.04, quad_segs=3), -w + 0.06, -w + 0.09))
        body = body - Solid.union_all(cuts)
        if police:
            # navy bonnet and doors over white
            bonnet = Solid.of(box_mesh(np.array([0.0, 4.5, -5.5]), np.array([3.0, 1.62, 2.7]), 0.0))
            doors = Solid.of(box_mesh(np.array([0.0, 2.3, 0.25]), np.array([3.0, 0.72, 2.65]), 0.0))
            navy = Solid.union_all([bonnet, doors])
            s.mesh("Paint", WHITE, (body - navy).mesh())
            s.mesh("Livery", POLICE_NAVY, (body & navy).mesh())
        else:
            s.mesh("Paint", CAR_PAINT, body.mesh())
        for g in glass:
            s.mesh("Glass", GLASS_DARK, g)
        s.style("Glass", reflectance=0.35)

        # wheels
        for z in CAR_WHEELS:
            for sx in (-1, 1):
                tyre(s, (sx * 2.3, CAR_WHEEL_Y, z), sx, radius=1.25, width=0.95, rim_r=0.74)
        s.box("Underbody", BLACK, (0, 0.95, 0.0), (2.0, 0.25, 4.4), 0.05, tol=0.02)

        # front: round headlights like eyes, a grinning grille, the bumper
        zf = CAR_LOWER[0][0] - 0.03
        front = rot_x(-90)
        for sx in (-1, 1):
            c = (sx * 1.82, 2.28, zf)
            s.lathe("Chrome", CHROME, [(0.4, -0.08), (0.53, -0.08), (0.55, 0.04), (0.5, 0.13), (0.42, 0.13), (0.4, 0.07), (0.4, -0.08)], at=c, R=front, segments=24, reflectance=0.3)
            s.lathe("Headlights", HEADLAMP_OFF, [(0, -0.05), (0.42, -0.05), (0.42, 0.04), (0.3, 0.11), (0, 0.13)], at=c, R=front, segments=24, reflectance=0.4)
            s.box("Indicators", AMBER, (sx * 1.82, 1.58, zf - 0.02), (0.25, 0.08, 0.05), 0.03, tol=0.01)
        grin = []
        for k in range(17):
            a = math.radians(205 + 130 * k / 16)
            grin.append((1.05 * math.cos(a), 2.55 + 0.75 * math.sin(a)))
        for k in range(17):
            a = math.radians(335 - 130 * k / 16)
            grin.append((0.92 * math.cos(a), 2.68 + 0.52 * math.sin(a)))
        s.mesh("Grille", BLACK, extrude_mesh(grin, zf - 0.04, zf + 0.2))
        bumper = CHARCOAL if police else CHROME
        s.box("Bumpers", bumper, (0, 1.22, -5.55), (2.78, 0.26, 0.26), 0.2, tol=0.01, reflectance=0.25)
        s.box("Plates", WHITE, (0, 1.22, -5.83), (0.85, 0.22, 0.02), 0.02, tol=0.02)
        s.anchor("PlateFront", (0, 1.22, -5.86), size=(1.6, 0.4))

        # back: tail lights, bumper, plate
        zb = CAR_LOWER[-1][0] + 0.03
        for sx in (-1, 1):
            s.box("TailLights", TAIL_OFF, (sx * 1.95, 2.35, zb), (0.42, 0.28, 0.06), 0.08, tol=0.01, reflectance=0.2)
            s.box("Reverse", WHITE, (sx * 1.95, 1.95, zb), (0.3, 0.08, 0.05), 0.03, tol=0.01)
        s.box("Bumpers", bumper, (0, 1.22, 5.55), (2.78, 0.26, 0.26), 0.2, tol=0.01, reflectance=0.25)
        s.box("Plates", WHITE, (0, 1.95, zb + 0.01), (0.85, 0.22, 0.03), 0.02, tol=0.02)
        s.anchor("PlateBack", (0, 1.95, zb + 0.05), look=(0, 0, 1), size=(1.6, 0.4))

        # mirrors, door seams and handles
        for sx in (-1, 1):
            s.rope("Mirrors", CHARCOAL, [(sx * 2.25, 3.6, -1.75), (sx * 2.72, 3.72, -1.75)], 0.06, sides=8, samples=1)
            s.box("Mirrors", CHARCOAL, (sx * 2.88, 3.85, -1.75), (0.22, 0.24, 0.12), 0.09, tol=0.01)
            x = sx * (CAR_HALF_W + 0.003)
            for z in (-1.85, 1.12):
                s.rope("Seams", CHARCOAL, [(x, 1.62, z), (x, 3.05, z)], 0.025, sides=4, samples=1)
            s.box("Chrome", CHROME, (sx * 2.72, 2.9, 0.72), (0.04, 0.07, 0.25), 0.03, tol=0.02, reflectance=0.3)

        if police:
            # the light bar, the POLICE doors and the note on the roof
            s.box("BarBase", CHARCOAL, (0, 5.36, 0.9), (1.6, 0.08, 0.5), 0.05, tol=0.01)
            for sx in (-1, 1):
                s.box("LightRed" if sx < 0 else "LightBlue", (230, 40, 40) if sx < 0 else (40, 90, 230), (sx * 0.8, 5.66, 0.9), (0.72, 0.24, 0.42), 0.16, tol=0.01)
            s.box("BarBase", CHARCOAL, (0, 5.66, 0.9), (0.08, 0.26, 0.44), 0.02, tol=0.02)
            s.style("LightRed", transparency=0.15, reflectance=0.2)
            s.style("LightBlue", transparency=0.15, reflectance=0.2)
            s.anchor("DoorR", (CAR_HALF_W + 0.02, 2.3, 0.25), look=(1, 0, 0), size=(3.4, 0.95))
            s.anchor("DoorL", (-CAR_HALF_W - 0.02, 2.3, 0.25), look=(-1, 0, 0), size=(3.4, 0.95))
            s.box("Note", (252, 214, 60), (0.0, 5.31, 2.6), (0.7, 0.01, 0.45), 0.0, R=rot_y(8))
            s.anchor("Note", (0.0, 5.33, 2.6), look=(0, 1, 0), up=tuple(rot_y(8) @ np.array([0.0, 0.0, -1.0])), size=(1.3, 0.8))
        return s

    return build

MODELS = {
    "GetawayVan": getaway_van,
    "Hatchback": hatchback(False),
    "PoliceCar": hatchback(True),
}
