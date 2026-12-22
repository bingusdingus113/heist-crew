"""The two roof openings the heist goes through: the Stinky Room's skylight (a curb, the safety
grating you step onto after climbing out, and the glass lid propped open on its hinges and
stays) and the Vault's (a curb with three glazed bays, the middle pane lifted out and laid on
the roof with a glazier's suction lifter on it, and a climbing rope tied round the frame)."""

from __future__ import annotations

import math

import numpy as np

from csg import extrude_mesh
from mesher import box_mesh, merge
from model import Sculpt
from palette import BLACK, CHARCOAL, STEEL, STRIPE
from props_staff import _rod
from sdf import rot_x, rot_y, rot_z

MEMBRANE = (78, 82, 90)
CAPPING = (176, 180, 188)
ALU = (232, 234, 238)
GLASS = (170, 210, 235)
ROPE = (196, 170, 120)
RUBBER = (200, 40, 40)


def _curb(s: Sculpt, w: float, d: float, h: float, sides: str):
    """The upstand round a roof opening w by d (centred on the origin, the roof's surface at
    y = 0): walls 1 thick on the given sides (n, s, e, w), dressed in roofing membrane, with a
    folded metal capping and a fillet where they meet the roof."""
    walls = []
    caps = []
    fillets = []
    tri = [(0.0, 0.0), (0.3, 0.0), (0.0, 0.3)]  # (out, y) fillet section
    for side in sides:
        if side in "ns":
            sz = -1 if side == "n" else 1
            zc = sz * (d / 2 + 0.45)
            walls.append(box_mesh((0.0, (h - 0.75) / 2, zc), (w / 2 + 0.95, (h + 0.75) / 2, 0.5), 0.0))
            caps.append(box_mesh((0.0, h + 0.04, zc), (w / 2 + 1.0, 0.04, 0.56), 0.0))
            caps.append(box_mesh((0.0, h - 0.06, sz * (d / 2 + 1.0)), (w / 2 + 1.0, 0.1, 0.025), 0.0))
            m = extrude_mesh(tri, -(w / 2 + 0.95), w / 2 + 0.95, R=rot_y(90 if sz < 0 else -90))
            v = m.verts.copy()
            v[:, 2] += sz * (d / 2 + 0.95)
            fillets.append(type(m)(v, m.faces, m.normals))
        else:
            sx = -1 if side == "w" else 1
            z0 = -d / 2 - (0.95 if "n" in sides else 0.5)
            z1 = d / 2 + (0.95 if "s" in sides else 0.5)
            xc = sx * (w / 2 + 0.45)
            walls.append(box_mesh((xc, (h - 0.75) / 2, (z0 + z1) / 2), (0.5, (h + 0.75) / 2, (z1 - z0) / 2), 0.0))
            caps.append(box_mesh((xc, h + 0.04, (z0 + z1) / 2), (0.56, 0.04, (z1 - z0) / 2 + 0.05), 0.0))
            caps.append(box_mesh((sx * (w / 2 + 1.0), h - 0.06, (z0 + z1) / 2), (0.025, 0.1, (z1 - z0) / 2 + 0.05), 0.0))
            m = extrude_mesh(tri, z0, z1)
            v = m.verts.copy()
            n = m.normals.copy()
            if sx > 0:
                v[:, 0] = w / 2 + 0.95 + v[:, 0]
                fillets.append(type(m)(v, m.faces, n))
            else:
                v[:, 0] = -(w / 2 + 0.95) - v[:, 0]
                n[:, 0] = -n[:, 0]
                fillets.append(type(m)(v, m.faces[:, ::-1].copy(), n))
    s.mesh("Curb", MEMBRANE, merge(walls + fillets))
    s.mesh("Capping", CAPPING, merge(caps))


