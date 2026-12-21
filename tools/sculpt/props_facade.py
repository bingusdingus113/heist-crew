"""Street fronts: the gift shop's face on the loading dock and the row of shops across the
street. Striped canvas awnings with scalloped valances, moulded window surrounds, panelled shop
doors, sign boards and cornices, the gift shop's glass doors and sign. Also the stone balustrade
round the Hall's roof: turned balusters, piers and urns.

Everything here hangs on a wall at z = 0 and faces -Z (the viewer), as the Luau places it."""

from __future__ import annotations

import math

import numpy as np

from csg import Solid, extrude_mesh, frame_mesh, rounded_prism, rounded_rect
from mesher import Mesh, box_mesh
from model import Sculpt
from palette import BRASS, CHARCOAL, CHEESE, CREAM, NAVY, WOOD_DARK
from props_security import _stripes
from props_staff import FRONT, _rod
from sdf import blend, ellipsoid, rot_x, rot_y, rot_z, round_cone

AWNING_A = (200, 44, 44)  # part StripeA, recoloured per shop
AWNING_B = (246, 242, 232)  # part StripeB
FRAME = WOOD_DARK  # part Frame, recoloured per copy
SILL = (232, 222, 200)
STONE = (226, 214, 190)
STONE_DARK = (196, 184, 160)
GILT = (222, 176, 64)
DOOR = (40, 70, 60)  # part Door, recoloured per shop
DARK_GLASS = (36, 46, 58)
ALONG_X = rot_y(90)  # extrude an outline drawn in (out from the wall, y) along x


def _moved(mesh: Mesh, t) -> Mesh:
    return Mesh(mesh.verts + np.asarray(t, dtype=mesh.verts.dtype), mesh.faces, mesh.normals)


def _profile_run(outline, x0: float, x1: float) -> Mesh:
    """A moulding run: an outline drawn counterclockwise in (out from the wall, y), carried
    along x from x0 to x1 (out becomes -z)."""
    return extrude_mesh(outline, x0, x1, R=ALONG_X, crease_deg=30.0)


# ------------------------------------------------------------------ awnings


