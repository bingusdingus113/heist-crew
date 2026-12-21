--!strict
-- Where everything in the Big Cheese Museum sits. All rooms line up on these numbers,
-- so moving a room means changing it here, not hunting through the builders.
--
-- Top view (north is -Z, east is +X). Walls sit on the lines below.
--
--   z -110 ┌──────────────┬─────────────────┬──────────────┐
--          │              │                 │  5 VAULT     │  thick steel walls,
--          │ 4 STINKY     │  STAFF WING     ├──┬───────┬───┘  skylight in the roof
--    z -82 │   ROOM       ├── back door ────┤  │corridor│ (lasers)
--          │              │                 │  │       │
--    z -46 │              ├──────door───────┴──┴──open─┴──────────┐
--    z -30 ├────door──────┤                                       │
--          │ 2 GIFT SHOP  door  3 HALL OF CHEESES (cellar below)  │
--    z  10 └────door──────┴──escape door──────main entrance───────┘
--          1 LOADING DOCK           │            FRONT PLAZA
--    z  46 ═══════════════════════ sidewalk and street ═══════════════
--         x -30          x 30                                   x 140

local Layout = {}

Layout.FLOOR = 1 -- top of every ground-floor floor
Layout.GRASS = 0.2 -- top of the grass
Layout.ROAD = 0.45 -- top of the road
Layout.CELLAR_FLOOR = -14 -- top of the cellar floor

export type Room = { x0: number, x1: number, z0: number, z1: number, height: number }

-- Interior boxes, measured between wall centre lines.
Layout.GiftShop = { x0 = -30, x1 = 30, z0 = -30, z1 = 10, height = 16 } :: Room
Layout.Hall = { x0 = 30, x1 = 140, z0 = -46, z1 = 10, height = 24 } :: Room
Layout.Stinky = { x0 = -30, x1 = 30, z0 = -82, z1 = -30, height = 16 } :: Room
Layout.Staff = { x0 = 30, x1 = 92, z0 = -82, z1 = -46, height = 14 } :: Room
-- The corridor and vault have 4-stud thick walls; these are the clear insides.
Layout.Corridor = { x0 = 96, x1 = 108, z0 = -66, z1 = -46, height = 12 } :: Room
Layout.Vault = { x0 = 96, x1 = 140, z0 = -106, z1 = -70, height = 18 } :: Room
Layout.Cellar = { x0 = 40, x1 = 136, z0 = -40, z1 = 4, height = 14 } :: Room
Layout.Security = { x0 = 112, x1 = 136, z0 = -40, z1 = -20, height = 14 } :: Room

Layout.THICK = 4 -- vault-grade wall thickness

-- Doorways: centre along the wall, width and height.
Layout.Doors = {
	GiftFront = { x = 0, z = 10, width = 10, height = 10 },
	GiftToHall = { x = 30, z = -8, width = 10, height = 11 },
	GiftToStinky = { x = -18, z = -30, width = 8, height = 10 },
	HallToStaff = { x = 58, z = -46, width = 8, height = 10 },
	StaffBack = { x = 60, z = -82, width = 6, height = 9 },
	HallToCorridor = { x = 102, z = -46, width = 11.4, height = 11 },
	CorridorToVault = { x = 102, z = -68, width = 10, height = 11.6 },
	HallEscape = { x = 50, z = 10, width = 10, height = 11 },
	HallMain = { x = 102, z = 10, width = 16, height = 15 },
}

-- Tall windows in the Hall's front (south) wall: centres along x, size, and height above the floor.
Layout.HallWindows = { xs = { 68, 84, 120, 134 }, width = 5, height = 12, bottom = 7 }

-- Openings in roofs and floors.
Layout.CellarHatch = { x0 = 126, x1 = 134, z0 = -14, z1 = -6 } -- one Hall floor tile
Layout.HallSkylight = { x0 = 54, x1 = 118, z0 = -34, z1 = -2 }
Layout.StinkySkylight = { x0 = 14, x1 = 26, z0 = -81.5, z1 = -75 }
Layout.VaultSkylight = { x0 = 112, x1 = 124, z0 = -94, z1 = -86 }

-- Outside areas.
Layout.Dock = { x0 = -42, x1 = 64, z0 = 10, z1 = 46 }
Layout.Plaza = { x0 = 64, x1 = 152, z0 = 10, z1 = 46 }
Layout.SidePath = { x0 = -44, x1 = -30.5, z0 = -112, z1 = 10 }
Layout.BackAlley = { x0 = -44, x1 = 152, z0 = -132, z1 = -82.5 }

-- The street in front of the museum. Players can walk it between the two roadworks closures;
-- past them it is scenery, running on to a cross street at each end (see Backdrop.luau).
Layout.Street = {
	x0 = -150, -- meets the west cross street
	x1 = 252, -- meets the east cross street
	closedWest = -100, -- roadworks
	closedEast = 196,
	frontNorth = 45.8, -- building fronts on the museum's side
	frontSouth = 85.4, -- shop fronts across the road
	roadZ0 = 52.6, -- the road between the kerbs
	roadZ1 = 76.4,
}

return Layout
