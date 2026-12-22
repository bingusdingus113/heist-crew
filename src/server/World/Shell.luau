--!strict
-- The museum building itself: every wall, doorway, floor, ceiling and roof, plus the ground.
-- Rooms are furnished by the builders in World/Rooms.

local Arch = require(script.Parent.Arch)
local Build = require(script.Parent.Build)
local Layout = require(script.Parent.Layout)

local C = Build.Palette
local box = Build.box
local DECOR = { decor = true }
local F = Layout.FLOOR
local D = Layout.Doors

local Shell = {}

local function v(x: number, z: number): Vector3
	return Vector3.new(x, 0, z)
end

local NORTH, SOUTH, EAST, WEST = v(0, -1), v(0, 1), v(1, 0), v(-1, 0)

---------------------------------------------------------------------------
-- Wall finishes
---------------------------------------------------------------------------
type Finish = Arch.Finish

local function with(base: Finish, changes: { [string]: any }): Finish
	local copy = table.clone(base) :: any
	for k, value in changes do
		copy[k] = value
	end
	return copy
end

Shell.Finish = {
	Gift = {
		color = C.Cream,
		wainscot = C.Teal,
		rail = C.WoodDark,
		baseboard = C.TealDark,
		crown = C.WoodDark,
		trim = C.WoodDark,
	} :: Finish,
	Hall = {
		color = Color3.fromRGB(236, 226, 204),
		wainscot = Color3.fromRGB(122, 34, 46),
		wainscotHeight = 6,
		rail = C.Brass,
		baseboard = Color3.fromRGB(70, 28, 32),
		crown = Color3.fromRGB(214, 200, 172),
		trim = C.WoodDark,
	} :: Finish,
	Stinky = {
		color = Color3.fromRGB(160, 172, 132),
		wainscot = Color3.fromRGB(92, 100, 78),
		wainscotHeight = 5,
		rail = Color3.fromRGB(70, 58, 40),
		baseboard = Color3.fromRGB(56, 60, 46),
		crown = Color3.fromRGB(96, 104, 80),
		trim = Color3.fromRGB(70, 58, 40),
		material = Enum.Material.Plaster,
	} :: Finish,
	Staff = {
		color = Color3.fromRGB(206, 214, 222),
		wainscot = Color3.fromRGB(150, 164, 180),
		wainscotHeight = 3.5,
		rail = C.Steel,
		baseboard = C.Charcoal,
		crown = C.White,
		trim = C.Steel,
	} :: Finish,
	Corridor = {
		color = Color3.fromRGB(122, 128, 140),
		material = Enum.Material.Metal,
		wainscot = Color3.fromRGB(86, 92, 104),
		wainscotHeight = 3,
		baseboard = C.Stripe,
		crown = Color3.fromRGB(80, 86, 98),
		crownAt = 12,
		trim = Color3.fromRGB(80, 86, 98),
	} :: Finish,
	Vault = {
		color = Color3.fromRGB(150, 156, 168),
		material = Enum.Material.Metal,
		wainscot = Color3.fromRGB(96, 102, 116),
		wainscotHeight = 4,
		rail = C.Brass,
		baseboard = Color3.fromRGB(60, 64, 74),
		crown = Color3.fromRGB(96, 102, 116),
		trim = Color3.fromRGB(96, 102, 116),
	} :: Finish,
	Cellar = {
		color = Color3.fromRGB(118, 108, 96),
		material = Enum.Material.Cobblestone,
		baseboard = Color3.fromRGB(70, 64, 58),
		trim = Color3.fromRGB(80, 62, 46),
	} :: Finish,
	Security = {
		color = Color3.fromRGB(176, 196, 184),
		wainscot = Color3.fromRGB(120, 140, 130),
		wainscotHeight = 3.5,
		rail = C.Charcoal,
		baseboard = C.Charcoal,
		trim = C.Charcoal,
	} :: Finish,
	-- the east wing's rooms
	Rotunda = {
		color = Color3.fromRGB(240, 232, 214),
		wainscot = Color3.fromRGB(210, 196, 168),
		wainscotHeight = 2.4,
		rail = Color3.fromRGB(250, 246, 236),
		baseboard = Color3.fromRGB(150, 118, 84),
		crown = Color3.fromRGB(250, 246, 236),
		trim = Color3.fromRGB(222, 178, 70),
	} :: Finish,
	Giants = {
		color = Color3.fromRGB(92, 128, 122),
		wainscot = Color3.fromRGB(96, 62, 42),
		wainscotHeight = 4.4,
		rail = Color3.fromRGB(70, 44, 30),
		baseboard = Color3.fromRGB(58, 36, 26),
		crown = Color3.fromRGB(222, 206, 172),
		trim = Color3.fromRGB(96, 62, 42),
	} :: Finish,
	Tomb = {
		color = Color3.fromRGB(222, 182, 120),
		material = Enum.Material.Sandstone,
		wainscot = Color3.fromRGB(196, 150, 92),
		wainscotHeight = 2.2,
		baseboard = Color3.fromRGB(150, 108, 64),
		crown = Color3.fromRGB(46, 98, 140),
		trim = Color3.fromRGB(196, 150, 92),
	} :: Finish,
	Armoury = {
		color = Color3.fromRGB(148, 146, 150),
		material = Enum.Material.Cobblestone,
		wainscot = Color3.fromRGB(104, 70, 46),
		wainscotHeight = 5,
		rail = Color3.fromRGB(78, 50, 34),
		baseboard = Color3.fromRGB(62, 40, 30),
		crown = Color3.fromRGB(78, 50, 34),
		trim = Color3.fromRGB(78, 50, 34),
	} :: Finish,
	Moon = {
		color = Color3.fromRGB(36, 40, 78),
		wainscot = Color3.fromRGB(196, 202, 216),
		wainscotHeight = 3.4,
		rail = Color3.fromRGB(90, 220, 240),
		baseboard = Color3.fromRGB(60, 66, 86),
		crown = Color3.fromRGB(196, 202, 216),
		trim = Color3.fromRGB(196, 202, 216),
	} :: Finish,
	Mould = {
		color = Color3.fromRGB(248, 248, 246),
		baseboard = Color3.fromRGB(214, 214, 212),
		trim = Color3.fromRGB(40, 42, 50),
	} :: Finish,
	Cafe = {
		color = Color3.fromRGB(252, 236, 208),
		wainscot = Color3.fromRGB(236, 128, 104),
		wainscotHeight = 3.6,
		rail = Color3.fromRGB(252, 250, 244),
		baseboard = Color3.fromRGB(150, 66, 56),
		crown = Color3.fromRGB(252, 250, 244),
		trim = Color3.fromRGB(252, 250, 244),
	} :: Finish,
	Brick = {
		color = C.Brick,
		material = Enum.Material.Brick,
		exterior = true,
		plinth = C.Concrete,
		trim = C.WoodDark,
	} :: Finish,
	Stone = {
		color = Color3.fromRGB(226, 214, 190),
		material = Enum.Material.Limestone,
		exterior = true,
		plinth = Color3.fromRGB(176, 166, 146),
		-- a rusticated base under a sill-height band, and a thin band above the window hoods
		courses = { 2.65, 3.9, 5.15 },
		courseColor = Color3.fromRGB(190, 178, 154),
		belt = 6.85,
		upperBand = 22,
		bandColor = Color3.fromRGB(204, 192, 168),
		trim = Color3.fromRGB(176, 166, 146),
	} :: Finish,
	Concrete = {
		color = Color3.fromRGB(150, 152, 158),
		material = Enum.Material.Concrete,
		exterior = true,
		plinth = Color3.fromRGB(110, 112, 118),
		trim = Color3.fromRGB(110, 112, 118),
	} :: Finish,
}
local Fin = Shell.Finish

