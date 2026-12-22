--!strict
-- 3. Hall of Cheeses: the big gallery. A colonnade holds up a glass skylight; six exhibits sit
-- on pedestals under it; display cases and paintings line the walls (the crooked "Portrait of
-- a Cheddar" hides a Prize spot); two cameras watch the room; a hatch leads down to the cellar;
-- and the red carpet runs from the main doors to the Grand Gouda's corridor.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)

-- the sculpted furniture (tools/sculpt/props_gallery.py, props_shop.py)
local Meshes = {
	InfoDesk = require(World.Meshes.InfoDesk) :: MeshKit.ModelData,
	FireExitLeafL = require(World.Meshes.FireExitLeafL) :: MeshKit.ModelData,
	FireExitLeafR = require(World.Meshes.FireExitLeafR) :: MeshKit.ModelData,
	WetFloorSign = require(World.Meshes.WetFloorSign) :: MeshKit.ModelData,
	MopBucket = require(World.Meshes.MopBucket) :: MeshKit.ModelData,
	ServiceBell = require(World.Meshes.ServiceBell) :: MeshKit.ModelData,
	-- the cellar hatch (tools/sculpt/props_security.py)
	CellarLadder = require(World.Meshes.CellarLadder) :: MeshKit.ModelData,
	HallLantern = require(World.Meshes.HallLantern) :: MeshKit.ModelData,
	HallLanternGlass = require(World.Meshes.HallLanternGlass) :: MeshKit.ModelData,
	HallCurtains = require(World.Meshes.HallCurtains) :: MeshKit.ModelData,
	HallWindow = require(World.Meshes.HallWindow) :: MeshKit.ModelData,
	HallWindowDressing = require(World.Meshes.HallWindowDressing) :: MeshKit.ModelData,
	HatchLid = require(World.Meshes.HatchLid) :: MeshKit.ModelData,
	HatchRailing = require(World.Meshes.HatchRailing) :: MeshKit.ModelData,
	HatchRim = require(World.Meshes.HatchRim) :: MeshKit.ModelData,
	-- the wall pilasters opposite the columns (tools/sculpt/props_hall.py)
	HallPilaster = require(World.Meshes.HallPilaster) :: MeshKit.ModelData,
	-- the ceiling: entablatures, beams and coffered bays (tools/sculpt/props_ceiling.py)
	HallEntablature = require(World.Meshes.HallEntablature) :: MeshKit.ModelData,
	HallCrossBeamRun = require(World.Meshes.HallCrossBeamRun) :: MeshKit.ModelData,
	HallCofferBeamRun = require(World.Meshes.HallCofferBeamRun) :: MeshKit.ModelData,
	CofferBayA = require(World.Meshes.CofferBayA) :: MeshKit.ModelData,
	CofferBayB = require(World.Meshes.CofferBayB) :: MeshKit.ModelData,
	CofferBayC = require(World.Meshes.CofferBayC) :: MeshKit.ModelData,
	CofferBayD = require(World.Meshes.CofferBayD) :: MeshKit.ModelData,
	CofferBayE = require(World.Meshes.CofferBayE) :: MeshKit.ModelData,
	CofferBayF = require(World.Meshes.CofferBayF) :: MeshKit.ModelData,
	CofferBayG = require(World.Meshes.CofferBayG) :: MeshKit.ModelData,
}
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }

local C = Build.Palette
local box, wedge, post = Build.box, Build.wedge, Build.post
local DECOR = { decor = true }
local F = Layout.FLOOR
local ROOM = Layout.Hall
local TOP = F + ROOM.height -- the ceiling
local BEAM_BOTTOM = TOP - 2.2 -- underside of the beams over the column rows

local MARBLE = Exhibits.Colors.Marble
local MARBLE_DARK = Exhibits.Colors.MarbleDark
local GOLD = Exhibits.Colors.Gold
local CARPET = Color3.fromRGB(160, 30, 42)

local Hall = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

-- Inside faces of the four walls
local WEST, EAST = ROOM.x0 + 0.5, ROOM.x1 - 0.5
local NORTH, SOUTH = ROOM.z0 + 0.5, ROOM.z1 - 0.5
local MID_X = (WEST + EAST) / 2

