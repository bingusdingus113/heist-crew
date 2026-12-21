"""A model being sculpted: its parts (one per colour and material) and its named anchors."""

from __future__ import annotations

import math

import numpy as np

from mesher import Mesh, Part, Piece, box_mesh, lathe_mesh, lathe_segments, loft_mesh, sweep_mesh
from sdf import Shape, fillet, normalize, vec


class Sculpt:
    """Collects pieces into parts, one part per colour and material.

    A piece is meshed either to a triangle budget (tris, or density per square stud) or, when
    tol is given, as coarsely as it can be while staying within tol studs of the true surface:
    flat faces then cost a handful of triangles and curves get what they need.
    """

    def __init__(self):
        self.parts: dict[str, Part] = {}
        self.anchors: dict[str, dict] = {}

    def add(
        self,
        part: str,
        color,
        shape: Shape,
        h=0.03,
        tris=None,
        density=220.0,
        material="SmoothPlastic",
        reflectance=0.0,
        frame=None,
        tol=None,
    ):
        p = self.parts.get(part)
        if p is None:
            p = Part(part, tuple(int(c) for c in color), material, [], reflectance)
            self.parts[part] = p
        p.pieces.append(Piece(shape, h, tris, density, frame, tol))

    def lathe(
        self,
        part: str,
        color,
        profile,
        at=(0, 0, 0),
        R=None,
        tol: float = 0.004,
        segments: int | None = None,
        crease: float = 35.0,
        arc=None,
        material="SmoothPlastic",
        reflectance=0.0,
    ):
        """A turned shape built exactly from its (radius, y) profile, which runs from the axis at
        the bottom, out and round, to the axis at the top. Sharp turns in the profile shade crisp."""
        n = segments or lathe_segments(profile, tol)
        mesh = lathe_mesh(profile, n, R, vec(at), crease, arc)
        p = self.parts.get(part)
        if p is None:
            p = Part(part, tuple(int(c) for c in color), material, [], reflectance)
            self.parts[part] = p
        p.pieces.append(Piece(None, mesh=mesh))

    def mesh(self, part: str, color, mesh: Mesh, material="SmoothPlastic", reflectance=0.0):
        """Adds a ready-made mesh to a part."""
        p = self.parts.get(part)
        if p is None:
            p = Part(part, tuple(int(c) for c in color), material, [], reflectance)
            self.parts[part] = p
        p.pieces.append(Piece(None, mesh=mesh))

    def box(self, part: str, color, c, half, r: float = 0.05, R=None, tol: float = 0.004, material="SmoothPlastic", reflectance=0.0):
        """A box with rounded edges, built exactly: crisp, light and evenly shaded."""
        self.mesh(part, color, box_mesh(vec(c), vec(half), r, R, tol), material, reflectance)

    def cyl(self, part: str, color, a, b, radius: float, r: float = 0.02, tol: float = 0.004, material="SmoothPlastic", reflectance=0.0, cap_a=True, cap_b=True):
        """A cylinder from a to b with rims rounded by r (an end without a cap is left open)."""
        a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
        L = float(np.linalg.norm(b - a))
        prof = [(0.0, 0.0), (radius, 0.0), (radius, L), (0.0, L)]
        radii = [0, r if cap_a else 0, r if cap_b else 0, 0]
        if not cap_a:
            prof, radii = prof[1:], radii[1:]
        if not cap_b:
            prof, radii = prof[:-1], radii[:-1]
        self._turned(part, color, fillet(prof, radii, 4), a, b, tol, material, reflectance)

    def tube(self, part: str, color, a, b, radius: float, tol: float = 0.004, material="SmoothPlastic", reflectance=0.0):
        """A capsule from a to b."""
        a, b = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
        L = float(np.linalg.norm(b - a))
        prof = []
        for k in range(9):
            t = -math.pi / 2 + math.pi / 2 * k / 8
            prof.append((radius * math.cos(t), radius * math.sin(t)))
        for k in range(9):
            t = math.pi / 2 * k / 8
            prof.append((radius * math.cos(t), L + radius * math.sin(t)))
        prof[0] = (0.0, -radius)
        prof[-1] = (0.0, L + radius)
        self._turned(part, color, prof, a, b, tol, material, reflectance)

    def ring(self, part: str, color, c, major: float, minor: float, R=None, tol: float = 0.004, material="SmoothPlastic", reflectance=0.0, arc=None):
        """A torus lying in its own XZ plane (turned by R), optionally only part of the way round."""
        prof = []
        n = max(10, int(math.ceil(2 * math.pi / max(2 * math.acos(max(-1.0, 1 - tol / max(minor, tol))), 1e-3))))
        for k in range(n + 1):
            t = 2 * math.pi * k / n
            prof.append((major + minor * math.cos(t), minor * math.sin(t)))
        segs = lathe_segments([(major + minor, 0)], tol)
        self.mesh(part, color, lathe_mesh(prof, segs, R, vec(c), 80.0, arc), material, reflectance)

    def loft(self, part: str, color, section, rows, at=(0, 0, 0), R=None, material="SmoothPlastic", reflectance=0.0, caps=(True, True)):
        """A closed (x, z) cross-section carried up through rows of (y, scale)."""
        self.mesh(part, color, loft_mesh(section, rows, R, vec(at), caps[0], caps[1]), material, reflectance)

    def rope(self, part: str, color, points, radius, sides: int = 12, samples: int = 6, material="SmoothPlastic", reflectance=0.0, caps: bool = True):
        """A round tube along a smooth curve through the points, with rounded ends (unless caps
        is False, for ends tucked out of sight)."""
        self.mesh(part, color, sweep_mesh(points, radius, sides, samples, caps), material, reflectance)

    def _turned(self, part, color, prof, a, b, tol, material, reflectance):
        d = b - a
        L = float(np.linalg.norm(d))
        y = d / L
        helper = np.array([1.0, 0, 0]) if abs(y[0]) < 0.9 else np.array([0, 0, 1.0])
        x = np.cross(y, helper)
        x /= np.linalg.norm(x)
        z = np.cross(x, y)
        R = np.stack([x, y, z], axis=1)
        self.mesh(part, color, lathe_mesh(prof, lathe_segments(prof, tol), R, a), material, reflectance)

    def style(self, part: str, transparency: float | None = None, material: str | None = None, reflectance: float | None = None):
        """Changes how an existing part looks: see-through (glass), its material or its shine."""
        p = self.parts[part]
        if transparency is not None:
            p.transparency = transparency
        if material is not None:
            p.material = material
        if reflectance is not None:
            p.reflectance = reflectance

    def anchor(self, name: str, pos, look=(0, 0, -1), up=(0, 1, 0), size=None):
        a = {
            "pos": [float(x) for x in pos],
            "look": [float(x) for x in normalize(look)],
            "up": [float(x) for x in normalize(up)],
        }
        if size is not None:
            a["size"] = [float(x) for x in size]
        self.anchors[name] = a
