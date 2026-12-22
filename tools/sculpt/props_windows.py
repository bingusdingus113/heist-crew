"""The Hall's tall front windows: the sash joinery with its fanlight and the moulded casing and
marble sill inside; the stone dressing outside (architrave, sill on corbels, consoles, cornice
hood, keystone); and gold velvet drapes on a brass rod, tied back with tasselled cords."""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, extrude_mesh, frame_mesh, rounded_prism
from mesher import Mesh, box_mesh, lathe_mesh, merge
from model import Sculpt
from palette import BRASS, WOOD_DARK
from props_facade import _profile_run
from props_staff import _rod
from sdf import rot_x, rot_y, rot_z

STONE = (226, 214, 190)
STONE_DARK = (204, 192, 168)
MARBLE_DARK = (206, 198, 184)
VELVET = (196, 140, 44)
CORD = (122, 34, 46)
FRONT = rot_x(-90)  # turns a lathe's +Y toward -Z; lays an (x, out) outline flat, extruded up y
ALONG_X_LATHE = rot_z(-90)  # turns a lathe's +Y toward +X

W, H = 5.0, 12.0  # the opening
HX = W / 2
WALL = 1.0
# a band 0.06 thick lining the opening's sides and head (in front of the wall's cut faces)
_LINING = [(-HX, 0.0), (-HX + 0.06, 0.0), (-HX + 0.06, H - 0.06), (HX - 0.06, H - 0.06), (HX - 0.06, 0.0), (HX, 0.0), (HX, H), (-HX, H)]


def _moved(mesh: Mesh, t) -> Mesh:
    return Mesh(mesh.verts + np.asarray(t, dtype=mesh.verts.dtype), mesh.faces, mesh.normals)


def _surround(hx: float, h: float, profile, cut_y: float) -> Mesh:
    """A three-sided moulded surround (jambs and head, mitred at the top corners) round an
    opening 2hx wide from y = 0 to h on a wall at z = 0 (out toward -z), the jambs cut off
    square at y = cut_y. The profile is a closed loop of (offset out from the opening, z)."""
    ring = _moved(frame_mesh(hx, (h + 3.0) / 2, profile), (0.0, (h - 3.0) / 2, 0.0))
    below = Solid.of(box_mesh(np.array([0.0, cut_y - 5.0, 0.0]), np.array([hx + 5.0, 5.0, 5.0]), 0.0, None, 0.01))
    return (Solid.of(ring) - below).mesh()


# ---------------------------------------------------------------------------------------------
# Inside: the joinery, the casing, the stool and apron
# ---------------------------------------------------------------------------------------------

CASING = [(-0.05, 0.01), (-0.05, -0.07), (0.02, -0.11), (0.1, -0.11), (0.13, -0.09), (0.28, -0.08), (0.32, -0.12), (0.44, -0.14), (0.5, -0.11), (0.54, -0.05), (0.56, 0.01), (-0.05, 0.01)]


