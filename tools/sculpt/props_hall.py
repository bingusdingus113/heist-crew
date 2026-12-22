"""The Hall of Cheeses, sculpted: columns, pedestals, rope barriers, benches and the six
exhibits (Sir Cheddington, the Swiss wheel, the Mouse King, the Edam, Stilton the Elder and the
thirty-year cheddar).

Coordinates as everywhere in tools/sculpt: y up, the model faces -Z, studs. Exhibits stand on
y = 0, which is the pedestal's top in the game.
"""

from __future__ import annotations

import math

import numpy as np

from kit import exit_point
from model import Sculpt
from palette import BLACK, CHEESE, RED, RED_DARK, WOOD_DARK, WOOD_LIGHT
from sdf import (
    blend,
    bumps,
    capsule,
    cut,
    cylinder,
    displace,
    ellipsoid,
    fillet,
    half_space,
    inflate,
    intersect,
    mirror_x,
    rot,
    rot_x,
    rot_y,
    rot_z,
    round_box,
    round_cone,
    shell,
    sphere,
    torus,
    tube,
    union,
    vec,
)

MARBLE = (240, 234, 222)
MARBLE_DARK = (206, 198, 184)
GOLD = (222, 178, 70)
BRONZE = (170, 120, 70)
BRONZE_DARK = (120, 82, 50)
VELVET = (150, 28, 40)
SWISS = (255, 226, 136)
CHEDDAR = (246, 150, 40)
CLOTH = (236, 222, 190)
STILTON = (240, 230, 196)
STILTON_RIND = (176, 150, 108)
VEIN = (74, 104, 146)
EDAM_PASTE = (255, 214, 96)
BUST_CHEESE = (255, 196, 64)
HAIR_BROWN = (120, 76, 30)
PINK = (240, 150, 160)
STEEL = (196, 200, 208)


# ------------------------------------------------------------------ columns


def _flute_section(radius: float, flutes: int = 20, depth: float = 0.075, land: float = 0.18, per_flute: int = 6):
    """A fluted shaft's cross-section: a circle with rounded grooves, counterclockwise from above."""
    pts = []
    w = 2 * math.pi / flutes
    for f in range(flutes):
        for k in range(per_flute):
            t = k / per_flute  # 0..1 across one flute and its land
            phi = (t - 0.5) * w
            half_groove = w * (1 - land) / 2
            if abs(phi) < half_groove:
                u = phi / half_groove
                r = radius - depth * math.sqrt(max(0.0, 1 - u * u))
            else:
                r = radius
            a = f * w + phi + w / 2
            pts.append((r * math.cos(a), -r * math.sin(a)))
    return pts


def column(height: float):
    def build() -> Sculpt:
        """A classical column with a moulded base, a fluted, gently swelling shaft and a capital."""
        s = Sculpt()
        H = height
        s.box("Plinth", MARBLE_DARK, (0, 0.5, 0), (1.8, 0.5, 1.8), 0.06)
        base = [(0, 1.0), (1.6, 1.0), (1.7, 1.18), (1.6, 1.4), (1.42, 1.48), (1.38, 1.6), (1.47, 1.7), (1.42, 1.82), (1.3, 1.86), (1.3, 1.98), (0, 1.98)]
        s.lathe("Marble", MARBLE, fillet(base, [0, 0.05, 0.14, 0.08, 0.04, 0.05, 0.06, 0.04, 0.02, 0, 0], 3), tol=0.018)
        y0, y1 = 1.98, H - 2.55
        L = y1 - y0
        rows = [(y0, 1.0), (y0 + L * 0.3, 1.0), (y0 + L * 0.6, 0.97), (y0 + L * 0.85, 0.92), (y1, 0.88)]
        s.loft("Marble", MARBLE, _flute_section(1.3), rows, caps=(False, False))
        # necking ring and the bowl of the capital (the echinus)
        r1 = 1.3 * 0.88
        cap = [(0, y1 - 0.05), (r1 + 0.02, y1 - 0.05), (r1 + 0.1, y1 + 0.05), (r1 + 0.02, y1 + 0.16), (r1, y1 + 0.5), (r1 + 0.06, y1 + 0.58), (r1 + 0.02, y1 + 0.66)]
        cap += [(r1 + 0.25, y1 + 0.9), (1.62, y1 + 1.2), (1.78, y1 + 1.36), (1.76, y1 + 1.45), (0, y1 + 1.45)]
        s.lathe("Marble", MARBLE, fillet(cap, [0, 0.03, 0.06, 0.03, 0.03, 0.04, 0.04, 0.2, 0.25, 0.08, 0.03, 0], 3), tol=0.018)
        s.box("Abacus", MARBLE_DARK, (0, H - 0.55, 0), (2.0, 0.55, 2.0), 0.08)
        s.box("Abacus", MARBLE_DARK, (0, H - 1.03, 0), (1.9, 0.06, 1.9), 0.04)
        return s

    return build


