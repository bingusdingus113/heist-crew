"""The Hall of Giants: Gorgonzilla (a tyrannosaur skeleton with something in its jaws), the
Woolly Mousemoth, a flying Pterobrie, Mount Fondue, the giants' fossils and a nest of eggs.

Coordinates as everywhere in tools/sculpt: y up, studs; each model says which way it faces.
"""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, extrude_mesh, sheet_mesh, sphere_mesh
from kit import exit_point
from mesher import Mesh, lathe_mesh, mesh_piece, merge, sweep_mesh, Piece
from model import Sculpt
from palette import CHEESE, LEAF, LEAF_DARK, LEAF_LIGHT, RIND, WAX
from sdf import (
    blend,
    bumps,
    catmull_rom,
    cut,
    displace,
    ellipsoid,
    frame,
    intersect,
    half_space,
    place,
    rot_x,
    rot_y,
    rot_z,
    round_box,
    round_cone,
    sphere,
    union,
    vec,
)

BONE = (240, 226, 194)
BONE_DARK = (214, 194, 154)
STEEL = (92, 98, 110)
FUR = (124, 78, 50)
FUR_DARK = (92, 56, 38)
FUR_LIGHT = (158, 104, 66)
SKIN = (222, 168, 150)
IVORY = (246, 234, 206)
STONE = (150, 140, 128)
ROCK = (104, 84, 74)
ROCK_DARK = (78, 62, 58)
SAND = (222, 190, 136)
LAVA = (255, 190, 52)


def _solid(shape, h: float, tol: float, tris: int | None = None) -> Mesh:
    return mesh_piece(Piece(shape, h, tris, 220.0, None, tol))


def _bone(a, b, ra: float, rb: float, thin: float = 0.6):
    """A long bone: a shaft with knobbly ends."""
    a, b = vec(a), vec(b)
    d = (b - a) / np.linalg.norm(b - a)
    side = np.cross(d, vec(0, 0, 1) if abs(d[2]) < 0.8 else vec(0, 1, 0))
    side = side / np.linalg.norm(side)
    m = (a + b) / 2
    r = min(ra, rb) * thin
    knobs = [ellipsoid(a + side * ra * 0.45, (ra * 0.72,) * 3), ellipsoid(a - side * ra * 0.45, (ra * 0.72,) * 3)]
    knobs += [ellipsoid(b + side * rb * 0.45, (rb * 0.7,) * 3), ellipsoid(b - side * rb * 0.45, (rb * 0.7,) * 3)]
    return blend([round_cone(a, m, ra * 0.62, r), round_cone(m, b, r, rb * 0.62), *knobs], 0.18 * max(ra, rb) + 0.05)


def _claw(p, d, length: float, r: float) -> Mesh:
    d = vec(d) / np.linalg.norm(d)
    p = vec(p)
    pts = [p, p + d * length * 0.5 + vec(0, 0.04, 0), p + d * length + vec(0, -length * 0.35, 0)]
    return sweep_mesh(pts, [r, r * 0.75, r * 0.12], 8, 3)


# ------------------------------------------------------------------ Gorgonzilla