def hall_window() -> Sculpt:
    """One of the Hall's front windows, 5 wide and 12 tall (the origin at the opening's bottom
    middle on the wall's centre line; the Hall toward -Z, the wall's faces at z = -+0.5): a box
    frame, two sashes of four panes each with a meeting rail, a transom bar and a fanlight with
    radiating bars; inside, a three-sided moulded casing, a jamb lining through the wall, a
    marble stool with horns and a moulded apron under it. The glass is left to the game."""
    s = Sculpt()
    t = 0.3  # the frame's face width
    ix = HX - t
    # the box frame
    outer = [(-HX + 0.01, 0.01), (HX - 0.01, 0.01), (HX - 0.01, H - 0.01), (-HX + 0.01, H - 0.01)]
    inner = [(-ix, t), (-ix, H - t), (ix, H - t), (ix, t)]
    s.mesh("Frame", WOOD_DARK, extrude_mesh(outer, -0.25, 0.25, holes=[inner]))
    # the sashes: the lower one inside, the upper one outside, overlapping at the meeting rail
    meet, transom = 4.6, 9.0
    sash = 0.17
    for y0, y1, z0, z1 in ((t, meet + 0.16, -0.2, -0.03), (meet, transom, 0.03, 0.2)):
        ring = [(-ix, y0), (ix, y0), (ix, y1), (-ix, y1)]
        hole = [(-ix + sash, y0 + sash), (-ix + sash, y1 - sash), (ix - sash, y1 - sash), (ix - sash, y0 + sash)]
        s.mesh("Sashes", WOOD_DARK, extrude_mesh(ring, z0, z1, holes=[hole]))
        zc, hz = (z0 + z1) / 2, (z1 - z0) / 2 - 0.02
        s.box("Bars", WOOD_DARK, (0.0, (y0 + y1) / 2, zc), (0.05, (y1 - y0) / 2 - sash + 0.01, hz), 0.025, tol=0.006)
        s.box("Bars", WOOD_DARK, (0.0, (y0 + y1) / 2, zc), (ix - sash + 0.01, 0.05, hz), 0.025, tol=0.006)
    # the transom bar and the fanlight above it: a half wheel of bars round a sunburst hub
    s.box("Frame", WOOD_DARK, (0.0, transom + 0.12, 0.0), (ix + 0.01, 0.13, 0.17), 0.03, tol=0.006)
    cy = transom + 0.25
    R = 2.05
    arc = np.linspace(0.0, math.pi, 25)
    ring = [(R * math.cos(a), cy + R * math.sin(a)) for a in arc] + [((R - 0.11) * math.cos(a), cy + (R - 0.11) * math.sin(a)) for a in arc[::-1]]
    s.mesh("Bars", WOOD_DARK, extrude_mesh(ring, -0.09, 0.09))
    hub = [(0.5 * math.cos(a), cy + 0.5 * math.sin(a)) for a in np.linspace(0.0, math.pi, 13)]
    s.mesh("Bars", WOOD_DARK, extrude_mesh(hub, -0.11, 0.11))
    for k in range(1, 6):
        a = math.pi * k / 6
        mid = (R + 0.5) / 2 - 0.05
        Rz = rot_z(math.degrees(a) - 90)
        s.box("Bars", WOOD_DARK, (mid * math.cos(a), cy + mid * math.sin(a), 0.0), (0.045, (R - 0.5) / 2, 0.07), 0.02, R=Rz, tol=0.006)
    # inside: the casing on the wall's face, a lining through the wall to the frame
    zi = -WALL / 2
    s.mesh("Casing", WOOD_DARK, _moved(_surround(HX, H, CASING, 0.0), (0.0, 0.0, zi)))
    lining = _LINING
    s.mesh("Casing", WOOD_DARK, extrude_mesh(lining, zi - 0.01, -0.24))
    # the marble stool: a slab across the reveal, its horns past the casing, a rounded nose
    stool = [(-HX, 0.25), (HX, 0.25), (HX, 0.5), (HX + 0.66, 0.5), (HX + 0.66, 0.95), (-HX - 0.66, 0.95), (-HX - 0.66, 0.5), (-HX, 0.5)]
    s.mesh("Stool", MARBLE_DARK, rounded_prism(stool, -0.23, 0.03, 0.07, R=FRONT, segments=8).mesh())
    apron = [(0.0, -0.7), (0.07, -0.7), (0.12, -0.66), (0.13, -0.58), (0.1, -0.52), (0.12, -0.46), (0.12, -0.28), (0.0, -0.2)]
    s.mesh("Casing", WOOD_DARK, _moved(_profile_run(apron, -HX - 0.45, HX + 0.45), (0.0, 0.0, zi)))
    return s


# ---------------------------------------------------------------------------------------------
# Outside: the stone dressing
# ---------------------------------------------------------------------------------------------

ARCHITRAVE = [(-0.04, 0.01), (-0.04, -0.06), (0.05, -0.1), (0.2, -0.1), (0.22, -0.13), (0.36, -0.13), (0.39, -0.16), (0.45, -0.17), (0.5, -0.12), (0.52, -0.05), (0.52, 0.01), (-0.04, 0.01)]
SILL = [(0.0, -0.46), (0.68, -0.46), (0.68, -0.4), (0.74, -0.36), (0.8, -0.26), (0.8, -0.1), (0.74, -0.04), (0.0, 0.03)]
CORBEL = [(0.0, -1.05), (0.12, -1.05), (0.18, -0.96), (0.26, -0.8), (0.4, -0.66), (0.56, -0.56), (0.62, -0.46), (0.0, -0.46)]
HOOD = [(0.0, 0.0), (0.12, 0.0), (0.12, 0.05), (0.24, 0.09), (0.3, 0.16), (0.5, 0.2), (0.55, 0.26), (0.55, 0.37), (0.64, 0.41), (0.64, 0.48), (0.0, 0.5)]
CONSOLE = [(0.0, -1.5), (0.08, -1.5), (0.13, -1.38), (0.15, -1.1), (0.2, -0.82), (0.28, -0.58), (0.38, -0.4), (0.45, -0.28), (0.48, -0.14), (0.48, 0.0), (0.0, 0.0)]


