"""The crew's getaway driver, sculpted in the guards' style (guards.py): a lanky crook in a
black-and-white striped jumper, dark trousers, sneakers, gloves, a red knitted beanie and a black
domino mask, standing with his hands behind his back and whistling, as innocent as can be,
beside a bulging loot sack with a dollar sign on it.

Coordinates as for the guards: feet at y = 0, facing -Z, his own right hand on +X, in studs."""

from __future__ import annotations

import numpy as np

from guards import Rig, Spec, eye_layout, head_shapes, leg_shapes, mouth_at, poly_region, pose, shoe_shape, torso_shape, tube_on
from kit import exit_point, front_z, hand, on_surface, region, smax
from mesher import Piece, merge, mesh_piece, split_mesh
from model import Sculpt
from sdf import (
    Shape,
    blend,
    bumps,
    cut,
    displace,
    ellipsoid,
    frame,
    half_space,
    inflate,
    intersect,
    mirror_x,
    normalize,
    place,
    rot_x,
    rot_y,
    round_cone,
    sphere,
    torus,
    union,
    vec,
)

JUMPER = (238, 236, 230)
STRIPE = (36, 36, 42)
TROUSERS = (58, 60, 72)
GLOVE = (30, 30, 34)
SNEAKER = (46, 48, 58)
SOLE = (240, 240, 236)
BEANIE = (178, 44, 48)
MASK = (24, 24, 28)
WHITE = (250, 250, 246)
PUPIL = (24, 22, 28)
LIPS = (206, 128, 116)
MOUTH = (90, 30, 36)
SACK = (190, 154, 104)
SACK_DARK = (150, 116, 74)
ROPE = (120, 92, 58)
DOLLAR = (46, 120, 66)

DRIVER = Spec(
    name="Driver",
    skin=(232, 184, 146),
    hair=(52, 38, 32),
    legs=1.1,
    width=0.86,
    head=0.88,
    head_long=1.06,
    jaw=0.92,
    nose="long",
    brows="bushy",
    mouth="hidden",
    look=(0.6, 0.04, -0.8),
    tie=False,
    pose="behindBack",
)

STRIPE_W = 0.23  # each stripe, black or white, is this tall


def _bands(coord, black: bool, lo, hi) -> Shape:
    """Bands STRIPE_W wide along a stripe coordinate, alternately black and white, black first:
    negative inside the black bands (or inside the white ones, if not black)."""
    w = STRIPE_W

    def f(p):
        u = np.mod(coord(p) + w / 2, 2 * w) - w
        d = np.abs(u) - w / 2
        return d if black else -d

    return Shape(f, lo, hi)


def _sleeve_fields(torso: Shape, arms: dict, r_sleeve: float):
    """Two fields for laying out a jumper's stripes: which is nearer, the body or a sleeve
    (negative on a sleeve), and the length down the arm, from the shoulder, on the sleeves."""
    segs = []
    for a in arms.values():
        S, E, W = vec(a["S"]), vec(a["E"]), vec(a["W"])
        segs.append((S, E, 0.0))
        segs.append((E, W, float(np.linalg.norm(E - S))))

    def nearest(p):
        best, s = None, None
        for A, B, start in segs:
            L = float(np.linalg.norm(B - A))
            d = (B - A) / L
            t = np.clip((p - A) @ d, 0.0, L)
            dist = np.linalg.norm(p - (A + t[:, None] * d), axis=1) - r_sleeve
            if best is None:
                best, s = dist, start + t
            else:
                s = np.where(dist < best, start + t, s)
                best = np.minimum(best, dist)
        return best, s

    def side(p):
        return nearest(p)[0] - torso.f(p)

    def down_arm(p):
        return nearest(p)[1]

    return side, down_arm


def _smooth_closed(pts, rounds: int = 2):
    """Chaikin corner cutting on a closed outline: rounds its corners off."""
    p = np.asarray(pts, dtype=float)
    for _ in range(rounds):
        q = np.roll(p, -1, axis=0)
        p = np.stack([0.75 * p + 0.25 * q, 0.25 * p + 0.75 * q], axis=1).reshape(-1, 2)
    return [tuple(x) for x in p]