def gorgonzilla() -> Sculpt:
    """A tyrannosaur skeleton on the prowl along -X, 44 long and 19 tall, tail out behind, its head
    turned a little toward the door, a great wedge of cheese in its jaws. Feet on y = 0."""
    s = Sculpt()
    spine = catmull_rom(
        [(25.5, 10.6, 3.4), (20.5, 10.0, 2.2), (15.0, 10.2, 1.0), (9.5, 11.0, 0.2), (4.5, 12.0, 0), (0.0, 12.6, 0), (-4.5, 13.0, 0), (-8.5, 14.0, 0), (-11.2, 15.8, -0.1), (-12.8, 17.6, -0.4), (-14.3, 18.6, -0.8)],
        24,
    )
    spine = np.asarray(spine, dtype=np.float64)
    seg = np.linalg.norm(np.diff(spine, axis=0), axis=1)
    run = np.r_[0, np.cumsum(seg)]
    total = run[-1]

    def on(d: float):
        p = np.array([np.interp(d, run, spine[:, k]) for k in range(3)])
        q = np.array([np.interp(min(d + 0.2, total), run, spine[:, k]) for k in range(3)])
        r = np.array([np.interp(max(d - 0.2, 0), run, spine[:, k]) for k in range(3)])
        t = (q - r) / np.linalg.norm(q - r)
        return p, t

    # the backbone: spool-shaped vertebrae, each with a spine on top (and wings near the hips)
    d = 0.5
    vertebrae, spines = [], []
    while d < total - 0.3:
        u = d / total
        size = float(np.interp(u, [0, 0.25, 0.5, 0.62, 0.8, 1.0], [0.16, 0.42, 0.72, 0.8, 0.72, 0.5]))
        step = size * 1.42
        p, t = on(d)
        prof = [(0, -0.6), (0.92, -0.58), (1.0, -0.45), (0.72, -0.12), (0.72, 0.12), (1.0, 0.45), (0.92, 0.58), (0, 0.6)]
        up = vec(0, 1, 0) - t * t[1]
        up = up / np.linalg.norm(up)
        R = np.stack([np.cross(t, up), t, up], axis=1)
        vertebrae.append(lathe_mesh([(r * size * 0.86, y * size * 1.1) for r, y in prof], 9 if size > 0.4 else 7, R, p, 40.0))
        tall = float(np.interp(u, [0, 0.2, 0.45, 0.6, 0.8, 0.95, 1.0], [0.2, 0.9, 1.9, 2.1, 1.6, 1.1, 0.8]))
        side = np.cross(t, up)
        fin = [(-0.42 * size, 0.6 * size), (0.42 * size, 0.6 * size), (0.2 * size, tall + 0.5 * size), (-0.34 * size, tall + 0.6 * size)]
        spines.append(extrude_mesh(fin, -0.13 * size - 0.03, 0.13 * size + 0.03, R=np.stack([-t, up, -side], axis=1), t=p))
        if u < 0.5 and size > 0.3:
            # a chevron hanging under the tail, and little side wings
            hang = [(-0.2 * size, -0.6 * size), (0.2 * size, -0.6 * size), (0.42 * size, -tall * 0.8 - 0.5 * size), (0.2 * size, -tall * 0.8 - 0.55 * size)]
            spines.append(extrude_mesh(hang, -0.1 * size - 0.02, 0.1 * size + 0.02, R=np.stack([-t, up, -side], axis=1), t=p))
            wing = tall * 0.6
            for sg in (-1, 1):
                q = p + side * sg * size * 0.6
                spines.append(sweep_mesh([q, q + side * sg * wing * 0.5 + up * 0.05, q + side * sg * wing - t * 0.1], [0.18 * size, 0.14 * size, 0.08 * size], 6, 2))
        d += step
    s.mesh("Backbone", BONE, merge(vertebrae))
    s.mesh("BoneDark", BONE_DARK, merge(spines))

    # ribs: long hoops from the back round to the belly, and belly ribs between them
    ribs = []
    for k in range(12):
        x = 0.62 + 0.0185 * k * 1.0
        p, t = on(total * x)
        f = math.sin(math.pi * (k + 1.6) / 14.2)
        wide, deep = 1.0 + 2.1 * f, 1.8 + 4.4 * f
        r = 0.15 + 0.07 * f
        for sg in (-1, 1):
            z = vec(0, 0, sg)
            pts = [p + vec(0, 0.1, 0), p + z * wide * 0.72 + vec(0.1, 0.1, 0), p + z * wide + vec(0.45, -deep * 0.36, 0), p + z * wide * 0.86 + vec(0.7, -deep * 0.72, 0), p + z * wide * 0.4 + vec(0.5, -deep, 0)]
            ribs.append(sweep_mesh(pts, [r * 1.1, r * 1.2, r, r * 0.9, r * 0.55], 7, 4))
        if 1 < k < 11:
            c = p + vec(0.5, -deep - 0.08, 0)
            ribs.append(sweep_mesh([c + vec(0.35, 0.25, -wide * 0.45), c, c + vec(0.35, 0.25, wide * 0.45)], 0.09, 6, 3))
    s.mesh("Ribs", BONE, merge(ribs))

    # hips, shoulder blades
    hip = on(total * 0.535)[0]
    pelvis = []
    for sg in (-1, 1):
        blade = blend(
            [
                ellipsoid(hip + vec(-0.2, 0.55, sg * 0.95), (2.7, 1.35, 0.26), rot_z(4)),
                ellipsoid(hip + vec(0.1, -0.7, sg * 1.05), (0.95, 0.8, 0.42)),
                round_cone(hip + vec(-0.4, -1.0, sg * 1.0), hip + vec(-1.9, -4.0, sg * 0.35), 0.42, 0.3),
                round_cone(hip + vec(0.7, -1.0, sg * 1.0), hip + vec(3.3, -3.2, sg * 0.4), 0.36, 0.2),
            ],
            0.25,
        )
        pelvis.append(cut(blade, ellipsoid(hip + vec(0.1, -0.75, sg * 1.45), (0.5, 0.5, 0.4)), 0.08))
        pelvis.append(round_cone(hip + vec(-1.2, -4.1, sg * 0.3), hip + vec(-3.0, -4.3, sg * 0.1), 0.42, 0.22))
        sh = on(total * 0.835)[0]
        socket = sh + vec(-0.4, -3.3, sg * 1.75)
        pelvis.append(
            blend(
                [
                    round_cone(sh + vec(2.9, -0.6, sg * 1.95), sh + vec(0.6, -2.4, sg * 2.1), 0.34, 0.24),
                    round_cone(sh + vec(0.6, -2.4, sg * 2.1), socket, 0.26, 0.36),
                    ellipsoid(sh + vec(-0.2, -3.5, sg * 1.4), (0.75, 0.55, 0.3), rot_z(-30)),
                    round_cone(socket, sh + vec(-0.9, -4.3, sg * 0.3), 0.26, 0.2),
                ],
                0.25,
            )
        )
    s.add("Bone", BONE, union(*pelvis), h=0.09, tol=0.02, tris=5200)

    # legs: the near one forward, the far one pushing off behind
    legs = []
    claws = []
    for sg, knee, ankle, ball, heel in (
        (-1, (-2.6, 7.4), (0.6, 3.0), (-1.0, 0.75), 1.0),
        (1, (-0.6, 6.9), (3.6, 3.6), (2.6, 0.85), 1.0),
    ):
        z = sg * 1.75
        h = hip + vec(0.1, -0.7, 0)
        a = (float(h[0]), float(h[1]), sg * 1.35)
        k = (knee[0], knee[1], z)
        an = (ankle[0], ankle[1], z)
        b = (ball[0], ball[1], z)
        legs += [_bone(a, k, 0.78, 0.82), _bone(k, an, 0.66, 0.5), round_cone((k[0] + 0.35, k[1] - 0.6, z + sg * 0.42), (an[0] + 0.1, an[1] + 0.3, z + sg * 0.3), 0.2, 0.14)]
        for off in (-0.3, 0.0, 0.3):
            legs.append(round_cone((an[0], an[1], z + off), (b[0], b[1], z + off * 1.7), 0.25, 0.24))
        for fan in (-26, 0, 26):
            dv = vec(-math.cos(math.radians(fan)), 0, math.sin(math.radians(fan)))
            q = vec(*b) + vec(0, -0.1, 0) + dv * 0.2
            m1, m2, m3 = q + dv * 0.9 + vec(0, 0.02, 0), q + dv * 1.65 + vec(0, -0.12, 0), q + dv * 2.3 + vec(0, -0.3, 0)
            legs += [round_cone(q, m1, 0.3, 0.24), round_cone(m1, m2, 0.26, 0.2), round_cone(m2, m3, 0.22, 0.17)]
            claws.append(_claw(m3, dv, 0.8, 0.17))
        legs.append(round_cone(vec(*b) + vec(0.5, 0.5, 0), vec(*b) + vec(1.1, 0.35, sg * -0.35), 0.16, 0.1))
    s.add("Bone", BONE, blend(legs, 0.05), h=0.085, tol=0.018, tris=8000)

    # famously tiny arms, one holding a cocktail fork
    arms = []
    for sg in (-1, 1):
        sh = on(total * 0.835)[0] + vec(-0.4, -3.3, sg * 1.75)
        el = sh + vec(0.2, -1.35, sg * 0.2)
        wr = el + vec(-1.3, 0.25, -sg * 0.1)
        arms += [_bone(sh, el, 0.3, 0.26), _bone(el, wr, 0.2, 0.17)]
        for f in (-0.13, 0.13):
            tip = wr + vec(-0.55, -0.1, f * 1.6)
            arms.append(round_cone(wr, tip, 0.13, 0.09))
            claws.append(_claw(tip, (-1, -0.5, 0), 0.38, 0.09))
        if sg < 0:
            s.cyl("Steel", (206, 210, 218), wr + vec(-0.35, -0.9, 0), wr + vec(-0.35, 1.5, 0), 0.07, 0.03, tol=0.02, reflectance=0.25)
            for f in (-0.16, 0, 0.16):
                s.cyl("Steel", (206, 210, 218), wr + vec(-0.35, 1.45, f), wr + vec(-0.35, 2.15, f), 0.045, 0.02, tol=0.02, reflectance=0.25)
            s.box("Steel", (206, 210, 218), wr + vec(-0.35, 1.48, 0), (0.045, 0.05, 0.2), 0.02, reflectance=0.25)
    s.add("Bone", BONE, blend(arms, 0.04), h=0.06, tol=0.015, tris=2600)

    # the skull, turned toward the door
    jaw_open = 24
    neck = spine[-1]
    H = frame(vec(-0.93, -0.12, -0.36), vec(0, 1, 0))  # local -Z is where the head points

    def put(shape):
        return place(shape, H, vec(neck) + vec(-0.3, 0.1, -0.1))

    def spot(p):
        return H @ vec(p) + vec(neck) + vec(-0.3, 0.1, -0.1)

    dome = blend(
        [
            ellipsoid((0, 0.35, -1.0), (1.45, 1.35, 1.5)),
            round_box((0, 0.35, -3.6), (0.78, 0.78, 2.2), 0.45),
            ellipsoid((0, 0.1, -5.7), (0.78, 0.9, 0.95)),
            ellipsoid((0, -0.2, -2.4), (1.18, 0.75, 2.2)),
        ],
        0.55,
    )
    for sx in (-1, 1):
        dome = blend([dome, ellipsoid((sx * 0.95, 1.15, -2.1), (0.35, 0.28, 0.62)), ellipsoid((sx * 1.2, -0.75, -0.55), (0.3, 0.7, 0.5))], 0.2)
    holes = []
    for sx in (-1, 1):
        holes += [
            ellipsoid((sx * 1.25, 0.5, -1.75), (1.0, 0.54, 0.46)),  # eye
            ellipsoid((sx * 1.05, 0.0, -3.4), (0.95, 0.52, 0.8)),  # cheek window
            ellipsoid((sx * 1.35, 0.05, -0.5), (0.85, 0.66, 0.34)),
            ellipsoid((sx * 0.7, 0.42, -5.75), (0.55, 0.2, 0.42)),  # nostril
        ]
    skull = cut(dome, union(*holes), 0.12)
    skull = cut(skull, round_box((0, -1.6, -3.4), (3, 0.75, 4.2), 0.05), 0.06)
    hollow = blend([ellipsoid((0, 0.35, -1.0), (0.95, 0.9, 1.05)), round_box((0, 0.2, -3.8), (0.4, 0.45, 2.0), 0.3)], 0.3)
    s.add("Hollow", (74, 58, 46), put(hollow), h=0.12, tol=0.04, tris=500)
    J = rot_x(-jaw_open)
    hinge = vec(0, -1.0, -0.5)

    def low(p):
        return J @ (vec(p) - hinge) + hinge

    jaw = blend(
        [round_cone(low((sx * 1.05, -1.25, -0.6)), low((sx * 0.55, -1.5, -5.2)), 0.42, 0.34) for sx in (-1, 1)]
        + [ellipsoid(low((0, -1.5, -5.4)), (0.72, 0.36, 0.62), J)]
        + [ellipsoid(low((sx * 1.1, -1.0, -1.3)), (0.2, 0.55, 0.95), J) for sx in (-1, 1)],
        0.25,
    )
    s.add("Skull", BONE, blend([put(skull), put(jaw)], 0.02), h=0.075, tol=0.014, tris=9000)
    teeth = []
    for sx in (-1, 1):
        for k in range(9):
            f = k / 8
            x = sx * float(np.interp(f, [0, 0.8, 1], [0.92, 0.66, 0.3]))
            z = -1.9 - 4.35 * f
            tall = 0.72 - 0.25 * abs(f - 0.55)
            teeth.append((spot((x, -0.72, z)), spot((x * 1.02, -0.72 - tall, z + 0.14)), 0.16))
            if k < 8:
                xl = sx * float(np.interp(f, [0, 0.8, 1], [0.8, 0.58, 0.3]))
                teeth.append((spot(low((xl, -1.15, z + 0.25))), spot(low((xl, -1.15 + tall * 0.75, z + 0.35))), 0.13))
    s.mesh("Teeth", IVORY, merge([sweep_mesh([a, (vec(a) + vec(b)) / 2, b], [r, r * 0.72, 0.02], 6, 1) for a, b, r in teeth]))
    s.mesh("Claws", (150, 128, 96), merge(claws))

    # a wedge of cheese clamped in its teeth
    wedge = Solid.of(extrude_mesh([(-1.9, -0.05), (1.7, -1.35), (1.7, 1.25)], -0.75, 0.75, R=rot_x(-90)))
    rng = np.random.default_rng(66)
    for _ in range(9):
        q = vec(rng.uniform(-0.6, 1.8), rng.choice([-0.78, 0.78]), rng.uniform(-0.9, 0.9))
        wedge = wedge - Solid.of(sphere_mesh(q, float(rng.uniform(0.16, 0.36)), tol=0.02))
    W = H @ rot_y(90) @ rot_z(12)
    m = wedge.mesh()
    c = spot((0, -1.55, -4.3))
    s.mesh("Cheese", CHEESE, Mesh((m.verts @ W.T + c).astype(np.float32), m.faces, (m.normals @ W.T).astype(np.float32)))
    rind = extrude_mesh([(1.66, -1.38), (1.92, -1.42), (1.92, 1.32), (1.66, 1.28)], -0.79, 0.79, R=W @ rot_x(-90), t=c)
    s.mesh("Rind", RIND, rind)

    # the steel that holds it all up
    for u in (0.2, 0.36, 0.53, 0.74):
        p, _ = on(total * u)
        low_y = float(p[1]) - 0.55
        s.cyl("Mount", STEEL, (p[0], 0, p[2]), (p[0], low_y, p[2]), 0.13, 0.0, tol=0.03, reflectance=0.1)
        s.lathe("Mount", STEEL, [(0, 0), (0.7, 0), (0.7, 0.08), (0.2, 0.2), (0, 0.2)], at=(p[0], 0, p[2]), segments=14, reflectance=0.1)
        s.ring("Mount", STEEL, (p[0], low_y + 0.35, p[2]), 0.62, 0.07, R=rot_z(90), tol=0.03, arc=(180, 360), reflectance=0.1)
    return s


