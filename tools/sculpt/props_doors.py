"""Doors: the heavy riveted steel portal round the vault's doorway, the Hall's grand panelled
main doors (chained and padlocked for the night, with brass pulls and a taped-on notice), and
the red steel fire-exit leaves with their panic bars."""

from __future__ import annotations

import math

import numpy as np

from csg import extrude_mesh, frame_mesh
from mesher import Mesh, lathe_mesh, merge, sweep_mesh
from model import Sculpt
from palette import BLACK, BRASS, CHROME, STEEL, STRIPE, WOOD, WOOD_DARK
from props_staff import _rod
from sdf import rot_x, rot_z

STEEL_DARK = (74, 78, 88)
FIRE_RED = (176, 52, 46)
FRONT = rot_x(-90)  # turns a lathe's +Y toward -Z
SIDEWAYS = rot_z(-90)  # turns a lathe's +Y toward +X
FLAT = rot_x(90)  # lays an outline flat: its y runs along +Z, its -z (extrusion) points up


def _moved(mesh: Mesh, t) -> Mesh:
    return Mesh(mesh.verts + np.asarray(t, dtype=mesh.verts.dtype), mesh.faces, mesh.normals)


def _mirror_z(mesh: Mesh) -> Mesh:
    v = mesh.verts.copy()
    v[:, 2] = -v[:, 2]
    n = mesh.normals.copy()
    n[:, 2] = -n[:, 2]
    return Mesh(v, mesh.faces[:, ::-1].copy(), n)


def _dome(c, r: float, R) -> Mesh:
    """A low round rivet head, its base at c, bulging along the axis R turns +Y to."""
    prof = [(0.0, -0.02), (r, -0.02), (r * 0.72, r * 0.42), (0.0, r * 0.6)]
    return lathe_mesh(prof, 7, R, np.asarray(c, dtype=float), 70.0)


# ---------------------------------------------------------------------------------------------
# The vault's doorway
# ---------------------------------------------------------------------------------------------


