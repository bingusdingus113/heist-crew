"""The vault's outside, where it stands out into the back alley (Exterior.luau): stepped concrete
piers against its walls, a moulded coping carried round its top, a burglar alarm bell, security
floodlights and striped steel guards on its corners.

Wall-hung things have their origin on the wall's face and face -Z."""

from __future__ import annotations

import numpy as np

from csg import Solid, extrude_mesh, frame_mesh, rounded_rect
from mesher import box_mesh
from model import Sculpt
from palette import CHROME
from props_staff import _pill, _rod
from props_townhall import _turned
from sdf import rot_x, rot_y

PIER = (172, 174, 180)
COPING = (184, 186, 192)
STEEL = (150, 156, 166)
DARK = (52, 54, 60)
CONDUIT = (126, 130, 138)
BELL_RED = (204, 34, 40)
PLATE = (214, 216, 220)
LENS = (255, 240, 212)
GUARD_YELLOW = (244, 192, 40)
GUARD_BLACK = (34, 34, 38)
FRONT = rot_x(-90)  # an outline in (x, out from the wall) stood up; or a lathe's axis pointing out (-Z)
EDGE_ON = rot_y(90)  # an outline drawn edge-on to the wall: (u, v) is (out from the wall, up)

# The vault's outside: x 92 to 144, z -110 to -66, walls 18 tall (Layout.Vault and its 4-stud walls).
VAULT_HX, VAULT_HZ = 26.0, 22.0


def vault_pier() -> Sculpt:
    """A buttress against the vault's wall (the middle of its foot on the wall's face at the
    origin): a plinth with a weathered top, a lower shaft, a sloping set-off, an upper shaft with
    a sunk panel and a weathered top that dies back into the wall under the coping. Every
    upright edge is chamfered."""

    def tier(a: float, d: float, c: float, v0: float, v1: float) -> Solid:
        plan = [(-a, -0.05), (a, -0.05), (a, d - c), (a - c, d), (-a + c, d), (-a, d - c)]
        return Solid.of(extrude_mesh(plan, v0, v1, R=FRONT))

    side = [(-0.05, 0.0), (1.9, 0.0), (1.9, 1.5), (1.6, 1.8), (1.6, 7.2), (1.1, 7.7), (1.1, 15.6), (-0.05, 17.25)]
    profile = Solid.of(extrude_mesh(side, -2.0, 2.0, R=EDGE_ON))
    body = (tier(1.75, 1.9, 0.12, 0.0, 1.9) + tier(1.5, 1.6, 0.18, 1.7, 7.8) + tier(1.3, 1.1, 0.18, 7.6, 17.4)) & profile
    panel = Solid.of(box_mesh(np.array([0.0, 11.8, -1.1]), np.array([0.78, 2.9, 0.07]), 0.0))
    s = Sculpt()
    s.mesh("Concrete", PIER, (body - panel).mesh())
    return s


def vault_coping() -> Sculpt:
    """The coping round the vault's top (the middle of the vault at ground level at the origin):
    a deep concrete band 1.4 proud of the walls with a rounded nose, a drip and a cove under it,
    falling a little toward the roof. It hides the plain cornice blocks inside it."""
    # (offset out from a ring 0.6 inside the walls' faces, height), traced with the solid on the
    # left so the faces point outward once the ring is laid flat: under the cove, up the front,
    # back over the top
    prof = [
        (0.56, 17.48),
        (0.62, 17.48),
        (0.76, 17.5),
        (0.9, 17.54),
        (1.04, 17.62),
        (1.1, 17.72),
        (1.1, 18.06),
        (1.14, 18.22),
        (1.2, 18.3),
        (1.2, 18.4),
        (1.32, 18.4),
        (1.4, 18.46),
        (1.4, 19.0),
        (1.34, 19.08),
        (1.22, 19.12),
        (0.0, 19.02),
    ]
    s = Sculpt()
    ring = frame_mesh(VAULT_HX - 0.6, VAULT_HZ - 0.6, prof)
    s.mesh("Concrete", COPING, _turned(ring, FRONT))
    return s