# ------------------------------------------------------------------ pedestal and ropes


def _panel_frame(s, part, color, face_centre, right, up, hw, hh, w, d, r):
    """Four bars making a frame on a face. right/up are unit vectors in the face."""
    c = np.asarray(face_centre, dtype=float)
    right, up = np.asarray(right, dtype=float), np.asarray(up, dtype=float)
    normal = np.cross(right, up)
    Rf = np.stack([right, up, normal], axis=1)
    for dy in (hh - w, -(hh - w)):
        s.box(part, color, c + up * dy, (hw, w, d), r, Rf)
    for dx in (hw - w, -(hw - w)):
        s.box(part, color, c + right * dx, (w, hh - 2 * w + 0.01, d), r, Rf)


def pedestal() -> Sculpt:
    """A marble pedestal with mouldings, sunk panels on every side and a brass plaque at the
    front. Its top is at y = 4.2."""
    s = Sculpt()
    s.box("Foot", MARBLE_DARK, (0, 0.3, 0), (2.7, 0.3, 2.7), 0.05)
    s.box("Marble", MARBLE, (0, 0.73, 0), (2.42, 0.14, 2.42), 0.13)
    s.box("Marble", MARBLE, (0, 2.3, 0), (2.2, 1.52, 2.2), 0.05)
    s.box("Marble", MARBLE, (0, 3.86, 0), (2.42, 0.12, 2.42), 0.11)
    s.box("Foot", MARBLE_DARK, (0, 4.05, 0), (2.56, 0.15, 2.56), 0.06)
    for k in range(4):
        R = rot_y(90 * k)
        n = R @ vec(0, 0, -1)
        right = R @ vec(1, 0, 0)
        _panel_frame(s, "Foot", MARBLE_DARK, vec(0, 2.3, 0) + n * 2.21, right, (0, 1, 0), 1.75, 1.18, 0.07, 0.04, 0.03)
    s.box("Plaque", GOLD, (0, 2.45, -2.27), (1.6, 0.6, 0.035), 0.035, reflectance=0.25)
    s.anchor("Plaque", (0, 2.45, -2.31), size=(3.1, 1.1))
    return s


def stanchion() -> Sculpt:
    """A brass rope post: a heavy domed foot, a slim post, a collar for the ropes and a ball."""
    s = Sculpt()
    prof = [(0, 0), (0.56, 0), (0.57, 0.06), (0.42, 0.16), (0.2, 0.3), (0.1, 0.42), (0.1, 2.5), (0.17, 2.6), (0.1, 2.7), (0.1, 2.9), (0.14, 2.95)]
    s.lathe("Brass", GOLD, fillet(prof + [(0.0, 2.95)], [0, 0.02, 0.03, 0.08, 0.1, 0.06, 0.03, 0.04, 0.03, 0.02, 0.02, 0], 1), segments=12, reflectance=0.3)
    ball = []
    for k in range(9):
        a = math.radians(-90 + 180 * k / 8)
        ball.append((0.22 * math.cos(a), 3.15 + 0.22 * math.sin(a)))
    ball[0], ball[-1] = (0.0, ball[0][1]), (0.0, ball[-1][1])
    s.lathe("Brass", GOLD, ball, segments=10, reflectance=0.3)
    return s