def vault_frame(w: float = 10.0, h: float = 11.6, jamb: float = 1.4, depth: float = 0.8, thick: float = 4.0) -> Sculpt:
    """The steel portal round the vault's doorway (the origin on the floor in the middle of the
    doorway, on the wall's vault-side face; the vault toward -Z): jambs and a head with a raised
    bead round the opening, a chamfered outer edge and two rows of rivets; steel lining plates
    through the wall's thickness (toward +Z) with the sockets the door's bolts shoot into; and a
    diamond-plate sill with yellow-and-black hazard bands."""
    s = Sculpt()
    hx = w / 2
    outer = [(-hx - jamb, 0.0), (-hx, 0.0), (-hx, h), (hx, h), (hx, 0.0), (hx + jamb, 0.0), (hx + jamb, h + jamb), (-hx - jamb, h + jamb)]
    s.mesh("Frame", STEEL_DARK, extrude_mesh(outer, -depth, 0.0))
    # the bead round the opening and the chamfered edge round the outside, both mitred round
    # four sides (their bottom runs are below the floor, out of sight)
    cy, hy = (h - 2.0) / 2, (h + 2.0) / 2
    bead = [(0.0, -depth + 0.01), (0.0, -depth - 0.12), (0.08, -depth - 0.2), (0.22, -depth - 0.2), (0.3, -depth - 0.12), (0.3, -depth + 0.01)]
    edge = [(jamb - 0.3, -depth + 0.01), (jamb - 0.2, -depth - 0.08), (jamb - 0.02, -depth - 0.08), (jamb + 0.03, -depth + 0.02), (jamb + 0.03, 0.0)]
    s.mesh("Bead", STEEL, _moved(merge([frame_mesh(hx, hy, bead), frame_mesh(hx, hy, edge)]), (0.0, cy, 0.0)), material="Metal")
    # rivets: two rows up each jamb and along the head
    heads = []
    z = -depth
    for sx in (-1, 1):
        for xr in (hx + 0.52, hx + 0.94):
            y = 0.5
            while y < h + 0.8:
                heads.append(_dome((sx * xr, y, z), 0.13, FRONT))
                y += 0.7
    for yr in (h + 0.52, h + 0.94):
        x = -hx + 0.35
        while x < hx - 0.2:
            heads.append(_dome((x, yr, z), 0.13, FRONT))
            x += 0.7
    s.mesh("Rivets", (160, 166, 176), merge(heads), material="Metal")
    # the lining through the wall, the sockets on the latch side and strap-hinge plates on the
    # hinge side (+X)
    lt = 0.06
    s.box("Lining", STEEL, (-hx + lt / 2, h / 2, thick / 2), (lt / 2, h / 2, thick / 2), 0.0, material="Metal")
    s.box("Lining", STEEL, (hx - lt / 2, h / 2, thick / 2), (lt / 2, h / 2, thick / 2), 0.0, material="Metal")
    s.box("Lining", STEEL, (0.0, h - lt / 2, thick / 2), (hx, lt / 2, thick / 2), 0.0, material="Metal")
    ring = [(0.0, 0.0), (0.34, 0.0), (0.34, 0.05), (0.27, 0.07), (0.25, 0.03), (0.0, 0.03)]
    holes = []
    rings = []
    for y in (2.2, 4.4, 6.6, 8.8):
        rings.append(lathe_mesh(ring, 14, SIDEWAYS, np.array([-hx + lt - 0.01, y, thick / 2]), 50.0))
        holes.append(lathe_mesh([(0.0, 0.0), (0.25, 0.0), (0.25, 0.035), (0.0, 0.035)], 14, SIDEWAYS, np.array([-hx + lt - 0.01, y, thick / 2]), 50.0))
    s.mesh("Sockets", CHROME, merge(rings), material="Metal")
    s.mesh("SocketHoles", BLACK, merge(holes))
    for y in (2.4, h - 2.4):
        s.box("Straps", STEEL_DARK, (hx - lt - 0.04, y, thick / 2), (0.04, 0.45, thick / 2 - 0.3), 0.02, tol=0.006)
        for zz in (0.7, thick / 2, thick - 0.7):
            heads.append(_dome((hx - lt - 0.08, y, zz), 0.1, rot_z(90)))
    s.mesh("Rivets", (160, 166, 176), merge(heads[-6:]), material="Metal")
    # the sill: diamond plate, hazard bands at both ends
    s.box("Sill", STEEL, (0.0, 0.04, thick / 2), (hx, 0.04, thick / 2), 0.0, material="Metal")
    lozenge = [(-0.17, 0.0), (0.0, -0.045), (0.17, 0.0), (0.0, 0.045)]
    treads = []
    row = 0
    zz = 0.95
    while zz < thick - 0.9:
        x = -hx + 0.3 + (0.25 if row % 2 else 0.0)
        k = 0
        while x < hx - 0.25:
            ang = math.radians(45 if (k + row) % 2 else -45)
            pts = [(x + px * math.cos(ang) - pz * math.sin(ang), zz + px * math.sin(ang) + pz * math.cos(ang)) for px, pz in lozenge]
            treads.append(extrude_mesh(pts, -0.025, 0.0, R=FLAT, t=(0.0, 0.08, 0.0)))
            x += 0.5
            k += 1
        zz += 0.42
        row += 1
    s.mesh("Treads", STEEL, merge(treads), material="Metal")
    bands, stripes = [], []
    for zc in (0.45, thick - 0.45):
        bands.append(extrude_mesh([(-hx, zc - 0.3), (hx, zc - 0.3), (hx, zc + 0.3), (-hx, zc + 0.3)], -0.008, 0.0, R=FLAT, t=(0.0, 0.08, 0.0)))
        x = -hx - 0.3
        while x < hx:
            para = [(max(-hx, x), zc - 0.3), (min(hx, x + 0.4), zc - 0.3), (min(hx, x + 0.95), zc + 0.3), (max(-hx, x + 0.55), zc + 0.3)]
            if para[1][0] > para[0][0] + 0.02 and para[2][0] > para[3][0] + 0.02:
                stripes.append(extrude_mesh(para, -0.012, 0.0, R=FLAT, t=(0.0, 0.08, 0.0)))
            x += 0.9
    s.mesh("SillBands", BLACK, merge(bands))
    s.mesh("SillStripes", STRIPE, merge(stripes))
    return s


# ---------------------------------------------------------------------------------------------
# The Hall's main doors
# ---------------------------------------------------------------------------------------------


