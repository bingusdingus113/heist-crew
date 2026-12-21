"""The Big Cheese Museum's three guards, sculpted: Gary, Barry and Larry.

Each guard is built from smooth shapes blended together (no boxes or balls stacked up), split
into one part per colour: skin, shirt, trousers, cap, shoes and so on. The pose, face and build
come from the Spec at the bottom of this file. Coordinates: feet at y = 0, facing -Z, the guard's
own right hand on +X, all in studs.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from kit import (
    smax,
    axis_to,
    back_z,
    exit_point,
    flip_x,
    front_z,
    hand,
    hand_point,
    on_surface,
    prism_xy,
    region,
    star,
    surface_hit,
)
from mesher import Part, Piece
from sdf import (
    F,
    Shape,
    blend,
    bumps,
    capsule,
    cone_frustum,
    cut,
    cylinder,
    displace,
    ellipsoid,
    frame,
    half_space,
    inflate,
    intersect,
    mirror_x,
    normalize,
    place,
    rot,
    rot_x,
    rot_y,
    rot_z,
    round_box,
    round_cone,
    slab,
    sphere,
    torus,
    tube,
    union,
    vec,
)

# ------------------------------------------------------------------ palette

SHIRT = (158, 190, 228)
NAVY = (40, 48, 82)
CAP = (34, 42, 74)
BLACK = (26, 26, 30)
SOLE = (64, 56, 50)
GOLD = (240, 190, 70)
BUTTON = (238, 238, 230)
WHITE = (250, 250, 246)
PUPIL = (24, 22, 28)
MOUTH = (110, 36, 42)
TONGUE = (232, 118, 126)
STEEL = (186, 192, 200)
TAG = (230, 230, 222)
RED_LIGHT = (255, 60, 50)


@dataclass
class Spec:
    name: str
    skin: tuple
    hair: tuple
    legs: float = 1.0  # leg length (1 is average)
    width: float = 1.0  # half the shoulder width
    torso: float = 1.0
    belly: float = 0.0  # 0: none; 1: round
    chest: float = 0.0  # pushes the chest out
    head: float = 0.9  # head radius
    head_long: float = 1.0  # stretches the head up and down
    jaw: float = 1.0  # jaw width
    nose: str = "round"  # round | long | bulb
    chin: str = "normal"  # normal | double
    mustache: str | None = None  # thin | bushy
    brows: str = "normal"  # normal | unibrow | bushy
    eyes: str = "open"  # open | sleepy
    mouth: str = "smile"  # smile | open | yawn | hidden
    look: tuple = (0.0, 0.0, -1.0)  # where the pupils point
    tie: bool = True
    pose: str = "stand"  # sandwich | flashlight | behindBack
    sideburns: float = 1.0


class Rig:
    def __init__(self, g: Spec):
        self.ankle = 0.36
        self.hip = 0.45 + 2.0 * g.legs
        self.knee = self.ankle + (self.hip - self.ankle) * 0.5
        self.waist = self.hip + 0.36
        self.sh = self.hip + 2.15 * g.torso
        self.R = g.head
        self.hc = self.sh + 0.3 + g.head * g.head_long * 0.92
        self.w = g.width
        self.hipx = 0.4 * min(max(g.width, 0.85), 1.2)
        self.cap = self.hc + 0.47 * g.head  # bottom of the cap band


class Sculpt:
    """Collects pieces into parts, one part per colour and material."""

    def __init__(self):
        self.parts: dict[str, Part] = {}
        self.anchors: dict[str, dict] = {}

    def add(self, part: str, color, shape: Shape, h=0.03, tris=None, density=220.0, material="SmoothPlastic", reflectance=0.0, frame=None):
        p = self.parts.get(part)
        if p is None:
            p = Part(part, tuple(int(c) for c in color), material, [], reflectance)
            self.parts[part] = p
        p.pieces.append(Piece(shape, h, tris, density, frame))

    def anchor(self, name: str, pos, look=(0, 0, -1), up=(0, 1, 0), size=None):
        a = {"pos": [float(x) for x in pos], "look": [float(x) for x in normalize(look)], "up": [float(x) for x in normalize(up)]}
        if size is not None:
            a["size"] = [float(x) for x in size]
        self.anchors[name] = a


# ------------------------------------------------------------------ body


def torso_shape(g: Spec, r: Rig) -> Shape:
    w = r.w
    shapes = [
        ellipsoid((0, r.hip + 0.05, 0.03), (w * 0.8, 0.52, 0.56)),
        ellipsoid((0, r.hip + 0.62, 0.02), (w * 0.8, 0.66, 0.55)),
        ellipsoid((0, r.sh - 0.5, 0.05 - 0.06 * g.chest), (w * 0.94, 0.68, 0.58 + 0.07 * g.chest)),
        capsule((-(w - 0.26), r.sh - 0.2, 0.05), ((w - 0.26), r.sh - 0.2, 0.05), 0.3),
    ]
    if g.belly > 0:
        b = g.belly
        shapes.append(ellipsoid((0, r.hip + 0.82, -0.06 - 0.22 * b), (min(0.92 * b, w * 0.9), 0.84 * b, 0.74 * b)))
    return blend(shapes, 0.3)


def neck_shape(r: Rig) -> Shape:
    return capsule((0, r.sh - 0.3, 0.07), (0, r.hc - 0.5 * r.R, 0.07), 0.3)


def leg_shapes(g: Spec, r: Rig):
    thigh = 0.36 + 0.1 * g.belly
    calf = 0.3 + 0.04 * g.belly
    out = []
    for sx in (-1, 1):
        x = sx * r.hipx
        hip = vec(x, r.hip, 0.02)
        knee = vec(x * 1.04, r.knee, -0.03)
        ankle = vec(x * 1.03, r.ankle + 0.02, 0.03)
        out.append(round_cone(hip, knee, thigh, calf))
        out.append(round_cone(knee, ankle, calf, 0.3))
    return out


def shoe_shape(x: float, toe_out: float):
    """One shoe on the ground at x (bottom at y = 0), turned out by toe_out degrees."""
    R = rot_y(toe_out)
    parts = [
        ellipsoid((0, 0.21, -0.36), (0.3, 0.23, 0.42)),
        ellipsoid((0, 0.24, 0.1), (0.27, 0.26, 0.28)),
        capsule((0, 0.3, 0.05), (0, 0.52, 0.05), 0.24),
    ]
    raw = blend(parts, 0.16)
    upper = intersect(raw, half_space((0, 0.07, 0), (0, -1, 0)), 0.03)
    sole = intersect(inflate(raw, 0.028), slab(1, 0.0, 0.11), 0.02)
    return place(upper, R, (x, 0, -0.06)), place(sole, R, (x, 0, -0.06))


def sleeve_shape(S, E, r_up: float):
    S, E = vec(S), vec(E)
    d = normalize(E - S)
    L = float(np.linalg.norm(E - S))
    end = S + d * L * 0.56
    sl = round_cone(S - d * 0.1, end + d * 0.12, r_up + 0.1, r_up + 0.085)
    sl = intersect(sl, half_space(end, d), 0.03)
    # hollow the opening a little so the arm looks like it comes out of the sleeve
    sl = cut(sl, round_cone(end - d * 0.09, end + d * 0.3, r_up + 0.025, r_up + 0.025), 0.02)
    hem = place(torus((0, 0, 0), r_up + 0.07, 0.03), axis_to(d), end - d * 0.035)
    return sl, hem


# ------------------------------------------------------------------ head


def head_shapes(g: Spec, r: Rig):
    R, L, hc = r.R, g.head_long, r.hc
    cranium = ellipsoid((0, hc + 0.05 * R, 0.03), (0.94 * R, 1.0 * R * L, 0.96 * R))
    parts = [
        cranium,
        ellipsoid((0, hc - 0.36 * R * L, -0.08 * R), (0.84 * R * g.jaw, 0.6 * R * L, 0.78 * R)),
        mirror_x(sphere((0.42 * R * g.jaw, hc - 0.24 * R * L, -0.46 * R), 0.38 * R)),
    ]
    if g.chin == "double":
        parts.append(ellipsoid((0, hc - 0.8 * R * L, -0.26 * R), (0.52 * R, 0.24 * R, 0.44 * R)))
    head = blend(parts, 0.22 * R)
    if g.nose == "long":
        nose = ellipsoid((0, hc - 0.14 * R, -0.98 * R), (0.15 * R, 0.3 * R, 0.19 * R), rot_x(18))
    elif g.nose == "bulb":
        nose = sphere((0, hc - 0.12 * R, -0.99 * R), 0.27 * R)
    else:
        nose = sphere((0, hc - 0.1 * R, -0.98 * R), 0.205 * R)
    head = blend([head, nose], 0.07)
    ear = ellipsoid((0.93 * R, hc - 0.03 * R, 0.06), (0.1, 0.23 * R, 0.16 * R), rot_y(-22))
    ear = cut(ear, ellipsoid((0.99 * R + 0.06, hc - 0.03 * R, 0.04), (0.06, 0.14 * R, 0.09 * R), rot_y(-22)), 0.03)
    head = blend([head, mirror_x(ear)], 0.05)
    head = blend([head, neck_shape(r)], 0.16)
    return head, cranium


def eye_layout(g: Spec, r: Rig, head: Shape):
    R, hc = r.R, r.hc
    ex, ey = 0.34 * R, hc + 0.07 * R
    out = []
    for sx in (1, -1):
        x = sx * ex
        zf = front_z(head, x, ey)
        c = vec(x, ey, zf + 0.06 * R)
        out.append((sx, c, rot_y(-12 * sx)))
    return out


def mouth_at(g: Spec, r: Rig):
    return r.hc - (0.5 if g.mouth != "yawn" else 0.56) * r.R * g.head_long


def tube_on(surface: Shape, pts2d, radii, lift: float, samples=6, k=0.0):
    """A tube laid on the front of `surface` through (x, y) points, `lift` studs out from it."""
    pts = [vec(x, y, front_z(surface, x, y) - lift) for x, y in pts2d]
    return tube(pts, radii, samples=samples, k=k)


# ------------------------------------------------------------------ poses


def pose(g: Spec, r: Rig, body: Shape):
    """Arm joints and hand settings for each pose: S shoulder, E elbow, W wrist."""
    w, sh = r.w, r.sh
    S = {"R": vec(w - 0.04, sh - 0.22, 0.05), "L": vec(-(w - 0.04), sh - 0.22, 0.05)}
    arms = {}
    if g.pose == "sandwich":
        arms["R"] = dict(E=vec(w + 0.24, sh - 0.95, -0.04), W=vec(0.95, sh - 0.3, -0.74),
                         fwd=(-0.42, 0.22, -1.0), back=(0.15, -1.0, 0.15), curl=24, thumb=45)
        side = float(surface_hit(body, (-3, r.waist + 0.1, 0.0), (1, 0, 0))[0])
        arms["L"] = dict(E=vec(-(w + 0.52), sh - 0.95, 0.14), W=vec(side - 0.1, r.waist + 0.12, 0.1),
                         fwd=(0.15, -0.35, -1.0), back=(-1.0, 0.15, 0.1), curl=14, thumb=10)
    elif g.pose == "flashlight":
        arms["R"] = dict(E=vec(w + 0.12, sh - 1.0, 0.12), W=vec(w + 0.1, sh - 1.86, -0.02),
                         fwd=(0.0, -0.95, 0.3), back=(1.0, 0.0, 0.0), curl=74, thumb=55)
        zf = front_z(body, -0.42, r.waist + 0.12)
        arms["L"] = dict(E=vec(-(w + 0.34), sh - 1.0, 0.06), W=vec(-0.46, r.waist + 0.3, zf - 0.13),
                         fwd=(0.3, -1.0, -0.1), back=(-0.45, 0.0, -1.0), curl=22, thumb=12)
    elif g.pose == "behindBack":
        y = r.hip + 0.72
        zb = back_z(body, 0.0, y)
        arms["R"] = dict(E=vec(w + 0.06, sh - 0.95, 0.46), W=vec(0.3, y, zb + 0.24),
                         fwd=(-1.0, -0.15, 0.08), back=(0.0, 0.1, 1.0), curl=48, thumb=30)
        arms["L"] = dict(E=vec(-(w + 0.06), sh - 0.95, 0.46), W=vec(-0.32, y - 0.04, zb + 0.2),
                         fwd=(1.0, -0.12, 0.08), back=(0.0, 0.1, 1.0), curl=52, thumb=30)
    else:
        for side, sx in (("R", 1), ("L", -1)):
            arms[side] = dict(E=vec(sx * (w + 0.22), sh - 1.0, 0.08), W=vec(sx * (w + 0.3), sh - 1.85, 0.0),
                              fwd=(sx * 0.1, -1.0, 0.0), back=(sx * 1.0, 0.0, 0.0), curl=30, thumb=20)
    for side in arms:
        arms[side]["S"] = S[side]
    return arms


# ------------------------------------------------------------------ props


def sandwich(s: Sculpt, centre, R, k: float = 1.3):
    """A tall sandwich (with the museum's own cheese in it) with a bite out of one corner."""
    c = vec(centre)

    def at(x, y, z):
        return c + R @ (vec(x, y, z) * k)

    bite = union(sphere(at(0.36, 0.0, -0.22), 0.17 * k), sphere(at(0.25, 0.02, -0.31), 0.15 * k), sphere(at(0.43, -0.02, -0.07), 0.14 * k))

    def slab_at(y, half, rr):
        return cut(place(round_box((0, y * k, 0), vec(*half) * k, rr * k), R, c), bite, 0.02)

    bottom = slab_at(-0.21, (0.42, 0.08, 0.3), 0.06)
    top = blend([slab_at(0.15, (0.42, 0.07, 0.3), 0.055), cut(place(ellipsoid((0, 0.2 * k, 0), (0.39 * k, 0.1 * k, 0.27 * k)), R, c), bite, 0.02)], 0.05)
    s.add("Bread", (222, 172, 104), union(bottom, top), h=0.014, tris=1800, frame=(R, c))
    lettuce = displace(slab_at(-0.12, (0.47, 0.028, 0.345), 0.02), bumps(22, 3), 0.02)
    s.add("Lettuce", (112, 194, 78), lettuce, h=0.01, tris=1100, frame=(R, c))
    ham = slab_at(-0.06, (0.45, 0.036, 0.32), 0.028)
    s.add("Ham", (236, 146, 150), ham, h=0.01, tris=700, frame=(R, c))
    tomato = union(*[cut(place(cylinder((x * k, 0.0, z * k), 0.13 * k, 0.026 * k, 0.012), R, c), bite, 0.01) for x, z in ((-0.2, -0.08), (0.12, 0.14))])
    s.add("Tomato", (226, 72, 60), tomato, h=0.008, tris=500, frame=(R, c))
    holes = union(*[sphere(at(x, 0.05, z), rr * k) for x, z, rr in ((-0.25, -0.2, 0.05), (-0.05, 0.28, 0.045), (0.3, 0.26, 0.04))])
    cheese = cut(place(round_box((0, 0.05 * k, 0.02 * k), vec(0.47, 0.026, 0.31) * k, 0.012), R @ rot_y(9), c), union(bite, holes), 0.01)
    s.add("Cheese", (255, 204, 64), cheese, h=0.008, tris=900, frame=(R @ rot_y(9), c))


def flashlight(s: Sculpt, grip, axis):
    """A chunky guard's torch held at `grip`, shining along `axis`."""
    d = normalize(axis)
    R = axis_to(d)  # local +Y along the beam
    g = vec(grip)

    def at(y):
        return g + d * y

    body = place(cylinder((0, 0.05, 0), 0.105, 0.42, 0.03), R, g)
    tail = place(cylinder((0, -0.38, 0), 0.115, 0.05, 0.03), R, g)
    neck = place(cone_frustum((0, 0.56, 0), 0.12, 0.11, 0.18, 0.02), R, g)
    head = place(cylinder((0, 0.74, 0), 0.19, 0.07, 0.03), R, g)
    rings = [place(torus((0, y, 0), 0.108, 0.018), R, g) for y in (-0.2, -0.1, 0.0, 0.1)]
    s.add("Torch", (52, 54, 62), blend([body, tail, neck, head], 0.03), h=0.012, tris=1200, reflectance=0.08, frame=(R, g))
    s.add("TorchRings", (150, 156, 168), union(*rings), h=0.008, tris=900, reflectance=0.2, frame=(R, g))
    lens = place(cylinder((0, 0.805, 0), 0.155, 0.012, 0.008), R, g)
    s.add("Lens", (255, 246, 196), lens, h=0.006, tris=200, material="Neon", frame=(R, g))
    s.anchor("TorchBeam", at(0.84), look=d)


# ------------------------------------------------------------------ the whole guard


def sculpt(g: Spec) -> Sculpt:
    s = Sculpt()
    r = Rig(g)
    R = r.R
    body = torso_shape(g, r)
    arms = pose(g, r, body)

    # ---- trousers, belt, shirt
    legs = leg_shapes(g, r)
    trousers = blend([inflate(body, 0.035)] + legs, 0.14)
    trousers = intersect(trousers, half_space((0, r.waist + 0.02, 0), (0, 1, 0)), 0.03)
    s.add("Trousers", NAVY, trousers, h=0.028, tris=2600)

    belt_band = intersect(inflate(body, 0.09), slab(1, r.waist - 0.11, r.waist + 0.11), 0.03)
    s.add("Belt", BLACK, belt_band, h=0.016, tris=1100, reflectance=0.05)
    # belt loops, in trouser cloth, all the way round
    loops = []
    for ang in (-150, -110, -62, 62, 110, 150, 180):
        a = math.radians(ang)
        d = vec(math.sin(a), 0, -math.cos(a))
        p = surface_hit(belt_band, vec(0, r.waist, 0) + d * 3, -d)
        Rl = frame(-d, (0, 1, 0))
        loops.append(place(round_box((0, 0, 0), (0.05, 0.13, 0.025), 0.018), Rl, p + d * 0.002))
    s.add("Trousers", NAVY, union(*loops), h=0.01, tris=700)
    zb = front_z(belt_band, 0, r.waist)
    buckle = round_box((0, r.waist, zb + 0.01), (0.17, 0.13, 0.045), 0.035)
    buckle = cut(buckle, round_box((0, r.waist, zb - 0.04), (0.095, 0.06, 0.05), 0.015))
    s.add("Gold", GOLD, buckle, h=0.01, tris=500, reflectance=0.25)

    r_up = 0.25 + 0.05 * g.belly
    shirt_parts = [intersect(body, half_space((0, r.waist - 0.1, 0), (0, -1, 0)), 0.03)]
    hems = []
    for side in ("R", "L"):
        a = arms[side]
        sl, hem = sleeve_shape(a["S"], a["E"], r_up)
        shirt_parts.append(sl)
        hems.append(hem)
    shirt = blend(shirt_parts, 0.12)
    s.add("Shirt", SHIRT, shirt, h=0.03, tris=3400)
    s.add("Shirt", SHIRT, union(*hems), h=0.014, tris=900)

    # collar round the neck, and its two points
    collar = place(torus((0, 0, 0), 0.355, 0.075), rot_x(14), (0, r.sh + 0.05, 0.08))
    flap_pts = []
    for sx in (1, -1):
        pts = [(sx * 0.05, r.sh + 0.06), (sx * 0.3, r.sh + 0.0), (sx * 0.15, r.sh - 0.26)]
        flap_pts.append(pts)
    flaps = [on_surface(body, poly_region(p, z1=0.0), 0.055, 0.03, 0.02) for p in flap_pts]
    s.add("Shirt", SHIRT, blend([collar] + flaps, 0.03), h=0.014, tris=1200)

    # pockets, with flaps and buttons
    px = 0.42 * r.w
    pocket_top = r.sh - 0.5
    pockets, pflaps, buttons = [], [], []
    for sx in (1, -1):
        x0, x1 = sx * px - 0.19, sx * px + 0.19
        pockets.append(on_surface(body, prism_xy(x0, x1, pocket_top - 0.44, pocket_top, -4, 0.0, 0.05), 0.032, 0.03))
        pflaps.append(on_surface(body, prism_xy(x0 - 0.02, x1 + 0.02, pocket_top - 0.13, pocket_top + 0.02, -4, 0.0, 0.03), 0.06, 0.03))
        bz = front_z(body, sx * px, pocket_top - 0.07)
        buttons.append(sphere((sx * px, pocket_top - 0.07, bz - 0.04), 0.04))
    s.add("Shirt", SHIRT, union(*pockets, *pflaps), h=0.012, tris=1400)

    # placket down the front and its buttons (hidden under a tie)
    tie_tip = r.hip + (1.25 if g.belly > 1.1 else 0.98)
    s.add("Shirt", SHIRT, on_surface(body, prism_xy(-0.065, 0.065, r.waist - 0.05, r.sh - 0.1, -4, 0.0, 0.02), 0.025, 0.03), h=0.012, tris=500)
    y = r.sh - 0.36
    while y > r.waist + 0.2:
        if not g.tie or y < tie_tip - 0.08:
            buttons.append(sphere((0, y, front_z(body, 0, y) - 0.028), 0.045))
        y -= 0.33
    s.add("Buttons", BUTTON, union(*buttons), h=0.01, tris=700)

    if g.tie:
        knot = on_surface(body, poly_region([(-0.085, r.sh + 0.03), (0.085, r.sh + 0.03), (0.06, r.sh - 0.14), (-0.06, r.sh - 0.14)], z1=0.0), 0.085, 0.03, 0.025)
        blade = on_surface(
            body,
            poly_region([(-0.05, r.sh - 0.12), (0.05, r.sh - 0.12), (0.135, tie_tip + 0.17), (0.0, tie_tip), (-0.135, tie_tip + 0.17)], z1=0.0),
            0.05,
            0.03,
            0.02,
        )
        s.add("Navy", NAVY, union(knot, blade), h=0.011, tris=900)

    # epaulettes on the shoulders, with a gold button each
    eps, ebtn = [], []
    for sx in (1, -1):
        cx = sx * (r.w - 0.42)
        reg = round_box((cx, r.sh + 0.4, 0.05), (0.3, 0.62, 0.16), 0.06)
        eps.append(on_surface(shirt, reg, 0.05, 0.03, 0.02))
        top = surface_hit(shirt, (sx * (r.w - 0.62), r.sh + 1.5, 0.05), (0, -1, 0))
        ebtn.append(sphere(top + vec(0, 0.045, 0), 0.05))
    s.add("Navy", NAVY, union(*eps), h=0.012, tris=900)
    s.add("Gold", GOLD, union(*ebtn), h=0.01, tris=300, reflectance=0.25)

    # badge (left chest, a gold star) and name tag (right chest)
    bx, by = -px, pocket_top + 0.2
    bz = front_z(body, bx, by)
    n = vec(0, 0, -1)
    s.add("Gold", GOLD, star((bx, by, bz - 0.02), n, (0, 1, 0), 0.15, 0.35, 0.06, 0.016), h=0.008, tris=600, reflectance=0.25)
    tx, ty = px, pocket_top + 0.15
    tag = on_surface(body, prism_xy(tx - 0.2, tx + 0.2, ty - 0.065, ty + 0.065, -4, 0.0, 0.02), 0.03, 0.03)
    s.add("Tag", TAG, tag, h=0.008, tris=300)
    tz = front_z(body, tx, ty)
    tn = -normalize(vec(0.25 * np.sign(tx), 0, -1))
    s.anchor("NameTag", (tx, ty, tz - 0.035), look=(0.18, 0.0, -1.0), size=(0.36, 0.1))

    # radio on the left hip, keys on the right
    side = surface_hit(belt_band, (-3, r.waist - 0.05, 0.05), (1, 0, 0))
    rc = side + vec(-0.07, -0.16, 0.0)
    radio = round_box(rc, (0.075, 0.2, 0.13), 0.045)
    antenna = capsule(rc + vec(0, 0.18, 0.06), rc + vec(0, 0.42, 0.06), 0.022)
    s.add("Belt", BLACK, blend([radio, antenna], 0.02), h=0.01, tris=700)
    s.add("RadioLight", RED_LIGHT, sphere(rc + vec(-0.02, 0.15, -0.06), 0.022), h=0.005, tris=80, material="Neon")
    kx = r.w * 0.56
    kz = front_z(belt_band, kx, r.waist - 0.06)
    ring = place(torus((0, 0, 0), 0.075, 0.016), rot_x(90), (kx, r.waist - 0.14, kz - 0.03))
    keys = [ring]
    for i, ang in enumerate((-22, 4, 28)):
        Rk = rot_z(ang)
        top = vec(kx, r.waist - 0.2, kz - 0.035 - 0.01 * i)
        keys.append(place(blend([sphere((0, -0.03, 0), 0.045), round_box((0, -0.15, 0), (0.017, 0.09, 0.01), 0.008)], 0.01), Rk, top))
    s.add("Keys", STEEL, union(*keys), h=0.007, tris=900, reflectance=0.3)

    # shoes
    uppers, soles = [], []
    for sx in (-1, 1):
        up, so = shoe_shape(sx * r.hipx * 1.04, -8 * sx)
        uppers.append(up)
        soles.append(so)
    for u in uppers:
        s.add("Shoes", BLACK, u, h=0.022, tris=700, reflectance=0.06)
    for so in soles:
        s.add("Soles", SOLE, so, h=0.014, tris=450)

    # ---- skin: head, arms, hands
    head, cranium = head_shapes(g, r)
    eyes = eye_layout(g, r, head)
    my = mouth_at(g, r)
    zf_mouth = front_z(head, 0, my)
    head_cut = head
    if g.mouth in ("open", "yawn"):
        big = g.mouth == "yawn"
        cav = ellipsoid((0, my, zf_mouth - 0.02), ((0.22 if big else 0.2) * R, (0.27 if big else 0.13) * R, 0.26 * R))
        head_cut = cut(head, cav, 0.04)
        s.add("Mouth", MOUTH, ellipsoid((0, my, zf_mouth + 0.13), ((0.21 if big else 0.19) * R, (0.26 if big else 0.13) * R, 0.2 * R)), h=0.012, tris=500)
        s.add("Tongue", TONGUE, ellipsoid((0, my - (0.17 if big else 0.08) * R, zf_mouth + 0.05), (0.14 * R, 0.07 * R, 0.15 * R)), h=0.01, tris=300)
        s.add("Teeth", WHITE, round_box((0, my + (0.22 if big else 0.09) * R, zf_mouth + 0.03), (0.13 * R, 0.035 * R, 0.06 * R), 0.02), h=0.008, tris=200)
    elif g.mouth == "smile":
        smile = [(-0.26 * R, my + 0.05 * R), (-0.12 * R, my - 0.03 * R), (0.0, my - 0.05 * R), (0.12 * R, my - 0.03 * R), (0.26 * R, my + 0.05 * R)]
        groove = tube_on(head, smile, 0.035, -0.005)
        head_cut = cut(head, groove, 0.02)
        s.add("Mouth", MOUTH, tube_on(head, smile, 0.028, -0.012), h=0.008, tris=400)
    s.add("Skin", g.skin, head_cut, h=0.016, tris=6500)

    for side, a in arms.items():
        S_, E_, W_ = a["S"], a["E"], a["W"]
        r0 = r_up
        arm = blend([round_cone(S_, E_, r0, r0 * 0.86), round_cone(E_, W_, r0 * 0.84, r0 * 0.64)], 0.08)
        hnd = hand(W_, a["fwd"], a["back"], side, curl=a["curl"], thumb=a["thumb"], chub=1.0 + 0.12 * g.belly)
        s.add("Skin", g.skin, blend([arm, hnd], 0.05), h=0.016, tris=2600)

    # eyes, pupils, eyelids
    whites, pupils, lids = [], [], []
    look = normalize(g.look)
    for sx, c, Re in eyes:
        white = ellipsoid(c, (0.17 * R, 0.21 * R, 0.13 * R), Re)
        whites.append(white)
        front = exit_point(white, c, look)
        Rp = frame(look, (0, 1, 0))
        pupils.append(ellipsoid(front - look * 0.018, (0.085 * R, 0.1 * R, 0.04 * R), Rp))
        hl = front + Rp @ vec(0.03 * R, 0.045 * R, 0.0) - look * 0.005
        whites.append(sphere(hl, 0.024 * R))
        if g.eyes == "sleepy":
            lid_n = rot_z(-10 * sx) @ vec(0, -1, 0)
            lids.append(intersect(inflate(white, 0.026), half_space(c + vec(0, 0.015 * R, 0), lid_n), 0.012))
    s.add("EyeWhites", WHITE, union(*whites), h=0.009, tris=900)
    s.add("Pupils", PUPIL, union(*pupils), h=0.006, tris=500, reflectance=0.1)
    if lids:
        s.add("Skin", g.skin, union(*lids), h=0.009, tris=700)

    # brows
    ey = eyes[0][1][1]
    ex = abs(float(eyes[0][1][0]))
    hair_bits = []
    if g.brows == "unibrow":
        pts = [(-ex - 0.2 * R, ey + 0.25 * R), (-ex, ey + 0.32 * R), (0.0, ey + 0.27 * R), (ex, ey + 0.32 * R), (ex + 0.2 * R, ey + 0.25 * R)]
        hair_bits.append(tube_on(head, pts, [0.05, 0.07, 0.065, 0.07, 0.05], 0.0, samples=5, k=0.02))
    else:
        thick = 0.075 if g.brows == "bushy" else 0.052
        for sx in (1, -1):
            lift = 0.06 * R if (g.brows == "bushy" and sx < 0) else 0.0
            pts = [(sx * (ex - 0.16 * R), ey + 0.27 * R + lift * 0.6), (sx * ex, ey + 0.33 * R + lift), (sx * (ex + 0.16 * R), ey + 0.27 * R + lift * 0.5)]
            brow = tube_on(head, pts, [thick * 0.9, thick, thick * 0.7], 0.0, samples=5, k=0.02)
            if g.brows == "bushy":
                brow = displace(brow, bumps(34, 7 + sx), 0.012)
            hair_bits.append(brow)

    # mustache
    mu_y = r.hc - 0.33 * R * g.head_long
    if g.mustache == "thin":
        for sx in (1, -1):
            pts = [(0.0, mu_y), (sx * 0.13 * R, mu_y - 0.035 * R), (sx * 0.27 * R, mu_y - 0.03 * R), (sx * 0.38 * R, mu_y + 0.04 * R), (sx * 0.39 * R, mu_y + 0.12 * R)]
            hair_bits.append(tube_on(head, pts, [0.06, 0.058, 0.045, 0.03, 0.02], 0.02, samples=6, k=0.015))
    elif g.mustache == "bushy":
        blobs = []
        for t in np.linspace(-1, 1, 11):
            x = 0.47 * R * t
            y = mu_y - 0.03 * R - 0.15 * R * abs(t) ** 1.4
            z = front_z(head, x, y) - 0.045
            k = 1 - 0.38 * abs(t)
            blobs.append(ellipsoid((x, y, z), (0.13 * R, 0.13 * R * k, 0.12 * R * k), rot_z(-25 * t)))
        hair_bits.append(displace(blend(blobs, 0.08), bumps(30, 11), 0.014))

    # hair below the cap, and sideburns
    band_y = r.cap + 0.06
    lowest = r.hc - 0.26 * R

    def hair_fn(p):
        d = cranium.f(p) - 0.05
        d = smax(d, p[:, 1] - band_y, 0.02)
        edge = lowest + 0.035 * np.cos(p[:, 0] * 7.5) + 0.02 * np.sin(p[:, 0] * 15 + 1.0)
        d = smax(d, edge - p[:, 1], 0.03)
        d = smax(d, -0.12 * R - p[:, 2], 0.04)
        return d

    hair = region(hair_fn, cranium.lo - 0.06, cranium.hi + 0.06)
    burns = mirror_x(ellipsoid((0.87 * R, r.hc - 0.08 * R, -0.12 * R), (0.085 * R, 0.24 * R * g.sideburns, 0.15 * R), rot_y(-20)))
    burns = intersect(burns, Shape(lambda p: cranium.f(p) - 0.06, cranium.lo - 0.1, cranium.hi + 0.1), 0.02)
    hair_bits.append(blend([hair, burns], 0.06))
    s.add("Hair", g.hair, union(*hair_bits), h=0.014, tris=2600)

    # ---- cap
    cb = r.cap
    band = cylinder((0, cb + 0.11, 0.01), 0.955 * R, 0.11, 0.025)
    crown = cone_frustum((0, 0, 0), 0.28, 0.93 * R, 1.13 * R, 0.1)
    crown = blend([crown, ellipsoid((0, 0.23, -0.01), (1.08 * R, 0.13, 1.08 * R))], 0.08)
    crown = place(crown, rot_x(4), (0, cb + 0.45, -0.02))
    s.add("Cap", CAP, crown, h=0.022, tris=1600)
    visor = ellipsoid((0, cb + 0.04, -0.6 * R), (0.85 * R, 0.05, 0.6 * R), rot_x(-14))
    visor = intersect(visor, half_space((0, 0, -0.5 * R), (0, 0, 1)), 0.02)
    s.add("Visor", BLACK, band, h=0.012, tris=1200, reflectance=0.12)
    s.add("Visor", BLACK, visor, h=0.01, tris=1000, reflectance=0.12)
    cord_pts = []
    for ang in np.linspace(-62, 62, 9):
        a = math.radians(float(ang))
        d = vec(math.sin(a), 0, -math.cos(a))
        cord_pts.append(surface_hit(band, vec(0, cb + 0.16, 0.01) + d * 3, -d) - d * 0.012)
    cord = tube(cord_pts, 0.024, samples=4)
    pins = [sphere(cord_pts[0] - vec(0, 0.0, 0) + vec(0, 0, 0), 0.045), sphere(cord_pts[-1], 0.045)]
    s.add("Gold", GOLD, union(cord, *pins), h=0.008, tris=900, reflectance=0.25)
    cz = front_z(crown, 0, cb + 0.42)
    s.add("Gold", GOLD, star((0, cb + 0.42, cz + 0.005), (0, 0.15, -1), (0, 1, 0), 0.13, 0.4, 0.05, 0.014), h=0.007, tris=500, reflectance=0.25)

    # ---- held things
    if g.pose == "sandwich":
        a = arms["R"]
        centre = hand_point(a["W"], a["fwd"], a["back"], (0.0, -0.44, -0.26))
        Rs = frame(normalize(vec(-0.5, 0.0, -1.0)), (0.0, 1.0, 0.25))
        sandwich(s, centre, Rs @ rot_z(-12))
    elif g.pose == "flashlight":
        a = arms["R"]
        grip = hand_point(a["W"], a["fwd"], a["back"], (0.02, -0.12, -0.3))
        Rh = frame(a["fwd"], a["back"])
        axis = -(Rh @ vec(1, 0, 0))
        flashlight(s, grip - axis * 0.05, axis)

    # where the invisible collision box goes
    s.anchor("Body", (0, (r.cap + 0.75) / 2, 0.0), size=(2 * r.w + 0.3, r.cap + 0.75, 1.6))
    return s


def poly_region(pts, z0: float = -4.0, z1: float = 0.0) -> Shape:
    """A prism through Z with the given (x, y) polygon as its cross-section."""
    v = np.asarray(pts, dtype=F)
    n = len(v)

    def f(p):
        px, py = p[:, 0], p[:, 1]
        d = (px - v[0, 0]) ** 2 + (py - v[0, 1]) ** 2
        s = np.ones_like(px)
        j = n - 1
        for i in range(n):
            ex, ey = v[j, 0] - v[i, 0], v[j, 1] - v[i, 1]
            wx, wy = px - v[i, 0], py - v[i, 1]
            t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
            bx, by = wx - ex * t, wy - ey * t
            d = np.minimum(d, bx * bx + by * by)
            c1 = py >= v[i, 1]
            c2 = py < v[j, 1]
            c3 = ex * wy > ey * wx
            flip = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3)
            s = np.where(flip, -s, s)
            j = i
        d2 = s * np.sqrt(d)
        zc, hz = (z0 + z1) / 2, (z1 - z0) / 2
        dz = np.abs(p[:, 2] - zc) - hz
        return np.maximum(d2, dz)

    lo = vec(v[:, 0].min(), v[:, 1].min(), z0)
    hi = vec(v[:, 0].max(), v[:, 1].max(), z1)
    return Shape(f, lo, hi)