def velvet_rope(span: float = 7.6, y: float = 2.6, sag: float = 0.38) -> Sculpt:
    """A sagging velvet rope along X between two posts `span` apart (centred on x = 0), with
    brass end caps hooked onto the posts' collars."""
    s = Sculpt()
    reach = span / 2 - 0.36  # where the velvet ends, inside the caps
    pts = []
    for k in range(11):
        x = -reach + 2 * reach * k / 10
        u = x / reach
        pts.append((x, y - sag * (1 - u * u), 0.0))
    s.rope("Rope", VELVET, pts, 0.11, sides=9, samples=3)
    for sx in (-1, 1):
        end = vec(sx * reach, y, 0)
        s.cyl("Brass", GOLD, end - vec(sx * 0.08, 0, 0), end + vec(sx * 0.1, 0, 0), 0.13, 0.0, tol=0.02, reflectance=0.3)
        s.ring("Brass", GOLD, vec(sx * (span / 2 - 0.2), y, 0), 0.07, 0.022, R=rot_x(90), tol=0.03, reflectance=0.3)
    return s


def bench() -> Sculpt:
    """A museum bench: a buttoned velvet cushion on a dark wooden frame with turned legs."""
    s = Sculpt()
    # the cushion: soft, slightly domed, with buttons pulling it in
    cushion = round_box((0, 1.93, 0), (3.5, 0.32, 1.1), 0.26)
    dents = union(*[sphere((x, 2.32, z), 0.16) for x in (-2.6, -1.3, 0, 1.3, 2.6) for z in (-0.45, 0.45)])
    cushion = cut(cushion, dents, 0.12)
    s.add("Cushion", VELVET, cushion, h=0.03, tol=0.006, tris=6000)
    for x in (-2.6, -1.3, 0, 1.3, 2.6):
        for z in (-0.45, 0.45):
            p = exit_point(cushion, (x, 1.9, z), (0, 1, 0))
            s.lathe("Buttons", (110, 20, 30), [(0, -0.03), (0.07, -0.03), (0.075, 0.0), (0.05, 0.035), (0, 0.04)], at=p, segments=12)
    s.box("Frame", WOOD_DARK, (0, 1.5, 0), (3.62, 0.16, 1.22), 0.07)
    s.tube("Frame", WOOD_DARK, (-3.6, 1.36, -1.22), (3.6, 1.36, -1.22), 0.06)
    s.tube("Frame", WOOD_DARK, (-3.6, 1.36, 1.22), (3.6, 1.36, 1.22), 0.06)
    leg = fillet([(0, 0), (0.2, 0), (0.22, 0.08), (0.14, 0.2), (0.12, 0.9), (0.17, 1.05), (0.15, 1.2), (0.2, 1.36), (0, 1.36)], [0, 0.03, 0.04, 0.08, 0.06, 0.04, 0.03, 0.03, 0], 4)
    for x in (-3.2, 3.2):
        for z in (-0.9, 0.9):
            s.lathe("Frame", WOOD_DARK, leg, at=(x, 0, z))
            s.lathe("Feet", GOLD, [(0, 0), (0.22, 0), (0.22, 0.06), (0, 0.06)], at=(x, 0, z), reflectance=0.3)
    s.tube("Frame", WOOD_DARK, (-3.2, 0.45, 0), (3.2, 0.45, 0), 0.07)
    s.anchor("Body", (0, 1.1, 0), size=(7.3, 2.25, 2.5))
    return s


# ------------------------------------------------------------------ the six exhibits


def swiss_wheel() -> Sculpt:
    """SWISS CHEESE, 1847: a big wheel on its edge in a wooden cradle, full of holes."""
    s = Sculpt()
    c = vec(0, 2.6, 0)
    R = 2.3
    wheel = cylinder(c, R, 0.9, 0.32, rot_x(90))
    rng = np.random.default_rng(1847)
    holes = []
    for k in range(26):
        side = rng.choice([-1, 1, 0], p=[0.38, 0.38, 0.24])
        r = float(rng.uniform(0.16, 0.42))
        if side == 0:  # on the rim
            a = float(rng.uniform(0, 2 * math.pi))
            if math.sin(a) < -0.55:
                continue  # not underneath, where the cradle is
            p = c + vec(math.cos(a) * (R + r * 0.25), math.sin(a) * (R + r * 0.25), rng.uniform(-0.5, 0.5))
        else:
            a = float(rng.uniform(0, 2 * math.pi))
            d = float(np.sqrt(rng.uniform(0.02, 1.0))) * (R - 0.45)
            p = c + vec(math.cos(a) * d, math.sin(a) * d, side * (0.9 + r * 0.35))
        holes.append(sphere(p, r))
    wheel = cut(wheel, union(*holes), 0.06)
    s.add("Cheese", SWISS, wheel, h=0.035, tol=0.008, tris=14000)
    # the cradle
    s.box("Cradle", WOOD_DARK, (0, 0.18, 0), (1.5, 0.18, 0.75), 0.05)
    arm = cut(round_box((0, 0.62, 0), (1.45, 0.42, 0.55), 0.06), cylinder(c, R + 0.02, 1.0, 0.0, rot_x(90)))
    s.add("Cradle", WOOD_DARK, arm, h=0.025, tol=0.006, tris=1500)
    return s