# ------------------------------------------------------------------ the Woolly Mousemoth


def mousemoth() -> Sculpt:
    """An ice-age giant, half mouse and half mammoth: a shaggy humped body, long curved tusks, a
    trunk curled round a wheel of cheese, round mouse ears and a long bare tail. Faces -Z, 12 tall,
    feet on y = 0."""
    s = Sculpt()
    body = blend(
        [
            ellipsoid((0, 6.6, 1.2), (3.2, 3.2, 4.4)),
            ellipsoid((0, 8.6, -0.6), (2.6, 2.5, 2.7)),
            ellipsoid((0, 6.0, 4.0), (2.7, 2.7, 2.6)),
        ],
        1.0,
    )
    head = blend([ellipsoid((0, 8.9, -4.0), (2.1, 2.2, 2.0)), ellipsoid((0, 10.6, -3.7), (1.35, 1.2, 1.3)), ellipsoid((0, 8.0, -5.2), (1.3, 1.3, 1.2))], 0.7)
    legs = []
    for sx in (-1, 1):
        legs += [round_cone((sx * 1.9, 5.2, -1.6), (sx * 2.0, 0.9, -1.9), 1.35, 1.05), round_cone((sx * 1.9, 5.0, 4.0), (sx * 2.0, 0.9, 4.2), 1.4, 1.05)]
    core = blend([body, head, *legs], 0.6)
    core = displace(core, bumps(1.5, 11), 0.12)
    s.add("Fur", FUR, core, h=0.13, tol=0.035, tris=8000)
    # hanging locks: rows of tapering strands along the flanks, the hump, the cheeks and the legs
    rng = np.random.default_rng(12000)
    dark, light = [], []

    def lock(p, n, length, wide, lean):
        """A flat tapering lock from p on the coat, hanging down and out along n."""
        p, n = vec(p), vec(n)
        out = vec(n[0], 0, n[2])
        out = out / max(float(np.linalg.norm(out)), 1e-6)
        q = p - n * 0.12
        pts = [q, q + out * 0.22 + vec(lean * 0.3, -length * 0.45, 0), q + out * 0.12 + vec(lean, -length, 0)]
        side = np.cross(out, vec(0, 1, 0))
        P = []
        for t, w in zip(catmull_rom(np.array(pts), 3), np.interp(np.linspace(0, 1, 7), [0, 0.35, 1], [0.8, 1.0, 0.04])):
            t = np.asarray(t, dtype=np.float64)
            P.append([t - side * wide * w, t + out * 0.13 * w, t + side * wide * w])
        return sheet_mesh(np.array(P), 0.07, closed_u=False, flip=True)

    coat = core
    for ring_y, spread, length in ((9.6, 0.9, 1.7), (8.3, 1.0, 1.9), (7.0, 1.0, 2.1), (5.6, 1.0, 2.5), (4.5, 1.0, 2.3)):
        for a in np.linspace(0, 360, 30, endpoint=False):
            a = math.radians(float(a) + rng.uniform(-5, 5))
            direction = vec(math.cos(a), 0, math.sin(a))
            start = vec(0, ring_y + rng.uniform(-0.3, 0.3), 1.2 if ring_y < 9 else -0.4)
            try:
                p = exit_point(coat, start, direction, 9.0, 0.02)
            except ValueError:
                continue
            if p[2] < -3.4:
                continue  # the head has its own
            m = lock(p, direction, length * rng.uniform(0.8, 1.15), rng.uniform(0.32, 0.5), rng.uniform(-0.25, 0.25))
            (light if rng.random() < 0.35 else dark).append(m)
    for sx in (-1, 1):
        for (lx, lz) in ((sx * 2.0, -1.8), (sx * 2.0, 4.2)):
            for y in (3.4, 2.2):
                for a in np.linspace(0, 360, 9, endpoint=False):
                    a = math.radians(float(a) + rng.uniform(-8, 8))
                    direction = vec(math.cos(a), 0, math.sin(a))
                    try:
                        p = exit_point(coat, (lx, y, lz), direction, 2.2, 0.02)
                    except ValueError:
                        continue  # under the belly, where the two legs meet the coat
                    m = lock(p, direction, rng.uniform(1.1, 1.5), rng.uniform(0.25, 0.36), 0)
                    (light if rng.random() < 0.3 else dark).append(m)
        for k in range(7):  # cheeks
            direction = vec(sx, 0, rng.uniform(-0.3, 0.5))
            p = exit_point(coat, (0, 9.4 - 0.35 * k, -4.0 + 0.2 * k), direction / np.linalg.norm(direction), 5.0, 0.02)
            dark.append(lock(p, direction / np.linalg.norm(direction), rng.uniform(1.0, 1.5), 0.32, 0))
    # a shaggy mop on top, falling over the brow
    for ring_y, count, length in ((10.9, 17, 1.5), (11.3, 13, 1.5), (11.6, 9, 1.3)):
        for a in np.linspace(0, 360, count, endpoint=False):
            a = math.radians(float(a) + rng.uniform(-9, 9))
            direction = vec(math.cos(a), 0.05, math.sin(a))
            direction = direction / np.linalg.norm(direction)
            p = exit_point(coat, (0, ring_y, -3.7), direction, 4.0, 0.02)
            (light if rng.random() < 0.6 else dark).append(lock(p, direction, length * rng.uniform(0.8, 1.2), 0.36, rng.uniform(-0.2, 0.2)))
    s.mesh("FurDark", FUR_DARK, merge(dark))
    s.mesh("FurLight", FUR_LIGHT, merge(light))
    # ears, trunk, tail, toes
    for sx in (-1, 1):
        R = rot_y(-sx * 18)
        ear = ellipsoid((sx * 2.75, 11.2, -3.2), (1.75, 1.85, 0.32), R)
        s.add("Fur", FUR, ear, h=0.075, tol=0.02, tris=1200)
        s.add("Skin", SKIN, ellipsoid((sx * 2.82, 11.15, -3.44), (1.35, 1.42, 0.2), R), h=0.06, tol=0.02, tris=900)
    trunk = [(0, 8.0, -5.8), (0, 6.6, -6.9), (0, 4.6, -7.3), (0, 2.9, -7.5), (0, 1.9, -8.5), (0, 2.3, -9.7), (0, 3.4, -9.9)]
    s.mesh("Trunk", FUR_DARK, sweep_mesh(trunk, [1.1, 0.95, 0.78, 0.62, 0.52, 0.44, 0.36], 16, 5))
    for k in range(9):
        t = k / 8
        c = np.array(catmull_rom(np.array(trunk), 10))[int(6 + t * 40)]
        r = float(np.interp(t, [0, 1], [1.02, 0.5]))
        s.ring("TrunkFold", (74, 46, 32), c, r, 0.07, R=rot_x(float(np.interp(t, [0, 0.5, 0.75, 1], [-40, 0, 60, 90]))), tol=0.05)
    s.mesh("Skin", SKIN, sweep_mesh([(0, 5.2, 6.3), (0.4, 4.2, 7.6), (1.6, 2.8, 8.4), (3.2, 1.6, 8.0), (4.2, 1.0, 6.6), (4.5, 0.9, 5.0)], [0.42, 0.36, 0.3, 0.24, 0.17, 0.08], 10, 6))
    for sx in (-1, 1):
        tusk = [(sx * 0.95, 7.4, -5.6), (sx * 1.7, 5.4, -7.0), (sx * 2.6, 3.9, -8.9), (sx * 2.7, 4.1, -11.0), (sx * 1.9, 5.6, -12.3), (sx * 1.0, 7.0, -12.5)]
        s.mesh("Tusks", IVORY, sweep_mesh(tusk, [0.5, 0.48, 0.42, 0.34, 0.24, 0.06], 14, 6), reflectance=0.05)
        curve = np.asarray(catmull_rom(np.array(tusk), 8), dtype=np.float64)
        for i, r in ((9, 0.5), (24, 0.41)):
            along = curve[i + 1] - curve[i - 1]
            band = [curve[i] - along * 0.45, curve[i] + along * 0.45]
            s.mesh("Gold", (222, 178, 70), sweep_mesh(band, r + 0.05, 16, 1), reflectance=0.2)
        eye = exit_point(core, (sx * 0.9, 9.5, -4.6), (sx * 0.55, 0.05, -1.0), 4.0, 0.01)
        s.mesh("Eyes", (250, 250, 250), sphere_mesh(vec(*eye) + vec(-sx * 0.05, 0, 0.12), 0.36, tol=0.01))
        s.mesh("Pupils", (30, 24, 24), sphere_mesh(vec(*eye) + vec(sx * 0.06, -0.02, -0.12), 0.2, tol=0.01))
        s.add("FurDark", FUR_DARK, ellipsoid(vec(*eye) + vec(0, 0.42, -0.05), (0.55, 0.16, 0.3), rot_z(-sx * 14)), h=0.05, tris=160)
        for (lx, lz) in ((sx * 2.0, -1.9), (sx * 2.0, 4.2)):
            for k in (-1, 0, 1):
                s.mesh("Skin", SKIN, sphere_mesh((lx + k * 0.5, 0.36, lz - 0.98 + abs(k) * 0.14), 0.34, tol=0.03))
    # a wheel of cheese in the curl of its trunk
    s.lathe("Wax", WAX, [(0, -0.4), (0.95, -0.4), (1.1, -0.28), (1.1, 0.28), (0.95, 0.4), (0, 0.4)], at=(0, 3.35, -8.75), R=rot_z(90), segments=28)
    return s