---------------------------------------------------------------------------
-- Walls
---------------------------------------------------------------------------
local function buildWalls(parent: Instance)
	local walls = Build.folder(parent, "Walls")
	local giftLow = with(Fin.Gift, { crownAt = 16 })
	local stinkyLow = with(Fin.Stinky, { crownAt = 16 })
	local staffLow = with(Fin.Staff, { crownAt = 14 })

	-- Gift shop front (south), with the shop door
	Arch.wall(walls, v(-30, 10), v(30, 10), NORTH, F, 16, 1, Fin.Gift, Fin.Brick, {
		{ at = D.GiftFront.x + 30, width = D.GiftFront.width, height = D.GiftFront.height },
	}, { ext1 = 0 })
	-- Hall front (south): escape door, the grand main entrance and four tall windows
	local hallFront: { Arch.Opening } = {
		{ at = D.HallEscape.x - 30, width = D.HallEscape.width, height = D.HallEscape.height },
		{ at = D.HallMain.x - 30, width = D.HallMain.width, height = D.HallMain.height },
	}
	local hw = Layout.HallWindows
	for _, x in hw.xs do
		table.insert(
			hallFront,
			{ at = x - 30, width = hw.width, height = hw.height, bottom = hw.bottom, frame = false }
		)
	end
	Arch.wall(
		walls,
		v(30, 10),
		v(140.5, 10),
		NORTH,
		F,
		24,
		1,
		Fin.Hall,
		Fin.Stone,
		hallFront,
		{ ext0 = 0, ext1 = 0 }
	)
	-- West side: Stinky Room and gift shop
	Arch.wall(walls, v(-30, -82), v(-30, -30), EAST, F, 16, 1, Fin.Stinky, Fin.Brick, nil, { ext1 = 0 })
	Arch.wall(walls, v(-30, -30), v(-30, 10), EAST, F, 16, 1, Fin.Gift, Fin.Brick, nil, { ext0 = 0 })
	-- Gift shop / Stinky Room
	Arch.wall(walls, v(-29.5, -30), v(29.5, -30), SOUTH, F, 16, 1, Fin.Gift, Fin.Stinky, {
		{ at = D.GiftToStinky.x + 29.5, width = D.GiftToStinky.width, height = D.GiftToStinky.height },
	}, { ext0 = 0, ext1 = 0 })
	-- The long x = 30 line: staff / Stinky, Hall / Stinky, Hall / gift shop
	Arch.wall(walls, v(30, -82), v(30, -46), EAST, F, 16, 1, staffLow, Fin.Stinky, nil, { ext1 = 0 })
	Arch.wall(walls, v(30, -46), v(30, -30), EAST, F, 24, 1, Fin.Hall, stinkyLow, nil, { ext0 = 0, ext1 = 0 })
	Arch.wall(walls, v(30, -30), v(30, 10), EAST, F, 24, 1, Fin.Hall, giftLow, {
		{ at = D.GiftToHall.z + 30, width = D.GiftToHall.width, height = D.GiftToHall.height },
	}, { ext0 = 0 })
	-- Hall north wall: staff door, corridor opening, then outside
	Arch.wall(walls, v(30.5, -46), v(92, -46), SOUTH, F, 24, 1, Fin.Hall, staffLow, {
		{ at = D.HallToStaff.x - 30.5, width = D.HallToStaff.width, height = D.HallToStaff.height },
	}, { ext0 = 0, ext1 = 0 })
	Arch.wall(walls, v(92, -46), v(112, -46), SOUTH, F, 24, 1, Fin.Hall, Fin.Concrete, {
		{ at = D.HallToCorridor.x - 92, width = D.HallToCorridor.width, height = D.HallToCorridor.height },
	}, { ext0 = 0, ext1 = 0 })
	Arch.wall(
		walls,
		v(112, -46),
		v(140.5, -46),
		SOUTH,
		F,
		24,
		1,
		Fin.Hall,
		Fin.Stone,
		nil,
		{ ext0 = 0, ext1 = 0 }
	)
	-- Stinky Room and staff wing, north side (the back of the building)
	Arch.wall(walls, v(-30, -82), v(30, -82), SOUTH, F, 16, 1, Fin.Stinky, Fin.Brick, nil, { ext1 = 0 })
	Arch.wall(walls, v(30, -82), v(92, -82), SOUTH, F, 14, 1, Fin.Staff, Fin.Brick, {
		{ at = D.StaffBack.x - 30, width = D.StaffBack.width, height = D.StaffBack.height },
	}, { ext0 = 0, ext1 = 0 })

	-- Vault corridor: thick steel walls
	local T = Layout.THICK
	local corridorLow = with(Fin.Corridor, {})
	Arch.wall(
		walls,
		v(94, -66),
		v(94, -46.5),
		EAST,
		F,
		14,
		T,
		corridorLow,
		staffLow,
		nil,
		{ ext0 = 0, ext1 = 0 }
	)
	Arch.wall(
		walls,
		v(110, -66),
		v(110, -46.5),
		WEST,
		F,
		14,
		T,
		corridorLow,
		Fin.Concrete,
		nil,
		{ ext0 = 0, ext1 = 0 }
	)
	-- The vault
	-- (corners run on by half a thickness, so each skin can stop just short of the outer faces)
	Arch.wall(
		walls,
		v(94, -108),
		v(94, -82),
		EAST,
		F,
		18,
		T,
		Fin.Vault,
		Fin.Concrete,
		nil,
		{ ext0 = T / 2, ext1 = 0 }
	)
	Arch.wall(walls, v(94, -82), v(94, -70), EAST, F, 18, T, Fin.Vault, staffLow, nil, { ext0 = 0, ext1 = 0 })
	Arch.wall(
		walls,
		v(94, -108),
		v(142, -108),
		SOUTH,
		F,
		18,
		T,
		Fin.Vault,
		Fin.Concrete,
		nil,
		{ ext0 = T / 2, ext1 = T / 2 }
	)
	Arch.wall(
		walls,
		v(142, -108),
		v(142, -66),
		WEST,
		F,
		18,
		T,
		Fin.Vault,
		Fin.Concrete,
		nil,
		{ ext0 = T / 2, ext1 = 0 }
	)
	Arch.wall(walls, v(92, -68), v(140, -68), NORTH, F, 18, T, Fin.Vault, Fin.Concrete, {
		{ at = D.CorridorToVault.x - 92, width = D.CorridorToVault.width, height = D.CorridorToVault.height },
	}, { ext0 = 0, ext1 = 0 })

	-- Outside facings where a tall wall rises above a lower neighbour's roof
	local function facing(
		name: string,
		x0: number,
		x1: number,
		z0: number,
		z1: number,
		y0: number,
		y1: number,
		finish: Finish
	)
		box(
			walls,
			name,
			Vector3.new(x1 - x0, y1 - y0, z1 - z0),
			CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
			finish.color,
			{
				Material = finish.material or Enum.Material.SmoothPlastic,
			}
		)
	end
	facing("HallFacing", 29.3, 29.5, -46.5, 10.5, F + 16.9, F + 24, Fin.Stone) -- above the gift shop and Stinky roofs
	facing("HallFacing", 30.5, 92, -46.7, -46.5, F + 14.9, F + 24, Fin.Stone) -- above the staff roof
	-- the corner where those two meet (inset a hair so no face lies flush with theirs)
	facing("HallFacing", 29.32, 30.5, -46.68, -46, F + 14.9, F + 24, Fin.Stone)
	-- the front's upper stone band carries on round the facings above the lower roofs
	local band = Fin.Stone.bandColor or Fin.Stone.color
	local bandTop = F + (Fin.Stone.upperBand or 22)
	local function bandRun(x0: number, x1: number, z0: number, z1: number)
		box(
			walls,
			"StringCourse",
			Vector3.new(x1 - x0, 0.4, z1 - z0),
			CFrame.new((x0 + x1) / 2, bandTop - 0.2, (z0 + z1) / 2),
			band,
			DECOR
		)
	end
	bandRun(29.14, 30.02, 10.5, 10.66) -- round the front corner
	bandRun(29.14, 29.3, -46.86, 10.66) -- west, above the gift shop and Stinky Room
	bandRun(29.14, 92, -46.86, -46.7) -- north, above the staff wing
	facing("StinkyFacing", 30.5, 30.7, -82.5, -46.5, F + 14.9, F + 16, Fin.Brick) -- above the staff roof
	facing("VaultFacing", 91.8, 92, -82, -66, F + 14.9, F + 18, Fin.Concrete)
	facing("CorridorFacing", 91.8, 92, -66, -46.5, F + 12.9, F + 14, Fin.Concrete)

	-- Cellar: stone walls underground, and the Security Room's walls inside it
	local cy = Layout.CELLAR_FLOOR
	local ch = Layout.Cellar.height
	local cellar = Build.folder(walls, "CellarWalls")
	Arch.wall(cellar, v(39.5, -40.5), v(136.5, -40.5), SOUTH, cy, ch, 1, Fin.Cellar, Fin.Cellar)
	Arch.wall(cellar, v(39.5, 4.5), v(136.5, 4.5), NORTH, cy, ch, 1, Fin.Cellar, Fin.Cellar)
	Arch.wall(cellar, v(39.5, -40.5), v(39.5, 4.5), EAST, cy, ch, 1, Fin.Cellar, Fin.Cellar)
	Arch.wall(cellar, v(136.5, -40.5), v(136.5, 4.5), WEST, cy, ch, 1, Fin.Cellar, Fin.Cellar)
	local sec = Layout.Security
	Arch.wall(cellar, v(sec.x0, sec.z0), v(sec.x0, sec.z1), EAST, cy, ch, 1, Fin.Security, Fin.Cellar, {
		{ at = 12, width = 5, height = 8 }, -- door
		{ at = 5, width = 7, height = 4, bottom = 4 }, -- window onto the cellar
	}, { ext0 = 0 })
	Arch.wall(cellar, v(sec.x0, sec.z1), v(sec.x1, sec.z1), NORTH, cy, ch, 1, Fin.Security, Fin.Cellar, {
		{ at = 12, width = 10, height = 4, bottom = 4 }, -- window
	}, { ext1 = 0 })