def blue_wheel() -> Sculpt:
    """STILTON THE ELDER: a tall crusty Stilton with a wedge cut out, blue veins showing."""
    s = Sculpt()
    Rr, H = 1.9, 3.0
    body = cylinder((0, H / 2, 0), Rr, H / 2, 0.22)
    notch = intersect(half_space((0, 0, 0), (-1, 0, 0.35)), half_space((0, 0, 0), (1, 0, 0.35)))  # a wedge to the front
    notch = intersect(notch, half_space((0, 0, -0.05), (0, 0, 1)))
    notch = intersect(notch, half_space((0, H + 1, 0), (0, 1, 0)))
    paste = cut(inflate(body, -0.1), notch)
    rind = cut(displace(shell(body, 0.12), bumps(9, 5), 0.03), inflate(notch, 0.0))
    rind = cut(rind, half_space((0, H - 0.05, 0), (0, -1, 0)))  # the top is cut: paste shows
    s.add("Paste", STILTON, paste, h=0.03, tol=0.008, tris=6000)
    s.add("Rind", STILTON_RIND, rind, h=0.03, tol=0.01, tris=9000)
    # veins: wiggly tubes lying just in the cut faces and the top
    rng = np.random.default_rng(9)
    veins = []
    for k in range(16):
        y = float(rng.uniform(0.35, H - 0.35))
        plane = k % 3
        pts = []
        start = float(rng.uniform(0.2, 1.4))
        for j in range(5):
            d = start + j * 0.14
            wob = float(rng.uniform(-0.12, 0.12))
            if plane == 0:  # left cut face
                p = vec(-0.33, 0, -0.94) * d + vec(0, y + wob, 0)
            elif plane == 1:  # right cut face
                p = vec(0.33, 0, -0.94) * d + vec(0, y + wob, 0)
            else:  # top
                a = float(rng.uniform(0.6, 5.6))
                p = vec(math.cos(a) * d * 0.9, H - 0.06, math.sin(a) * d * 0.9 + wob)
            pts.append(tuple(float(v) for v in p))
        veins.append(tube(pts, 0.05, samples=4))
    vein_shape = intersect(union(*veins), inflate(paste, 0.02))
    s.add("Veins", VEIN, vein_shape, h=0.012, tris=3000)
    return s


def edam() -> Sculpt:
    """EDAM: a red wax ball with a quarter cut out, on a board with a slice and a cheese knife."""
    s = Sculpt()
    s.box("Board", WOOD_LIGHT, (0, 0.15, 0), (2.0, 0.15, 1.5), 0.08)
    c = vec(-0.35, 1.72, 0.2)
    ball = ellipsoid(c, (1.5, 1.42, 1.5))
    quarter = intersect(half_space(c, (1, 0, 0)), half_space(c, (0, 0, 1)))  # the front-right quarter goes
    quarter = intersect(quarter, half_space(c + vec(0, 0.35, 0), (0, -1, 0)))
    wax = cut(shell(ball, 0.1), quarter)
    paste = cut(inflate(ball, -0.05), quarter)
    s.add("Wax", (205, 45, 45), wax, h=0.025, tol=0.006, tris=6000, reflectance=0.08)
    s.add("Paste", EDAM_PASTE, paste, h=0.025, tol=0.006, tris=5000)
    # the slice, lying on the board: a wedge of the same ball, wax on its round side
    sl = vec(1.25, 0.3, -0.75)
    Rs = rot_y(-35)
    E = ellipsoid(sl + Rs @ vec(-0.9, 0.0, 0), (1.15, 0.36, 1.15), Rs)
    region = intersect(half_space(sl, Rs @ vec(-1, 0, 0)), half_space(sl, (0, -1, 0)))
    region = intersect(region, intersect(half_space(sl, Rs @ vec(-0.5, 0, 0.87)), half_space(sl, Rs @ vec(-0.5, 0, -0.87))))
    s.add("Paste", EDAM_PASTE, intersect(inflate(E, -0.05), region), h=0.02, tris=1500)
    s.add("Wax", (205, 45, 45), intersect(shell(E, 0.08), region), h=0.02, tris=900)
    # a little cheese knife
    kc = vec(-0.9, 0.32, -1.05)
    Rk = rot_y(12)
    s.box("Steel", STEEL, kc + Rk @ vec(0.55, 0.01, 0), (0.55, 0.012, 0.11), 0.01, Rk, reflectance=0.3)
    s.box("Board", WOOD_DARK, kc + Rk @ vec(-0.35, 0.04, 0), (0.38, 0.05, 0.07), 0.04, Rk)
    return s