# ------------------------------------------------------------------ the Pterobrie


def pterobrie() -> Sculpt:
    """A flying reptile's skeleton hung in full glide, 24 across the wings, nose along -Z; a wheel
    of brie clutched in its feet. The origin is the middle of its back; wires go up to y = 7."""
    s = Sculpt()
    bones = []

    def bone(pts, radii, sides=8):
        bones.append(sweep_mesh([vec(p) for p in pts], radii, sides, 4))

    bone([(0, 0, 3.2), (0, 0.2, 1.5), (0, 0.3, -0.5), (0, 0.7, -2.2), (0, 1.4, -3.4)], [0.12, 0.3, 0.34, 0.26, 0.22])
    for k in range(7):
        z = -0.9 + 0.5 * k
        w = 0.95 - 0.09 * k
        for sx in (-1, 1):
            bone([(0, 0.25, z), (sx * w, 0.0, z + 0.1), (sx * w * 0.9, -0.8, z + 0.2), (0, -1.15 + 0.05 * k, z + 0.1)], [0.08, 0.09, 0.08, 0.06], 6)
    for sx in (-1, 1):
        elbow, wrist = (sx * 3.4, 0.9, 0.5), (sx * 6.0, 1.9, -1.6)
        bones.append(_solid(blend([_bone((sx * 0.7, 0.35, -0.7), elbow, 0.34, 0.3), _bone(elbow, wrist, 0.28, 0.24)], 0.02), 0.07, 0.02))
        bone([wrist, (sx * 8.6, 2.2, -0.9), (sx * 10.8, 1.8, 0.9), (sx * 12.3, 1.0, 3.2)], [0.24, 0.18, 0.13, 0.04])
        for f in range(3):
            d = (sx * (0.35 + 0.2 * f), 0.1 - 0.1 * f, -0.75 + 0.1 * f)
            q = tuple(np.array(wrist) + np.array(d) * 1.1)
            bone([wrist, q, tuple(np.array(q) + np.array([sx * 0.1, -0.35, -0.3]))], [0.09, 0.08, 0.02], 6)
        knee, foot = (sx * 1.3, -0.5, 4.4), (sx * 0.7, -2.0, 5.2)
        bone([(sx * 0.3, 0, 3.0), knee], [0.18, 0.15])
        bone([knee, foot], [0.14, 0.1])
        for f in (-1, 0, 1):
            bone([foot, (sx * 0.7 + f * 0.25, -2.6, 5.0), (sx * 0.5 + f * 0.2, -3.0, 4.7)], [0.08, 0.07, 0.02], 6)
        # the wing's skin, thin and see-through, scalloped along its trailing edge
        top = np.array(catmull_rom(np.array([(sx * 0.6, 0.35, -0.6), elbow, wrist, (sx * 8.6, 2.2, -0.9), (sx * 10.8, 1.8, 0.9), (sx * 12.3, 1.0, 3.2)]), 5))
        cols = len(top)
        P = []
        for row in np.linspace(0, 1, 5):
            line = []
            for i, t in enumerate(top):
                u = i / (cols - 1)
                back = 3.9 - 3.9 * u + 0.35 * abs(math.sin(u * math.pi * 3))
                line.append(t + np.array([0, -0.5 * row * (1 - u), back * row]))
            P.append(line)
        s.mesh("Wing", (214, 168, 120), sheet_mesh(np.array(P), 0.03, closed_u=False))
    s.style("Wing", transparency=0.35)
    # a long beak and a crest shaped like a slice of cheese
    skull = blend([ellipsoid((0, 1.65, -4.0), (0.42, 0.5, 0.7)), round_cone((0, 1.6, -4.4), (0, 1.0, -7.8), 0.36, 0.06)], 0.15)
    skull = cut(skull, union(*[ellipsoid((sx * 0.42, 1.8, -4.15), (0.2, 0.2, 0.24)) for sx in (-1, 1)]), 0.04)
    jaw = round_cone((0, 1.25, -4.2), (0, 0.45, -7.3), 0.2, 0.05)
    bones.append(_solid(union(skull, jaw), 0.05, 0.012))
    s.mesh("Bone", BONE, merge(bones))
    crest = Solid.of(extrude_mesh([(3.9, 1.95), (1.0, 3.3), (3.4, 2.75), (4.3, 2.2)], -0.1, 0.1, R=rot_y(90)))
    s.mesh("Cheese", CHEESE, crest.mesh())
    s.lathe("Brie", (250, 240, 214), [(0, -0.45), (1.15, -0.45), (1.3, -0.3), (1.3, 0.3), (1.15, 0.45), (0, 0.45)], at=(0, -3.0, 4.8), segments=28)
    for p in ((0, 0.5, -1.5), (0, 0.2, 2.6), (6.0, 1.9, -1.6), (-6.0, 1.9, -1.6)):
        s.cyl("Wire", STEEL, p, (p[0] * 0.75, 7.0, p[2] * 0.6), 0.03, 0.0, tol=0.02)
    return s


# ------------------------------------------------------------------ Mount Fondue