local COLUMN_XS = { 44, 60, 76, 92, 112, 128 }
local ROW_ZS = { -34, -2 }
local AXIS_X = Layout.Doors.HallMain.x -- red carpet: main doors to the vault corridor
local CROSS_Z = Layout.Doors.GiftToHall.z -- runner from the gift shop door

---------------------------------------------------------------------------
-- Structure: columns, beams, coffers and wall pilasters
---------------------------------------------------------------------------
local function structure(parent: Instance)
	local m = Build.model(parent, "Colonnade")
	for _, z in ROW_ZS do
		for _, x in COLUMN_XS do
			Exhibits.column(m, CFrame.new(x, F, z), BEAM_BOTTOM - F)
		end
		-- the entablature over the row (sculpted, wall to wall)
		MeshKit.place(m, Meshes.HallEntablature, CFrame.new(MID_X, BEAM_BOTTOM, z))
	end
	assert(
		math.abs(EAST - WEST - 109) < 0.01 and math.abs(TOP - BEAM_BOTTOM - 2.2) < 0.01,
		"the sculpted ceiling is made for a hall 109 long with beams 2.2 deep"
	)

	-- beams across the ends of the skylight and across the two ends of the hall (each end buried
	-- in an entablature's face)
	local sky = Layout.HallSkylight
	local span = (ROW_ZS[2] - ROW_ZS[1]) - 2.6
	for _, x in { sky.x0, sky.x1, 44, 128 } do
		MeshKit.place(
			m,
			Meshes.HallCrossBeamRun,
			CFrame.new(x, BEAM_BOTTOM, (ROW_ZS[1] + ROW_ZS[2]) / 2),
			{ stretch = Vector3.new(1, 1, span) }
		)
	end

	-- coffer beams from each column row out to the walls
	for _, x in COLUMN_XS do
		for _, run in { { NORTH, ROW_ZS[1] - 1.6 }, { ROW_ZS[2] + 1.6, SOUTH } } do
			MeshKit.place(
				m,
				Meshes.HallCofferBeamRun,
				CFrame.new(x, TOP - 1.2, (run[1] + run[2]) / 2),
				{ stretch = Vector3.new(1, 1, run[2] - run[1]) }
			)
		end
	end

	-- coffered bays between the beams: along the two strips between the column rows and the
	-- walls, and at the ends of the hall between the rows (each model is made to its bay's size)
	local function bay(model: MeshKit.ModelData, x0: number, x1: number, z0: number, z1: number)
		MeshKit.place(m, model, CFrame.new((x0 + x1) / 2, TOP, (z0 + z1) / 2), { shadows = false })
	end
	local wallX0, wallX1 = WEST + 0.3, EAST - 0.3 -- inside the walls' crown moulding
	for _, strip in { { NORTH + 0.3, ROW_ZS[1] - 2.3 }, { ROW_ZS[2] + 2.3, SOUTH - 0.3 } } do
		local z0, z1 = strip[1], strip[2]
		bay(Meshes.CofferBayA, wallX0, 43.04, z0, z1)
		bay(Meshes.CofferBayB, 44.96, 59.04, z0, z1)
		bay(Meshes.CofferBayB, 60.96, 75.04, z0, z1)
		bay(Meshes.CofferBayB, 76.96, 91.04, z0, z1)
		bay(Meshes.CofferBayC, 92.96, 111.04, z0, z1)
		bay(Meshes.CofferBayB, 112.96, 127.04, z0, z1)
		bay(Meshes.CofferBayD, 128.96, wallX1, z0, z1)
	end
	local rowZ0, rowZ1 = ROW_ZS[1] + 2.3, ROW_ZS[2] - 2.3
	bay(Meshes.CofferBayE, wallX0, 42.75, rowZ0, rowZ1)
	bay(Meshes.CofferBayF, 45.25, sky.x0 - 1.25, rowZ0, rowZ1)
	bay(Meshes.CofferBayF, sky.x1 + 1.25, 126.75, rowZ0, rowZ1)
	bay(Meshes.CofferBayG, 129.25, wallX1, rowZ0, rowZ1)

	-- flat pilasters on the long walls, opposite the columns (skipping doors and windows)
	-- (sculpted: a plinth, base mouldings, a fluted shaft and a capital like the columns')
	local function pilaster(base: CFrame)
		local h = BEAM_BOTTOM - F
		assert(math.abs(h - 21.8) < 0.05, "the sculpted pilaster is 21.8 tall")
		box(m, "Pilaster", Vector3.new(2.4, h, 0.5), base * CFrame.new(0, h / 2, -0.25), MARBLE, HIDDEN)
		box(m, "PilasterBase", Vector3.new(3.4, 1, 1), base * CFrame.new(0, 0.5, -0.5), MARBLE_DARK, HIDDEN)
		MeshKit.place(m, Meshes.HallPilaster, base)
	end
	for _, x in { 44, 76, 92, 112, 128 } do
		pilaster(CFrame.new(x, F, NORTH) * FACE_SOUTH)
	end
	for _, x in { 60, 76, 112, 128 } do
		pilaster(CFrame.new(x, F, SOUTH))
	end
	return m
end

---------------------------------------------------------------------------
-- Glass lantern over the roof opening: a pitched glass roof with white mullions.
-- The glass casts no shadow, so moonlight falls through onto the exhibits.
---------------------------------------------------------------------------
local function skylight(parent: Instance)
	local m = Build.model(parent, "Skylight")
	local sky = Layout.HallSkylight
	local curbTop = TOP + 2.1
	local rise = 5.5
	local w = sky.x1 - sky.x0
	local midX, midZ = (sky.x0 + sky.x1) / 2, (sky.z0 + sky.z1) / 2
	local half = (sky.z1 - sky.z0) / 2

	-- invisible stand-ins: the curb round the opening, the two glass slopes, the ridge, the gables
	for _, z in { sky.z0, sky.z1 } do
		local out = if z == sky.z0 then -1 else 1
		box(
			m,
			"Curb",
			Vector3.new(w + 2, curbTop - TOP - 0.15, 1),
			CFrame.new(midX, (TOP + 0.15 + curbTop) / 2, z + out * 0.5),
			C.Charcoal,
			HIDDEN
		)
	end
	for _, x in { sky.x0, sky.x1 } do
		local out = if x == sky.x0 then -1 else 1
		box(
			m,
			"Curb",
			Vector3.new(1, curbTop - TOP - 0.15, sky.z1 - sky.z0),
			CFrame.new(x + out * 0.5, (TOP + 0.15 + curbTop) / 2, midZ),
			C.Charcoal,
			HIDDEN
		)
	end
	local slope = math.sqrt(half * half + rise * rise)
	local angle = math.atan2(rise, half)
	for _, side in { -1, 1 } do
		local tilt = CFrame.new(midX, curbTop + rise / 2, midZ + side * half / 2)
			* CFrame.Angles(side * angle, 0, 0)
		box(m, "Glass", Vector3.new(w, 0.2, slope), tilt, C.White, HIDDEN)
	end
	box(
		m,
		"Ridge",
		Vector3.new(w + 0.8, 0.6, 0.6),
		CFrame.new(midX, curbTop + rise + 0.1, midZ),
		C.White,
		HIDDEN
	)
	for _, x in { sky.x0, sky.x1 } do
		wedge(
			m,
			"Gable",
			Vector3.new(0.2, rise, half),
			CFrame.new(x, curbTop + rise / 2, midZ - half / 2),
			C.White,
			HIDDEN
		)
		wedge(
			m,
			"Gable",
			Vector3.new(0.2, rise, half),
			CFrame.new(x, curbTop + rise / 2, midZ + half / 2) * FACE_SOUTH,
			C.White,
			HIDDEN
		)
	end
	-- the sculpted lantern: iron frame and trusses, and its glass, which casts no shadow so the
	-- moonlight falls through onto the exhibits
	local origin = CFrame.new(midX, curbTop, midZ)
	MeshKit.place(m, Meshes.HallLantern, origin)
	MeshKit.place(m, Meshes.HallLanternGlass, origin, { shadows = false })
	return m
end

---------------------------------------------------------------------------
-- Tall windows in the front wall (the wall has the openings; this fills them)
---------------------------------------------------------------------------
local function window(parent: Instance, x: number)
	local m = Build.model(parent, "Window")
	local spec = Layout.HallWindows
	local w, h = spec.width, spec.height
	local bottom = F + spec.bottom
	local cy = bottom + h / 2
	local z = ROOM.z1 -- the wall's centre line
	box(m, "Glass", Vector3.new(w, h, 0.15), CFrame.new(x, cy, z), Color3.fromRGB(120, 160, 205), {
		Material = Enum.Material.Glass,
		Transparency = 0.45,
		CastShadow = false,
	})
	-- the sculpted sash joinery with its fanlight, the casing and marble stool inside, gold velvet
	-- drapes, and the stone dressing on the street side (the wall leaves these openings unframed)
	local origin = CFrame.new(x, bottom, z)
	MeshKit.place(m, Meshes.HallWindow, origin)
	MeshKit.place(m, Meshes.HallCurtains, origin)
	MeshKit.place(m, Meshes.HallWindowDressing, CFrame.new(x, bottom, z + 0.5) * FACE_SOUTH)
	return m
end

---------------------------------------------------------------------------
-- Red carpet, rope lines and the medallion rug where the runners meet
---------------------------------------------------------------------------
local function carpets(parent: Instance)
	local m = Build.model(parent, "Carpets")
	local fabric = { decor = true, Material = Enum.Material.Fabric }
	local function runner(cf: CFrame, length: number, width: number)
		box(m, "Runner", Vector3.new(width, 0.08, length), cf, CARPET, fabric)
		for _, side in { -1, 1 } do
			box(
				m,
				"RunnerBorder",
				Vector3.new(0.35, 0.14, length),
				cf * CFrame.new(side * (width / 2 - 0.45), 0.03, 0),
				GOLD,
				fabric
			)
		end
	end
	runner(CFrame.new(AXIS_X, F + 0.04, (SOUTH + NORTH) / 2), SOUTH - NORTH, 6)
	local crossEnd = AXIS_X - 3
	runner(CFrame.new((WEST + crossEnd) / 2, F + 0.04, CROSS_Z) * yaw(90), crossEnd - WEST, 5)

	local rug = CFrame.new(AXIS_X, F, CROSS_Z)
	post(m, "RugBorder", 0.1, 11.6, rug, GOLD, fabric)
	post(m, "Rug", 0.12, 10.8, rug, CARPET, fabric)
	post(m, "RugRing", 0.13, 6.8, rug, GOLD, fabric)
	post(m, "RugCentre", 0.14, 6, rug, C.Cheese, fabric)
	local emblem = box(m, "Emblem", Vector3.new(4.4, 0.05, 4.4), rug * CFrame.new(0, 0.17, 0), C.Cheese, {
		decor = true,
		Transparency = 1,
	})
	Build.text(emblem, Enum.NormalId.Top, "🧀", { pixelsPerStud = 30 })

	-- rope lines by the main doors
	for _, x in { AXIS_X - 4.4, AXIS_X + 4.4 } do
		local prev: Vector3? = nil
		for z = SOUTH - 2, SOUTH - 14, -4 do
			local p = Vector3.new(x, F, z)
			Exhibits.ropePost(m, CFrame.new(p))
			if prev then
				Exhibits.rope(m, prev, p)
			end
			prev = p
		end
	end
	return m
end

---------------------------------------------------------------------------
-- The six exhibits, in two rows under the skylight, each with its own spotlight
---------------------------------------------------------------------------
type Exhibit = { x: number, z: number, plaque: string, build: (Instance, CFrame) -> Model }

local function exhibits(parent: Instance)
	local m = Build.model(parent, "Exhibits")
	local list: { Exhibit } = {
		{ x = 52, z = -27, plaque = "SIR CHEDDINGTON\nFounder. Smelled great.", build = Exhibits.bust },
		{
			x = 68,
			z = -27,
			plaque = "SWISS CHEESE, 1847\nHoles added in the 1923 restoration.",
			build = Exhibits.swissWheel,
		},
		{ x = 84, z = -27, plaque = "THE MOUSE KING\nPlease do not feed.", build = Exhibits.mouseStatue },
		{ x = 52, z = -15, plaque = "EDAM\nIt's 'made' backwards.", build = Exhibits.edam },
		{ x = 68, z = -15, plaque = "STILTON THE ELDER\nBlue on purpose.", build = Exhibits.blueWheel },
		{
			x = 84,
			z = -15,
			plaque = "CHEDDAR, AGED 30 YEARS\nOlder than the curator.",
			build = Exhibits.cheddarBlock,
		},
	}
	for _, e in list do
		local _, top = Exhibits.pedestal(m, CFrame.new(e.x, F, e.z) * FACE_SOUTH, e.plaque)
		e.build(m, top)
		local beamZ = if e.z < -20 then ROW_ZS[1] + 1.2 else ROW_ZS[2] - 1.2
		Exhibits.spot(m, Vector3.new(e.x, F + 6.5, e.z), Vector3.new(e.x, BEAM_BOTTOM - 0.15, beamZ), nil, 3)
	end
	return m
end

---------------------------------------------------------------------------
-- Things along the walls: display cases, paintings, signs, cameras, doors
---------------------------------------------------------------------------
type Art = { cf: CFrame, size: Vector2, title: string, art: string, a: Color3, b: Color3 }

local function walls(parent: Instance)
	local m = Build.model(parent, "WallDisplays")
	local seed = 20
	for _, x in { 37, 68, 84, 120, 134 } do
		seed += 1
		Exhibits.displayCase(m, CFrame.new(x, F, NORTH + 2) * FACE_SOUTH, seed)
	end

	local y = F + 12.5
	local arts: { Art } = {
		{
			cf = CFrame.new(37, y, NORTH) * FACE_SOUTH,
			size = Vector2.new(5, 6),
			title = "STILL LIFE WITH CRACKERS",
			art = "🧀🍇",
			a = Color3.fromRGB(120, 70, 40),
			b = Color3.fromRGB(240, 210, 150),
		},
		{
			cf = CFrame.new(68, y, NORTH) * FACE_SOUTH,
			size = Vector2.new(6, 5),
			title = "THE BIRTH OF BRIE",
			art = "🐚",
			a = Color3.fromRGB(90, 170, 180),
			b = Color3.fromRGB(250, 196, 190),
		},
		{
			cf = CFrame.new(84, y, NORTH) * FACE_SOUTH,
			size = Vector2.new(6, 5),
			title = "MOUSE AT DAWN",
			art = "🐭",
			a = Color3.fromRGB(50, 60, 120),
			b = Color3.fromRGB(250, 160, 90),
		},
		{
			cf = CFrame.new(120, y, NORTH) * FACE_SOUTH,
			size = Vector2.new(5, 6),
			title = "GIRL WITH A GOUDA EARRING",
			art = "👧",
			a = Color3.fromRGB(30, 34, 50),
			b = Color3.fromRGB(70, 100, 150),
		},
		{
			cf = CFrame.new(134, y, NORTH) * FACE_SOUTH,
			size = Vector2.new(5, 6),
			title = "THE SCREAM (SOMEONE ATE THE GOUDA)",
			art = "😱",
			a = Color3.fromRGB(240, 120, 50),
			b = Color3.fromRGB(80, 70, 150),
		},
		{
			cf = CFrame.new(37, y, SOUTH),
			size = Vector2.new(5, 5),
			title = "THE NIGHT WATCHMAN",
			art = "🔦",
			a = Color3.fromRGB(40, 36, 30),
			b = Color3.fromRGB(150, 110, 60),
		},
		{
			cf = CFrame.new(WEST, y, -24) * FACE_EAST,
			size = Vector2.new(5, 6),
			title = "THE CURATOR (ON A GOOD DAY)",
			art = "🧐",
			a = Color3.fromRGB(110, 70, 50),
			b = Color3.fromRGB(230, 200, 160),
		},
		{
			cf = CFrame.new(WEST, y, 4) * FACE_EAST,
			size = Vector2.new(8, 4),
			title = "THE LAST SNACK",
			art = "🍽️🧀🍷",
			a = Color3.fromRGB(150, 110, 70),
			b = Color3.fromRGB(240, 220, 170),
		},
		{
			cf = CFrame.new(EAST, y, -13) * FACE_WEST,
			size = Vector2.new(5, 6),
			title = "THE MONA CHEESA",
			art = "🙂",
			a = Color3.fromRGB(60, 90, 60),
			b = Color3.fromRGB(200, 170, 110),
		},
		{
			cf = CFrame.new(EAST, y, 2) * FACE_WEST,
			size = Vector2.new(5, 6),
			title = "CHEESY SUNFLOWERS",
			art = "🌻",
			a = Color3.fromRGB(240, 200, 80),
			b = Color3.fromRGB(70, 130, 170),
		},
	}
	for _, art in arts do
		Exhibits.painting(m, art.cf, art.size, art.title, art.art, art.a, art.b)
	end

	-- The Portrait of a Cheddar: big, a little crooked, with its own picture light.
	local portrait = CFrame.new(EAST, F + 11.5, -30) * FACE_WEST * CFrame.Angles(0, 0, math.rad(-4))
	Exhibits.painting(
		m,
		portrait,
		Vector2.new(7, 9),
		"PORTRAIT OF A CHEDDAR (do not move)",
		"🧀",
		Color3.fromRGB(60, 30, 20),
		Color3.fromRGB(200, 120, 40)
	)
	local lampBar = box(
		m,
		"PictureLight",
		Vector3.new(4, 0.4, 0.4),
		CFrame.new(EAST, F + 17.6, -30) * FACE_WEST * CFrame.new(0, 0, -0.9),
		GOLD,
		DECOR
	)
	box(
		m,
		"PictureLightArm",
		Vector3.new(0.2, 0.2, 0.9),
		CFrame.new(EAST, F + 17.8, -30) * FACE_WEST * CFrame.new(0, 0, -0.45),
		GOLD,
		DECOR
	)
	local glow = Build.spotLight(lampBar, Enum.NormalId.Bottom, C.WarmLight, 12, 70, 2.5)
	glow.Shadows = false

	-- signs over the doorways
	Props.wallSign(
		m,
		CFrame.new(AXIS_X, F + 16.8, NORTH) * FACE_SOUTH,
		Vector2.new(15, 2.6),
		"THE GRAND GOUDA  ▲  THIS WAY",
		C.Navy,
		C.Cheese
	)
	Props.wallSign(
		m,
		CFrame.new(WEST, F + 16.6, CROSS_Z) * FACE_EAST, -- clear of the fire shutter's housing
		Vector2.new(8, 1.6),
		"GIFT SHOP",
		C.Teal,
		C.Cheese
	)
	local staffDoor = Layout.Doors.HallToStaff
	Props.wallSign(
		m,
		CFrame.new(staffDoor.x, F + staffDoor.height + 1.8, NORTH) * FACE_SOUTH,
		Vector2.new(7, 1.4),
		"STAFF ONLY",
		C.Red,
		C.White
	)
	Props.wallSign(
		m,
		CFrame.new(EAST - 0.25, F + 4, -10) * FACE_WEST,
		Vector2.new(3.4, 1.6),
		"↓ CELLAR\nSTAFF ONLY",
		C.Stripe,
		C.Black,
		Enum.Font.GothamBlack
	)

	-- fire shutters (they slam shut during the Escape, later), exit sign, cameras
	local corridor = Layout.Doors.HallToCorridor
	Props.fireShutter(
		m,
		CFrame.new(corridor.x, F + corridor.height + 0.7, NORTH) * FACE_SOUTH,
		corridor.width
	)
	local gift = Layout.Doors.GiftToHall
	Props.fireShutter(m, CFrame.new(WEST, F + gift.height + 0.7, gift.z) * FACE_EAST, gift.width)
	local escape = Layout.Doors.HallEscape
	Props.exitSign(m, CFrame.new(escape.x, F + escape.height + 1.6, SOUTH))
	Exhibits.securityCamera(m, CFrame.new(WEST, F + 18, -40) * FACE_EAST, -30)
	Exhibits.securityCamera(m, CFrame.new(EAST, F + 18, 6) * FACE_WEST, -30)

	-- The main doors: shut and chained for the night, inside and out
	local main = Layout.Doors.HallMain
	Exhibits.closedDoors(
		m,
		CFrame.new(main.x, F, SOUTH),
		main.width,
		main.height,
		"CLOSED FOR THE NIGHT\n(nice try)"
	)
	Exhibits.closedDoors(m, CFrame.new(main.x, F, ROOM.z1 + 0.5) * FACE_SOUTH, main.width, main.height, nil)

	-- The escape door is always open: two fire-exit leaves pushed out onto the dock
	for _, side in { -1, 1 } do
		local leafWidth = escape.width / 2 - 0.2
		local leaf = CFrame.new(
			escape.x + side * (escape.width / 2 - 0.2),
			F + (escape.height - 0.2) / 2,
			ROOM.z1 + 0.5 + leafWidth / 2
		)
		box(
			m,
			"EscapeLeaf",
			Vector3.new(0.3, escape.height - 0.2, leafWidth),
			leaf,
			Color3.fromRGB(176, 52, 46),
			HIDDEN
		)
		-- the sculpted leaf is drawn shut (push face -Z, hinges on its outer edge) and swung open
		MeshKit.place(
			m,
			if side < 0 then Meshes.FireExitLeafL else Meshes.FireExitLeafR,
			leaf * yaw(if side < 0 then -90 else 90)
		)
	end
	Props.wallSign(
		m,
		CFrame.new(escape.x, F + escape.height + 1.6, ROOM.z1 + 0.5) * FACE_SOUTH,
		Vector2.new(8, 1.4),
		"FIRE EXIT · KEEP CLEAR",
		Color3.fromRGB(40, 170, 80),
		C.White
	)
	return m
end

---------------------------------------------------------------------------
-- Cellar hatch: an open steel lid, yellow railings and a ladder down
---------------------------------------------------------------------------
local function hatch(parent: Instance)
	local m = Build.model(parent, "CellarHatch")
	local h = Layout.CellarHatch
	local cx = (h.x0 + h.x1) / 2
	local w = h.x1 - h.x0
	-- the steel rim round the opening, hazard paint on the floor round that
	local origin = CFrame.new(cx, F, h.z0)
	MeshKit.place(m, Meshes.HatchRim, origin, { shadows = false })
	-- the lid, swung up past upright on its hinges along the north edge
	local lid = origin * CFrame.Angles(math.rad(-100), 0, 0)
	box(m, "Lid", Vector3.new(w - 0.2, 0.4, w), lid * CFrame.new(0, 0.2, w / 2), C.Steel, HIDDEN)
	MeshKit.place(m, Meshes.HatchLid, lid)
	-- railings on the two sides, a CAUTION sign hung on the outside of each
	for _, side in { CFrame.new(h.x0 - 0.3, F, h.z0), CFrame.new(h.x1 + 0.3, F, h.z1) * FACE_SOUTH } do
		box(m, "Railing", Vector3.new(0.3, 3.2, w), side * CFrame.new(0, 1.6, w / 2), C.Stripe, HIDDEN)
		MeshKit.place(m, Meshes.HatchRailing, side)
		Exhibits.writeOn(m, Meshes.HatchRailing, "Sign", side, "CAUTION\nOPEN HATCH", {
			color = C.Black,
			font = Enum.Font.GothamBlack,
		})
	end
	-- ladder down to the cellar floor, by the south edge (climb out to the south): its rails
	-- bend over into grab hoops bolted to the rim. A truss length must be even.
	local ladderZ = h.z1 - 1.6
	local ladderHeight = math.floor((F + 3 - Layout.CELLAR_FLOOR) / 2) * 2
	local base = CFrame.new(cx, Layout.CELLAR_FLOOR, ladderZ)
	local ladder = Build.model(m, "Ladder")
	for _, x in { -0.9, 0.9 } do
		box(
			ladder,
			"Rail",
			Vector3.new(0.25, ladderHeight, 0.25),
			base * CFrame.new(x, ladderHeight / 2, 0),
			C.Steel,
			HIDDEN
		)
	end
	local truss = Instance.new("TrussPart")
	truss.Name = "Climb"
	truss.Anchored = true
	truss.Size = Vector3.new(2, ladderHeight, 2)
	truss.CFrame = base * CFrame.new(0, ladderHeight / 2, 0.6)
	truss.Transparency = 1
	truss.Parent = ladder
	MeshKit.place(ladder, Meshes.CellarLadder, base)
	return m
end

---------------------------------------------------------------------------
-- Furniture: info desk, benches, palms, chandeliers, a wet-floor sign and a mop bucket
---------------------------------------------------------------------------
local function infoDesk(parent: Instance, base: CFrame)
	local m = Build.model(parent, "InfoDesk")
	local data = Meshes.InfoDesk
	box(m, "Body", Vector3.new(9.6, 3.7, 3.2), base * CFrame.new(0, 1.85, 0), C.WoodDark, HIDDEN)
	box(m, "Chair", Vector3.new(1.9, 2.2, 1.9), base * CFrame.new(0, 1.1, 2.6), C.Navy, HIDDEN)
	MeshKit.place(m, data, base)
	MeshKit.place(m, Meshes.ServiceBell, base * CFrame.new(-3, 3.7, -0.7))
	Exhibits.writeOn(m, data, "Sign", base, "INFORMATION", { color = C.Cheese })
	Exhibits.writeOn(m, data, "Note", base, "LOST & FOUND:\n1 sock", {
		color = C.Black,
		font = Enum.Font.PermanentMarker,
	})
	return m
end

local function wetFloorSign(parent: Instance, base: CFrame)
	local m = Build.model(parent, "WetFloorSign")
	local data = Meshes.WetFloorSign
	box(m, "Boards", Vector3.new(1.6, 2.6, 1.3), base * CFrame.new(0, 1.3, 0), C.Stripe, HIDDEN)
	MeshKit.place(m, data, base)
	for _, face in { "FaceFront", "FaceBack" } do
		Exhibits.writeOn(m, data, face, base, "CAUTION\nWET FLOOR\n(cheese juice)", {
			color = C.Black,
			font = Enum.Font.GothamBlack,
		})
	end
	return m
end

local function mopBucket(parent: Instance, base: CFrame)
	local m = Build.model(parent, "MopBucket")
	box(m, "Bucket", Vector3.new(2, 1.65, 1.6), base * CFrame.new(0, 0.83, 0), C.Stripe, HIDDEN)
	MeshKit.place(m, Meshes.MopBucket, base)
	return m
end

local function furniture(parent: Instance)
	local m = Build.model(parent, "Furniture")
	infoDesk(m, CFrame.new(124, F, 3) * FACE_WEST)
	Exhibits.bench(m, CFrame.new(68, F, 3))
	Exhibits.bench(m, CFrame.new(84, F, 3))
	Exhibits.bench(m, CFrame.new(132, F, -30) * FACE_EAST)
	Exhibits.palm(m, CFrame.new(35, F, -37), 1)
	Exhibits.palm(m, CFrame.new(35, F, 5.5), 2)
	Exhibits.palm(m, CFrame.new(135.5, F, -37), 3)
	Exhibits.palm(m, CFrame.new(135.5, F, 6), 4)
	Props.mouseHole(m, CFrame.new(EAST - 0.24, F, -40) * FACE_WEST, true)
	wetFloorSign(m, CFrame.new(121, F, -11) * yaw(25))
	mopBucket(m, CFrame.new(63, F, -41) * yaw(15))

	local ceiling = TOP - 0.05
	for _, spot in
		{
			-- (each from the middle of a coffer)
			Vector2.new(36.8, -18),
			Vector2.new(134.2, -18),
			Vector2.new(AXIS_X, 2.5),
			Vector2.new(AXIS_X, -38.5),
			Vector2.new(68, -38.5),
			Vector2.new(68, 2.5),
		}
	do
		Exhibits.chandelier(m, Vector3.new(spot.X, ceiling, spot.Y), 7, 0.9)
	end
	return m
end

---------------------------------------------------------------------------
-- Banners
---------------------------------------------------------------------------
local function banners(parent: Instance)
	local m = Build.model(parent, "Banners")
	local rodY = BEAM_BOTTOM - 0.3
	local sky = Layout.HallSkylight
	Exhibits.banner(
		m,
		CFrame.new(sky.x0, rodY, -18) * FACE_WEST,
		12,
		4.5,
		"HALL OF CHEESES",
		C.Navy,
		C.Cheese
	)
	Exhibits.banner(
		m,
		CFrame.new(AXIS_X, rodY, ROW_ZS[2]) * FACE_SOUTH,
		14,
		4,
		"WELCOME TO THE BIG CHEESE MUSEUM",
		CARPET,
		C.Cheese
	)
	for _, x in { AXIS_X - 7, AXIS_X + 7 } do
		Exhibits.banner(
			m,
			CFrame.new(x, rodY, ROW_ZS[1]) * FACE_SOUTH,
			3.4,
			8,
			"THE\nGRAND\nGOUDA",
			C.Cheese,
			CARPET
		)
	end
	return m
end

function Hall.build(parent: Instance)
	local hall = Build.model(parent, "Hall")
	structure(hall)
	skylight(hall)
	for _, x in Layout.HallWindows.xs do
		window(hall, x)
	end
	carpets(hall)
	exhibits(hall)
	walls(hall)
	hatch(hall)
	furniture(hall)
	banners(hall)
	return hall
end

return Hall