end

---------------------------------------------------------------------------
-- The east wing's walls, in two courses: the ground floor up to the upstairs floors, and the
-- upper storey. Rooms open all the way up have both courses in the same finish.
---------------------------------------------------------------------------
local LOW = Layout.UPPER - F -- height of the lower course
local HIGH = Layout.Rotunda.height - LOW -- and of the upper one

-- the stone of the wing's outside: a sill-height band, and another at the upstairs floor
local WingLow = with(Fin.Stone, { courses = { 1.95 }, belt = 2.6, upperBand = LOW - 0.4 })
local WingHigh = with(Fin.Stone, {
	plinth = nil,
	courses = {},
	belt = 3,
	upperBand = HIGH - 1.6,
	bandColor = Fin.Stone.bandColor,
})
WingHigh.plinth = nil

local function buildWingWalls(parent: Instance)
	local walls = Build.folder(parent, "WingWalls")
	-- the lower course has the upstairs floor's thickness in it, so its crowns sit 1 down
	local function low(finish: Finish): Finish
		return with(finish, { crownAt = LOW - 1 })
	end
	-- the same room carried on up: no skirting or panelling there
	local function high(finish: Finish): Finish
		local copy = table.clone(finish)
		copy.wainscot, copy.rail, copy.baseboard = nil, nil, nil
		return copy
	end
	-- and a tall room's lower course has no crown halfway up
	local function base(finish: Finish): Finish
		local copy = table.clone(finish)
		copy.crown = nil
		return copy
	end
	local U = Layout.UPPER
	type Openings = { Arch.Opening }
	-- one wall in both courses; a and b are its ends, and openings are given as map coordinates
	-- (x for walls running east-west, z for walls running north-south)
	type Side = { low: Finish, high: Finish }
	local function wall(
		a: Vector3,
		b: Vector3,
		front: Vector3,
		inside: Side,
		outside: Side,
		lower: Openings?,
		upper: Openings?,
		ext: { ext0: number?, ext1: number? }?
	)
		local start = if a.X == b.X then a.Z else a.X
		local function placed(list: Openings?): Openings
			local out: Openings = {}
			for _, op in list or {} do
				local copy = table.clone(op)
				copy.at = op.at - start
				table.insert(out, copy)
			end
			return out
		end
		local ends: { ext0: number?, ext1: number? } = ext or { ext0 = 0, ext1 = 0 }
		Arch.wall(walls, a, b, front, F, LOW, 1, inside.low, outside.low, placed(lower), ends)
		Arch.wall(walls, a, b, front, U, HIGH, 1, inside.high, outside.high, placed(upper), ends)
	end
	local function door(
		d: { x: number, z: number, width: number, height: number },
		along: string,
		frame: boolean?
	)
		return { at = (d :: any)[along], width = d.width, height = d.height, frame = frame } :: Arch.Opening
	end
	local function windows(w: { xs: { number }, width: number, height: number, bottom: number }): Openings
		local out: Openings = {}
		for _, x in w.xs do
			table.insert(
				out,
				{ at = x, width = w.width, height = w.height, bottom = w.bottom, frame = false }
			)
		end
		return out
	end

	local rotunda = { low = base(Fin.Rotunda), high = high(Fin.Rotunda) }
	local giants = { low = base(Fin.Giants), high = high(Fin.Giants) }
	local moon = { low = base(Fin.Moon), high = high(Fin.Moon) }
	local tomb = { low = low(Fin.Tomb), high = Fin.Mould }
	local armoury = { low = low(Fin.Armoury), high = Fin.Cafe }
	local stone = { low = WingLow, high = WingHigh }
	local R, G, T, A, M = Layout.Rotunda, Layout.Giants, Layout.Tomb, Layout.Armoury, Layout.Moon

	-- between the Hall and the Rotunda, and the part that rises above the Hall's roof
	Arch.wall(walls, v(R.x0, R.z0), v(R.x0, R.z1), WEST, F, 24, 1, Fin.Hall, rotunda.low, {
		{
			at = D.HallToRotunda.z - R.z0,
			width = D.HallToRotunda.width,
			height = D.HallToRotunda.height,
			frame = false,
		},
	})
	local above = with(Fin.Stone, { courses = {}, belt = 99, upperBand = 4.4 })
	above.plinth = nil
	Arch.wall(walls, v(R.x0, R.z0), v(R.x0, R.z1), WEST, F + 23.9, 6.1, 1, above, rotunda.high)

	-- the front: the Rotunda's windows and doors, then the Hall of Giants' great windows
	local frontLow = windows(Layout.RotundaWindows)
	table.insert(frontLow, door(D.RotundaFront, "x", false))
	wall(v(140.5, 10), v(204, 10), NORTH, rotunda, stone, frontLow, windows(Layout.RotundaUpperWindows))
	local giantFront: Openings = {}
	for _, op in windows(Layout.GiantsWindows) do
		op.at -= 204
		table.insert(giantFront, op)
	end
	local giantsWhole = table.clone(Fin.Giants)
	local frontStone = with(WingLow, { upperBand = LOW + HIGH - 1.6 })
	Arch.wall(
		walls,
		v(204, 10),
		v(300, 10),
		NORTH,
		F,
		LOW + HIGH,
		1,
		giantsWhole,
		frontStone,
		giantFront,
		{ ext0 = 0 }
	)

	-- the north side of the Rotunda: outside as far as the Tomb, then the Tomb and the gallery
	wall(v(140.5, -46), v(152, -46), SOUTH, rotunda, stone)
	wall(
		v(152, -46),
		v(203.5, -46),
		SOUTH,
		rotunda,
		tomb,
		{ door(D.RotundaToTomb, "x") },
		{ door(D.RotundaToMould, "x") }
	)
	-- the x = 204 line: Tomb / Armoury (and the gallery / café upstairs), then Rotunda / Giants
	wall(
		v(204, T.z0),
		v(204, -46),
		EAST,
		armoury,
		tomb,
		{ door(D.TombToArmoury, "z") },
		{ door(D.MouldToCafe, "z") }
	)
	wall(
		v(204, -46),
		v(204, 9.5),
		EAST,
		giants,
		rotunda,
		{ door(D.RotundaToGiants, "z", false) },
		{ door(D.RotundaToWalk, "z") }
	)
	-- the north side of the Hall of Giants
	wall(
		v(204.5, -46),
		v(250, -46),
		SOUTH,
		giants,
		armoury,
		{ door(D.GiantsToArmoury, "x") },
		{ door(D.WalkToCafe, "x") }
	)
	wall(
		v(250, -46),
		v(299.5, -46),
		SOUTH,
		giants,
		moon,
		{ door(D.GiantsToMoon, "x") },
		{ door(D.MoonOverlook, "x") }
	)
	-- between the Armoury (and the café) and the planetarium
	wall(v(250, A.z0 + 0.5), v(250, -46.5), EAST, moon, armoury, { door(D.ArmouryToMoon, "z") })
	-- the west and north outside walls
	wall(v(T.x0, T.z0), v(T.x0, -46.5), EAST, tomb, stone, nil, nil, { ext1 = 0 })
	local back = Layout.BackWindows
	local westBack: Openings, midBack: Openings = {}, {}
	for _, op in windows(back) do
		table.insert(if op.at < 204 then westBack else midBack, op)
	end
	wall(v(T.x0, T.z0), v(204, T.z0), SOUTH, tomb, stone, nil, westBack, { ext1 = 0 })
	local glass = Layout.ArmouryWindow
	wall(v(204, A.z0), v(250, A.z0), SOUTH, armoury, stone, {
		{ at = glass.x, width = glass.width, height = glass.height, bottom = glass.bottom, frame = false },
	}, midBack)
	wall(v(250, M.z0), v(M.x1, M.z0), SOUTH, moon, stone, nil, nil, { ext0 = 0 })
	-- the east wall
	wall(v(M.x1, M.z0), v(M.x1, -46), WEST, moon, stone, nil, nil, { ext1 = 0 })
	wall(v(G.x1, -46), v(G.x1, 10), WEST, giants, stone, { door(D.GiantsExit, "z") }, nil, { ext0 = 0 })