def cheddar_block() -> Sculpt:
    """CHEDDAR, AGED 30 YEARS: a big clothbound block with a ribbon and a tag."""
    s = Sculpt()
    block = displace(round_box((0, 1.3, 0), (1.8, 1.3, 1.3), 0.2), bumps(3, 2), 0.03)
    s.add("Cheddar", CHEDDAR, block, h=0.03, tol=0.008, tris=4000)
    cloth = intersect(shell(inflate(block, 0.02), 0.05), union(round_box((0, 1.25, 0), (2.0, 0.55, 1.5), 0.02)))
    cloth = displace(cloth, bumps(14, 3), 0.012)
    s.add("Cloth", CLOTH, cloth, h=0.018, tris=4000)
    ribbon = intersect(shell(inflate(block, 0.05), 0.045), round_box((0.8, 1.3, 0), (0.2, 1.6, 1.6), 0.02))
    s.add("Ribbon", RED_DARK, ribbon, h=0.015, tris=1800)
    # bow on top
    bow_c = vec(0.8, 2.66, -0.2)
    for sx in (-1, 1):
        loop = torus(bow_c + vec(sx * 0.27, 0.1, 0), 0.22, 0.055, rot_z(sx * 38) @ rot_x(90))
        s.add("Ribbon", RED_DARK, loop, h=0.012, tris=600)
    s.add("Ribbon", RED_DARK, sphere(bow_c + vec(0, 0.06, 0), 0.1), h=0.012, tris=200)
    # the tag on a string
    tag_c = vec(1.05, 2.05, -1.42)
    Rt = rot_z(14)
    s.box("Tag", (240, 232, 210), tag_c, (0.4, 0.26, 0.015), 0.04, Rt)
    s.rope("String", (90, 80, 70), [(0.8, 2.62, -1.32), (0.95, 2.4, -1.42), tuple(tag_c + Rt @ vec(-0.3, 0.16, 0))], 0.012, sides=6)
    s.anchor("Tag", tag_c + vec(0, 0, -0.02), up=Rt @ vec(0, 1, 0), size=(0.7, 0.42))
    return s