def shop_awning(width: float):
    def build() -> Sculpt:
        """A striped canvas shop awning `width` wide hung from its cassette on the wall (its top
        edge at the origin): the canvas slopes 4.2 out and 1.8 down with a little sag, a
        scalloped valance hangs from its front bar, and two folding arms hold it up from below.
        Parts StripeA and StripeB take the shop's colours."""
        s = Sculpt()
        depth, drop, sag, th = 4.2, 1.8, 0.14, 0.05
        stripes = max(1, int(width // 2))
        sw = width / stripes
        ts = np.linspace(0.0, 1.0, 11)
        top = [(depth * t, -drop * t - sag * math.sin(math.pi * t)) for t in ts]
        sheet = [(u, v - th) for u, v in top] + list(reversed(top))
        hem_top, hem = -drop - 0.02, 0.5
        for i in range(stripes):
            xa, xb = -width / 2 + i * sw, -width / 2 + (i + 1) * sw
            part, colour = ("StripeA", AWNING_A) if i % 2 == 0 else ("StripeB", AWNING_B)
            s.mesh(part, colour, _profile_run(sheet, xa, xb))
            xm = (xa + xb) / 2
            scallop = [(xm + (sw / 2) * math.cos(math.radians(a)), hem_top - hem + 0.3 * math.sin(math.radians(a))) for a in np.linspace(180, 360, 9)]
            outline = [(xa, hem_top)] + scallop + [(xb, hem_top)]
            s.mesh(part, colour, extrude_mesh(outline, -depth - 0.025, -depth + 0.015))
        # the cassette on the wall, the front bar and the folding arms
        s.box("Frame", CHARCOAL, (0, 0.12, -0.17), (width / 2 + 0.12, 0.2, 0.17), 0.05, tol=0.02)
        s.mesh("Frame", CHARCOAL, _rod((-width / 2 - 0.05, -drop - 0.06, -depth + 0.07), (width / 2 + 0.05, -drop - 0.06, -depth + 0.07), 0.07, 8))
        for sx in (-1, 1):
            x = sx * (width / 2 - 0.9)
            s.box("Frame", CHARCOAL, (x, -0.95, -0.03), (0.14, 0.22, 0.03), 0.02, tol=0.02)
            elbow = (x, -1.3, -2.1)
            s.mesh("Frame", CHARCOAL, _rod((x, -0.95, -0.08), elbow, 0.05, 6))
            s.mesh("Frame", CHARCOAL, _rod(elbow, (x, -drop - 0.06, -depth + 0.1), 0.05, 6))
            s.lathe("Frame", CHARCOAL, [(0, -0.07), (0.08, -0.07), (0.08, 0.07), (0, 0.07)], at=elbow, R=rot_y(90) @ rot_x(90), segments=8)
            s.lathe("Frame", CHARCOAL, [(0, 0), (0.1, 0), (0.1, 0.06), (0.06, 0.1), (0, 0.1)], at=(sx * (width / 2 + 0.05), -drop - 0.06, -depth + 0.07), R=rot_y(90) @ rot_x(90 * sx), segments=8)
        return s

    return build


# ------------------------------------------------------------------ windows

ARCHITRAVE = [(0.0, -0.06), (0.0, -0.18), (0.05, -0.24), (0.16, -0.25), (0.2, -0.3), (0.3, -0.31), (0.36, -0.26), (0.42, -0.2), (0.42, 0.0)]


def window_frame(w: float, h: float, style: str):
    def build() -> Sculpt:
        """A moulded window surround for a `w` by `h` opening (its middle at the origin) with
        glazing bars and a stone sill; the glass is left to the game, lit or not, recessed at
        z = -0.06. "shop": a big shop window with two mullions and a transom bar and little
        brackets under its sill. "sash": an upper-floor sash window with glazing bars, a meeting
        rail and a stone lintel with a keystone. Part Frame is recoloured per copy."""
        s = Sculpt()
        hx, hy = w / 2, h / 2
        s.mesh("Frame", FRAME, frame_mesh(hx, hy, ARCHITRAVE))
        bar = 0.07 if style == "shop" else 0.05
        if style == "shop":
            for x in (-w / 6, w / 6):
                s.box("Frame", FRAME, (x, 0, -0.13), (bar, hy, 0.05), 0.015, tol=0.01)
            ty = hy - min(1.4, h * 0.26)
            s.box("Frame", FRAME, (0, ty, -0.13), (hx, bar + 0.02, 0.06), 0.015, tol=0.01)
        else:
            s.box("Frame", FRAME, (0, 0, -0.13), (bar, hy, 0.05), 0.012, tol=0.01)
            s.box("Frame", FRAME, (0, 0, -0.14), (hx, 0.09, 0.07), 0.015, tol=0.01)
            for y in (-hy / 2, hy / 2):
                s.box("Frame", FRAME, (0, y, -0.12), (hx, bar, 0.045), 0.012, tol=0.01)
        # the sill: a moulded stone shelf with a drip under its nose
        sy = -hy - 0.42
        sill = [(0.0, -0.3), (0.62, -0.3), (0.62, -0.22), (0.68, -0.2), (0.72, -0.12), (0.72, -0.02), (0.66, 0.04), (0.0, 0.1)]
        s.mesh("Sill", SILL, _moved(_profile_run(sill, -hx - 0.62, hx + 0.62), (0, sy, 0)))
        if style == "shop":
            for x in (-hx - 0.2, hx + 0.2):
                brace = [(0.0, -0.75), (0.08, -0.75), (0.2, -0.62), (0.32, -0.42), (0.42, -0.32), (0.0, -0.3)]
                s.mesh("Sill", SILL, _moved(_profile_run(brace, x - 0.12, x + 0.12), (0, sy, 0)))
        else:
            ly = hy + 0.42
            s.box("Sill", SILL, (0, ly + 0.28, -0.1), (hx + 0.55, 0.28, 0.1), 0.02, tol=0.01)
            key = [(-0.2, 0.0), (0.2, 0.0), (0.27, 0.72), (-0.27, 0.72)]
            s.mesh("Sill", SILL, extrude_mesh(key, -0.24, 0.0, t=(0, ly - 0.04, 0)))
        return s

    return build


# ------------------------------------------------------------------ doors, signs, cornices


def shop_door() -> Sculpt:
    """A shop's front door, 3 wide and 6.5 tall (its bottom middle at the origin), in a moulded
    frame: a panelled leaf (part Door, recoloured per shop) with a glazed upper half, a brass
    knob, letterbox and kick plate, a fanlight over it and a stone step in front."""
    s = Sculpt()
    s.mesh("Frame", FRAME, _moved(frame_mesh(1.5, 3.25, ARCHITRAVE), (0, 3.25, 0)))
    s.box("Door", DOOR, (0, 2.85, -0.06), (1.45, 2.8, 0.05), 0.0)
    for x in (-1.3, 1.3):
        s.box("Door", DOOR, (x, 2.85, -0.14), (0.15, 2.8, 0.04), 0.02, tol=0.01)
    for y, hh in ((0.28, 0.23), (2.62, 0.12), (5.5, 0.15)):
        s.box("Door", DOOR, (0, y, -0.14), (1.2, hh, 0.04), 0.02, tol=0.01)
    s.box("Door", DOOR, (0, 1.53, -0.14), (0.1, 0.98, 0.04), 0.02, tol=0.01)
    for x in (-0.6, 0.6):
        s.mesh("Door", DOOR, rounded_prism(rounded_rect(0.42, 0.8, 0.06, 3), -0.15, -0.08, 0.025, t=(x, 1.53, 0), segments=3).mesh())
    s.box("Glass", DARK_GLASS, (0, 4.05, -0.1), (1.15, 1.3, 0.02), 0.0, reflectance=0.25)
    s.box("Door", DOOR, (0, 4.05, -0.15), (0.05, 1.3, 0.035), 0.01, tol=0.01)
    s.box("Door", DOOR, (0, 4.05, -0.15), (1.15, 0.05, 0.035), 0.01, tol=0.01)
    # fanlight
    s.box("Frame", FRAME, (0, 5.8, -0.12), (1.45, 0.1, 0.07), 0.015, tol=0.01)
    s.box("Glass", DARK_GLASS, (0, 6.18, -0.05), (1.45, 0.3, 0.02), 0.0)
    for x in (-0.5, 0.5):
        s.box("Frame", FRAME, (x, 6.18, -0.1), (0.04, 0.3, 0.035), 0.01, tol=0.01)
    # brass: knob, letterbox, kick plate
    s.lathe("Brass", BRASS, [(0, 0), (0.06, 0), (0.05, 0.08), (0.1, 0.14), (0.09, 0.2), (0, 0.22)], at=(1.05, 3.0, -0.18), R=FRONT, segments=10, reflectance=0.2)
    s.lathe("Brass", BRASS, [(0, 0), (0.1, 0), (0.1, 0.03), (0, 0.03)], at=(1.05, 3.0, -0.16), R=FRONT, segments=10)
    s.box("Brass", BRASS, (0, 2.62, -0.19), (0.38, 0.08, 0.015), 0.01, tol=0.01, reflectance=0.2)
    s.box("Brass", (60, 48, 30), (0, 2.62, -0.2), (0.3, 0.025, 0.01), 0.0)
    s.box("Brass", BRASS, (0, 0.25, -0.19), (1.15, 0.2, 0.012), 0.0, reflectance=0.2)
    # the step
    s.box("Step", STONE_DARK, (0, 0.1, -0.35), (1.85, 0.1, 0.35), 0.03, tol=0.01)
    return s


SIGN_FRAME = [(0.0, -0.24), (0.0, -0.3), (0.06, -0.36), (0.16, -0.36), (0.22, -0.3), (0.25, -0.2), (0.25, 0.0)]
BEAD = [(-0.04, -0.2), (-0.04, -0.24), (0.0, -0.27), (0.04, -0.24), (0.04, -0.2)]


def shop_sign(width: float):
    def build() -> Sculpt:
        """A shop's sign board `width` wide and 1.8 tall (its middle at the origin): a cream field
        (anchor Sign) inside a gilt bead and a moulded frame (part Frame, recoloured per shop),
        with a brass rosette at each end."""
        s = Sculpt()
        hx, hy = width / 2 - 0.25, 0.65
        s.box("Field", CREAM, (0, 0, -0.11), (hx + 0.02, hy + 0.02, 0.11), 0.0)
        s.mesh("Frame", NAVY, frame_mesh(hx, hy, SIGN_FRAME))
        s.mesh("Bead", GILT, frame_mesh(hx - 0.05, hy - 0.05, BEAD))
        for x in (-hx + 0.38, hx - 0.38):
            s.lathe("Bead", GILT, [(0, 0), (0.16, 0), (0.15, 0.03), (0.1, 0.06), (0.04, 0.09), (0, 0.1)], at=(x, 0, -0.22), R=FRONT, segments=12, reflectance=0.15)
        s.anchor("Sign", (0, 0, -0.226), size=(width - 2.0, 1.15))
        return s

    return build


CORNICE = [(0.0, -0.7), (0.12, -0.7), (0.12, -0.5), (0.3, -0.45), (0.36, -0.35), (0.75, -0.3), (0.8, -0.25), (0.8, 0.05), (0.9, 0.12), (0.9, 0.25), (0.5, 0.32), (0.0, 0.32)]


def shop_cornice(width: float):
    def build() -> Sculpt:
        """The cornice along the top of a shop's front, `width` wide (its middle at the origin on
        the wall's face, 0.3 below the top of the wall): a moulded run with dentils under its
        corona and a scrolled bracket at each end, turning back 1 stud at each side."""
        s = Sculpt()
        hx = width / 2
        front = Solid.of(_profile_run(CORNICE, -hx - 1.0, hx + 1.0))
        pieces = []
        for sx in (-1, 1):
            # the mitre: a big box on the outer side of the 45-degree plane through the corner
            L = 5.0
            cut = Solid.of(box_mesh((sx * (hx + L / math.sqrt(2)), 0.0, L / math.sqrt(2)), (L, 3.0, L), 0.0, R=rot_y(-45 if sx > 0 else -135)))
            front = front - cut
            pieces.append(Solid.of(_side_return(hx, sx)) & cut)
        s.mesh("Cornice", STONE, Solid.union_all([front] + pieces).mesh())
        for sx in (-1, 1):
            bracket = [(0.0, -1.5), (0.14, -1.5), (0.2, -1.36), (0.24, -1.1), (0.34, -0.86), (0.5, -0.7), (0.66, -0.62), (0.76, -0.5), (0.78, -0.3), (0.0, -0.3)]
            x = sx * (hx - 0.35)
            s.mesh("Brackets", STONE_DARK, _profile_run(bracket, x - 0.2, x + 0.2))
        x = -hx + 0.75
        while x < hx - 0.6:
            s.box("Dentils", STONE_DARK, (x, -0.4, -0.27), (0.1, 0.1, 0.15), 0.0)
            x += 0.42
        return s

    return build


def _side_return(hx: float, sx: int) -> Mesh:
    """The cornice turning back along the side wall at x = sx * hx, for 1 stud."""
    # draw the profile in (out from the side wall, y) and carry it along z from -0.9 to 1
    m = extrude_mesh(CORNICE, -1.0, 1.0, crease_deg=30.0)  # outline in (x, y), along z
    v = m.verts.copy()
    n = m.normals.copy()
    if sx > 0:
        v[:, 0] = hx + v[:, 0]
    else:
        v[:, 0] = -hx - v[:, 0]
        n[:, 0] = -n[:, 0]
        m = Mesh(v, m.faces[:, ::-1].copy(), n)
        return m
    return Mesh(v, m.faces, n)


# ------------------------------------------------------------------ the gift shop's face


def glass_door_leaf(hand: int):
    def build() -> Sculpt:
        """One of the gift shop's glass doors, 4.4 wide and 9.4 tall (its middle at the origin),
        folded back flat against the shop front: a varnished frame, a big pane of glass, a brass
        push bar on the side toward the doorway (+X when hand is 1) and a kick plate."""
        s = Sculpt()
        s.mesh("Frame", WOOD_DARK, rounded_prism(rounded_rect(2.2, 4.7, 0.05, 3), -0.15, 0.15, 0.04, holes=[rounded_rect(1.7, 3.8, 0.04, 3, 0, 0.4)], segments=3).mesh())
        s.mesh("Frame", WOOD_DARK, _moved(frame_mesh(1.7, 3.8, [(0.0, -0.1), (0.0, -0.18), (0.06, -0.22), (0.12, -0.18), (0.12, -0.15)]), (0, 0.4, 0)))
        s.box("Glass", (170, 210, 230), (0, 0.4, 0.0), (1.72, 3.82, 0.03), 0.0)
        s.style("Glass", transparency=0.3, material="Glass")
        x = hand * 1.75
        s.mesh("Brass", BRASS, _rod((x, -1.2, -0.42), (x, 0.8, -0.42), 0.06, 10))
        for y in (-1.1, 0.7):
            s.mesh("Brass", BRASS, _rod((x, y, -0.15), (x, y, -0.42), 0.04, 8))
            s.lathe("Brass", BRASS, [(0, 0), (0.1, 0), (0.1, 0.03), (0, 0.03)], at=(x, y, -0.15), R=FRONT, segments=10)
        s.box("Brass", BRASS, (0, -4.3, -0.16), (2.0, 0.3, 0.012), 0.0, reflectance=0.2)
        s.style("Brass", reflectance=0.2)
        return s

    return build


def gift_shop_sign() -> Sculpt:
    """The gift shop's sign over its doors, 11.6 by 2.6 (its middle at the origin): a navy field
    (anchor Sign) in a gilt moulded frame, a cheese wedge perched on each top corner."""
    s = Sculpt()
    s.box("Field", NAVY, (0, 0, -0.12), (5.52, 1.02, 0.12), 0.0)
    prof = [(0.0, -0.26), (0.0, -0.32), (0.06, -0.4), (0.14, -0.42), (0.2, -0.36), (0.26, -0.4), (0.3, -0.3), (0.3, 0.0)]
    s.mesh("Gilt", GILT, frame_mesh(5.5, 1.0, prof))
    s.style("Gilt", reflectance=0.15)
    for sx in (-1, 1):
        wedge = [(0.0, 0.0), (0.9, 0.0), (0.0, 0.62)] if sx > 0 else [(0.0, 0.0), (0.0, 0.62), (-0.9, 0.0)]
        x = sx * 5.0
        s.mesh("Cheese", CHEESE, rounded_prism(wedge, -0.45, -0.05, 0.04, t=(x - sx * 0.45, 1.3, 0), segments=3).mesh())
        for hx_, hy_, r in ((0.2, 0.12, 0.07), (-0.1, 0.25, 0.05)):
            s.lathe("Holes", (226, 162, 40), [(0, 0), (r, 0), (r * 0.8, 0.015), (0, 0.02)], at=(x - sx * 0.45 + sx * hx_, 1.3 + hy_, -0.455), R=FRONT, segments=8)
    s.anchor("Sign", (0, 0, -0.245), size=(10.2, 1.7))
    return s


# ------------------------------------------------------------------ the Hall's roof balustrade


def _baluster() -> list:
    """A turned vase baluster 1.5 tall standing on y = 0: (r, y) from foot to top."""
    return [(0.0, 0.0), (0.24, 0.0), (0.24, 0.1), (0.2, 0.13), (0.21, 0.18), (0.16, 0.22), (0.2, 0.32), (0.25, 0.48), (0.25, 0.62), (0.2, 0.8), (0.12, 0.98), (0.1, 1.06), (0.14, 1.12), (0.12, 1.17), (0.15, 1.24), (0.21, 1.34), (0.24, 1.38), (0.24, 1.5), (0.0, 1.5)]


def balustrade_bay() -> Sculpt:
    """One bay of the Hall's roof balustrade between two piers, 8 long along z (its middle at the
    origin, standing on the cornice at y = 0; the game stretches it along z to fit): a moulded
    plinth to 0.45, seven turned balusters and a weathered rail from 1.95 to 2.35."""
    s = Sculpt()
    plinth = [(-0.55, 0.0), (0.55, 0.0), (0.55, 0.32), (0.5, 0.36), (0.42, 0.45), (-0.42, 0.45), (-0.5, 0.36), (-0.55, 0.32)]
    rail = [(-0.5, 1.95), (0.5, 1.95), (0.5, 2.02), (0.6, 2.08), (0.6, 2.2), (0.3, 2.35), (-0.3, 2.35), (-0.6, 2.2), (-0.6, 2.08), (-0.5, 2.02)]
    # drawn in (x, y) and carried along z
    s.mesh("Stone", STONE, extrude_mesh(plinth, -4.0, 4.0, crease_deg=30.0))
    s.mesh("Stone", STONE, extrude_mesh(rail, -4.0, 4.0, crease_deg=30.0))
    for k in range(7):
        z = -4.0 + (k + 0.5) * 8.0 / 7
        s.lathe("Stone", STONE, _baluster(), at=(0, 0.45, z), segments=10, crease=40.0)
    return s


def balustrade_pier() -> Sculpt:
    """A pier of the roof balustrade, 1.3 square (its middle at the origin, on the cornice at
    y = 0): a base moulding, a sunk panel on each face and a moulded cap whose top is at 2.6."""
    s = Sculpt()
    s.box("Stone", STONE, (0, 1.15, 0), (0.65, 1.2, 0.65), 0.02, tol=0.01)
    s.box("Stone", STONE, (0, 0.15, 0), (0.75, 0.18, 0.75), 0.03, tol=0.01)
    s.box("Stone", STONE, (0, 2.28, 0), (0.72, 0.08, 0.72), 0.02, tol=0.01)
    s.box("Cap", STONE_DARK, (0, 2.48, 0), (0.78, 0.12, 0.78), 0.03, tol=0.01)
    for R in (rot_y(0), rot_y(90), rot_y(180), rot_y(270)):
        panel = box_mesh((0, 1.2, -0.66), (0.42, 0.72, 0.02), 0.0, R=R)
        s.mesh("Panel", STONE_DARK, panel)
    return s


def roof_urn() -> Sculpt:
    """A stone urn on a balustrade pier's cap (its foot at the origin): a fluted-looking body on a
    stem, a lid and a pine-cone finial, 1.9 tall."""
    s = Sculpt()
    prof = [(0.0, 0.0), (0.4, 0.0), (0.4, 0.1), (0.32, 0.14), (0.2, 0.22), (0.16, 0.34), (0.22, 0.4), (0.4, 0.5), (0.55, 0.68), (0.6, 0.86), (0.56, 1.04), (0.46, 1.16), (0.5, 1.2), (0.5, 1.26), (0.38, 1.3), (0.3, 1.36), (0.26, 1.42), (0.0, 1.42)]
    s.lathe("Stone", STONE, prof, segments=20, crease=40.0)
    s.lathe("Stone", STONE, [(0.0, 0.0), (0.12, 0.0), (0.16, 0.12), (0.14, 0.26), (0.08, 0.4), (0.0, 0.48)], at=(0, 1.42, 0), segments=10)
    return s


# ------------------------------------------------------------------ fire shutters, mouse holes, sconces

SHUTTER_RED = (160, 36, 40)


def shutter_housing() -> Sculpt:
    """The box over a doorway that a fire shutter rolls up into, 11.2 long (for a doorway 10
    wide; the game stretches it along x for other widths). Its origin sits on the wall 0.7 above
    the doorway's top: a red steel housing with end plates, a hazard band and a label plate
    (anchor Label), a lip underneath and the shutter's bottom bar with its rubber seal."""
    s = Sculpt()
    s.box("Housing", SHUTTER_RED, (0, 1.3, -0.6), (5.6, 0.8, 0.6), 0.1, tol=0.01)
    for x in (-5.63, 5.63):
        s.box("Steel", CHARCOAL, (x, 1.3, -0.62), (0.05, 0.86, 0.64), 0.03, tol=0.01)
    s.box("Steel", CHARCOAL, (0, 0.45, -0.7), (5.7, 0.06, 0.72), 0.02, tol=0.01)
    s.box("Band", (30, 30, 36), (0, 0.8, -1.203), (5.45, 0.2, 0.005), 0.0)
    for poly in _stripes(5.45, 0.2, 0.32, 0.32, 0.9, 0.0, 0.8):
        s.mesh("Stripes", (252, 214, 60), extrude_mesh(poly, -1.214, -1.204))
    s.box("LabelPlate", (240, 236, 226), (0, 1.62, -1.203), (1.7, 0.22, 0.006), 0.0)
    s.anchor("Label", (0, 1.62, -1.212), size=(3.2, 0.36))
    s.box("Steel", (150, 156, 166), (0, 0.3, -0.62), (5.0, 0.08, 0.05), 0.02, tol=0.01)
    s.box("Seal", (30, 30, 36), (0, 0.19, -0.62), (5.0, 0.03, 0.04), 0.0)
    return s


def shutter_guide(side: int):
    def build() -> Sculpt:
        """A fire shutter's guide channel, 1 tall (the game stretches it to the doorway's
        height), on the wall beside a doorway: its origin at the doorway's edge on the floor, the
        channel reaching `side` (+1: +X) away from the doorway, its slot facing the doorway."""
        s = Sculpt()
        c = [(0.0, 0.0), (0.3, 0.0), (0.3, 0.4), (0.0, 0.4), (0.0, 0.34), (0.24, 0.34), (0.24, 0.06), (0.0, 0.06)]
        if side < 0:
            c = [(-u, v) for u, v in reversed(c)]
        s.mesh("Guide", CHARCOAL, extrude_mesh(c, 0.0, 1.0, R=rot_x(-90)))
        return s

    return build


def _mouse_head(s: Sculpt, c, look: float):
    """A grey mouse head the size of a fist, looking along -Z turned by `look` degrees."""
    R = rot_y(look)
    c = np.asarray(c, dtype=np.float64)

    def p(v):
        return c + R @ np.asarray(v, dtype=np.float64)

    head = blend([
        ellipsoid(p((0, 0, 0)), (0.17, 0.15, 0.18), R=R),
        round_cone(p((0, -0.02, -0.08)), p((0, -0.04, -0.24)), 0.11, 0.035),
    ], 0.06)
    s.add("Mouse", (150, 150, 160), head, h=0.012, tol=0.003)
    for sx in (-1, 1):
        s.add("Ears", (240, 150, 170), ellipsoid(p((sx * 0.12, 0.13, 0.02)), (0.09, 0.09, 0.025), R=R @ rot_y(sx * 25) @ rot_z(-sx * 20)), h=0.01, tol=0.003)
        s.add("Eyes", (20, 20, 26), ellipsoid(p((sx * 0.065, 0.04, -0.14)), (0.028, 0.032, 0.02), R=R), h=0.006, tol=0.002)
        for dy in (-0.01, 0.015):
            a, b = p((sx * 0.04, dy - 0.04, -0.22)), p((sx * 0.2, dy - 0.02 + sx * 0.0, -0.2))
            s.mesh("Whiskers", (230, 230, 236), _rod(tuple(a), tuple(b), 0.004, 3))
    s.add("Nose", (240, 130, 150), ellipsoid(p((0, -0.04, -0.27)), (0.03, 0.025, 0.025), R=R), h=0.006, tol=0.002)


def mouse_hole(peek: bool):
    def build() -> Sculpt:
        """A mouse hole cut into a skirting board (its origin on the board's face at the floor):
        a dark arched opening with a little wooden frame and doormat, and a tiny NO CATS placard
        (anchor Sign) leaning on the wall above the skirting. With peek, a mouse looks out."""
        s = Sculpt()
        arch = [(-0.42, 0.0), (0.42, 0.0)] + [(0.42 * math.cos(math.radians(a)), 0.3 + 0.3 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 13)]
        s.mesh("Hole", (12, 10, 10), extrude_mesh(arch, -0.006, 0.2))
        outer = [(-0.52, 0.0), (0.52, 0.0)] + [(0.52 * math.cos(math.radians(a)), 0.3 + 0.38 * math.sin(math.radians(a))) for a in np.linspace(0, 180, 15)]
        frame = extrude_mesh(outer, -0.05, -0.006, holes=[list(reversed(arch))])
        s.mesh("Frame", (150, 100, 60), frame)
        s.box("Mat", (190, 60, 60), (0, 0.006, -0.22), (0.3, 0.006, 0.16), 0.0)
        s.box("Mat", (240, 200, 90), (0, 0.013, -0.22), (0.24, 0.002, 0.1), 0.0)
        # the placard leaning on the wall above the skirting (the wall is 0.24 behind)
        Rl = rot_x(12)
        c = np.array([0.0, 0.855, 0.19])
        n = Rl @ np.array([0, 0, -1.0])
        up = Rl @ np.array([0, 1.0, 0])
        s.box("Placard", (246, 240, 226), tuple(c), (0.36, 0.14, 0.012), 0.0, R=Rl)
        s.box("PlacardBack", (120, 80, 50), tuple(c - n * 0.018), (0.39, 0.17, 0.008), 0.0, R=Rl)
        s.anchor("Sign", tuple(c + n * 0.014), look=tuple(n), up=tuple(up), size=(0.66, 0.24))
        if peek:
            _mouse_head(s, (0.1, 0.17, -0.06), -15.0)
        return s

    return build


def wall_sconce() -> Sculpt:
    """A brass wall lamp (its origin on the wall, facing -Z): an oval back plate, a curled arm,
    a glowing bulb (part Bulb) under a pleated cream shade (anchor Bulb at the bulb)."""
    s = Sculpt()
    s.lathe("Brass", BRASS, [(0, 0), (0.3, 0), (0.3, 0.04), (0.22, 0.08), (0.08, 0.1), (0, 0.1)], R=FRONT, segments=16, reflectance=0.2)
    s.rope("Brass", BRASS, [(0, 0.0, -0.08), (0, -0.05, -0.35), (0, 0.05, -0.62), (0, 0.22, -0.82), (0, 0.3, -0.9)], 0.035, sides=6, samples=4)
    s.lathe("Brass", BRASS, [(0, 0), (0.08, 0), (0.08, 0.14), (0.06, 0.18), (0, 0.18)], at=(0, 0.28, -0.9), segments=10)
    s.lathe("Bulb", (255, 226, 170), [(0, 0), (0.1, 0.04), (0.16, 0.16), (0.14, 0.3), (0.07, 0.38), (0, 0.4)], at=(0, 0.42, -0.9), segments=10)
    s.style("Bulb", material="Neon")
    shade = [(0.38, 0.3), (0.4, 0.3), (0.22, 0.9), (0.2, 0.9)]
    s.lathe("Shade", (246, 236, 214), shade, at=(0, 0.26, -0.9), segments=12, crease=10.0)
    s.style("Shade", transparency=0.15)
    s.anchor("Bulb", (0, 0.6, -0.9))
    return s


MODELS = {
    "ShopAwning12": shop_awning(12.0),
    "ShopAwning14": shop_awning(14.0),
    "WindowShop10": window_frame(10.0, 6.5, "shop"),
    "WindowShop12": window_frame(12.0, 4.6, "shop"),
    "WindowSash": window_frame(3.0, 3.6, "sash"),
    "ShopDoor": shop_door,
    "ShopSign18": shop_sign(18.0),
    "ShopSign20": shop_sign(20.0),
    "ShopSign22": shop_sign(22.0),
    "ShopSign24": shop_sign(24.0),
    "ShopCornice22": shop_cornice(22.0),
    "ShopCornice24": shop_cornice(24.0),
    "ShopCornice26": shop_cornice(26.0),
    "ShopCornice28": shop_cornice(28.0),
    "GlassDoorLeaf": glass_door_leaf(1),
    "GlassDoorLeafMirror": glass_door_leaf(-1),
    "GiftShopSign": gift_shop_sign,
    "BalustradeBay": balustrade_bay,
    "BalustradePier": balustrade_pier,
    "RoofUrn": roof_urn,
    "ShutterHousing": shutter_housing,
    "ShutterGuideL": shutter_guide(-1),
    "ShutterGuideR": shutter_guide(1),
    "MouseHole": mouse_hole(False),
    "MouseHolePeek": mouse_hole(True),
    "WallSconce": wall_sconce,
}
