--!strict
-- Where everything in the Big Cheese Museum sits. All rooms line up on these numbers,
-- so moving a room means changing it here, not hunting through the builders.
--
-- Top view (north is -Z, east is +X). Walls sit on the lines below.
--
--   z -110            ┌──────────────┐
--   z -106            │   5 VAULT    │  ┌──────────────┬───────────┬──────────────┐
--          ┌──────────┴─┬────────────┤  │ TOMB OF      │ ARMOURY   │ MOON CHEESE  │
--    z -82 │ 4 STINKY   │ STAFF WING │  │ TUTANCAMEM-  │ of the    │ PLANETARIUM  │
--          │   ROOM     │   ┌corridor┘  │ BERT         │ ROUND     │ (two floors  │
--          │            │   │ (lasers)  │ (MODERN MOULD│ CHEESE    │  high)       │
--    z -46 │            ├───┴───────────┤  upstairs)   │ (CAFE up) │              │
--    z -30 ├────door────┤               ├──────┬───────┴─┬─────────┴───door───────┤
--          │ 2 GIFT SHOP│ 3 HALL OF     arch   │ ROTUNDA │ arch  HALL OF GIANTS   │
--          │            │ CHEESES       │      │ (dome)  │       (skeletons)      │
--    z  10 └────door────┴──main door────┴──────┴─────────┴────────────────────────┘
--          1 LOADING DOCK │ FRONT PLAZA        CHEESE GARDEN
--    z  46 ════════════════════════ sidewalk and street ══════════════════════════
--         x -30          x 30             x 140         x 204                   x 300
--
-- The east wing has two floors. Upstairs (at Layout.UPPER): a balcony round the Rotunda, the
-- Modern Mould gallery over the Tomb, the Brie-ak Room café over the Armoury, and a walkway along
-- the Hall of Giants with a stair back down at its far end.

local Layout = {}

Layout.FLOOR = 1 -- top of every ground-floor floor
Layout.GRASS = 0.2 -- top of the grass
Layout.ROAD = 0.45 -- top of the road
Layout.CELLAR_FLOOR = -14 -- top of the cellar floor
Layout.UPPER = 18 -- top of the east wing's upstairs floors (their slabs are 1 thick)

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

-- The east wing. Its roofs are all 30 above the ground floor; the Tomb and the Armoury have the
-- upstairs rooms over them, the other three are open all the way up.
Layout.Rotunda = { x0 = 140, x1 = 204, z0 = -46, z1 = 10, height = 30 } :: Room
Layout.Giants = { x0 = 204, x1 = 300, z0 = -46, z1 = 10, height = 30 } :: Room
Layout.Tomb = { x0 = 152, x1 = 204, z0 = -106, z1 = -46, height = 16 } :: Room
Layout.Armoury = { x0 = 204, x1 = 250, z0 = -106, z1 = -46, height = 16 } :: Room
Layout.Moon = { x0 = 250, x1 = 300, z0 = -106, z1 = -46, height = 30 } :: Room
-- upstairs (heights measured from Layout.UPPER)
Layout.Mould = { x0 = 152, x1 = 204, z0 = -106, z1 = -46, height = 13 } :: Room
Layout.Cafe = { x0 = 204, x1 = 250, z0 = -106, z1 = -46, height = 13 } :: Room