def alarm_bell(conduit: float = 5.1) -> Sculpt:
    """A burglar alarm bell (its gong's middle on the wall at the origin): a red underdome gong
    with a beaded rim and a chrome boss on an enamelled back plate with a label strip (anchor
    Label), a junction box above it and a conduit running up `conduit` to the coping."""
    s = Sculpt()
    plate = rounded_rect(1.3, 1.75, 0.28)
    s.mesh("Plate", PLATE, extrude_mesh(plate, -0.12, 0.02, t=(0.0, -0.4, 0.0)))
    for x, y in ((-1.06, 1.08), (1.06, 1.08), (-1.06, -2.0), (1.06, -2.0)):
        s.lathe("Steel", CHROME, [(0.0, 0.0), (0.07, 0.0), (0.06, 0.03), (0.0, 0.045)], at=(x, y, -0.12), R=FRONT, segments=8)
    gong = [(0.0, 0.0), (0.92, 0.0), (1.04, 0.05), (1.08, 0.14), (1.05, 0.26), (0.95, 0.4), (0.76, 0.53), (0.5, 0.62), (0.24, 0.67), (0.0, 0.68)]
    s.lathe("Gong", BELL_RED, gong, at=(0.0, 0.0, -0.12), R=FRONT, segments=40, reflectance=0.08)
    s.ring("Gong", BELL_RED, (0.0, 0.0, -0.25), 1.07, 0.045, R=rot_x(90), tol=0.006, reflectance=0.08)
    s.lathe("Steel", CHROME, [(0.0, 0.0), (0.17, 0.0), (0.17, 0.05), (0.11, 0.12), (0.0, 0.13)], at=(0.0, 0.0, -0.79), R=FRONT, segments=16, reflectance=0.2)
    s.anchor("Label", (0.0, -1.62, -0.125), size=(2.1, 0.5))
    # the junction box and its conduit, clipped to the wall
    s.box("Box", CONDUIT, (0.0, 1.72, -0.2), (0.34, 0.3, 0.2), 0.04)
    s.lathe("Box", CONDUIT, [(0.0, 0.0), (0.13, 0.0), (0.13, 0.08), (0.0, 0.08)], at=(0.0, 2.02, -0.2), segments=10)
    s.mesh("Box", CONDUIT, _rod((0.0, 2.08, -0.2), (0.0, conduit, -0.2), 0.08, 10))
    y = 2.8
    while y < conduit - 0.4:
        s.box("Box", CONDUIT, (0.0, y, -0.12), (0.12, 0.05, 0.12), 0.015)
        y += 1.1
    return s


def security_flood() -> Sculpt:
    """A security floodlight (its wall plate's middle on the wall at the origin): a die-cast
    head with a glowing lens (anchor Lens, looking where the light goes) and cooling fins,
    tipped down 38 degrees in a steel yoke on an arm."""
    s = Sculpt()
    s.mesh("Body", DARK, extrude_mesh(rounded_rect(0.28, 0.4, 0.06), -0.08, 0.02))
    s.mesh("Body", DARK, _pill((0.0, 0.0, -0.05), (0.0, 0.0, -0.62), 0.08, 10))
    s.mesh("Body", DARK, _rod((-0.76, 0.0, -0.66), (0.76, 0.0, -0.66), 0.06, 8))
    pivot = np.array([0.0, -0.24, -1.0])
    for x in (-0.76, 0.76):
        s.mesh("Body", DARK, _rod((x, 0.0, -0.66), (x, pivot[1], pivot[2]), 0.05, 8))
    R = rot_x(-38)
    head = [
        box_mesh(np.array([0.0, 0.0, 0.02]), np.array([0.64, 0.42, 0.2]), 0.08),
        _rod((-0.76, 0.0, 0.0), (0.76, 0.0, 0.0), 0.07, 10),
    ]
    head += [box_mesh(np.array([x, 0.0, 0.28]), np.array([0.02, 0.34, 0.08]), 0.0) for x in np.linspace(-0.5, 0.5, 6)]
    for m in head:
        s.mesh("Body", DARK, _turned(m, R, pivot))
    bezel = frame_mesh(0.54, 0.31, [(0.0, -0.205), (0.05, -0.205), (0.08, -0.19), (0.08, -0.17)])
    s.mesh("Body", STEEL, _turned(bezel, R, pivot))
    s.mesh("Lens", LENS, _turned(box_mesh(np.array([0.0, 0.0, -0.185]), np.array([0.54, 0.31, 0.01]), 0.0), R, pivot), material="Neon")
    look = R @ np.array([0.0, 0.0, -1.0])
    up = R @ np.array([0.0, 1.0, 0.0])
    s.anchor("Lens", R @ np.array([0.0, 0.0, -0.21]) + pivot, look=look, up=up)
    return s