def bust() -> Sculpt:
    """SIR CHEDDINGTON, founder: a cheese bust with a handlebar moustache, a monocle, a bow
    tie and a top hat. Holes, because he is cheese."""
    s = Sculpt()
    shoulders = ellipsoid((0, 0.95, 0.05), (2.05, 0.78, 1.0))
    shoulders = intersect(shoulders, half_space((0, 0.45, 0), (0, -1, 0)))
    socle = fillet([(0, 0), (1.1, 0), (1.12, 0.1), (0.95, 0.2), (0.9, 0.45), (1.0, 0.55), (0, 0.55)], [0, 0.03, 0.05, 0.08, 0.05, 0.03, 0], 4)
    s.lathe("Socle", MARBLE_DARK, socle, tol=0.006)
    chest = ellipsoid((0, 1.25, -0.15), (1.2, 0.8, 0.75))
    neck = capsule((0, 1.3, 0), (0, 2.3, -0.05), 0.55)
    head = ellipsoid((0, 3.05, -0.1), (1.12, 1.2, 1.08))
    jowls = mirror_x(ellipsoid((0.5, 2.55, -0.55), (0.45, 0.42, 0.42)))
    body = blend([shoulders, chest, neck, head, jowls], 0.3)
    # a square base so it sits flat on the pedestal
    body = intersect(body, half_space((0, 0.5, 0), (0, -1, 0)))
    nose = ellipsoid((0, 2.9, -1.17), (0.3, 0.28, 0.3))
    body = blend([body, nose], 0.12)
    holes = []
    for p, r in (((-0.85, 3.45, -0.6), 0.2), ((0.95, 3.6, -0.25), 0.16), ((-1.0, 2.7, 0.3), 0.18), ((1.3, 0.9, -0.55), 0.22), ((-1.25, 0.75, -0.45), 0.2), ((0.4, 3.95, 0.6), 0.18), ((-0.4, 1.2, -0.8), 0.14)):
        holes.append(sphere(exit_point(body, (p[0] * 0.5, p[1], p[2] * 0.5), vec(*p) - vec(0, p[1], 0)), r))
    body = cut(body, union(*holes), 0.05)
    s.add("Cheese", BUST_CHEESE, body, h=0.03, tol=0.006, tris=16000)
    # eyes and brows
    for sx in (-1, 1):
        e = exit_point(head, (sx * 0.42, 3.35, -0.2), (sx * 0.25, 0.05, -1))
        s.add("Eyes", BLACK, sphere(e - vec(0, 0, -0.02), 0.12), h=0.01, tris=300)
        brow = [tuple(exit_point(head, (sx * x, 3.62 + y, -0.2), (sx * 0.2 * x, 0.15, -1)) + vec(0, 0, -0.02)) for x, y in ((0.2, 0.0), (0.42, 0.08), (0.66, 0.02))]
        s.rope("Hair", HAIR_BROWN, brow, [0.05, 0.075, 0.05], sides=8, samples=4)
    # handlebar moustache
    mu = []
    for sx in (-1, 1):
        pts = [(0.0, 2.68, -1.18), (sx * 0.3, 2.62, -1.12), (sx * 0.62, 2.66, -0.98), (sx * 0.86, 2.82, -0.82), (sx * 0.84, 2.98, -0.78), (sx * 0.72, 2.97, -0.82)]
        mu.append(pts)
    for pts in mu:
        s.rope("Hair", HAIR_BROWN, pts, [0.13, 0.12, 0.1, 0.07, 0.05, 0.035], sides=10, samples=5)
    # monocle on his left eye (the viewer's right) with its chain
    e = exit_point(head, (0.42, 3.35, -0.2), (0.25, 0.05, -1))
    mono_c = e + vec(0, 0, -0.08)
    s.ring("Gold", GOLD, mono_c, 0.24, 0.035, R=rot_x(90) @ rot_z(0), reflectance=0.35)
    s.add("Glass", (210, 230, 240), cylinder(mono_c, 0.22, 0.01, 0.005, rot_x(90)), h=0.01, tris=200)
    s.rope("Gold", GOLD, [tuple(mono_c + vec(0.2, -0.15, 0)), (0.75, 2.6, -0.95), (0.85, 2.0, -0.82), (0.65, 1.55, -0.95)], 0.025, sides=6, samples=6)
    # bow tie
    bt = vec(0, 1.95, -0.98)
    for sx in (-1, 1):
        wing = ellipsoid(bt + vec(sx * 0.32, 0, 0), (0.32, 0.2, 0.1), rot_z(sx * 8))
        s.add("Tie", RED, wing, h=0.012, tris=500)
    s.add("Tie", RED_DARK, sphere(bt + vec(0, 0, -0.04), 0.1), h=0.012, tris=200)
    # top hat, tipped a little
    Rh = rot_z(-6)
    hc = vec(0.05, 4.08, -0.05)
    brim = fillet([(0, 0), (1.0, 0), (1.06, 0.06), (0.98, 0.1), (0, 0.1)], [0, 0.03, 0.04, 0.03, 0], 4)
    s.lathe("Hat", (36, 34, 38), brim, at=hc, R=Rh)
    crown = fillet([(0, 0.05), (0.66, 0.05), (0.7, 1.2), (0.66, 1.3), (0, 1.3)], [0, 0.0, 0.06, 0.04, 0], 4)
    s.lathe("Hat", (36, 34, 38), crown, at=hc, R=Rh)
    s.lathe("HatBand", RED_DARK, [(0, 0.12), (0.675, 0.12), (0.69, 0.42), (0, 0.42)], at=hc, R=Rh)
    return s


