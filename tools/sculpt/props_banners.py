"""Cloth banners hanging from gilt rods: in the Hall (from the roof beams) and on the museum's
facade (on wall brackets). The cloth hangs in soft folds, its bottom is cut into a swallow tail
with tassels, a gilt braid runs round it, and it is recoloured per banner (parts Cloth and
Pocket)."""

from __future__ import annotations

import math

import numpy as np

from mesher import Mesh
from model import Sculpt
from palette import NAVY
from props_staff import _rod

GILT = (222, 178, 74)
GILT_DARK = (176, 132, 48)


def _fold(x: float, y: float, width: float, height: float) -> float:
    """How far the cloth at (x, y) sits in front of (-) or behind (+) its middle plane: folds
    that open out from the rod pocket and deepen toward the bottom."""
    n = max(2, round(width / 1.3))
    k = (0.35 + 0.65 * min(1.0, -y / (height + 1.2))) * min(0.09, 0.03 + 0.012 * width)
    return k * math.sin((x / width + 0.5) * n * 2 * math.pi)


def _sheet(width: float, height: float, thick: float) -> Mesh:
    """The cloth: a sheet `thick` thick from just under the rod (y = -0.25) down `height`, with a
    swallow-tail bottom (corners 1.2 lower than the notch), bent into folds."""
    nx = max(16, int(width / 0.12))
    ny = 10
    xs = np.linspace(-width / 2, width / 2, nx + 1)
    top = -0.25

    def bottom(x: float) -> float:
        return -0.25 - height - 1.1 * abs(x) / (width / 2) + 0.15

    verts, norms = [], []
    rows = []
    for side in (-1, 1):  # front (-z) then back (+z)
        grid = []
        for j in range(ny + 1):
            row = []
            for x in xs:
                y = top + (bottom(x) - top) * j / ny
                z = _fold(x, y, width, height) + side * thick / 2
                e = 1e-3
                dzdx = (_fold(x + e, y, width, height) - _fold(x - e, y, width, height)) / (2 * e)
                dzdy = (_fold(x, y + e, width, height) - _fold(x, y - e, width, height)) / (2 * e)
                nrm = np.array([-dzdx, -dzdy, 1.0]) * side
                nrm /= np.linalg.norm(nrm)
                row.append(len(verts))
                verts.append((x, y, z))
                norms.append(tuple(nrm))
            grid.append(row)
        rows.append(grid)
    faces = []
    front, back = rows
    for j in range(ny):
        for i in range(nx):
            a, b, c, d = front[j][i], front[j][i + 1], front[j + 1][i], front[j + 1][i + 1]
            faces += [(a, c, b), (b, c, d)]  # facing -z
            a, b, c, d = back[j][i], back[j][i + 1], back[j + 1][i], back[j + 1][i + 1]
            faces += [(a, b, c), (b, d, c)]
    # the edges: their own vertices so they shade flat
    def strip(pairs, outward):
        for (fa, ba), (fb, bb) in zip(pairs, pairs[1:]):
            base = len(verts)
            for idx in (fa, fb, bb, ba):
                verts.append(verts[idx])
            mid = (np.array(verts[fa]) + np.array(verts[fb])) / 2
            n = outward(mid)
            norms.extend([n] * 4)
            faces.extend([(base, base + 1, base + 2), (base, base + 2, base + 3)])

    top_pairs = [(front[0][i], back[0][i]) for i in range(nx + 1)]
    bot_pairs = [(front[ny][i], back[ny][i]) for i in range(nx + 1)]
    left = [(front[j][0], back[j][0]) for j in range(ny + 1)]
    right = [(front[j][nx], back[j][nx]) for j in range(ny + 1)]
    strip(top_pairs, lambda m: (0.0, 1.0, 0.0))
    strip(bot_pairs, lambda m: (0.0, -1.0, 0.0) if abs(m[0]) < 1e-9 else tuple(np.array([math.copysign(1.1, m[0]) / (width / 2), -1.0, 0.0]) / np.linalg.norm([1.1 / (width / 2), 1.0])))
    strip(left, lambda m: (-1.0, 0.0, 0.0))
    strip(right, lambda m: (1.0, 0.0, 0.0))
    V = np.asarray(verts, dtype=np.float64)
    N = np.asarray(norms, dtype=np.float64)
    F = np.asarray(faces, dtype=np.int64)
    # make every face wind with its normal
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    flip = np.einsum("ij,ij->i", fn, N[F].sum(axis=1)) < 0
    F[flip] = F[flip][:, ::-1]
    return Mesh(V.astype(np.float32), F, N.astype(np.float32))