def mount_fondue() -> Sculpt:
    """A volcano 11 tall and 13 across, erupting cheese: craggy flanks, glowing rivers of fondue
    running into pools round its foot, bread cubes bobbing in them. The base is y = 0."""
    s = Sculpt()
    rough, fine = bumps(0.55, 4), bumps(1.7, 9)

    def rivers(p):
        """How deep a point sits in one of the river beds (0 outside)."""
        a = np.degrees(np.arctan2(p[:, 2], p[:, 0]))
        y = p[:, 1]
        depth = np.zeros(len(p))
        for at, sway in ((-95, 14), (20, -12), (140, 16), (-160, 9)):
            centre = at + sway * np.sin(y * 0.6)
            off = np.abs((a - centre + 180) % 360 - 180)
            r = np.maximum(np.hypot(p[:, 0], p[:, 2]), 0.5)
            wide = 0.75 + 0.05 * (10 - y)
            depth = np.maximum(depth, np.clip(1 - np.radians(off) * r / wide, 0, 1))
        return depth

    from sdf import Shape

    def cone(p, grow=0.0):
        r = np.hypot(p[:, 0], p[:, 2])
        y = p[:, 1]
        slope = 1.7 + 4.9 * np.clip(1 - y / 10.4, 0, 1) ** 1.5
        d = (r - slope) * 0.72
        d = np.maximum(d, y - 10.4)
        crater = (np.hypot(r, (y - 11.2) * 0.8) - 1.75) * 0.8
        d = np.maximum(d, -crater)
        return np.maximum(d, -y - 0.1) - grow

    lo, hi = vec(-7.4, -0.3, -7.4), vec(7.4, 11.2, 7.4)

    def crags(p):
        """Folds running down the flanks, with lumps on top."""
        a = np.arctan2(p[:, 2], p[:, 0])
        r = np.hypot(p[:, 0], p[:, 2])
        folds = np.abs(np.sin(a * 5.5 + 1.3 * rough(p) * 2)) * 0.5 + np.abs(np.sin(a * 11 + p[:, 1] * 0.5)) * 0.2
        return folds * np.clip(r / 5, 0.25, 1) + rough(p) * 0.4 + fine(p) * 0.2

    def bed(p):
        return np.clip(rivers(p) * 1.6, 0, 1)

    rock = Shape(lambda p: cone(p) - crags(p) * np.clip(p[:, 1] * 2, 0, 1) * (1 - bed(p)) + bed(p) * 0.22, lo, hi)
    lava = Shape(lambda p: np.maximum(cone(p) + 0.02, 0.3 - rivers(p)), lo, hi)
    s.add("Rock", ROCK, rock, h=0.15, tol=0.022, tris=9000)
    s.add("Fondue", LAVA, lava, h=0.13, tol=0.04, tris=4200, material="Neon")
    s.lathe("Fondue", LAVA, [(0, 9.95), (0.9, 9.95), (1.9, 9.75)][::-1], segments=20, material="Neon")
    # fountains and drips out of the crater
    rng = np.random.default_rng(3)
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        d = vec(math.cos(a), 0, math.sin(a))
        tall, reach = rng.uniform(1.0, 2.0), rng.uniform(1.0, 1.9)
        c = vec(0, 9.9, 0) + d * 0.5
        s.mesh("Fondue", LAVA, sweep_mesh([c, c + d * reach * 0.45 + vec(0, tall, 0), c + d * reach + vec(0, tall * 0.7, 0)], [0.3, 0.17, 0.09], 7, 4), material="Neon")
        s.mesh("Fondue", LAVA, sphere_mesh(c + d * reach * 1.2 + vec(0, tall * 0.55, 0), 0.17, tol=0.03), material="Neon")
    # pools, bread and forks
    for at, r in ((-95, 1.7), (20, 1.5), (140, 1.6), (-160, 1.3)):
        a = math.radians(at)
        c = vec(6.5 * math.cos(a), 0, 6.5 * math.sin(a))
        s.lathe("Fondue", LAVA, [(r, 0.02), (r * 0.94, 0.16), (r * 0.7, 0.24), (0, 0.24)], at=c, segments=20, material="Neon")
        for _ in range(2):
            q = c + vec(rng.uniform(-0.6, 0.6), 0.35, rng.uniform(-0.6, 0.6))
            s.box("Bread", (226, 176, 108), q, (0.3, 0.26, 0.3), 0.08, rot_y(rng.uniform(0, 90)) @ rot_x(12), tol=0.02)
    for k in range(9):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(5.9, 7.0)
        s.add("Boulder", ROCK_DARK, displace(sphere((r * math.cos(a), 0.3, r * math.sin(a)), rng.uniform(0.35, 0.7)), bumps(2.4, k), 0.14), h=0.1, tol=0.04, tris=160)
    s.anchor("Glow", (0, 10.8, 0), size=(0.4, 0.4))
    return s


# ------------------------------------------------------------------ smaller finds


def fossil_slab() -> Sculpt:
    """A slab of rock on an iron easel holding a huge spiral fossil, which looks a great deal like
    a cheese wheel with a bite out of it. Faces -Z, 8 wide and 8 tall."""
    s = Sculpt()
    slab = displace(round_box((0, 4.6, 0), (3.6, 3.3, 0.42), 0.2), bumps(1.1, 21), 0.22)
    spiral = []
    n = 46
    for k in range(n + 1):
        t = k / n
        a = t * 2 * math.pi * 2.6
        r = 0.25 + 2.2 * t**1.25
        spiral.append((r * math.cos(a), 4.6 + r * math.sin(a), -0.5 - 0.1 * t))
    s.add("Stone", STONE, slab, h=0.1, tol=0.025, tris=2600)
    rib = []
    for k in range(6, n * 2 + 1, 2):
        t = k / (n * 2)
        a = t * 2 * math.pi * 2.6
        r = 0.25 + 2.2 * t**1.25
        w = 0.12 + 0.42 * t
        c, d = vec(r * math.cos(a), 4.6 + r * math.sin(a), -0.5 - 0.1 * t), vec(math.cos(a), math.sin(a), 0)
        hoop = [c + (d * math.sin(q) - vec(0, 0, math.cos(q))) * w for q in np.radians([-85, -45, 0, 45, 85])]
        rib.append(sweep_mesh(hoop, 0.04 + 0.05 * t, 5, 2))
    s.mesh("Fossil", (222, 186, 124), sweep_mesh(spiral, [0.12 + 0.42 * (k / n) for k in range(n + 1)], 14, 2))
    s.mesh("FossilDark", (180, 142, 88), merge(rib))
    for sx in (-1, 1):
        s.cyl("Iron", (52, 54, 62), (sx * 2.4, 0, -0.9), (sx * 1.9, 7.4, 0.62), 0.12, 0.02, tol=0.02)
        s.cyl("Iron", (52, 54, 62), (sx * 2.4, 0, 2.2), (sx * 1.9, 6.4, 0.5), 0.1, 0.02, tol=0.02)
        s.box("Iron", (52, 54, 62), (sx * 2.2, 1.18, -0.35), (0.2, 0.12, 0.75), 0.04)
    s.box("Iron", (52, 54, 62), (0, 1.0, 0.4), (2.3, 0.08, 0.08), 0.02)
    return s


def egg_nest() -> Sculpt:
    """A nest of six speckled eggs, one of them hatching a baby with a bit of shell for a hat, and
    one that is plainly a red waxed cheese. 7 across, faces -Z."""
    s = Sculpt()
    rng = np.random.default_rng(65)
    ring = displace(blend([ellipsoid((0, 0.3, 0), (3.5, 0.9, 3.5))], 0.1), bumps(1.6, 5), 0.16)
    ring = cut(ring, ellipsoid((0, 1.4, 0), (2.7, 1.2, 2.7)), 0.3)
    ring = intersect(ring, half_space((0, 0, 0), (0, -1, 0)))
    s.add("Mud", (150, 112, 76), ring, h=0.12, tol=0.04, tris=1800)
    twigs = []
    for k in range(70):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(2.5, 3.5)
        c = vec(r * math.cos(a), rng.uniform(0.5, 1.15), r * math.sin(a))
        t = vec(-math.sin(a), rng.uniform(-0.18, 0.18), math.cos(a)) * rng.uniform(0.7, 1.2)
        twigs.append(sweep_mesh([c - t, c + vec(0, 0.1, 0), c + t], rng.uniform(0.05, 0.09), 5, 1))
    s.mesh("Twigs", (176, 134, 84), merge(twigs))
    egg_prof = [(0.8 * math.cos(a) * (1 - 0.16 * math.sin(a)), 1.02 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 15)]
    egg_prof[0], egg_prof[-1] = (0.0, -1.02), (0.0, 1.02)
    spots = [((-1.35, 1.0, -0.8), 14, -12), ((1.2, 1.05, -1.1), -16, 10), ((-1.1, 1.05, 1.0), -10, -18), ((1.35, 1.0, 0.75), 10, 20), ((0.05, 1.1, 1.75), 25, 0)]
    speck = []
    for k, (p, tx, tz) in enumerate(spots):
        R = rot_x(tx) @ rot_z(tz)
        if k == 1:
            s.mesh("Wax", WAX, lathe_mesh(egg_prof, 22, R, p))
            s.box("Label", (250, 246, 236), vec(*p) + R @ vec(0, 0.1, -0.8), (0.34, 0.16, 0.03), 0.02, R)
            continue
        s.mesh("Egg", (244, 232, 200), lathe_mesh(egg_prof, 22, R, p))
        for _ in range(7):
            u, v = rng.uniform(0, 2 * math.pi), rng.uniform(-0.5, 0.9)
            q = vec(0.8 * math.cos(v) * math.cos(u) * (1 - 0.16 * math.sin(v)), 1.02 * math.sin(v), 0.8 * math.cos(v) * math.sin(u) * (1 - 0.16 * math.sin(v)))
            speck.append(sphere_mesh(vec(*p) + R @ (q * 0.98), rng.uniform(0.05, 0.12), tol=0.06))
    s.mesh("Speckles", (158, 120, 82), merge(speck))
    # the hatchling in the middle
    half = [pt for pt in egg_prof if pt[1] < 0.12]
    s.mesh("Egg", (244, 232, 200), sheet_mesh(np.array([[vec(r * math.cos(a), 1.0 + y + (0.14 * (k % 2) if j == len(half) - 1 else 0), r * math.sin(a) - 0.2) for k, a in enumerate(np.linspace(0, 2 * math.pi, 16, endpoint=False))] for j, (r, y) in enumerate(half)]), 0.07, closed_u=True, flip=True))
    baby = blend([ellipsoid((0, 1.35, -0.2), (0.55, 0.6, 0.55)), ellipsoid((0, 2.15, -0.35), (0.52, 0.46, 0.5)), round_cone((0, 2.05, -0.6), (0, 1.98, -1.12), 0.3, 0.2)], 0.15)
    s.add("Baby", (132, 184, 104), baby, h=0.05, tol=0.012, tris=1800)
    for sx in (-1, 1):
        s.mesh("White", (252, 252, 250), sphere_mesh((sx * 0.27, 2.36, -0.72), 0.17, tol=0.01))
        s.mesh("Black", (28, 28, 32), sphere_mesh((sx * 0.27, 2.36, -0.83), 0.09, tol=0.01))
        s.mesh("Black", (28, 28, 32), sphere_mesh((sx * 0.09, 2.1, -1.27), 0.03, tol=0.01))
        s.add("Baby", (132, 184, 104), round_cone((sx * 0.42, 1.5, -0.55), (sx * 0.55, 1.62, -0.95), 0.12, 0.09), h=0.04, tris=160)
    s.mesh("Egg", (244, 232, 200), sheet_mesh(np.array([[vec(r * math.cos(a), 2.5 + y * 0.62 + (0.1 * (k % 2) if j == 0 else 0), r * math.sin(a) - 0.3) for k, a in enumerate(np.linspace(0, 2 * math.pi, 16, endpoint=False))] for j, (r, y) in enumerate([(0.5, 0.0), (0.46, 0.25), (0.33, 0.48), (0.16, 0.6), (0.0, 0.64)])]), 0.05, closed_u=True, flip=True))
    return s