def _cuff_section(radius: float, ribs: int, depth: float, per_rib: int = 8):
    """A circle with soft knitted ribs round it, counterclockwise seen from above."""
    n = ribs * per_rib
    th = np.linspace(0.0, 2 * np.pi, n, endpoint=False)
    r = radius + depth * np.cos(th * ribs)
    return [(float(r[i] * np.cos(th[i])), float(-r[i] * np.sin(th[i]))) for i in range(n)]


def _sack(s: Sculpt, c):
    """A bulging burlap loot sack standing on the ground at c, gathered and tied at the neck,
    with a patch sewn on and a big green dollar sign on its front."""
    c = vec(c)
    lumps = [
        ellipsoid(c + vec(0.0, 0.74, 0.0), (0.66, 0.74, 0.56)),
        sphere(c + vec(0.3, 0.5, -0.18), 0.42),
        sphere(c + vec(-0.32, 0.62, 0.1), 0.4),
        sphere(c + vec(0.05, 1.05, -0.12), 0.36),
    ]
    body = blend(lumps, 0.2)
    neck = round_cone(c + vec(0.0, 1.25, 0.02), c + vec(0.0, 1.66, 0.04), 0.26, 0.13)
    tuft = displace(ellipsoid(c + vec(0.0, 1.76, 0.04), (0.27, 0.12, 0.24)), bumps(18, 5), 0.03)
    sack = blend([body, neck, tuft], 0.1)
    sack = intersect(sack, half_space(c + vec(0, 0.02, 0), (0, -1, 0)), 0.04)
    sack = displace(sack, bumps(9, 2), 0.02)
    s.add("Sack", SACK, sack, h=0.02, tris=2800)
    rope = place(torus((0, 0, 0), 0.17, 0.045), rot_x(8), c + vec(0.0, 1.46, 0.03))
    tail = round_cone(c + vec(0.12, 1.44, -0.12), c + vec(0.3, 1.12, -0.3), 0.04, 0.035)
    s.add("Rope", ROPE, blend([rope, tail], 0.03), h=0.01, tris=600)
    cx, cy = float(c[0]), float(c[1])
    curve = [(0.15, 1.0), (0.07, 1.07), (-0.06, 1.07), (-0.15, 0.99), (-0.13, 0.89), (0.0, 0.83), (0.13, 0.77), (0.16, 0.67), (0.08, 0.59), (-0.07, 0.59), (-0.16, 0.66)]
    sign = [
        tube_on(sack, [(cx + x, cy + y) for x, y in curve], 0.042, 0.0, samples=4, k=0.01),
        tube_on(sack, [(cx, cy + 1.16), (cx, cy + 0.5)], 0.04, 0.0, samples=2),
    ]
    s.add("Dollar", DOLLAR, union(*sign), h=0.01, tris=1000)
    patch = poly_region([(cx + 0.3, cy + 0.3), (cx + 0.54, cy + 0.34), (cx + 0.52, cy + 0.56), (cx + 0.28, cy + 0.52)])
    s.add("SackPatch", SACK_DARK, on_surface(sack, patch, 0.02, 0.03, 0.01), h=0.008, tris=250)
    s.anchor("Sack", c + vec(0, 0.9, 0), size=(1.4, 1.8, 1.2))