def banner(width: float, height: float, mount: str):
    def build() -> Sculpt:
        """A banner `width` wide whose cloth hangs `height` (plus its tails) under a gilt rod
        (the rod's middle at the origin, its faces toward -Z and +Z). `mount` is "beam" (two
        hangers up to a beam just above) or "wall" (brackets back to a wall 0.9 behind, at -Z).
        Anchors Front and Back carry the lettering on both faces."""
        s = Sculpt()
        thick = 0.05
        s.mesh("Cloth", NAVY, _sheet(width, height, thick))
        # the rod pocket: a sleeve of cloth round the rod
        s.mesh("Pocket", NAVY, _rod((-width / 2, -0.02, 0), (width / 2, -0.02, 0), 0.24, 14))
        # the rod and its finials
        half = width / 2 + 0.55
        s.mesh("Rod", GILT, _rod((-half, 0, 0), (half, 0, 0), 0.13, 12))
        for sx in (-1, 1):
            prof = [(0, 0), (0.2, 0.0), (0.2, 0.08), (0.12, 0.14), (0.12, 0.2), (0.22, 0.34), (0.24, 0.46), (0.16, 0.6), (0.06, 0.74), (0, 0.8)]
            R = np.array([[0, sx, 0], [-sx, 0, 0], [0, 0, 1.0]])  # the lathe's +Y along +-X
            s.lathe("Finials", GILT, prof, at=(sx * half, 0, 0), R=R, segments=14)
        # braid round the cloth's edges, on both faces, following the folds
        braid_r = 0.035
        for side in (-1, 1):
            z_off = side * (thick / 2 + braid_r * 0.6)
            # along the bottom (the swallow tail), the sides and under the pocket
            def y_bot(x):
                return -0.25 - height - 1.1 * abs(x) / (width / 2) + 0.15 + 0.22

            path = []
            xl, xr = -width / 2 + 0.2, width / 2 - 0.2
            for y in np.linspace(-0.55, y_bot(xl), 10):
                path.append((xl, y))
            for x in np.linspace(xl, 0.0, 12)[1:]:
                path.append((x, y_bot(x)))
            for x in np.linspace(0.0, xr, 12)[1:]:
                path.append((x, y_bot(x)))
            for y in np.linspace(y_bot(xr), -0.55, 10)[1:]:
                path.append((xr, y))
            for x in np.linspace(xr, xl, 24)[1:]:
                path.append((x, -0.55))
            pts3 = [(x, y, _fold(x, y, width, height) + z_off) for x, y in path]
            s.rope("Braid", GILT, pts3, braid_r, sides=5, samples=2)
        # tassels at the two tail tips and the notch
        for x in (-width / 2 + 0.12, 0.0, width / 2 - 0.12):
            yb = -0.25 - height - 1.1 * abs(x) / (width / 2) + 0.15
            z = _fold(x, yb, width, height)
            prof = [(0, 0), (0.17, 0.02), (0.2, 0.2), (0.12, 0.42), (0.09, 0.5), (0.13, 0.6), (0.1, 0.7), (0, 0.72)]
            s.lathe("Tassels", GILT_DARK, prof, at=(x, yb - 0.72, z), segments=10)
            s.mesh("Tassels", GILT_DARK, _rod((x, yb + 0.05, z), (x, yb - 0.04, z), 0.02, 4))
        if mount == "beam":
            for sx in (-1, 1):
                x = sx * (width / 2 - 0.3)
                s.mesh("Hangers", GILT_DARK, _rod((x, 0.0, 0), (x, 0.32, 0), 0.03, 6))
                s.box("Hangers", GILT_DARK, (x, 0.31, 0), (0.12, 0.02, 0.12), 0.0)
        else:
            for sx in (-1, 1):
                x = sx * (width / 2 + 0.25)
                s.mesh("Hangers", GILT_DARK, _rod((x, 0.0, 0.0), (x, 0.0, -0.9), 0.06, 8))
                s.mesh("Hangers", GILT_DARK, _rod((x, 0.0, -0.45), (x, 0.55, -0.88), 0.04, 6))
                s.box("Hangers", GILT_DARK, (x, 0.2, -0.88), (0.16, 0.4, 0.03), 0.01, tol=0.01)
        cy = -0.25 - (height - 0.35) / 2 - 0.3
        depth = min(0.09, 0.03 + 0.012 * width) + thick / 2 + 0.04
        size = (width - 0.7, height - 0.9)
        s.anchor("Front", (0, cy, -depth), size=size)
        s.anchor("Back", (0, cy, depth), look=(0, 0, 1), size=size)
        return s

    return build


MODELS = {
    "BannerHall": banner(12, 4.5, "beam"),
    "BannerWelcome": banner(14, 4, "beam"),
    "BannerGouda": banner(3.4, 8, "beam"),
    "BannerFacade": banner(4, 12, "wall"),
}