def fern() -> Sculpt:
    """A prehistoric fern: a ring of arching fronds round a shaggy stump, 6 across and 4.5 tall."""
    s = Sculpt()
    s.add("Stump", (104, 72, 48), displace(blend([ellipsoid((0, 0.5, 0), (0.7, 0.9, 0.7)), ellipsoid((0, 1.3, 0), (0.5, 0.6, 0.5))], 0.2), bumps(3.5, 2), 0.13), h=0.08, tol=0.025, tris=700)
    rng = np.random.default_rng(8)
    colours = (("LeafA", LEAF), ("LeafB", LEAF_DARK), ("LeafC", LEAF_LIGHT))
    parts = {"LeafA": [], "LeafB": [], "LeafC": []}
    stems = []
    for k in range(13):
        a = math.radians(360 / 13 * k + rng.uniform(-8, 8))
        d = vec(math.cos(a), 0, math.sin(a))
        reach, tall = rng.uniform(2.3, 3.1), rng.uniform(2.6, 4.3)
        pts = np.array([vec(0, 1.6, 0) + d * 0.2, d * reach * 0.35 + vec(0, 1.6 + tall * 0.55, 0), d * reach * 0.75 + vec(0, 1.2 + tall * 0.66, 0), d * reach + vec(0, 0.6 + tall * 0.42, 0)])
        curve = np.asarray(catmull_rom(pts, 6), dtype=np.float64)
        stems.append(sweep_mesh(pts, [0.09, 0.07, 0.05, 0.02], 5, 3))
        side = np.cross(d, vec(0, 1, 0))
        name = colours[k % 3][0]
        n = len(curve)
        for i in range(2, n):
            t = i / (n - 1)
            tang = curve[min(i + 1, n - 1)] - curve[i - 1]
            tang /= np.linalg.norm(tang)
            size = 0.95 * math.sin(math.pi * min(1.0, 0.18 + t * 0.86)) + 0.12
            for sg in (-1, 1):
                tip = curve[i] + side * sg * size + tang * size * 0.45 + vec(0, -0.22 * size, 0)
                mid = curve[i] + side * sg * size * 0.5 + tang * 0.1 + vec(0, 0.05, 0)
                root = curve[i] - tang * 0.05
                up = np.cross(tang, side * sg)
                parts[name].append(_leaflet(root, mid, tip, tang * 0.17, up))
    s.mesh("Stem", LEAF_DARK, merge(stems))
    for name, colour in colours:
        s.mesh(name, colour, merge(parts[name]))
    return s


def _leaflet(root, mid, tip, half, up) -> Mesh:
    """A pointed two-sided leaf blade: root, a wide middle, tip."""
    V = [root, mid - half, mid + half, tip]
    n = np.cross(V[1] - V[0], V[2] - V[0])
    n = n / max(float(np.linalg.norm(n)), 1e-9)
    if float(n @ up) < 0:
        n = -n
    verts, norms, faces = [], [], []
    for sign in (1.0, -1.0):
        b = len(verts)
        verts += [v + n * 0.012 * sign for v in V]
        norms += [n * sign] * 4
        for f in ((0, 1, 2), (1, 3, 2)):
            tri = np.cross(verts[b + f[1]] - verts[b + f[0]], verts[b + f[2]] - verts[b + f[0]])
            faces.append(tuple(b + i for i in (f if float(tri @ (n * sign)) > 0 else (f[0], f[2], f[1]))))
    return Mesh(np.asarray(verts, dtype=np.float32), np.asarray(faces, dtype=np.int64), np.asarray(norms, dtype=np.float32))


def dig_site() -> Sculpt:
    """A sand tray where the next giant is still being dug up: ribs and a skull poking out, a
    trowel, brushes, a bucket and little flags on strings. 14 by 8, the front edge toward -Z."""
    s = Sculpt()
    s.mesh("Wood", (150, 104, 66), extrude_mesh([(-7, -4), (7, -4), (7, 4), (-7, 4)], 0, 0.9, [[(-6.7, -3.7), (6.7, -3.7), (6.7, 3.7), (-6.7, 3.7)]], R=rot_x(-90)))
    wave = bumps(0.45, 14)
    xs, zs = np.linspace(-6.75, 6.75, 34), np.linspace(-3.75, 3.75, 20)
    P = []
    for z in zs:
        pts = np.stack([xs, np.zeros_like(xs), np.full_like(xs, z)], axis=1)
        y = 0.72 + 0.4 * wave(pts.astype(np.float32)) - 0.55 * np.exp(-((pts[:, 0] + 1.0) ** 2 / 14 + (z + 0.3) ** 2 / 3.0))
        P.append(np.stack([xs, y, np.full_like(xs, z)], axis=1))
    s.mesh("Sand", SAND, sheet_mesh(np.array(P), 0.0, closed_u=False, flip=True))
    bones = []
    for k in range(7):
        x = -3.6 + 0.85 * k
        h = 1.3 * math.sin(math.pi * (k + 1) / 8.5)
        bones.append(sweep_mesh([(x, 0.0, 1.0), (x + 0.1, 0.5 + h, 0.7), (x + 0.15, 0.55 + h, -0.5), (x + 0.1, 0.1, -1.3)], [0.13, 0.14, 0.12, 0.07], 7, 4))
        bones.append(sphere_mesh((x + 0.1, 0.35, 1.15), 0.3, tol=0.04))
    skull = blend([ellipsoid((3.6, 0.65, 0.2), (0.95, 0.75, 0.8)), round_cone((4.1, 0.55, 0.1), (5.5, 0.5, -0.3), 0.55, 0.28)], 0.2)
    skull = cut(skull, union(ellipsoid((3.8, 0.95, -0.55), (0.3, 0.26, 0.3)), ellipsoid((4.7, 0.75, -0.45), (0.3, 0.16, 0.2))), 0.05)
    bones.append(_solid(skull, 0.06, 0.02))
    s.mesh("Bone", BONE, merge(bones))
    # tools
    s.mesh("Steel", (196, 200, 208), extrude_mesh([(0, 0.7), (0.24, 0.1), (0.2, -0.15), (-0.2, -0.15), (-0.24, 0.1)], -0.03, 0.03, R=rot_y(30) @ rot_x(-82), t=(-5.2, 0.9, -2.2)), reflectance=0.2)
    s.cyl("Handle", (186, 60, 52), (-5.12, 0.92, -2.02), (-4.7, 1.12, -1.35), 0.1, 0.04, tol=0.02)
    s.cyl("Handle", (186, 60, 52), (0.6, 0.85, -2.6), (1.7, 1.0, -2.4), 0.09, 0.04, tol=0.02)
    s.box("Bristle", (236, 214, 160), (0.25, 0.86, -2.66), (0.3, 0.1, 0.24), 0.05, rot_y(10))
    s.lathe("Bucket", (70, 130, 190), [(0, 0.6), (0.62, 0.6), (0.86, 1.95), (0.92, 1.95), (0.92, 2.05), (0.8, 2.05), (0.58, 0.72), (0, 0.72)], at=(5.6, 0.0, 2.2), segments=22)
    s.lathe("Sand", SAND, [(0.78, 1.78), (0.4, 1.95), (0, 2.02)], at=(5.6, 0.0, 2.2), segments=18)
    corners = [(-6.4, -3.4), (0, -3.5), (6.4, -3.4), (6.4, 3.4), (0, 3.5), (-6.4, 3.4)]
    for i, (x, z) in enumerate(corners):
        s.cyl("Steel", (196, 200, 208), (x, 0.4, z), (x, 2.2, z), 0.05, 0.0, tol=0.02, reflectance=0.2)
        x2, z2 = corners[(i + 1) % 6]
        s.rope("String", (250, 246, 236), [(x, 2.1, z), ((x + x2) / 2, 1.9, (z + z2) / 2), (x2, 2.1, z2)], 0.025, sides=5, samples=3)
        for f in (0.25, 0.5, 0.75):
            c = vec(x + (x2 - x) * f, 1.95, z + (z2 - z) * f)
            ang = math.degrees(math.atan2(-(z2 - z), x2 - x))
            s.mesh("Flag" + ("A" if f == 0.5 else "B"), WAX if f == 0.5 else CHEESE, extrude_mesh([(-0.22, 0), (0.22, 0), (0, -0.45)], -0.015, 0.015, R=rot_y(ang), t=c))
    return s