def stinky_skylight(w: float = 12.0, d: float = 6.5, h: float = 0.9, grate_from: float = -0.35) -> Sculpt:
    """The Stinky Room's skylight (the origin on the roof's surface in the middle of the opening,
    north toward -Z): a curb on three sides (the north edge, where the climber comes up, is
    open), a bar grating over the south part of the opening with a striped edge, and the glass
    lid hinged along the south curb, propped open past upright on two stays."""
    s = Sculpt()
    _curb(s, w, d, h, "swe")
    # the grating: bearing bars along z, cross rods, a frame, and a striped nosing on its edge
    z0, z1 = grate_from, d / 2
    bars = []
    x = -w / 2 + 0.2
    while x < w / 2 - 0.1:
        bars.append(box_mesh((x, -0.15, (z0 + z1) / 2), (0.03, 0.15, (z1 - z0) / 2), 0.0))
        x += 0.3
    for z in np.arange(z0 + 0.5, z1 - 0.2, 1.0):
        bars.append(box_mesh((0.0, -0.05, z), (w / 2, 0.035, 0.035), 0.0))
    for sx in (-1, 1):
        bars.append(box_mesh((sx * (w / 2 - 0.04), -0.15, (z0 + z1) / 2), (0.04, 0.15, (z1 - z0) / 2), 0.0))
    bars.append(box_mesh((0.0, -0.15, z1 - 0.04), (w / 2, 0.15, 0.04), 0.0))
    s.mesh("Grating", CHARCOAL, merge(bars), material="Metal")
    s.box("Nosing", STRIPE, (0.0, -0.17, z0 + 0.12), (w / 2, 0.17, 0.12), 0.0)
    stripes = []
    k = -w / 2
    while k < w / 2 - 0.3:
        stripes.append(box_mesh((k + 0.3, -0.17, z0 + 0.12), (0.15, 0.175, 0.125), 0.0, R=None))
        k += 0.9
    s.mesh("NosingStripes", BLACK, merge(stripes))
    # the lid: built closed (lying from the hinge toward -Z), then swung open 104 degrees
    hinge = np.array([0.0, h, d / 2 + 0.15])
    R = rot_x(104)

    def lid(p):
        return tuple(hinge + R @ np.asarray(p, dtype=float))

    frame = []
    for zc in (-0.15, -d / 2, -d + 0.15):
        frame.append(box_mesh(lid((0.0, 0.12, zc)), (w / 2, 0.14, 0.15), 0.0, R=R))
    for xc in (-w / 2 + 0.15, 0.0, w / 2 - 0.15):
        frame.append(box_mesh(lid((xc, 0.12, -d / 2)), (0.15, 0.14, d / 2), 0.0, R=R))
    s.mesh("LidFrame", ALU, merge(frame))
    panes = []
    for xc in (-w / 4, w / 4):
        for zc in (-d / 4, -3 * d / 4):
            panes.append(box_mesh(lid((xc, 0.14, zc)), (w / 4 - 0.22, 0.04, d / 4 - 0.22), 0.0, R=R))
    s.mesh("LidGlass", GLASS, merge(panes))
    s.style("LidGlass", transparency=0.55, material="Glass")
    gaskets = []
    for xc in (-w / 4, w / 4):
        for zc in (-d / 4, -3 * d / 4):
            for dz in (-1, 1):
                gaskets.append(box_mesh(lid((xc, 0.2, zc + dz * (d / 4 - 0.2))), (w / 4 - 0.2, 0.02, 0.03), 0.0, R=R))
            for dx in (-1, 1):
                gaskets.append(box_mesh(lid((xc + dx * (w / 4 - 0.2), 0.2, zc)), (0.03, 0.02, d / 4 - 0.2), 0.0, R=R))
    s.mesh("Gaskets", BLACK, merge(gaskets))
    # barrel hinges and the stays that hold the lid open
    for xh in (-w / 2 + 1.0, w / 2 - 1.0):
        s.mesh("Hinges", STEEL, _rod(tuple(hinge + np.array([xh - 0.35, 0, 0])), tuple(hinge + np.array([xh + 0.35, 0, 0])), 0.11, 10))
        s.box("Hinges", STEEL, tuple(hinge + np.array([xh, -0.12, 0.12])), (0.3, 0.12, 0.02), 0.0)
        foot = np.array([xh, h, d / 2 + 0.6])
        top = np.array(lid((xh, 0.0, -d / 4)))
        mid = foot + (top - foot) * 0.55
        s.mesh("Stays", STEEL, _rod(tuple(foot), tuple(mid), 0.08, 8))
        s.mesh("Stays", STEEL, _rod(tuple(mid - (top - foot) * 0.05), tuple(top), 0.055, 8))
        s.box("Stays", STEEL, tuple(foot + np.array([0, 0.03, 0])), (0.14, 0.03, 0.14), 0.0)
    return s