def _hood(hx: float, y: float) -> Mesh:
    """The cornice hood along y, 2hx long, turning back to the wall at both ends (mitred)."""
    front = Solid.of(_profile_run(HOOD, -hx - 1.0, hx + 1.0))
    pieces = []
    for sx in (-1, 1):
        L = 5.0
        cut = Solid.of(box_mesh(np.array([sx * (hx + L / math.sqrt(2)), 0.0, L / math.sqrt(2)]), np.array([L, 3.0, L]), 0.0, rot_y(-45 if sx > 0 else -135), 0.01))
        front = front - cut
        side = extrude_mesh(HOOD, -1.0, 1.0, crease_deg=30.0)  # the outline in (x, y), along z
        v = side.verts.copy()
        n = side.normals.copy()
        if sx > 0:
            v[:, 0] = hx + v[:, 0]
            side = Mesh(v, side.faces, n)
        else:
            v[:, 0] = -hx - v[:, 0]
            n[:, 0] = -n[:, 0]
            side = Mesh(v, side.faces[:, ::-1].copy(), n)
        pieces.append(Solid.of(side) & cut)
    return _moved(Solid.union_all([front] + pieces).mesh(), (0.0, y, 0.0))


def hall_window_dressing() -> Sculpt:
    """The stone dressing round one of the Hall's front windows on the street side (the origin
    at the opening's bottom middle on the wall's outer face, out toward -Z): a moulded
    architrave on three sides, the reveal lined in stone back to the window frame, a sill on two
    corbels, a cornice hood on two scrolled consoles and a keystone with a little cheese wedge
    carved on it. Everything stays below 0.95 over the opening, under the portico's ceiling."""
    s = Sculpt()
    s.mesh("Stone", STONE, _surround(HX, H, ARCHITRAVE, -0.06))
    lining = _LINING
    s.mesh("Stone", STONE, extrude_mesh(lining, 0.0, WALL / 2 - 0.24))
    s.mesh("Stone", STONE, _profile_run(SILL, -HX - 0.9, HX + 0.9))
    for sx in (-1, 1):
        x = sx * (HX + 0.5)
        s.mesh("Carving", STONE_DARK, _profile_run(CORBEL, x - 0.17, x + 0.17))
    top = H + 0.45
    s.mesh("Stone", STONE, _hood(HX + 0.85, top))
    for sx in (-1, 1):
        x = sx * (HX + 0.69)
        s.mesh("Carving", STONE_DARK, _moved(_profile_run(CONSOLE, x - 0.15, x + 0.15), (0.0, top, 0.0)))
    key = [(-0.26, H - 0.25), (0.26, H - 0.25), (0.36, top + 0.02), (-0.36, top + 0.02)]
    s.mesh("Stone", STONE, extrude_mesh(key, -0.26, 0.0))
    wedge = [(-0.17, H + 0.02), (0.17, H + 0.02), (-0.17, H + 0.28)]
    s.mesh("Carving", STONE_DARK, extrude_mesh(wedge, -0.31, -0.25))
    return s


# ---------------------------------------------------------------------------------------------
# The drapes
# ---------------------------------------------------------------------------------------------


def _drape(side: int, top: float, floor: float, tie: float, z0: float) -> Mesh:
    """A velvet drape hanging from top to the floor beside the window on the given side (-1 left,
    +1 right), gathered at y = tie: a two-sided cloth in folds."""
    nu, nv = 36, 30

    def edges(y: float):
        # (outer, inner) distance out from the window's middle
        if y >= tie:
            f = (top - y) / (top - tie)
            outer = HX + 1.75 - 0.75 * f**1.6
            inner = HX - 0.65 + 1.25 * f**1.4
        else:
            f = (tie - y) / (tie - floor)
            g = 1 - (1 - f) ** 2
            outer = HX + 1.0 + 0.85 * g
            inner = HX + 0.6 - 0.62 * g
        return outer, inner

    def point(u: float, v: float):
        y = top + (floor - top) * v
        outer, inner = edges(y)
        r = outer + (inner - outer) * u
        width = outer - inner
        folds = 4.5
        amp = min(0.16, 0.9 * width / folds)  # gathered tight, the folds get shallower
        z = z0 - amp * math.sin(2 * math.pi * folds * u + 0.6 * v) - 0.05 * math.sin(math.pi * u)
        return np.array([side * r, y, z])

    us = np.linspace(0.0, 1.0, nu + 1)
    vs = np.linspace(0.0, 1.0, nv + 1)
    P = np.array([[point(u, v) for u in us] for v in vs])  # (nv+1, nu+1, 3)
    du = np.gradient(P, axis=1)
    dv = np.gradient(P, axis=0)
    N = np.cross(du, dv)
    N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9)
    if float(N[..., 2].mean()) > 0:
        N = -N  # the front faces the room (-z)
    # the back is the same sheet facing the other way: each side hides the other, so the cloth
    # needs no thickness (an offset sheet would cut through itself in the tight folds)
    verts, norms, faces = [], [], []
    for sgn in (1, -1):  # front, back
        base = len(verts)
        verts += list(P.reshape(-1, 3))
        norms += list((N * sgn).reshape(-1, 3))
        for j in range(nv):
            for i in range(nu):
                a = base + j * (nu + 1) + i
                b, c, d = a + 1, a + nu + 1, a + nu + 2
                faces += [(a, c, b), (b, c, d)] if sgn > 0 else [(a, b, c), (b, d, c)]
    V = np.asarray(verts, dtype=np.float64)
    Nn = np.asarray(norms, dtype=np.float64)
    F = np.asarray(faces, dtype=np.int64)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    flip = np.einsum("ij,ij->i", fn, Nn[F].sum(axis=1)) < 0
    F[flip] = F[flip][:, ::-1]
    return Mesh(V.astype(np.float32), F, Nn.astype(np.float32))