def _raised_panel(s: Sculpt, cy: float, hx: float, hy: float, z: float):
    """A raised-and-fielded panel (half size hx, hy, centred on x = 0, y = cy) in a door whose
    face is at z (toward -Z): a bolection moulding round it, a bevelled raise and a flat field."""
    mould = [(-0.05, z + 0.01), (-0.05, z - 0.06), (0.02, z - 0.14), (0.13, z - 0.15), (0.21, z - 0.08), (0.24, z + 0.01)]
    s.mesh("Mouldings", WOOD_DARK, _moved(frame_mesh(hx, hy, mould), (0.0, cy, 0.0)))
    i = min(0.5, 0.45 * min(hx, hy))
    raise_ = [(0.0, z - 0.1), (i, z - 0.01)]
    s.mesh("Panels", WOOD, _moved(frame_mesh(hx - i, hy - i, raise_), (0.0, cy, 0.0)))
    s.box("Panels", WOOD, (0.0, cy, z - 0.055), (hx - i, hy - i, 0.045), 0.0)


def grand_door_leaf(w: float = 7.9, h: float = 15.0, t: float = 0.6) -> Sculpt:
    """One leaf of the Hall's main doors (the origin at its middle, its face toward -Z): stiles
    and rails framing three raised-and-fielded panels, a moulded cap along the top and a brass
    kick plate."""
    s = Sculpt()
    s.box("Leaf", WOOD_DARK, (0.0, 0.0, 0.0), (w / 2, h / 2, t / 2), 0.03, tol=0.01)
    z = -t / 2
    y0 = -h / 2
    hx = w / 2 - 1.0
    for a, b in ((1.5, 5.0), (6.2, 11.9), (12.7, 14.0)):
        _raised_panel(s, y0 + (a + b) / 2, hx, (b - a) / 2, z)
    s.box("Kick", BRASS, (0.0, y0 + 0.62, z - 0.015), (w / 2 - 0.12, 0.5, 0.015), 0.0, material="Metal")
    cap = [(-0.3, z + 0.01), (-0.3, z - 0.05), (-0.22, z - 0.12), (-0.06, z - 0.16), (0.0, z - 0.2), (0.12, z - 0.2), (0.12, z + 0.01)]
    s.mesh("Leaf", WOOD_DARK, extrude_mesh(cap, -w / 2, w / 2, R=_ALONG_X, t=(0.0, h / 2 - 0.12, 0.0)))
    return s