def vault_skylight(w: float = 12.0, d: float = 8.0, h: float = 1.0) -> Sculpt:
    """The Vault's skylight (the origin on the roof's surface in the middle of the opening): a curb
    all round, aluminium glazing bars making three bays across x, glass in the outer two (the
    middle pane has been taken out), and a climbing rope wrapped round the north bar and hanging
    down into the vault."""
    s = Sculpt()
    _curb(s, w, d, h, "nswe")
    bars = []
    caps = []
    for i in range(4):
        x = -w / 2 + i * w / 3
        bars.append(box_mesh((x, h + 0.12, 0.0), (0.09, 0.12, d / 2 + 0.1), 0.0))
        caps.append(box_mesh((x, h + 0.27, 0.0), (0.16, 0.03, d / 2 + 0.1), 0.01))
    for sz in (-1, 1):
        bars.append(box_mesh((0.0, h + 0.12, sz * (d / 2)), (w / 2 + 0.09, 0.12, 0.09), 0.0))
        caps.append(box_mesh((0.0, h + 0.27, sz * (d / 2)), (w / 2 + 0.16, 0.03, 0.16), 0.01))
    s.mesh("Glazing", ALU, merge(bars + caps))
    panes = []
    gaskets = []
    for xc in (-w / 3, w / 3):
        panes.append(box_mesh((xc, h + 0.2, 0.0), (w / 6 - 0.12, 0.035, d / 2 - 0.12), 0.0))
        for sx in (-1, 1):
            gaskets.append(box_mesh((xc + sx * (w / 6 - 0.12), h + 0.25, 0.0), (0.035, 0.02, d / 2 - 0.1), 0.0))
        for sz in (-1, 1):
            gaskets.append(box_mesh((xc, h + 0.25, sz * (d / 2 - 0.12)), (w / 6 - 0.1, 0.02, 0.035), 0.0))
    s.mesh("Glass", GLASS, merge(panes))
    s.style("Glass", transparency=0.55, material="Glass")
    # the empty middle bay still shows its rubber seals
    for sx in (-1, 1):
        gaskets.append(box_mesh((sx * (w / 6 - 0.1), h + 0.2, 0.0), (0.035, 0.03, d / 2 - 0.1), 0.0))
    s.mesh("Gaskets", BLACK, merge(gaskets))
    # the rope: three turns round the north bar, a knot, then down through the open bay
    bx, by, bz = -1.6, h + 0.12, -d / 2
    pts = []
    for t in np.linspace(0, 3 * 2 * math.pi, 37):
        pts.append((bx + 0.07 * t / (2 * math.pi), by + 0.2 * math.cos(t), bz + 0.2 * math.sin(t)))
    end = pts[-1]
    pts += [(end[0] + 0.1, end[1] - 0.25, bz + 0.3), (bx + 0.35, by - 0.6, bz + 0.42)]
    drop = 12.5
    for k in range(1, 9):
        f = k / 8
        sway = 0.25 * math.sin(f * math.pi)
        pts.append((bx + 0.35 + sway, by - 0.6 - drop * f, bz + 0.42 + 0.15 * f))
    s.rope("Rope", ROPE, pts, 0.09, sides=6, samples=3)
    s.lathe("Rope", ROPE, [(0, 0), (0.17, 0.02), (0.2, 0.15), (0.14, 0.3), (0, 0.32)], at=(bx + 0.42, by - 0.36, bz + 0.38), segments=8)
    # a fat knot near the bottom to stand on
    s.lathe("Rope", ROPE, [(0, 0), (0.2, 0.03), (0.24, 0.18), (0.18, 0.34), (0, 0.38)], at=(bx + 0.35, by - 0.6 - drop + 0.6, bz + 0.55), segments=8)
    return s


def lifted_pane(w: float = 3.8, d: float = 8.0) -> Sculpt:
    """The Vault skylight's middle pane, lifted out and laid flat on the roof on two foam blocks
    (its middle at the origin on the roof), with a glazier's two-cup suction lifter still stuck
    to it."""
    s = Sculpt()
    for z in (-d / 2 + 1.2, d / 2 - 1.2):
        s.box("Blocks", (90, 120, 200), (0.0, 0.06, z), (w / 2 - 0.3, 0.06, 0.25), 0.02, tol=0.01)
    s.box("Glass", GLASS, (0.0, 0.16, 0.0), (w / 2, 0.035, d / 2), 0.0)
    s.style("Glass", transparency=0.5, material="Glass")
    edge = []
    for sx in (-1, 1):
        edge.append(box_mesh((sx * (w / 2 - 0.02), 0.16, 0.0), (0.04, 0.05, d / 2), 0.0))
    for sz in (-1, 1):
        edge.append(box_mesh((0.0, 0.16, sz * (d / 2 - 0.02)), (w / 2, 0.05, 0.04), 0.0))
    s.mesh("Gaskets", BLACK, merge(edge))
    # the suction lifter: two red rubber cups, levers and a grey handle bridging them
    for z in (-0.55, 0.55):
        s.lathe("Cups", RUBBER, [(0, 0), (0.42, 0), (0.4, 0.04), (0.25, 0.12), (0.12, 0.16), (0, 0.17)], at=(0.4, 0.195, z), segments=16)
        s.box("Lifter", CHARCOAL, (0.4, 0.4, z), (0.14, 0.06, 0.2), 0.02, tol=0.01)
        s.box("Levers", (240, 240, 240), (0.62, 0.44, z), (0.06, 0.03, 0.18), 0.01, tol=0.01, R=rot_z(-18))
    s.mesh("Lifter", CHARCOAL, _rod((0.4, 0.46, -0.6), (0.4, 0.62, -0.4), 0.06, 8))
    s.mesh("Lifter", CHARCOAL, _rod((0.4, 0.62, -0.4), (0.4, 0.62, 0.4), 0.06, 8))
    s.mesh("Lifter", CHARCOAL, _rod((0.4, 0.62, 0.4), (0.4, 0.46, 0.6), 0.06, 8))
    return s


MODELS = {
    "StinkySkylight": stinky_skylight,
    "VaultSkylight": vault_skylight,
    "LiftedPane": lifted_pane,
}