def hall_curtains() -> Sculpt:
    """Gold velvet drapes either side of one of the Hall's front windows (the origin as for
    HallWindow: the opening's bottom middle on the wall's centre line, the Hall toward -Z): a
    brass rod on two wall brackets with ball finials and curtain rings, the drapes falling to
    the floor 7 below the opening, each held back by a tasselled cord to a hook on the wall."""
    s = Sculpt()
    zr = -1.25
    ry = H + 1.15
    top = ry - 0.18
    floor = -6.95
    tie = 1.6
    drapes = [_drape(sx, top, floor, tie, zr) for sx in (-1, 1)]
    s.mesh("Drapes", VELVET, merge(drapes))
    # the rod, its brackets, finials and rings
    L = HX + 2.25
    s.mesh("Rod", BRASS, _rod((-L, ry, zr), (L, ry, zr), 0.08, 12), material="Metal", reflectance=0.1)
    finial = [(0.0, 0.0), (0.1, 0.0), (0.1, 0.05), (0.06, 0.1), (0.14, 0.2), (0.17, 0.32), (0.14, 0.44), (0.07, 0.5), (0.0, 0.52)]
    s.lathe("Rod", BRASS, finial, at=(L, ry, zr), R=ALONG_X_LATHE, segments=12)
    s.lathe("Rod", BRASS, finial, at=(-L, ry, zr), R=rot_z(90), segments=12)
    for sx in (-1, 1):
        x = sx * (HX + 1.95)
        s.mesh("Rod", BRASS, _rod((x, ry, -WALL / 2), (x, ry, zr), 0.05, 8))
        s.lathe("Rod", BRASS, [(0, 0), (0.16, 0), (0.16, 0.04), (0.1, 0.08), (0, 0.08)], at=(x, ry, -WALL / 2), R=FRONT, segments=12)
    rings = []
    ring = [(0.13, 0.0), (0.16, 0.03), (0.13, 0.06), (0.1, 0.03), (0.13, 0.0)]
    for sx in (-1, 1):
        for k in range(6):
            x = sx * (HX + 1.7 - k * 0.47)
            rings.append(lathe_mesh(ring, 10, ALONG_X_LATHE, np.array([x - 0.03, ry, zr]), 60.0))
    s.mesh("Rings", BRASS, merge(rings), material="Metal")
    # the tiebacks: a cord loop round each gathered drape, out to a hook on the wall, a tassel
    for sx in (-1, 1):
        mid = HX + 0.8
        pts = []
        for k in range(13):
            a = 2 * math.pi * k / 12
            pts.append((sx * (mid + 0.48 * math.cos(a)), tie - 0.05 * math.sin(a), zr - 0.06 + 0.3 * math.sin(a)))
        s.rope("Cord", CORD, pts, 0.05, sides=6, samples=3, caps=False)
        hook = (sx * (HX + 2.0), tie + 0.1, -WALL / 2 - 0.08)
        s.rope("Cord", CORD, [pts[0], (sx * (HX + 1.6), tie + 0.05, zr + 0.25), hook], 0.045, sides=6, samples=4)
        s.lathe("Rod", BRASS, [(0, 0), (0.12, 0), (0.12, 0.04), (0.06, 0.08), (0, 0.1)], at=(hook[0], hook[1], -WALL / 2), R=FRONT, segments=10)
        tassel = [(0.0, -0.75), (0.16, -0.72), (0.2, -0.6), (0.17, -0.42), (0.1, -0.3), (0.07, -0.22), (0.1, -0.14), (0.08, -0.04), (0.0, 0.0)]
        s.lathe("Tassels", (214, 170, 70), tassel, at=(sx * (mid - 0.1), tie - 0.05, zr - 0.38), segments=12)
    return s


MODELS = {
    "HallWindow": hall_window,
    "HallWindowDressing": hall_window_dressing,
    "HallCurtains": hall_curtains,
}