# ------------------------------------------------------------------ what they stand on


def _round_rect_prism(hx, hz, r, y0, y1, n=9) -> Mesh:
    from csg import rounded_rect

    return extrude_mesh(rounded_rect(hx, hz, r, n), y0, y1, R=rot_x(-90))


def giants_plinth() -> Sculpt:
    """The long low plinth under Gorgonzilla, 48 by 17 and 1.1 high: walnut steps with a brass line,
    a bed of sand, claw prints and a scatter of small bones."""
    s = Sculpt()
    s.mesh("Wood", (92, 58, 40), _round_rect_prism(24.0, 8.5, 3.0, 0, 0.42))
    s.mesh("Wood", (92, 58, 40), _round_rect_prism(23.5, 8.0, 2.7, 0.42, 0.95))
    s.mesh("Gold", (222, 178, 70), _round_rect_prism(23.62, 8.12, 2.8, 0.56, 0.7), reflectance=0.2)
    s.mesh("Lip", (120, 78, 52), _round_rect_prism(23.7, 8.2, 2.85, 0.95, 1.08))
    s.mesh("Sand", SAND, _round_rect_prism(23.2, 7.7, 2.5, 1.08, 1.14))
    rng = np.random.default_rng(77)
    dunes, pebbles = [], []
    for _ in range(9):
        x, z = rng.uniform(-20, 20), rng.uniform(-5.5, 5.5)
        dunes.append(ellipsoid((x, 1.0, z), (rng.uniform(1.6, 3.4), rng.uniform(0.22, 0.42), rng.uniform(1.0, 1.8)), rot_y(rng.uniform(-25, 25))))
    s.add("Sand", SAND, union(*dunes), h=0.16, tol=0.03, tris=2600)
    for _ in range(26):
        x, z = rng.uniform(-22, 22), rng.uniform(-6.8, 6.8)
        pebbles.append(sphere_mesh((x, 1.15, z), rng.uniform(0.08, 0.2), tol=0.06))
    s.mesh("Pebbles", STONE, merge(pebbles))
    prints = []
    for k, x in enumerate((-19.0, -14.5, -10.0, 10.5, 15.0, 19.5)):
        prints += _print(x, 4.6 if k % 2 else -4.4, 1.2, 1.145)
    s.mesh("Prints", (188, 152, 100), merge(prints))
    bones = [_solid(_bone((x, 1.32, z), (x + dx, 1.28, z + dz), 0.24, 0.2), 0.05, 0.015) for x, z, dx, dz in ((-17, 5.6, 1.6, 0.5), (12.0, -5.4, 1.4, -0.7), (17.5, 5.2, -1.2, 0.8))]
    s.mesh("Bone", BONE, merge(bones))
    return s


def _print(x: float, z: float, size: float, y: float) -> list[Mesh]:
    """A three-toed footprint pointing along -X."""
    out = [extrude_mesh([(x + 0.35 * size + 0.42 * size * math.cos(a), -z + 0.36 * size * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)], 0, 0.02, R=rot_x(-90), t=(0, y, 0))]
    for fan in (-32, 0, 32):
        a = math.radians(180 + fan)
        d = np.array([math.cos(a), math.sin(a)])
        n = np.array([-d[1], d[0]])
        c = np.array([x + 0.3 * size, -z])
        pts = [c + d * 0.3 * size - n * 0.17 * size, c + d * 1.0 * size - n * 0.15 * size, c + d * 1.5 * size, c + d * 1.0 * size + n * 0.15 * size, c + d * 0.3 * size + n * 0.17 * size]
        out.append(extrude_mesh([tuple(q) for q in pts], 0, 0.02, R=rot_x(-90), t=(0, y, 0)))
    return out


def dino_print() -> Sculpt:
    """One of the big claw prints painted on the floor, leading visitors in; points along -Z."""
    s = Sculpt()
    m = merge(_print(0, 0, 1.25, 0.0))
    R = rot_y(-90)
    s.mesh("Paint", (232, 190, 84), Mesh((m.verts @ R.T).astype(np.float32), m.faces, (m.normals @ R.T).astype(np.float32)))
    return s


def ice_plinth() -> Sculpt:
    """The Mousemoth's ice floe, 15 by 25 and 1.2 high: a slab of cracked blue ice under wind-blown
    snow, with ice boulders and a small snow mouse for company (front right). Front is -Z."""
    s = Sculpt()
    rng = np.random.default_rng(31)
    outline = []
    for a in np.linspace(0, 2 * math.pi, 22, endpoint=False):
        k = 1 + rng.uniform(-0.07, 0.05)
        outline.append((7.3 * k * np.sign(math.cos(a)) * abs(math.cos(a)) ** 0.75, 12.4 * k * np.sign(math.sin(a)) * abs(math.sin(a)) ** 0.75))
    s.mesh("Ice", (150, 206, 232), extrude_mesh(outline, 0, 0.75, R=rot_x(-90)), reflectance=0.12)
    s.mesh("IceDark", (104, 168, 208), extrude_mesh([(x * 1.03, z * 1.02) for x, z in outline], 0, 0.3, R=rot_x(-90)), reflectance=0.12)
    from sdf import Shape

    poly = np.array(outline)
    lump = bumps(0.5, 6)

    def snow(p):
        a = np.arctan2(-p[:, 2] / 12.4, p[:, 0] / 7.3)
        r = np.hypot(p[:, 0] / 7.3, p[:, 2] / 12.4)
        lim = np.interp(np.mod(a, 2 * np.pi), np.linspace(0, 2 * math.pi, 23), np.r_[np.hypot(poly[:, 0] / 7.3, poly[:, 1] / 12.4), math.hypot(poly[0][0] / 7.3, poly[0][1] / 12.4)])
        edge = (r - lim * 0.965) * 6.0
        top = p[:, 1] - 0.95 - 0.22 * lump(p)
        d = np.maximum(edge, top)
        d = np.where((edge > -0.5) & (top > -0.5), np.hypot(np.maximum(edge + 0.5, 0), np.maximum(top + 0.5, 0)) - 0.5, d)
        return np.maximum(d, 0.6 - p[:, 1]) * 0.7

    s.add("Snow", (244, 248, 252), Shape(snow, vec(-8.2, 0.5, -13.6), vec(8.2, 1.9, 13.6)), h=0.2, tol=0.05, tris=3200)
    for x, z, r in ((-5.6, -8.4, 1.2), (5.9, 7.6, 1.5), (-5.8, 9.2, 1.0), (4.9, 9.9, 0.8)):
        block = Solid.of(sphere_mesh((0, 0, 0), r * 1.4, tol=0.05))
        for _ in range(12):
            n = rng.normal(size=3)
            n /= np.linalg.norm(n)
            cutter = extrude_mesh([(-9, -9), (9, -9), (9, 9), (-9, 9)], r * rng.uniform(0.72, 0.95), 9, R=_toward(n))
            block = block - Solid.of(cutter)
        m = block.mesh()
        s.mesh("Ice", (150, 206, 232), Mesh((m.verts + vec(x, 1.0 + r * 0.45, z)).astype(np.float32), m.faces, m.normals), reflectance=0.12)
    # the snow mouse
    c = vec(5.4, 0.95, -9.2)
    s.add("Snow", (244, 248, 252), blend([ellipsoid(c + vec(0, 0.75, 0), (1.0, 0.9, 0.95)), ellipsoid(c + vec(0, 2.0, -0.05), (0.68, 0.64, 0.66)), round_cone(c + vec(0, 1.95, -0.4), c + vec(0, 1.88, -0.95), 0.34, 0.2)], 0.12), h=0.07, tol=0.015, tris=1500)
    for sx in (-1, 1):
        s.add("Snow", (244, 248, 252), ellipsoid(c + vec(sx * 0.62, 2.62, 0), (0.44, 0.44, 0.14)), h=0.06, tol=0.015, tris=300)
        s.mesh("Coal", (34, 32, 36), sphere_mesh(c + vec(sx * 0.26, 2.22, -0.6), 0.09, tol=0.02))
        s.cyl("Twig", (110, 76, 50), c + vec(sx * 0.8, 1.0, 0), c + vec(sx * 1.7, 1.6, -0.3), 0.06, 0.02, tol=0.02)
    s.mesh("Coal", (34, 32, 36), sphere_mesh(c + vec(0, 1.95, -1.17), 0.11, tol=0.02))
    for y in (0.75, 1.15):
        s.mesh("Coal", (34, 32, 36), sphere_mesh(c + vec(0, y, -0.93 + 0.12 * abs(y - 0.75)), 0.09, tol=0.02))
    s.mesh("Scarf", WAX, sweep_mesh([c + vec(0.62 * math.cos(a), 1.5, 0.62 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 9)], 0.15, 8, 3))
    s.mesh("Scarf", WAX, sweep_mesh([c + vec(0.35, 1.45, -0.6), c + vec(0.5, 1.0, -0.98), c + vec(0.45, 0.55, -1.0)], [0.15, 0.17, 0.14], 8, 3))
    return s