-- The Rotunda's round well: the balcony's inner edge, and the dome over it.
Layout.Well = { x = 172, z = -18, radius = 22 }
-- The planetarium's dome.
Layout.MoonDome = { x = 275, z = -76, radius = 19 }
-- The two curved stairs climb inside the well's edge to a landing on its north side. Angles are
-- in degrees, counted from east (+X) round to north (-Z).
Layout.RotundaStair = { inner = 15.4, outer = 21.6, foot = 165, top = 105, steps = 17 }
-- The upstairs walkway along the north side of the Hall of Giants, and the stair at its east end.
Layout.GiantsWalk = { x0 = 204, x1 = 300, z0 = -46, z1 = -37.5 }
Layout.GiantsStair = { x0 = 293, x1 = 299.5, z0 = -37.5, z1 = -12, steps = 17 }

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
	-- the east wing, downstairs
	HallToRotunda = { x = 140, z = -18, width = 12, height = 13.5 },
	RotundaFront = { x = 172, z = 10, width = 10, height = 12 },
	RotundaToGiants = { x = 204, z = -18, width = 12, height = 13.5 },
	RotundaToTomb = { x = 172, z = -46, width = 10, height = 12 },
	TombToArmoury = { x = 204, z = -76, width = 8, height = 10 },
	GiantsToArmoury = { x = 227, z = -46, width = 8, height = 10 },
	ArmouryToMoon = { x = 250, z = -76, width = 8, height = 10 },
	GiantsToMoon = { x = 275, z = -46, width = 10, height = 12 },
	GiantsExit = { x = 300, z = 2, width = 10, height = 11 }, -- fire exit onto the east path
	-- and upstairs
	RotundaToMould = { x = 172, z = -46, width = 8, height = 9 },
	RotundaToWalk = { x = 204, z = -41.5, width = 6, height = 9 },
	MouldToCafe = { x = 204, z = -76, width = 8, height = 9 },
	WalkToCafe = { x = 227, z = -46, width = 8, height = 9 },
	MoonOverlook = { x = 275, z = -46, width = 16, height = 9.5 }, -- a railed opening, not a door
}

-- Tall windows in the Hall's front (south) wall: centres along x, size, and height above the floor.
Layout.HallWindows = { xs = { 68, 84, 120, 134 }, width = 5, height = 12, bottom = 7 }

-- The east wing's windows: two rows either side of the Rotunda's front doors, full-height ones
-- along the Hall of Giants, and a row upstairs at the back.
Layout.RotundaWindows = { xs = { 148, 160, 184, 196 }, width = 5, height = 12, bottom = 2.6 }
Layout.RotundaUpperWindows = { xs = { 148, 160, 172, 184, 196 }, width = 5, height = 8, bottom = 3 }
Layout.GiantsWindows = { xs = { 212, 228, 244, 260, 276, 292 }, width = 9, height = 22, bottom = 2.6 }
Layout.BackWindows = { xs = { 160, 172, 184, 196, 212, 227, 242 }, width = 5, height = 8, bottom = 3 }
Layout.ArmouryWindow = { x = 227, width = 10, height = 11, bottom = 3 } -- stained glass

-- Openings in roofs and floors.
Layout.CellarHatch = { x0 = 126, x1 = 134, z0 = -14, z1 = -6 } -- one Hall floor tile
Layout.HallSkylight = { x0 = 54, x1 = 118, z0 = -34, z1 = -2 }
Layout.StinkySkylight = { x0 = 14, x1 = 26, z0 = -81.5, z1 = -75 }
Layout.GiantsSkylight = { x0 = 220, x1 = 284, z0 = -34, z1 = -2 } -- the same size as the Hall's
Layout.VaultSkylight = { x0 = 112, x1 = 124, z0 = -94, z1 = -86 }

-- Outside areas.
Layout.Dock = { x0 = -42, x1 = 64, z0 = 10, z1 = 46 }
Layout.Plaza = { x0 = 64, x1 = 312, z0 = 10, z1 = 46 }
Layout.SidePath = { x0 = -44, x1 = -30.5, z0 = -112, z1 = 10 }
Layout.BackAlley = { x0 = -44, x1 = 312, z0 = -132, z1 = -82.5 }

-- The street in front of the museum. Players can walk it between the two roadworks closures;
-- past them it is scenery, running on to a cross street at each end (see Backdrop.luau).
Layout.Street = {
	x0 = -150, -- meets the west cross street
	x1 = 412, -- meets the east cross street
	closedWest = -100, -- roadworks
	closedEast = 356,
	frontNorth = 45.8, -- building fronts on the museum's side
	frontSouth = 85.4, -- shop fronts across the road
	roadZ0 = 52.6, -- the road between the kerbs
	roadZ1 = 76.4,
}

return Layout