def mouse_king() -> Sculpt:
    """THE MOUSE KING: a bronze mouse in a crown, sitting up and hugging a wedge of cheese."""
    s = Sculpt()
    body = ellipsoid((0, 1.35, 0.15), (1.15, 1.35, 1.05))
    belly = ellipsoid((0, 1.2, -0.35), (0.85, 0.95, 0.6))
    head = ellipsoid((0, 3.0, -0.25), (0.88, 0.82, 0.85))
    snout = ellipsoid((0, 2.85, -0.95), (0.42, 0.38, 0.55), rot_x(-12))
    cheeks = mirror_x(ellipsoid((0.45, 2.75, -0.6), (0.35, 0.3, 0.3)))
    feet = mirror_x(ellipsoid((0.55, 0.16, -0.75), (0.32, 0.16, 0.5)))
    haunch = mirror_x(ellipsoid((0.75, 0.6, 0.15), (0.5, 0.55, 0.7)))
    arms = []
    for sx in (-1, 1):
        arms.append(capsule((sx * 0.85, 2.0, -0.2), (sx * 0.45, 1.55, -0.85), 0.2))
    statue = blend([body, belly, head, snout, cheeks, feet, haunch] + arms, 0.22)
    statue = intersect(statue, half_space((0, 0.0, 0), (0, -1, 0)))
    ears = []
    for sx in (-1, 1):
        ear_c = vec(sx * 0.78, 3.7, -0.05)
        Re = rot(rot_y(-20 * sx), rot_z(25 * sx))
        ear = cylinder(ear_c, 0.62, 0.09, 0.08, Re @ rot_x(90))
        cup = cylinder(ear_c + Re @ vec(0, 0, -0.08), 0.48, 0.06, 0.04, Re @ rot_x(90))
        ears.append(cut(ear, cup, 0.03))
    statue = blend([statue] + ears, 0.08)
    s.add("Bronze", BRONZE, statue, h=0.03, tol=0.006, tris=16000, reflectance=0.12)
    # the tail, curling round behind and up
    tail = [(0.2, 0.25, 1.1), (0.8, 0.2, 1.6), (1.4, 0.45, 1.75), (1.65, 1.0, 1.5), (1.5, 1.5, 1.15), (1.15, 1.7, 1.05)]
    s.rope("Bronze", BRONZE, tail, [0.16, 0.14, 0.12, 0.1, 0.08, 0.06], sides=12, samples=6, reflectance=0.12)
    # face details in darker bronze, a pink nose
    for sx in (-1, 1):
        e = exit_point(head, (sx * 0.34, 3.2, -0.3), (sx * 0.2, 0.05, -1))
        s.add("Eyes", BLACK, sphere(e + vec(0, 0, -0.03), 0.11), h=0.01, tris=300)
        for k, dy in enumerate((-0.04, 0.06)):
            w0 = vec(sx * 0.3, 2.86 + dy, -1.28)
            s.rope("Whiskers", BRONZE_DARK, [tuple(w0), tuple(w0 + vec(sx * 0.45, dy * 2 + 0.04, 0.12)), tuple(w0 + vec(sx * 0.85, dy * 3 + 0.02, 0.3))], 0.018, sides=5, samples=3)
    s.add("Nose", PINK, sphere((0, 2.95, -1.5), 0.13), h=0.01, tris=300)
    # the cheese wedge he's hugging
    wedge_c = vec(0, 1.5, -1.5)
    Rw = rot(rot_y(90), rot_x(0))
    wedge = intersect(cylinder(wedge_c + vec(0, 0, 0.45), 0.75, 0.32, 0.05, Rw @ rot_z(90)), intersect(half_space(wedge_c + vec(0, 0, 0.45), (0.0, 0.5, -0.87)), half_space(wedge_c + vec(0, 0, 0.45), (0.0, -0.5, -0.87))))
    wedge = cut(wedge, union(sphere(wedge_c + vec(0.33, 0.05, -0.05), 0.12), sphere(wedge_c + vec(-0.32, -0.1, 0.1), 0.1)), 0.02)
    s.add("Cheese", CHEESE, wedge, h=0.015, tris=1600)
    # the crown
    cc = vec(0, 3.68, -0.3)
    band = cylinder(cc, 0.5, 0.15, 0.03)
    band = cut(band, cylinder(cc, 0.44, 0.3, 0.0))
    spikes = []
    for k in range(5):
        a = math.radians(90 + 72 * k)
        p = cc + vec(math.cos(a) * 0.47, 0.15, math.sin(a) * 0.47)
        spikes.append(round_cone(p, p + vec(0, 0.32, 0), 0.09, 0.03))
        spikes.append(sphere(p + vec(0, 0.36, 0), 0.06))
    s.add("Gold", GOLD, blend([band] + spikes, 0.03), h=0.012, tris=2500, reflectance=0.35)
    for k in range(5):
        a = math.radians(90 + 72 * k + 36)
        p = cc + vec(math.cos(a) * 0.5, 0.0, math.sin(a) * 0.5)
        s.add("Jewels", RED, sphere(p, 0.06), h=0.008, tris=120)
    return s


