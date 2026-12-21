--!strict
-- 3. Hall of Cheeses: the big gallery. A colonnade holds up a glass skylight; six exhibits sit
-- on pedestals under it; display cases and paintings line the walls (the crooked "Portrait of
-- a Cheddar" hides a Prize spot); two cameras watch the room; a hatch leads down to the cellar;
-- and the red carpet runs from the main doors to the Grand Gouda's corridor.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local Props = require(World.Props)

local C = Build.Palette
local box, wedge, cyl, ball, post = Build.box, Build.wedge, Build.cylinder, Build.ball, Build.post
local ALONG_Z = Build.ALONG_Z
local DECOR = { decor = true }
local F = Layout.FLOOR
local ROOM = Layout.Hall
local TOP = F + ROOM.height -- the ceiling
local BEAM_BOTTOM = TOP - 2.2 -- underside of the beams over the column rows

local MARBLE = Exhibits.Colors.Marble
local MARBLE_DARK = Exhibits.Colors.MarbleDark
local GOLD = Exhibits.Colors.Gold
local VELVET = Exhibits.Colors.Velvet
local CARPET = Color3.fromRGB(160, 30, 42)
local STONE = Color3.fromRGB(206, 194, 170)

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
		box(
			m,
			"Architrave",
			Vector3.new(EAST - WEST, TOP - BEAM_BOTTOM, 3.4),
			CFrame.new(MID_X, (BEAM_BOTTOM + TOP) / 2, z),
			MARBLE_DARK
		)
		box(
			m,
			"Fascia",
			Vector3.new(EAST - WEST, 0.5, 3.7),
			CFrame.new(MID_X, BEAM_BOTTOM + 0.35, z),
			MARBLE,
			DECOR
		)
		box(
			m,
			"Moulding",
			Vector3.new(EAST - WEST, 0.3, 3.9),
			CFrame.new(MID_X, TOP - 0.45, z),
			MARBLE,
			DECOR
		)
	end

	-- beams across the ends of the skylight and across the two ends of the hall
	local sky = Layout.HallSkylight
	local between = (ROW_ZS[2] - ROW_ZS[1]) - 3.4
	for _, x in { sky.x0, sky.x1, 44, 128 } do
		box(
			m,
			"CrossBeam",
			Vector3.new(2, TOP - BEAM_BOTTOM, between),
			CFrame.new(x, (BEAM_BOTTOM + TOP) / 2, (ROW_ZS[1] + ROW_ZS[2]) / 2),
			MARBLE_DARK
		)
	end

	-- coffer beams from each column row out to the walls
	local northEnd, southEnd = ROW_ZS[1] - 1.7, ROW_ZS[2] + 1.7
	for _, x in COLUMN_XS do
		box(
			m,
			"Coffer",
			Vector3.new(1.6, 1.2, northEnd - NORTH),
			CFrame.new(x, TOP - 0.6, (NORTH + northEnd) / 2),
			MARBLE_DARK,
			DECOR
		)
		box(
			m,
			"Coffer",
			Vector3.new(1.6, 1.2, SOUTH - southEnd),
			CFrame.new(x, TOP - 0.6, (SOUTH + southEnd) / 2),
			MARBLE_DARK,
			DECOR
		)
	end

	-- flat pilasters on the long walls, opposite the columns (skipping doors and windows)
	local function pilaster(base: CFrame)
		local h = BEAM_BOTTOM - F
		box(m, "Pilaster", Vector3.new(2.4, h, 0.5), base * CFrame.new(0, h / 2, -0.25), MARBLE)
		box(m, "PilasterBase", Vector3.new(3, 1.2, 0.8), base * CFrame.new(0, 0.6, -0.4), MARBLE_DARK, DECOR)
		box(
			m,
			"PilasterCap",
			Vector3.new(3, 1, 0.8),
			base * CFrame.new(0, h - 0.45, -0.4),
			MARBLE_DARK,
			DECOR
		)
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
	local frame = Color3.fromRGB(232, 234, 238)
	local glass = Color3.fromRGB(170, 210, 235)
	local glassProps = { Material = Enum.Material.Glass, Transparency = 0.62, CastShadow = false }

	-- curb around the opening, lined inside so the edge looks finished from below
	for _, z in { sky.z0, sky.z1 } do
		local out = if z == sky.z0 then -1 else 1
		box(
			m,
			"Curb",
			Vector3.new(w + 2, curbTop - TOP - 0.15, 1),
			CFrame.new(midX, (TOP + 0.15 + curbTop) / 2, z + out * 0.5),
			C.Charcoal
		)
		box(
			m,
			"Lining",
			Vector3.new(w, curbTop - TOP, 0.1),
			CFrame.new(midX, (TOP + curbTop) / 2, z - out * 0.05),
			frame,
			DECOR
		)
	end
	for _, x in { sky.x0, sky.x1 } do
		local out = if x == sky.x0 then -1 else 1
		box(
			m,
			"Curb",
			Vector3.new(1, curbTop - TOP - 0.15, sky.z1 - sky.z0),
			CFrame.new(x + out * 0.5, (TOP + 0.15 + curbTop) / 2, midZ),
			C.Charcoal
		)
		box(
			m,
			"Lining",
			Vector3.new(0.1, curbTop - TOP, sky.z1 - sky.z0),
			CFrame.new(x - out * 0.05, (TOP + curbTop) / 2, midZ),
			frame,
			DECOR
		)
	end

	-- two sloping glass faces meeting at a ridge
	local slope = math.sqrt(half * half + rise * rise)
	local angle = math.atan2(rise, half)
	for _, side in { -1, 1 } do
		local tilt = CFrame.new(midX, curbTop + rise / 2, midZ + side * half / 2)
			* CFrame.Angles(side * angle, 0, 0)
		box(m, "Glass", Vector3.new(w, 0.2, slope), tilt, glass, glassProps)
		for i = 0, w / 8 do
			box(
				m,
				"Mullion",
				Vector3.new(0.35, 0.35, slope + 0.2),
				tilt * CFrame.new(-w / 2 + i * 8, 0.15, 0),
				frame,
				DECOR
			)
		end
		box(m, "Purlin", Vector3.new(w, 0.3, 0.3), tilt * CFrame.new(0, 0.15, 0), frame, DECOR)
		box(
			m,
			"Eave",
			Vector3.new(w + 0.6, 0.5, 0.5),
			CFrame.new(midX, curbTop + 0.1, midZ + side * half),
			frame,
			DECOR
		)
	end
	box(m, "Ridge", Vector3.new(w + 0.8, 0.6, 0.6), CFrame.new(midX, curbTop + rise + 0.1, midZ), frame)
	box(
		m,
		"RidgeCap",
		Vector3.new(w + 1.2, 0.2, 1),
		CFrame.new(midX, curbTop + rise + 0.45, midZ),
		C.Charcoal,
		DECOR
	)
	for _, x in { sky.x0, sky.x1 } do
		wedge(
			m,
			"Gable",
			Vector3.new(0.2, rise, half),
			CFrame.new(x, curbTop + rise / 2, midZ - half / 2),
			glass,
			glassProps
		)
		wedge(
			m,
			"Gable",
			Vector3.new(0.2, rise, half),
			CFrame.new(x, curbTop + rise / 2, midZ + half / 2) * FACE_SOUTH,
			glass,
			glassProps
		)
		box(
			m,
			"GablePost",
			Vector3.new(0.35, rise, 0.35),
			CFrame.new(x, curbTop + rise / 2, midZ),
			frame,
			DECOR
		)
	end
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
	box(m, "Mullion", Vector3.new(0.25, h, 0.35), CFrame.new(x, cy, z), C.WoodDark, DECOR)
	for i = 1, 3 do
		box(m, "Transom", Vector3.new(w, 0.25, 0.35), CFrame.new(x, bottom + i * h / 4, z), C.WoodDark, DECOR)
	end
	-- inside: marble sill. Outside: stone sill and a keystone over the head.
	box(m, "Sill", Vector3.new(w + 1.4, 0.35, 1), CFrame.new(x, bottom - 0.1, z - 0.9), MARBLE_DARK, DECOR)
	box(m, "OutsideSill", Vector3.new(w + 2, 0.5, 1), CFrame.new(x, bottom - 0.2, z + 0.9), STONE, DECOR)
	box(
		m,
		"Keystone",
		Vector3.new(1.2, 1.8, 0.7),
		CFrame.new(x, bottom + h + 0.85, z + 0.75),
		Color3.fromRGB(226, 214, 190),
		DECOR
	)
	box(m, "Hood", Vector3.new(w + 2.4, 0.5, 0.9), CFrame.new(x, bottom + h + 1.9, z + 0.85), STONE, DECOR)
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
			post(m, "StanchionFoot", 0.25, 1.2, CFrame.new(p), GOLD)
			post(m, "Stanchion", 3.2, 0.3, CFrame.new(p), GOLD, { Reflectance = 0.15 })
			ball(m, "StanchionTop", 0.5, CFrame.new(p + Vector3.new(0, 3.3, 0)), GOLD, DECOR)
			if prev then
				local a = prev + Vector3.new(0, 2.6, 0)
				local b = p + Vector3.new(0, 2.6, 0)
				cyl(
					m,
					"Rope",
					(b - a).Magnitude - 0.3,
					0.22,
					CFrame.lookAt((a + b) / 2, b) * ALONG_Z,
					VELVET,
					DECOR
				)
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
		CFrame.new(WEST, F + 15.6, CROSS_Z) * FACE_EAST,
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
			Color3.fromRGB(176, 52, 46)
		)
		box(
			m,
			"PushBar",
			Vector3.new(0.25, 0.3, leafWidth - 1.4),
			leaf * CFrame.new(-side * 0.28, -0.6, 0),
			C.Chrome,
			DECOR
		)
		box(
			m,
			"Kickplate",
			Vector3.new(0.34, 1, leafWidth - 0.2),
			leaf * CFrame.new(0, -(escape.height - 0.2) / 2 + 0.55, 0),
			C.Steel,
			DECOR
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
	-- steel rim around the opening
	for _, z in { h.z0, h.z1 } do
		box(m, "Rim", Vector3.new(w + 0.8, 0.12, 0.4), CFrame.new(cx, F + 0.02, z), C.Steel, DECOR)
	end
	for _, x in { h.x0, h.x1 } do
		box(
			m,
			"Rim",
			Vector3.new(0.4, 0.12, h.z1 - h.z0),
			CFrame.new(x, F + 0.02, (h.z0 + h.z1) / 2),
			C.Steel,
			DECOR
		)
	end
	-- the lid, swung up past upright on its hinge along the north edge
	local lid = CFrame.new(cx, F, h.z0) * CFrame.Angles(math.rad(-100), 0, 0) * CFrame.new(0, 0.2, w / 2)
	box(m, "Lid", Vector3.new(w - 0.2, 0.4, w - 0.2), lid, Color3.fromRGB(120, 126, 136), {
		Material = Enum.Material.DiamondPlate,
	})
	for i = -3, 3 do
		box(
			m,
			"LidStripe",
			Vector3.new(0.8, 0.05, w * 1.3),
			lid * CFrame.new(i * 1.15, -0.22, 0) * CFrame.Angles(0, math.rad(45), 0),
			C.Stripe,
			DECOR
		)
	end
	box(m, "LidEdge", Vector3.new(w, 0.5, 0.3), lid * CFrame.new(0, 0, w / 2 - 0.1), C.Stripe, DECOR)
	box(m, "LidHandle", Vector3.new(1.6, 0.4, 0.3), lid * CFrame.new(0, 0.4, w / 2 - 1), C.Charcoal, DECOR)
	for _, x in { -w / 3, w / 3 } do
		cyl(m, "Hinge", 0.8, 0.5, CFrame.new(cx + x, F + 0.1, h.z0 - 0.1), C.Charcoal, DECOR)
	end
	-- railings on the two sides
	for _, x in { h.x0 - 0.3, h.x1 + 0.3 } do
		Exhibits.railing(m, Vector3.new(x, 0, h.z0), Vector3.new(x, 0, h.z1), F, C.Stripe)
	end
	-- ladder down to the cellar floor, by the south edge (climb out to the south).
	-- Its rails stick up out of the hatch as grab handles; a truss length must be even.
	local ladderZ = h.z1 - 1.6
	local ladderHeight = math.floor((F + 3 - Layout.CELLAR_FLOOR) / 2) * 2
	Exhibits.ladder(m, CFrame.new(cx, Layout.CELLAR_FLOOR, ladderZ), ladderHeight)
	for _, x in { -0.9, 0.9 } do
		box(
			m,
			"GrabRailTop",
			Vector3.new(0.25, 0.25, 1.6),
			CFrame.new(cx + x, Layout.CELLAR_FLOOR + ladderHeight, ladderZ + 0.8),
			C.Steel,
			DECOR
		)
	end
	return m
end

---------------------------------------------------------------------------
-- Furniture: info desk, benches, palms, chandeliers, a wet-floor sign and a mop bucket
---------------------------------------------------------------------------
local function infoDesk(parent: Instance, base: CFrame)
	local m = Build.model(parent, "InfoDesk")
	box(m, "Body", Vector3.new(9, 3.4, 2.6), base * CFrame.new(0, 1.7, 0), C.WoodDark, {
		Material = Enum.Material.Wood,
	})
	box(m, "Top", Vector3.new(9.6, 0.3, 3.2), base * CFrame.new(0, 3.55, 0), MARBLE, {
		Material = Enum.Material.Marble,
	})
	box(m, "Kick", Vector3.new(8.6, 0.4, 2.2), base * CFrame.new(0, 0.2, 0.1), C.Black, DECOR)
	box(m, "Trim", Vector3.new(9.1, 0.25, 2.7), base * CFrame.new(0, 3.2, 0), GOLD, DECOR)
	local front =
		box(m, "FrontPanel", Vector3.new(7, 1.6, 0.1), base * CFrame.new(0, 2, -1.32), C.Navy, DECOR)
	Build.text(front, Enum.NormalId.Front, "INFORMATION", { color = C.Cheese })
	post(m, "Bell", 0.2, 0.7, base * CFrame.new(-3, 3.7, -0.7), GOLD, DECOR)
	ball(m, "BellDome", 0.6, base * CFrame.new(-3, 3.95, -0.7), GOLD, DECOR)
	for i = -1, 1 do
		box(
			m,
			"Brochure",
			Vector3.new(0.5, 0.9, 0.06),
			base * CFrame.new(2.8 + i * 0.6, 4.15, -0.8) * CFrame.Angles(math.rad(-14), 0, 0),
			if i == 0 then C.Cheese else C.Sky,
			DECOR
		)
	end
	box(m, "BrochureStand", Vector3.new(2, 0.5, 0.6), base * CFrame.new(2.8, 3.95, -0.7), C.WoodLight, DECOR)
	local note = box(
		m,
		"Note",
		Vector3.new(2.2, 1.4, 0.05),
		base * CFrame.new(-0.6, 4.4, -0.2) * CFrame.Angles(math.rad(-15), 0, 0),
		C.Cream,
		DECOR
	)
	Build.text(
		note,
		Enum.NormalId.Front,
		"LOST & FOUND:\n1 sock",
		{ color = C.Black, font = Enum.Font.PermanentMarker }
	)
	box(m, "Monitor", Vector3.new(2.2, 1.5, 0.2), base * CFrame.new(1.4, 4.6, 0.8), C.Charcoal, DECOR)
	box(m, "MonitorStand", Vector3.new(0.3, 0.8, 0.3), base * CFrame.new(1.4, 3.9, 0.9), C.Charcoal, DECOR)
	-- a chair behind the desk
	local chair = base * CFrame.new(0, 0, 2.6) * FACE_SOUTH
	box(m, "ChairSeat", Vector3.new(2, 0.4, 2), chair * CFrame.new(0, 2, 0), C.Navy)
	box(m, "ChairBack", Vector3.new(2, 2.2, 0.3), chair * CFrame.new(0, 3.2, 0.9), C.Navy, DECOR)
	post(m, "ChairPost", 1.8, 0.3, chair, C.Charcoal, DECOR)
	return m
end

local function wetFloorSign(parent: Instance, base: CFrame)
	local m = Build.model(parent, "WetFloorSign")
	for _, side in { -1, 1 } do
		local board = box(
			m,
			"Board",
			Vector3.new(1.6, 2.6, 0.1),
			base * CFrame.new(0, 1.25, side * 0.4) * CFrame.Angles(math.rad(side * 14), 0, 0),
			C.Stripe
		)
		Build.text(
			board,
			if side == -1 then Enum.NormalId.Front else Enum.NormalId.Back,
			"CAUTION\nWET FLOOR\n(cheese juice)",
			{ color = C.Black, font = Enum.Font.GothamBlack }
		)
	end
	return m
end

local function mopBucket(parent: Instance, base: CFrame)
	local m = Build.model(parent, "MopBucket")
	box(m, "Bucket", Vector3.new(1.8, 1.4, 1.4), base * CFrame.new(0, 0.9, 0), C.Stripe)
	box(
		m,
		"Water",
		Vector3.new(1.6, 0.1, 1.2),
		base * CFrame.new(0, 1.55, 0),
		Color3.fromRGB(150, 170, 120),
		DECOR
	)
	for _, x in { -0.7, 0.7 } do
		for _, z in { -0.5, 0.5 } do
			ball(m, "Wheel", 0.3, base * CFrame.new(x, 0.15, z), C.Black, DECOR)
		end
	end
	box(
		m,
		"MopHandle",
		Vector3.new(0.2, 5, 0.2),
		base * CFrame.new(0.3, 3.2, 0.1) * CFrame.Angles(0, 0, math.rad(-12)),
		C.WoodLight,
		DECOR
	)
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
			Vector2.new(37, -18),
			Vector2.new(134, -18),
			Vector2.new(AXIS_X, 4),
			Vector2.new(AXIS_X, -40),
			Vector2.new(68, -40),
			Vector2.new(68, 4),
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