end

---------------------------------------------------------------------------
-- Floors
---------------------------------------------------------------------------
local function buildFloors(parent: Instance)
	local floors = Build.folder(parent, "Floors")

	-- Footing under the whole building (the cellar is dug out of it)
	local cellarOuter = { x0 = 39, x1 = 137, z0 = -41, z1 = 5 }
	Arch.slab(
		floors,
		"Footing",
		{ x0 = -31, x1 = 301, z0 = -110.5, z1 = 10.5 },
		-1.5,
		F - 0.05,
		C.Concrete,
		nil,
		{ cellarOuter }
	)

	local gift = Arch.tiles(
		floors,
		{ x0 = -30, x1 = 30, z0 = -30, z1 = 10 },
		F,
		4,
		C.Ivory,
		Color3.fromRGB(222, 196, 150)
	)
	gift.Name = "GiftShopFloor"
	local hall = Arch.tiles(
		floors,
		{ x0 = 30, x1 = 140, z0 = -46, z1 = 10 },
		F,
		8,
		Color3.fromRGB(238, 232, 220),
		Color3.fromRGB(176, 166, 154),
		Enum.Material.Marble,
		{ Layout.CellarHatch }
	)
	hall.Name = "HallFloor"
	local stinky = Arch.tiles(
		floors,
		{ x0 = -30, x1 = 30, z0 = -82, z1 = -30 },
		F,
		4,
		Color3.fromRGB(104, 112, 92),
		Color3.fromRGB(84, 92, 76),
		Enum.Material.Slate
	)
	stinky.Name = "StinkyFloor"
	local staff = Arch.tiles(
		floors,
		{ x0 = 30, x1 = 92, z0 = -82, z1 = -46 },
		F,
		4,
		Color3.fromRGB(226, 228, 232),
		Color3.fromRGB(186, 194, 206)
	)
	staff.Name = "StaffFloor"
	box(
		floors,
		"CorridorFloor",
		Vector3.new(12, 1, 20),
		CFrame.new(102, F - 0.5, -56),
		Color3.fromRGB(96, 100, 110),
		{
			Material = Enum.Material.DiamondPlate,
		}
	)
	local vault = Arch.tiles(
		floors,
		{ x0 = 96, x1 = 140, z0 = -106, z1 = -70 },
		F,
		4,
		Color3.fromRGB(64, 68, 80),
		Color3.fromRGB(84, 90, 104),
		nil
	)
	vault.Name = "VaultFloor"
	for _, tile in vault:GetChildren() do
		(tile :: BasePart).Reflectance = 0.12
	end

	-- The east wing, downstairs and upstairs
	local function tiled(
		name: string,
		room: Layout.Room,
		yTop: number,
		size: number,
		a: Color3,
		b: Color3,
		material: Enum.Material?,
		shine: number?
	)
		local floor = Arch.tiles(floors, room, yTop, size, a, b, material)
		floor.Name = name
		if shine then
			for _, tile in floor:GetChildren() do
				(tile :: BasePart).Reflectance = shine
			end
		end
	end
	local U = Layout.UPPER
	local rgb = Color3.fromRGB
	tiled("RotundaFloor", Layout.Rotunda, F, 8, rgb(244, 238, 226), rgb(226, 214, 192), Enum.Material.Marble)
	tiled("GiantsFloor", Layout.Giants, F, 8, rgb(176, 160, 136), rgb(110, 100, 92), Enum.Material.Slate)
	tiled("TombFloor", Layout.Tomb, F, 6, rgb(214, 174, 114), rgb(198, 156, 98), Enum.Material.Sandstone)
	tiled("ArmouryFloor", Layout.Armoury, F, 5, rgb(120, 118, 122), rgb(104, 102, 108), Enum.Material.Slate)
	tiled("MoonFloor", Layout.Moon, F, 5, rgb(44, 48, 74), rgb(56, 62, 92), nil, 0.14)
	tiled("MouldFloor", Layout.Mould, U, 8.6, rgb(222, 222, 220), rgb(214, 214, 212), Enum.Material.Concrete)
	tiled("CafeFloor", Layout.Cafe, U, 4.6, rgb(250, 246, 234), rgb(142, 200, 184))

	-- Cellar floor and the wooden beams under the Hall floor (the cellar's ceiling)
	local cy = Layout.CELLAR_FLOOR
	box(
		floors,
		"CellarFloor",
		Vector3.new(98, 1, 46),
		CFrame.new(88, cy - 0.5, -18),
		Color3.fromRGB(104, 96, 88),
		{
			Material = Enum.Material.Cobblestone,
		}
	)
	local hatch = Layout.CellarHatch
	for x = 44, 132, 8 do
		if x > hatch.x0 and x < hatch.x1 then
			-- leave the hatch open: this beam stops at a header on each side of it
			box(
				floors,
				"CellarBeam",
				Vector3.new(1.2, 1, hatch.z0 + 40.5),
				CFrame.new(x, -0.5, (hatch.z0 - 40.5) / 2),
				C.WoodDark,
				DECOR
			)
			box(
				floors,
				"CellarBeam",
				Vector3.new(1.2, 1, 4.5 - hatch.z1),
				CFrame.new(x, -0.5, (hatch.z1 + 4.5) / 2),
				C.WoodDark,
				DECOR
			)
		else
			box(floors, "CellarBeam", Vector3.new(1.2, 1, 45), CFrame.new(x, -0.5, -18), C.WoodDark, DECOR)
		end
	end
	for _, z in { hatch.z0 - 0.55, hatch.z1 + 0.55 } do
		box(
			floors,
			"HatchHeader",
			Vector3.new(hatch.x1 - hatch.x0 + 4, 1, 1.2),
			CFrame.new((hatch.x0 + hatch.x1) / 2, -0.5, z),
			C.WoodDark,
			DECOR
		)
	end
	Arch.slab(
		floors,
		"CellarBoards",
		{ x0 = 39.5, x1 = 136.5, z0 = -40.5, z1 = 4.5 },
		-0.1,
		0,
		C.Wood,
		{ decor = true, Material = Enum.Material.WoodPlanks },
		{ hatch }
	)
end

---------------------------------------------------------------------------
-- Roofs and ceilings
---------------------------------------------------------------------------
local function buildRoofs(parent: Instance)
	local roofs = Build.folder(parent, "Roofs")
	local roofColor = Color3.fromRGB(70, 72, 80)
	Arch.roof(roofs, { x0 = -30.5, x1 = 29.5, z0 = -30, z1 = 10.5 }, F + 16, C.Cream, roofColor)
	Arch.roof(
		roofs,
		{ x0 = -30.5, x1 = 29.5, z0 = -82.5, z1 = -30 },
		F + 16,
		Color3.fromRGB(150, 160, 128),
		roofColor,
		{ Layout.StinkySkylight }
	)
	Arch.roof(roofs, { x0 = 30.5, x1 = 92, z0 = -82.5, z1 = -46.5 }, F + 14, C.White, roofColor)
	Arch.roof(
		roofs,
		{ x0 = 30.5, x1 = 139.9, z0 = -46.5, z1 = 10.5 }, -- (stops inside the Rotunda's wall)
		F + 24,
		Color3.fromRGB(242, 236, 222),
		roofColor,
		{ Layout.HallSkylight }
	)
	Arch.roof(
		roofs,
		{ x0 = 96, x1 = 108, z0 = -66, z1 = -46.5 },
		F + 12,
		Color3.fromRGB(80, 86, 98),
		roofColor
	)
	Arch.roof(
		roofs,
		{ x0 = 92, x1 = 144, z0 = -110, z1 = -66 },
		F + 18,
		Color3.fromRGB(110, 116, 128),
		roofColor,
		{ Layout.VaultSkylight }
	)

	-- The east wing: ceilings under the upstairs floors, then the roofs, with square holes for the
	-- two domes (their sculpted rings close the corners) and the Hall of Giants' glass lantern
	local wingTop = F + Layout.Rotunda.height
	local under = Layout.UPPER - 1
	Arch.slab(
		roofs,
		"Ceiling",
		{ x0 = 152.5, x1 = 203.5, z0 = -105.5, z1 = -46.5 },
		under - 0.1,
		under,
		Color3.fromRGB(34, 62, 104),
		DECOR
	)
	Arch.slab(
		roofs,
		"Ceiling",
		{ x0 = 204.5, x1 = 249.5, z0 = -105.5, z1 = -46.5 },
		under - 0.1,
		under,
		Color3.fromRGB(150, 108, 72),
		{ decor = true, Material = Enum.Material.WoodPlanks }
	)
	local well, r = Layout.Well, Layout.Well.radius + 0.4
	Arch.roof(
		roofs,
		{ x0 = 139.5, x1 = 204, z0 = -46.5, z1 = 10.5 },
		wingTop,
		Color3.fromRGB(250, 246, 236),
		roofColor,
		{ { x0 = well.x - r, x1 = well.x + r, z0 = well.z - r, z1 = well.z + r } }
	)
	Arch.roof(
		roofs,
		{ x0 = 204, x1 = 300.5, z0 = -46.5, z1 = 10.5 },
		wingTop,
		Color3.fromRGB(236, 224, 196),
		roofColor,
		{ Layout.GiantsSkylight }
	)
	Arch.roof(
		roofs,
		{ x0 = 151.5, x1 = 204, z0 = -106.5, z1 = -46.5 },
		wingTop,
		Color3.fromRGB(252, 252, 250),
		roofColor
	)
	Arch.roof(
		roofs,
		{ x0 = 204, x1 = 250, z0 = -106.5, z1 = -46.5 },
		wingTop,
		Color3.fromRGB(252, 246, 232),
		roofColor
	)
	local moonDome = Layout.MoonDome
	Arch.roof(
		roofs,
		{ x0 = 250, x1 = 300.5, z0 = -106.5, z1 = -46.5 },
		wingTop,
		Color3.fromRGB(24, 26, 58),
		roofColor,
		{
			{
				x0 = moonDome.x - moonDome.radius,
				x1 = moonDome.x + moonDome.radius,
				z0 = moonDome.z - moonDome.radius,
				z1 = moonDome.z + moonDome.radius,
			},
		}
	)

	-- Cornices along the tops of the outside walls
	local brickTop, stoneTop = C.BrickDark, Color3.fromRGB(200, 188, 164)
	Arch.cornice(roofs, v(-30, 10), v(30, 10), F + 16, brickTop, C.Cream)
	Arch.cornice(roofs, v(-30, -82), v(-30, 10), F + 16, brickTop, C.Cream)
	Arch.cornice(roofs, v(-30, -82), v(30, -82), F + 16, brickTop, C.Cream)
	Arch.cornice(roofs, v(30, -82), v(92, -82), F + 14, brickTop, C.Cream)
	Arch.cornice(roofs, v(30, 10), v(138.4, 10), F + 24, stoneTop, Color3.fromRGB(176, 166, 146), 2.4)
	for _, line in
		{
			{ v(140, 10), v(300, 10) },
			{ v(300, -106), v(300, 10) },
			{ v(152, -106), v(300, -106) },
			{ v(152, -106), v(152, -46) },
			{ v(140, -46), v(152, -46) },
			{ v(140, -46), v(140, 10) },
		}
	do
		Arch.cornice(roofs, line[1], line[2], wingTop, stoneTop, Color3.fromRGB(176, 166, 146), 2.4)
	end
	Arch.cornice(roofs, v(30, -46), v(138.4, -46), F + 24, stoneTop, Color3.fromRGB(176, 166, 146), 2.4)
	Arch.cornice(roofs, v(30, -46), v(30, 10), F + 24, stoneTop, Color3.fromRGB(176, 166, 146), 2.4)
	local vaultTop = Color3.fromRGB(110, 112, 118)
	Arch.cornice(roofs, v(92, -108), v(144, -108), F + 18, vaultTop, C.Steel, 4.6)
	Arch.cornice(roofs, v(142, -110), v(142, -66), F + 18, vaultTop, C.Steel, 4.6)
	Arch.cornice(roofs, v(94, -110), v(94, -66), F + 18, vaultTop, C.Steel, 4.6)
	Arch.cornice(roofs, v(92, -68), v(144, -68), F + 18, vaultTop, C.Steel, 4.6)
	Arch.cornice(roofs, v(94, -66), v(94, -46.5), F + 14, vaultTop, C.Steel, 4.6)
	Arch.cornice(roofs, v(110, -66), v(110, -46.5), F + 14, vaultTop, C.Steel, 4.6)
end

---------------------------------------------------------------------------
-- Ground: grass everywhere except over the cellar
---------------------------------------------------------------------------
local function buildGround(parent: Instance)
	local ground = Build.folder(parent, "Ground")
	Arch.slab(
		ground,
		"Grass",
		{ x0 = -500, x1 = 700, z0 = -500, z1 = 500 },
		Layout.GRASS - 2,
		Layout.GRASS,
		C.Grass,
		nil,
		{
			{ x0 = 39, x1 = 137, z0 = -41, z1 = 5 },
		}
	)
	-- under the cellar, so nothing falls forever
	box(ground, "Bedrock", Vector3.new(110, 2, 60), CFrame.new(88, Layout.CELLAR_FLOOR - 2, -18), C.Charcoal)
end

function Shell.build(parent: Instance)
	local shell = Build.model(parent, "Shell")
	buildGround(shell)
	buildFloors(shell)
	buildWalls(shell)
	buildWingWalls(shell)
	buildRoofs(shell)
	return shell
end

return Shell