def hall_pilaster(height: float = 21.8):
    def build() -> Sculpt:
        """A flat pilaster for the Hall's walls, matching the columns opposite (its foot's middle on
        the wall at the origin, facing -Z, 2.4 wide and standing 0.5 proud): a plinth, the
        columns' base mouldings carried round it, a shaft with five flutes, a necking bead, an
        echinus and an abacus under the beam at `height`. Its back half is buried in the wall."""
        from csg import Solid, frame_mesh
        from mesher import box_mesh
        from props_staff import _pill
        from props_townhall import _turned

        s = Sculpt()
        H = height
        hx, hz = 1.2, 0.5
        s.box("Plinth", MARBLE_DARK, (0.0, 0.5, 0.0), (hx + 0.5, 0.5, hz + 0.5), 0.05)
        base = [
            (0.0, -1.98), (0.0, -1.86), (0.12, -1.82), (0.17, -1.72), (0.12, -1.62), (0.08, -1.58), (0.1, -1.5),
            (0.18, -1.44), (0.3, -1.4), (0.37, -1.32), (0.4, -1.2), (0.37, -1.08), (0.3, -1.0),
        ]
        s.mesh("Marble", MARBLE, _turned(frame_mesh(hx, hz, base), rot_x(90)))
        y0, y1 = 1.98, H - 2.62
        shaft = Solid.of(box_mesh(np.array([0.0, (y0 + y1) / 2, 0.0]), np.array([hx, (y1 - y0) / 2, hz]), 0.0))
        flutes = Solid.union_all([Solid.of(_pill((x, y0 + 0.5, -hz + 0.04), (x, y1 - 0.5, -hz + 0.04), 0.15, 10)) for x in (-0.84, -0.42, 0.0, 0.42, 0.84)])
        s.mesh("Marble", MARBLE, (shaft - flutes).mesh())
        cap = [
            (0.0, -2.62), (0.03, -2.6), (0.1, -2.52), (0.1, -2.47), (0.03, -2.39), (0.0, -2.37), (0.0, -2.02),
            (0.06, -1.97), (0.06, -1.91), (0.03, -1.89), (0.1, -1.8), (0.25, -1.65), (0.4, -1.47), (0.52, -1.33),
            (0.64, -1.19), (0.64, -1.1),
        ]
        s.mesh("Marble", MARBLE, _turned(frame_mesh(hx, hz, cap), rot_x(-90), (0.0, H, 0.0)))
        s.box("Plinth", MARBLE_DARK, (0.0, H - 0.55, 0.0), (hx + 0.7, 0.55, hz + 0.7), 0.06)
        s.box("Plinth", MARBLE_DARK, (0.0, H - 1.03, 0.0), (hx + 0.6, 0.06, hz + 0.6), 0.03)
        return s

    return build


MODELS = {
    "ColumnHall": column(21.8),
    "ColumnPortico": column(18.8),
    "HallPilaster": hall_pilaster(21.8),
    "Pedestal": pedestal,
    "Stanchion": stanchion,
    "VelvetRope": velvet_rope,
    "VelvetRopeShort": lambda: velvet_rope(4.0, sag=0.22),
    "VelvetRopeShop": lambda: velvet_rope(7.2),
    "Bench": bench,
    "SwissWheel": swiss_wheel,
    "BlueWheel": blue_wheel,
    "Edam": edam,
    "CheddarBlock": cheddar_block,
    "Bust": bust,
    "MouseKing": mouse_king,
}