_ALONG_X = np.array([[0.0, 0.0, 1.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])  # extrude along x: (a, b, c) -> (c, a, b)


def door_pull() -> Sculpt:
    """A long brass pull handle (its middle at the origin, on a door face at z = 0, standing off
    toward -Z): a bar on two standoffs with round roses."""
    s = Sculpt()
    s.mesh("Brass", BRASS, _rod((0, -1.1, -0.4), (0, 1.1, -0.4), 0.07, 10), material="Metal", reflectance=0.1)
    for y in (-0.85, 0.85):
        s.mesh("Brass", BRASS, _rod((0, y, 0.0), (0, y, -0.4), 0.05, 8))
        s.lathe("Brass", BRASS, [(0, 0), (0.15, 0), (0.15, 0.03), (0.1, 0.07), (0, 0.07)], at=(0, y, 0.0), R=FRONT, segments=12)
    s.lathe("Brass", BRASS, [(0, 0), (0.09, 0.0), (0.07, 0.06), (0, 0.08)], at=(0, 1.1, -0.4), segments=10)
    s.lathe("Brass", BRASS, [(0, 0), (0.09, 0.0), (0.07, 0.06), (0, 0.08)], at=(0, -1.1, -0.4), R=rot_x(180), segments=10)
    return s


def _link(c, t, n, long_r: float, short_r: float, wire: float) -> Mesh:
    """One oval chain link centred at c, long along t, lying in the plane of t and n."""
    t = np.asarray(t, dtype=float)
    t /= np.linalg.norm(t)
    n = np.asarray(n, dtype=float)
    n = n - t * float(n @ t)
    n /= np.linalg.norm(n)
    c = np.asarray(c, dtype=float)
    pts = [tuple(c + t * long_r * math.cos(2 * math.pi * k / 12) + n * short_r * math.sin(2 * math.pi * k / 12)) for k in range(13)]
    return sweep_mesh(pts, wire, 4, 1, False)


def _chain_along(path, odd: bool, long_r: float = 0.15, short_r: float = 0.09, wire: float = 0.032) -> list[Mesh]:
    """Interlocking links along a polyline, alternately flat and upright (an odd count for an
    open chain whose two end links should lie the same way, an even one for a closed loop)."""
    P = np.asarray(path, dtype=float)
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s = np.concatenate([[0.0], np.cumsum(seg)])
    pitch = 2 * (long_r - wire)
    n = max(3, int(round(s[-1] / pitch)))
    if (n % 2 == 1) != odd:
        n += 1

    def at(u):
        i = min(int(np.searchsorted(s, u, side="right")) - 1, len(seg) - 1)
        f = (u - s[i]) / max(seg[i], 1e-9)
        return P[i] + (P[i + 1] - P[i]) * f

    out = []
    for i in range(n):
        p0, p1 = at(s[-1] * i / n), at(s[-1] * (i + 1) / n)
        t = p1 - p0
        across = np.cross(t, [0.0, 1.0, 0.0])
        if np.linalg.norm(across) < 1e-6:
            across = np.array([1.0, 0.0, 0.0])
        nrm = across if i % 2 == 0 else np.cross(t, across)
        out.append(_link((p0 + p1) / 2, t, nrm, long_r, short_r, wire))
    return out


def door_chain(a: float = 0.8) -> Sculpt:
    """A chain wrapped round the pull handles of a pair of doors (the origin between the two bars,
    which stand at x = +-a, on their axes' plane; the doors' faces at z = +0.4), and a padlock
    hanging off the front, joining the chain's two ends."""
    s = Sculpt()
    r = 0.2
    links = []
    # an upper turn: a closed loop round both bars
    loop = []
    for k in range(17):
        x = -a + 2 * a * k / 16
        loop.append((x, 0.4 - 0.12 * (1 - (x / a) ** 2), -r))
    for k in range(1, 8):
        g = math.pi * k / 8
        loop.append((a + r * math.sin(g), 0.4, -r * math.cos(g)))
    for k in range(17):
        x = a - 2 * a * k / 16
        loop.append((x, 0.4 - 0.04 * (1 - (x / a) ** 2), r))
    for k in range(1, 9):
        g = math.pi * k / 8
        loop.append((-a - r * math.sin(g), 0.4, r * math.cos(g)))
    links += _chain_along(loop, False)
    # a lower turn whose two ends hang down to the padlock in front
    top = (0.0, -0.48, -0.27)
    low = [top]
    for k in range(1, 7):
        f = k / 6
        low.append((-a * f, -0.48 + 0.44 * math.sin(f * math.pi / 2), -0.27 + (0.27 - r) * f))
    for k in range(1, 8):
        g = math.pi * k / 8
        low.append((-a - r * math.sin(g), -0.04, -r * math.cos(g)))
    for k in range(17):
        x = -a + 2 * a * k / 16
        low.append((x, -0.04 - 0.05 * (1 - (x / a) ** 2), r))
    for k in range(1, 8):
        g = math.pi * k / 8
        low.append((a + r * math.sin(g), -0.04, r * math.cos(g)))
    for k in range(0, 7):
        f = 1 - k / 6
        low.append((a * f, -0.48 + 0.44 * math.sin(f * math.pi / 2), -0.27 + (0.27 - r) * f))
    links += _chain_along(low, True)
    s.mesh("Chain", (176, 182, 190), merge(links), material="Metal")
    # the padlock
    body_y = top[1] - 0.52
    s.box("Padlock", BRASS, (0.0, body_y, top[2]), (0.26, 0.22, 0.1), 0.06, tol=0.006, material="Metal", reflectance=0.1)
    s.rope("Shackle", CHROME, [(-0.12, body_y + 0.18, top[2]), (-0.12, top[1] - 0.06, top[2]), (-0.07, top[1] + 0.05, top[2]), (0.07, top[1] + 0.05, top[2]), (0.12, top[1] - 0.06, top[2]), (0.12, body_y + 0.18, top[2])], 0.04, sides=8, samples=3, caps=False)
    s.lathe("Keyhole", BLACK, [(0, 0), (0.05, 0), (0.05, 0.01), (0, 0.01)], at=(0.0, body_y - 0.02, top[2] - 0.1), R=FRONT, segments=8)
    s.box("Keyhole", BLACK, (0.0, body_y - 0.08, top[2] - 0.103), (0.02, 0.06, 0.004), 0.0)
    return s


def taped_notice() -> Sculpt:
    """A card notice 4 by 2 taped to a door (its middle at the origin, the door's face at z = 0),
    curling a little off the door at the bottom, with two strips of tape (anchor Text)."""
    s = Sculpt()
    nx, ny = 8, 6
    verts, norms = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -2.0 + 4.0 * i / nx
            y = -1.0 + 2.0 * j / ny
            lift = max(0.0, (-y - 0.55) / 0.45)
            verts.append((x, y, -0.02 - 0.16 * lift**2))
            norms.append((0.0, -0.3 * lift, -1.0))
    faces = []
    for j in range(ny):
        for i in range(nx):
            q = j * (nx + 1) + i
            faces += [(q, q + nx + 1, q + 1), (q + 1, q + nx + 1, q + nx + 2)]
    V = np.asarray(verts, dtype=np.float64)
    N = np.asarray(norms, dtype=np.float64)
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    F = np.asarray(faces, dtype=np.int64)
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    flip = np.einsum("ij,ij->i", fn, N[F].sum(axis=1)) < 0
    F[flip] = F[flip][:, ::-1]
    front = Mesh(V.astype(np.float32), F, N.astype(np.float32))
    back = Mesh((V + np.array([0.0, 0.0, 0.012])).astype(np.float32), F[:, ::-1].copy(), (-N).astype(np.float32))
    s.mesh("Card", (250, 250, 246), merge([front, back]))
    for sx in (-1, 1):
        g = math.radians(-sx * 35)
        Rz = np.array([[math.cos(g), -math.sin(g), 0.0], [math.sin(g), math.cos(g), 0.0], [0.0, 0.0, 1.0]])
        s.box("Tape", (236, 228, 196), (sx * 1.85, 0.92, -0.03), (0.42, 0.13, 0.006), 0.0, R=Rz)
    s.style("Tape", transparency=0.2)
    s.anchor("Text", (0.0, 0.12, -0.04), size=(3.6, 1.3))
    return s


# ---------------------------------------------------------------------------------------------
# The fire exit
# ---------------------------------------------------------------------------------------------


def fire_exit_leaf(hand: int):
    def build() -> Sculpt:
        """A red steel fire-exit leaf 4.8 wide and 10.8 tall (its middle at the origin, the
        panic-bar face toward -Z), pressed panels on both faces, a chrome panic bar between end
        housings, steel kick plates and three hinges on the +X edge (the -X edge if hand is -1)."""
        s = Sculpt()
        w, h, t = 4.8, 10.8, 0.3
        s.box("Leaf", FIRE_RED, (0, 0, 0), (w / 2, h / 2, t / 2), 0.03, tol=0.01)
        press = [(0.0, -t / 2 + 0.01), (0.07, -t / 2 - 0.045), (0.15, -t / 2 - 0.045), (0.22, -t / 2 + 0.01)]
        for cy, hy in ((-3.4, 0.95), (1.75, 2.9)):
            m = _moved(frame_mesh(w / 2 - 0.65, hy, press), (0, cy, 0))
            s.mesh("Leaf", FIRE_RED, merge([m, _mirror_z(m)]))
        s.box("PanicBar", CHROME, (0.0, -1.8, -t / 2 - 0.3), (w / 2 - 0.78, 0.12, 0.09), 0.05, tol=0.006, material="Metal")
        for sx in (-1, 1):
            s.box("Housings", (60, 62, 70), (sx * (w / 2 - 0.52), -1.8, -t / 2 - 0.2), (0.26, 0.22, 0.2), 0.06, tol=0.006)
        for zf in (-1, 1):
            s.box("Kick", STEEL, (0.0, -h / 2 + 0.42, zf * (t / 2 + 0.012)), (w / 2 - 0.1, 0.32, 0.012), 0.0, material="Metal")
        for y in (-h / 2 + 1.2, 0.0, h / 2 - 1.2):
            s.mesh("Hinges", STEEL, _rod((hand * (w / 2 + 0.07), y - 0.42, 0), (hand * (w / 2 + 0.07), y + 0.42, 0), 0.08, 8))
        # an overhead closer on the push face, its arm folded
        s.box("Closer", (60, 62, 70), (-hand * 0.9, h / 2 - 0.45, -t / 2 - 0.16), (0.8, 0.18, 0.16), 0.06, tol=0.006)
        s.mesh("Closer", (60, 62, 70), _rod((-hand * 0.35, h / 2 - 0.3, -t / 2 - 0.34), (hand * 0.9, h / 2 - 0.25, -t / 2 - 0.34), 0.05, 6))
        return s

    return build


MODELS = {
    "VaultFrame": vault_frame,
    "GrandDoorLeaf": grand_door_leaf,
    "DoorPull": door_pull,
    "DoorChain": door_chain,
    "TapedNotice": taped_notice,
    "FireExitLeafR": fire_exit_leaf(1),
    "FireExitLeafL": fire_exit_leaf(-1),
}