def corner_guard() -> Sculpt:
    """A steel angle guarding an outside corner of a wall at the foot (the corner at the origin,
    the walls running off along +X and +Z): two legs standing clear of the plinth on bolted
    spacers, painted yellow with black chevron stripes that wrap round the corner."""
    s = Sculpt()
    t0, t1, L, H = -0.44, -0.34, 1.05, 4.0
    s.box("Yellow", GUARD_YELLOW, ((t0 + L) / 2, H / 2 + 0.02, (t0 + t1) / 2), ((L - t0) / 2, H / 2, (t1 - t0) / 2), 0.02)
    s.box("Yellow", GUARD_YELLOW, ((t0 + t1) / 2, H / 2 + 0.02, (t0 + L) / 2), ((t1 - t0) / 2, H / 2, (L - t0) / 2), 0.02)
    w, period = 0.32, 0.64
    stripes = []
    for k in range(-4, 12):
        c = k * period
        band = [(-3.0, c - 3.0), (3.0, c + 3.0), (3.0, c + 3.0 + w), (-3.0, c - 3.0 + w)]
        # on the leg along X (its face toward -Z): the band c <= y - x <= c + w
        skin = Solid.of(box_mesh(np.array([(t0 + L) / 2, H / 2 + 0.02, t0 - 0.005]), np.array([(L - t0) / 2 - 0.01, H / 2 - 0.01, 0.01]), 0.0))
        stripes.append(skin & Solid.of(extrude_mesh(band, -1.0, 1.0)))
        # on the leg along Z (its face toward -X): the band c <= y - z <= c + w
        skin = Solid.of(box_mesh(np.array([t0 - 0.005, H / 2 + 0.02, (t0 + L) / 2]), np.array([0.01, H / 2 - 0.01, (L - t0) / 2 - 0.01]), 0.0))
        stripes.append(skin & Solid.of(extrude_mesh(band, -1.0, 1.0, R=rot_y(-90))))
    s.mesh("Black", GUARD_BLACK, Solid.union_all([st for st in stripes if not st.empty()]).mesh())
    for y in (1.0, 2.4, 3.6):
        s.box("Black", GUARD_BLACK, (0.62, y, -0.17), (0.12, 0.12, 0.17), 0.01)
        s.box("Black", GUARD_BLACK, (-0.17, y, 0.62), (0.17, 0.12, 0.12), 0.01)
        s.lathe("Black", GUARD_BLACK, [(0.0, 0.0), (0.07, 0.0), (0.06, 0.03), (0.0, 0.045)], at=(0.62, y, t0 - 0.01), R=FRONT, segments=8)
        s.lathe("Black", GUARD_BLACK, [(0.0, 0.0), (0.07, 0.0), (0.06, 0.03), (0.0, 0.045)], at=(t0 - 0.01, y, 0.62), R=rot_y(90) @ FRONT, segments=8)
    return s


MODELS = {
    "VaultPier": vault_pier,
    "VaultCoping": vault_coping,
    "AlarmBell": alarm_bell,
    "SecurityFlood": security_flood,
    "CornerGuard": corner_guard,
}