def sculpt_driver(g: Spec = DRIVER) -> Sculpt:
    s = Sculpt()
    r = Rig(g)
    R = r.R
    body = torso_shape(g, r)
    arms = pose(g, r, body)

    # ---- trousers, with the hems rolled up over the sneakers
    legs = leg_shapes(g, r)
    trousers = blend([inflate(body, 0.035)] + legs, 0.14)
    trousers = intersect(trousers, half_space((0, r.waist + 0.02, 0), (0, 1, 0)), 0.03)
    s.add("Trousers", TROUSERS, trousers, h=0.028, tris=2400)
    rolls = [place(torus((0, 0, 0), 0.3, 0.07), None, (sx * r.hipx * 1.03, 0.8, 0.03)) for sx in (-1, 1)]
    s.add("Trousers", TROUSERS, union(*rolls), h=0.012, tris=500)

    # ---- sneakers, each with a white flash on its outer side
    for sx in (-1, 1):
        x = sx * r.hipx * 1.04
        up, so = shoe_shape(x, -8 * sx)
        s.add("Sneakers", SNEAKER, up, h=0.022, tris=700)
        s.add("Soles", SOLE, so, h=0.014, tris=450)
        flash = intersect(inflate(up, 0.012), ellipsoid((x + sx * 0.27, 0.27, -0.2), (0.1, 0.075, 0.24), rot_y(-8 * sx)), 0.01)
        s.add("Soles", SOLE, flash, h=0.008, tris=200)

    # ---- the striped jumper, untucked, with long sleeves down to the gloves: level stripes round
    # the body, rings round the sleeves, the bottom band black like a ribbed hem
    r_up = 0.25
    r_sleeve = r_up + 0.07
    y0 = r.waist - 0.24
    torso = inflate(body, 0.045)
    jumper = [intersect(torso, half_space((0, y0, 0), (0, -1, 0)), 0.07)]
    for a in arms.values():
        S_, E_, W_ = a["S"], a["E"], a["W"]
        jumper.append(blend([round_cone(S_, E_, r_sleeve, r_up * 0.86 + 0.06), round_cone(E_, W_, r_up * 0.84 + 0.06, r_up * 0.64 + 0.05)], 0.08))
    jumper = blend(jumper, 0.12)
    lo, hi = jumper.lo - 0.05, jumper.hi + 0.05
    side, down_arm = _sleeve_fields(torso, arms, r_sleeve)

    def level(p):
        return p[:, 1] - y0

    # mesh the jumper once, part it at the shoulder seams, then cut each part along its stripes'
    # edges (level on the body, ringing the sleeves): flush bands with nothing hidden under them
    sleeves, body_part = split_mesh(mesh_piece(Piece(jumper, h=0.02, tris=3200)), side)
    whites, blacks = [], []
    for part, coord in ((body_part, level), (sleeves, down_arm)):
        black, white = split_mesh(part, _bands(coord, True, lo, hi).f, along=coord, step=0.115)
        whites.append(white)
        blacks.append(black)
    s.mesh("Jumper", JUMPER, merge(whites))
    s.mesh("Stripes", STRIPE, merge(blacks))
    s.add("Stripes", STRIPE, place(torus((0, 0, 0), 0.37, 0.065), rot_x(12), (0, r.sh + 0.06, 0.08)), h=0.012, tris=600)

    # ---- gloves, their cuffs over the sleeves
    for side, a in arms.items():
        W_ = a["W"]
        fwd = normalize(vec(a["fwd"]))
        hnd = hand(W_, a["fwd"], a["back"], side, curl=a["curl"], thumb=a["thumb"], chub=1.05)
        cuff = round_cone(W_ - fwd * 0.22, W_ + fwd * 0.02, r_up * 0.64 + 0.075, r_up * 0.64 + 0.04)
        s.add("Gloves", GLOVE, blend([hnd, cuff], 0.04), h=0.014, tris=1800, reflectance=0.04)

    # ---- the head, its lips puckered to whistle
    head, cranium = head_shapes(g, r)
    my = mouth_at(g, r)
    zf = front_z(head, 0, my)
    head_cut = cut(head, ellipsoid((0, my, zf - 0.01), (0.06 * R, 0.07 * R, 0.16 * R)), 0.02)
    s.add("Skin", g.skin, head_cut, h=0.016, tris=6000)
    lips = place(torus((0, 0, 0), 0.085 * R, 0.042 * R), rot_x(90), (0, my, zf - 0.03))
    s.add("Lips", LIPS, lips, h=0.008, tris=400)
    s.add("Mouth", MOUTH, ellipsoid((0, my, zf + 0.06), (0.07 * R, 0.08 * R, 0.08 * R)), h=0.01, tris=150)

    # eyes glancing off to one side
    eyes = eye_layout(g, r, head)
    whites, pupils = [], []
    look = normalize(g.look)
    for sx, c, Re in eyes:
        white = ellipsoid(c, (0.17 * R, 0.21 * R, 0.13 * R), Re)
        whites.append(white)
        front = exit_point(white, c, look)
        Rp = frame(look, (0, 1, 0))
        pupils.append(ellipsoid(front - look * 0.018, (0.085 * R, 0.1 * R, 0.04 * R), Rp))
        whites.append(sphere(front + Rp @ vec(0.03 * R, 0.045 * R, 0.0) - look * 0.005, 0.024 * R))
    s.add("EyeWhites", WHITE, union(*whites), h=0.009, tris=900)
    s.add("Pupils", PUPIL, union(*pupils), h=0.006, tris=500, reflectance=0.1)

    # the domino mask across the eyes and over the bridge of the nose, holes round the eyes
    ey = float(eyes[0][1][1])
    outline = [(-0.68, 0.04), (-0.56, 0.21), (-0.3, 0.27), (-0.09, 0.19), (0.0, 0.17), (0.09, 0.19), (0.3, 0.27), (0.56, 0.21), (0.68, 0.04), (0.56, -0.14), (0.32, -0.22), (0.12, -0.13), (0.0, -0.09), (-0.12, -0.13), (-0.32, -0.22), (-0.56, -0.14)]
    mask = on_surface(head, poly_region([(x * R, ey + y * R) for x, y in _smooth_closed(outline)]), 0.05, 0.03, 0.015)
    for sx, c, Re in eyes:
        mask = cut(mask, ellipsoid(c, (0.2 * R, 0.235 * R, 0.6 * R), Re), 0.015)
    s.add("Mask", MASK, mask, h=0.01, tris=1800, reflectance=0.06)

    # bushy brows, one cocked, sitting on the mask's top edge
    ex = abs(float(eyes[0][1][0]))
    hair_bits = []
    for sx in (1, -1):
        lift = 0.06 * R if sx < 0 else 0.0
        pts = [(sx * (ex - 0.17 * R), ey + 0.28 * R + lift * 0.6), (sx * ex, ey + 0.33 * R + lift), (sx * (ex + 0.17 * R), ey + 0.28 * R + lift * 0.5)]
        brow = tube_on(head, pts, [0.064, 0.074, 0.054], 0.0, samples=5, k=0.02)
        hair_bits.append(displace(brow, bumps(34, 7 + sx), 0.012))

    # ---- the beanie: a slouchy knitted crown over an upright ribbed cuff, ears showing
    hc = r.hc
    cuff_lo = ey + 0.5 * R
    rows = [(0.0, 0.94), (0.012, 0.975), (0.035, 0.995), (0.07, 1.0), (0.23, 0.975), (0.265, 0.965), (0.288, 0.945), (0.3, 0.91)]
    s.loft("Beanie", BEANIE, _cuff_section(0.86, 20, 0.016), [(cuff_lo + y, k) for y, k in rows], at=(0, 0, 0.03))
    crown = blend([ellipsoid((0, cuff_lo + 0.28, 0.05), (0.78, 0.5, 0.8)), ellipsoid((0, cuff_lo + 0.56, 0.22), (0.5, 0.3, 0.52))], 0.15)
    crown = intersect(crown, half_space((0, cuff_lo + 0.2, 0), (0, -1, 0)), 0.03)
    s.add("Beanie", BEANIE, displace(crown, bumps(26, 3), 0.008), h=0.018, tris=2400)
    top_y = float(crown.hi[1])

    # short hair round the back and sides below the cuff, and sideburns
    lowest = hc - 0.26 * R

    def hair_fn(p):
        d = cranium.f(p) - 0.05
        d = smax(d, p[:, 1] - (cuff_lo + 0.04), 0.02)
        edge = lowest + 0.035 * np.cos(p[:, 0] * 7.5) + 0.02 * np.sin(p[:, 0] * 15 + 1.0)
        d = smax(d, edge - p[:, 1], 0.03)
        d = smax(d, -0.12 * R - p[:, 2], 0.04)
        return d

    hair = region(hair_fn, cranium.lo - 0.06, cranium.hi + 0.06)
    burns = mirror_x(ellipsoid((0.87 * R, hc - 0.08 * R, -0.12 * R), (0.085 * R, 0.24 * R, 0.15 * R), rot_y(-20)))
    burns = intersect(burns, Shape(lambda p: cranium.f(p) - 0.06, cranium.lo - 0.1, cranium.hi + 0.1), 0.02)
    hair_bits.append(blend([hair, burns], 0.06))
    s.add("Hair", g.hair, union(*hair_bits), h=0.012, tris=2000)

    # ---- the loot sack by his left foot
    _sack(s, (-1.6, 0.0, -0.3))

    s.anchor("Body", (0, (top_y + 0.1) / 2, 0.05), size=(2 * r.w + 0.3, top_y + 0.1, 1.5))
    return s


MODELS = {
    "CrewDriver": lambda: sculpt_driver(DRIVER),
}