def _toward(n) -> np.ndarray:
    """A rotation that carries +Z to the unit vector n."""
    n = np.asarray(n, dtype=np.float64)
    helper = np.array([0, 1.0, 0]) if abs(n[1]) < 0.9 else np.array([1.0, 0, 0])
    x = np.cross(helper, n)
    x /= np.linalg.norm(x)
    return np.stack([x, np.cross(n, x), n], axis=1).astype(np.float32)


def info_lectern() -> Sculpt:
    """A tilted information panel on a brass-footed iron leg, 3.1 wide and 3.6 high; you read it
    standing at -Z."""
    s = Sculpt()
    s.lathe("Iron", (52, 54, 62), [(0, 0), (0.95, 0), (0.95, 0.1), (0.75, 0.2), (0.3, 0.28), (0.2, 0.45), (0, 0.45)], segments=24)
    s.ring("Gold", (222, 178, 70), (0, 0.2, 0), 0.76, 0.05, tol=0.02, reflectance=0.2)
    s.cyl("Iron", (52, 54, 62), (0, 0.3, 0), (0, 2.75, 0), 0.15, 0.0, tol=0.02)
    for y in (0.6, 2.35):
        s.ring("Gold", (222, 178, 70), (0, y, 0), 0.16, 0.06, tol=0.02, reflectance=0.2)
    R = rot_x(-52)  # the panel's face leans back toward +Z
    c = vec(0, 3.0, 0.1)
    s.box("Frame", (92, 58, 40), c, (1.55, 1.05, 0.12), 0.07, R)
    s.box("Gold", (222, 178, 70), c + R @ vec(0, 0, -0.1), (1.42, 0.92, 0.045), 0.02, R, reflectance=0.2)
    s.box("Card", (246, 240, 222), c + R @ vec(0, 0, -0.13), (1.36, 0.86, 0.035), 0.0, R)
    s.box("Iron", (52, 54, 62), c + R @ vec(0, 0, 0.16), (0.4, 0.4, 0.08), 0.02, R)
    s.anchor("Panel", c + R @ vec(0, 0, -0.175), look=R @ vec(0, 0, -1), up=R @ vec(0, 1, 0), size=(2.66, 1.66))
    return s


def evolution_mural() -> Sculpt:
    """A framed relief 15 by 6, "the march of progress": a drop of milk, a wheel, a wedge on legs,
    a hunched mouse and at last a mouse standing tall with its cheese. On a wall, facing -Z."""
    s = Sculpt()
    W, H = 15.0, 6.0
    s.box("Frame", (92, 58, 40), (0, 0, -0.14), (W / 2, H / 2, 0.14), 0.0)
    s.box("Panel", (226, 178, 108), (0, 0, -0.3), (W / 2 - 0.35, H / 2 - 0.35, 0.03), 0.0)
    rim = [(-W / 2 + 0.3, -H / 2 + 0.3), (W / 2 - 0.3, -H / 2 + 0.3), (W / 2 - 0.3, H / 2 - 0.3), (-W / 2 + 0.3, H / 2 - 0.3)]
    s.mesh("Gold", (222, 178, 70), extrude_mesh([(x * 1.02, y * 1.05) for x, y in rim], -0.42, -0.26, [rim]), reflectance=0.2)
    s.box("Ground", (150, 96, 60), (0, -2.12, -0.36), (W / 2 - 0.36, 0.42, 0.05), 0.0)

    def disc(x, y, r, n=26):
        return Solid.of(extrude_mesh([(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)], -0.62, -0.32))

    def poly(*pts):
        return Solid.of(extrude_mesh(list(pts), -0.62, -0.32))

    def limb(x0, y0, x1, y1, r):
        d = np.array([x1 - x0, y1 - y0])
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * r
        a, b = np.array([x0, y0]), np.array([x1, y1])
        return poly(tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)) + disc(x0, y0, r, 14) + disc(x1, y1, r, 14)

    g = -1.72
    # (+X is the viewer's left, so the march runs from +X to -X)
    drop = disc(5.8, g + 0.62, 0.62) + poly((5.22, g + 0.85), (6.38, g + 0.85), (5.8, g + 2.1))
    wheel = disc(3.5, g + 0.95, 0.95) - disc(3.2, g + 1.2, 0.18, 14) - disc(3.8, g + 0.8, 0.22, 14) - disc(3.35, g + 0.5, 0.13, 14)
    wedge = poly((0.2, g + 0.8), (2.0, g + 0.8), (0.2, g + 2.3)) - disc(0.75, g + 1.25, 0.2, 14) - disc(1.25, g + 1.05, 0.12, 14) + limb(0.6, g + 0.85, 0.45, g + 0.1, 0.11) + limb(1.5, g + 0.85, 1.65, g + 0.1, 0.11)
    hunched = disc(-2.0, g + 1.15, 0.85) + disc(-3.0, g + 1.75, 0.5) + disc(-2.75, g + 2.4, 0.4) + poly((-3.3, g + 1.35), (-2.95, g + 2.1), (-3.95, g + 1.5)) + limb(-1.7, g + 0.6, -1.75, g + 0.12, 0.16) + limb(-2.4, g + 0.6, -2.5, g + 0.12, 0.16) + limb(-2.7, g + 1.2, -3.2, g + 0.5, 0.12) + limb(-1.3, g + 0.8, -0.6, g + 0.45, 0.07) + limb(-0.6, g + 0.45, -0.3, g + 0.9, 0.06)
    tall = disc(-5.3, g + 1.35, 0.72) + disc(-5.35, g + 2.1, 0.5) + disc(-5.5, g + 3.0, 0.55) + disc(-5.05, g + 3.6, 0.42) + disc(-5.85, g + 3.68, 0.38) + poly((-5.7, g + 2.6), (-5.4, g + 3.4), (-6.45, g + 2.85)) + limb(-5.05, g + 0.8, -5.0, g + 0.12, 0.18) + limb(-5.6, g + 0.8, -5.7, g + 0.12, 0.18) + limb(-5.6, g + 2.0, -6.4, g + 2.15, 0.13) + limb(-4.75, g + 1.0, -4.1, g + 0.35, 0.07) + limb(-4.1, g + 0.35, -3.85, g + 1.0, 0.06)
    for part in (drop, wheel, wedge, hunched, tall):
        s.mesh("Figures", (104, 58, 40), part.mesh(crease_deg=30) if "crease_deg" in part.mesh.__code__.co_varnames else part.mesh())
    s.mesh("Cheese", CHEESE, (poly((-6.25, g + 2.28), (-7.0, g + 2.28), (-6.25, g + 2.78))).mesh())
    return s


MODELS = {
    "EvolutionMural": evolution_mural,
    "GiantsPlinth": giants_plinth,
    "IcePlinth": ice_plinth,
    "DinoPrint": dino_print,
    "InfoLectern": info_lectern,
    "Gorgonzilla": gorgonzilla,
    "Mousemoth": mousemoth,
    "Pterobrie": pterobrie,
    "MountFondue": mount_fondue,
    "FossilSlab": fossil_slab,
    "EggNest": egg_nest,
    "PrehistoricFern": fern,
    "DigSite": dig_site,
}