# ------------------------------------------------------------------ the cast

GARY = Spec(
    name="Gary",
    skin=(236, 188, 150),
    hair=(102, 66, 40),
    legs=1.0,
    width=1.0,
    belly=1.0,
    head=0.9,
    jaw=1.05,
    chin="double",
    nose="round",
    mustache="thin",
    brows="normal",
    mouth="open",
    look=(0.35, -0.45, -0.82),
    tie=False,
    pose="sandwich",
)

BARRY = Spec(
    name="Barry",
    skin=(204, 144, 104),
    hair=(42, 34, 30),
    legs=1.15,
    width=0.9,
    belly=0.0,
    head=0.84,
    head_long=1.14,
    jaw=0.9,
    nose="long",
    brows="unibrow",
    eyes="sleepy",
    mouth="yawn",
    look=(0.0, -0.25, -0.97),
    tie=True,
    pose="flashlight",
)

LARRY = Spec(
    name="Larry",
    skin=(246, 206, 172),
    hair=(200, 96, 52),
    legs=0.85,
    width=1.18,
    belly=1.2,
    chest=1.0,
    head=0.92,
    jaw=1.12,
    nose="bulb",
    mustache="bushy",
    brows="bushy",
    mouth="hidden",
    look=(0.55, -0.05, -0.83),
    tie=True,
    pose="behindBack",
    sideburns=1.4,
)

CAST = [GARY, BARRY, LARRY]
