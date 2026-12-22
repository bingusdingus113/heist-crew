--!strict
-- 6. The Rotunda, the heart of the east wing. A bronze mouse carries a globe of cheese over a
-- basin of fondue, right under the glass eye of a starry dome. Two curved stairs climb round it
-- to a balcony; arches lead west to the Hall of Cheeses and east to the Hall of Giants, a door
-- under the landing to the Tomb, and the doors upstairs to the Modern Mould gallery and the
-- walkway over the giants.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)
local Shell = require(World.Shell)
local Wing = require(World.WingProps)

-- the sculpted models (tools/sculpt/props_rotunda.py, props_wing.py)
local Meshes = {
	CheeseAtlas = require(World.Meshes.CheeseAtlas) :: MeshKit.ModelData,
	ColumnGallery = require(World.Meshes.ColumnGallery) :: MeshKit.ModelData,
	ColumnRotunda = require(World.Meshes.ColumnRotunda) :: MeshKit.ModelData,
	NewelMouse = require(World.Meshes.NewelMouse) :: MeshKit.ModelData,
	RotundaBalcony = require(World.Meshes.RotundaBalcony) :: MeshKit.ModelData,
	RotundaDome = require(World.Meshes.RotundaDome) :: MeshKit.ModelData,
	RotundaDomeRoof = require(World.Meshes.RotundaDomeRoof) :: MeshKit.ModelData,
	RotundaLandingRail = require(World.Meshes.RotundaLandingRail) :: MeshKit.ModelData,
	RotundaMosaic = require(World.Meshes.RotundaMosaic) :: MeshKit.ModelData,
	RotundaRail = require(World.Meshes.RotundaRail) :: MeshKit.ModelData,
	RotundaStairEast = require(World.Meshes.RotundaStairEast) :: MeshKit.ModelData,
	RotundaStairWest = require(World.Meshes.RotundaStairWest) :: MeshKit.ModelData,
	WingDoors = require(World.Meshes.WingDoors) :: MeshKit.ModelData,
	WingWindow = require(World.Meshes.WingWindow) :: MeshKit.ModelData,
	WingWindowUpper = require(World.Meshes.WingWindowUpper) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, post = Build.box, Build.post
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
local HOLDER = { decor = true, Transparency = 1, CastShadow = false }
local F, U = Layout.FLOOR, Layout.UPPER
local ROOM = Layout.Rotunda
local TOP = F + ROOM.height
local WELL = Layout.Well
local STAIR = Layout.RotundaStair
local D = Layout.Doors

local Rotunda = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local WEST, EAST = ROOM.x0 + 0.5, ROOM.x1 - 0.5
local NORTH, SOUTH = ROOM.z0 + 0.5, ROOM.z1 - 0.5
local CENTRE = CFrame.new(WELL.x, F, WELL.z)

-- A spot `radius` from the well's middle at `degrees` (from east round to north), `y` above the
-- floor, its +X axis pointing outward.
local function around(radius: number, degrees: number, y: number): CFrame
	return CENTRE * CFrame.new(0, y, 0) * yaw(degrees) * CFrame.new(radius, 0, 0)
end

---------------------------------------------------------------------------
-- Dome, columns, balcony
---------------------------------------------------------------------------
local function structure(parent: Instance)
	local m = Build.model(parent, "Structure")
	local ceiling = CFrame.new(WELL.x, TOP, WELL.z)
	MeshKit.place(m, Meshes.RotundaDome, ceiling, { shadows = false })
	MeshKit.place(m, Meshes.RotundaDomeRoof, ceiling)
	-- moonlight through the eye of the dome, and the drum's windows glowing over the roofs
	local eye = box(
		m,
		"DomeEye",
		Vector3.new(2, 2, 0.1),
		MeshKit.at(Meshes.RotundaDome, "Eye", ceiling) * CFrame.new(0, 0, -1),
		C.White,
		HOLDER
	)
	local beam = Build.spotLight(eye, Enum.NormalId.Front, Color3.fromRGB(190, 210, 255), 60, 44, 3)
	beam.Shadows = true
	Wing.glow(m, Vector3.new(WELL.x, TOP + 9, WELL.z), C.WarmLight, 34, 0.9)

	-- twelve columns under the balcony and twelve more on it, holding up the dome
	for k = 0, 11 do
		local spot = around(24.2, 15 + 30 * k, 0)
		post(m, "Column", 16, 2.2, spot, C.Cream, HIDDEN)
		box(m, "ColumnBase", Vector3.new(2.7, 0.7, 2.7), spot * CFrame.new(0, 0.35, 0), C.Cream, HIDDEN)
		MeshKit.place(m, Meshes.ColumnRotunda, spot)
		local up = around(23.2, 15 + 30 * k, U - F) -- (standing in line with the balustrade)
		post(m, "Column", 11.8, 2.2, up, C.Cream, HIDDEN)
		MeshKit.place(m, Meshes.ColumnGallery, up)
	end

	-- the balcony: its sculpted floor, the invisible one you walk on, the landing, the railings
	MeshKit.place(m, Meshes.RotundaBalcony, CENTRE)
	Wing.roundDeck(m, { x0 = WEST, x1 = EAST, z0 = NORTH, z1 = SOUTH }, WELL, U)
	local half = 90 - STAIR.top
	for i = -2, 2 do
		local width = 2 * math.tan(math.rad(math.abs(half) / 5)) * WELL.radius + 0.2
		box(
			m,
			"Landing",
			Vector3.new(WELL.radius - STAIR.inner + 1, 1, width),
			around((WELL.radius + STAIR.inner + 1) / 2, 90 + i * math.abs(half) * 2 / 5, U - F - 0.5),
			C.Cream,
			HIDDEN
		)
	end
	local rail = Build.model(m, "Balustrade")
	local function guard(radius: number, degrees: number, arc: number)
		local length = 2 * radius * math.sin(math.rad(arc / 2)) + 0.3
		box(
			rail,
			"Guard",
			Vector3.new(0.5, 3.2, length),
			around(radius * math.cos(math.rad(arc / 2)), degrees + arc / 2, U - F + 1.6),
			C.Cream,
			HIDDEN
		)
	end
	for k = 0, 21 do
		local degrees = STAIR.top + 15 * k
		MeshKit.place(rail, Meshes.RotundaRail, CENTRE * CFrame.new(0, U - F, 0) * yaw(degrees), {
			shadows = false,
		})
		guard(WELL.radius + 0.4, degrees, 15)
	end
	MeshKit.place(rail, Meshes.RotundaLandingRail, CENTRE * CFrame.new(0, U - F, 0), { shadows = false })
	guard(STAIR.inner + 0.4, 180 - STAIR.top, 2 * STAIR.top - 180)
end

---------------------------------------------------------------------------
-- The curved stairs
---------------------------------------------------------------------------
local function stairs(parent: Instance)
	local m = Build.model(parent, "Stairs")
	local treads = STAIR.steps - 1
	local rise = (U - F) / STAIR.steps
	local middle = (STAIR.inner + STAIR.outer) / 2
	for _, spec in
		{
			{ model = Meshes.RotundaStairWest, mirror = false },
			{ model = Meshes.RotundaStairEast, mirror = true },
		}
	do
		local function angle(t: number): number
			local a = STAIR.foot + (STAIR.top - STAIR.foot) * t
			return if spec.mirror then 180 - a else a
		end
		for i = 1, treads do
			local depth = STAIR.outer * math.rad((STAIR.foot - STAIR.top) / treads)
			box(
				m,
				"Tread",
				Vector3.new(STAIR.outer - STAIR.inner, 1.6, depth),
				around(middle, angle((i - 0.5) / treads), i * rise - 0.8),
				C.Cream,
				HIDDEN
			)
		end
		-- something to lean on along both edges, two treads at a time
		for i = 1, treads, 2 do
			local t = i / treads
			for _, radius in { STAIR.inner + 0.2, STAIR.outer - 0.2 } do
				local length = radius * math.rad((STAIR.foot - STAIR.top) / treads * 2) + 0.1
				box(
					m,
					"Guard",
					Vector3.new(0.4, 5.2, length),
					around(radius, angle(t), (i + 0.5) * rise + 1.4),
					C.Cream,
					HIDDEN
				)
			end
		end
		MeshKit.place(m, spec.model, CENTRE)
		-- a gilded mouse holding up a lamp on each newel post
		for _, anchor in { "NewelInner", "NewelOuter" } do
			local spot = MeshKit.at(spec.model, anchor, CENTRE)
			box(m, "Newel", Vector3.new(1.1, 5, 1.1), spot * CFrame.new(0, -1.4, 0), C.TealDark, HIDDEN)
			MeshKit.place(m, Meshes.NewelMouse, spot, { shadows = false })
			local lamp =
				box(m, "Lamp", Vector3.new(0.4, 0.4, 0.4), spot * CFrame.new(0, 2.9, 0), C.WarmLight, HOLDER)
			if anchor == "NewelInner" then
				Build.pointLight(lamp, C.WarmLight, 24, 1.1)
			end
		end
	end
end

---------------------------------------------------------------------------
-- The centrepiece and the floor round it
---------------------------------------------------------------------------
local function centrepiece(parent: Instance)
	local m = Build.model(parent, "CheeseAtlas")
	MeshKit.place(m, Meshes.RotundaMosaic, CENTRE, { shadows = false })
	local facing = CENTRE * FACE_SOUTH -- toward the front doors
	post(m, "Basin", 1.75, 16.6, CENTRE, C.Cream, HIDDEN)
	post(m, "Pedestal", 5.1, 8, CENTRE, C.TealDark, HIDDEN)
	box(m, "Mouse", Vector3.new(4, 7, 5), CENTRE * CFrame.new(0, 8.6, 0), C.Wood, HIDDEN)
	Build.ball(m, "World", 9, CENTRE * CFrame.new(0, 16.4, 0), C.Cheese, HIDDEN)
	MeshKit.place(m, Meshes.CheeseAtlas, facing)
	Exhibits.writeOn(m, Meshes.CheeseAtlas, "Plaque", facing, "THE WORLD\n(it's a cheese)", {
		color = C.Black,
		font = Enum.Font.Merriweather,
	})
	Wing.glow(m, Vector3.new(WELL.x, F + 3.4, WELL.z + 6), Color3.fromRGB(255, 190, 80), 20, 0.9)
end

---------------------------------------------------------------------------
-- Doorways, windows and the front doors
---------------------------------------------------------------------------
local function openings(parent: Instance)
	local m = Build.model(parent, "Openings")
	local wall = Shell.Finish
	local west, east = D.HallToRotunda, D.RotundaToGiants
	Wing.archway(m, CFrame.new(west.x, F, west.z) * yaw(90), wall.Hall.color, wall.Rotunda.color)
	Wing.archway(m, CFrame.new(east.x, F, east.z) * yaw(90), wall.Rotunda.color, wall.Giants.color)
	local low, high = Layout.RotundaWindows, Layout.RotundaUpperWindows
	for _, x in low.xs do
		Wing.window(m, Meshes.WingWindow, CFrame.new(x, F + low.bottom, ROOM.z1), low.width, low.height)
	end
	for _, x in high.xs do
		Wing.window(
			m,
			Meshes.WingWindowUpper,
			CFrame.new(x, U + high.bottom, ROOM.z1),
			high.width,
			high.height
		)
	end
	-- the glass front doors, locked for the night
	local front = D.RotundaFront
	local base = CFrame.new(front.x, F, front.z) * FACE_SOUTH
	box(
		m,
		"FrontDoors",
		Vector3.new(front.width, front.height, 0.6),
		base * CFrame.new(0, 6, 0),
		C.Wood,
		HIDDEN
	)
	MeshKit.place(m, Meshes.WingDoors, base)
	Exhibits.writeOn(m, Meshes.WingDoors, "Name", base, "THE EAST WING", {
		color = Color3.fromRGB(120, 90, 50),
		font = Enum.Font.Merriweather,
	})
	Props.exitSign(m, CFrame.new(front.x, F + front.height + 0.9, SOUTH))
end

---------------------------------------------------------------------------
-- Pictures, signs, seats, plants, cameras and lamps
---------------------------------------------------------------------------
type Art = { cf: CFrame, size: Vector2, title: string, art: string, a: Color3, b: Color3 }

local function dressing(parent: Instance)
	local m = Build.model(parent, "Dressing")
	local rgb = Color3.fromRGB
	local arts: { Art } = {
		{
			cf = CFrame.new(WEST, F + 8.6, -35) * FACE_EAST,
			size = Vector2.new(7, 9),
			title = "THE MONA CHEESA",
			art = "🙂",
			a = rgb(60, 90, 60),
			b = rgb(200, 170, 110),
		},
		{
			cf = CFrame.new(EAST, F + 8.6, -35) * FACE_WEST,
			size = Vector2.new(7, 9),
			title = "MOUSE CROSSING THE ALPS",
			art = "🐁",
			a = rgb(120, 150, 190),
			b = rgb(170, 110, 70),
		},
		{
			cf = CFrame.new(WEST, F + 8.4, 0) * FACE_EAST,
			size = Vector2.new(8, 4),
			title = "WATER LILIES (AND ONE CRACKER)",
			art = "🪷🧀🪷",
			a = rgb(80, 130, 120),
			b = rgb(130, 170, 190),
		},
		{
			cf = CFrame.new(EAST, F + 8.4, 0) * FACE_WEST,
			size = Vector2.new(8, 4),
			title = "THE GREAT WAVE (OF FONDUE)",
			art = "🌊🫕",
			a = rgb(230, 220, 190),
			b = rgb(60, 90, 140),
		},
		-- and upstairs, round the balcony
		{
			cf = CFrame.new(WEST, U + 6.4, -18) * FACE_EAST,
			size = Vector2.new(6, 5),
			title = "NAPOLEON RUNNING LATE",
			art = "🐎",
			a = rgb(190, 90, 60),
			b = rgb(240, 210, 150),
		},
		{
			cf = CFrame.new(EAST, U + 6.4, -18) * FACE_WEST,
			size = Vector2.new(6, 5),
			title = "THE KISS (OF GARLIC)",
			art = "🧄",
			a = rgb(214, 170, 60),
			b = rgb(130, 80, 40),
		},
		{
			cf = CFrame.new(158, U + 6.4, NORTH) * FACE_SOUTH,
			size = Vector2.new(5, 6),
			title = "SELF-PORTRAIT WITH BANDAGED EAR",
			art = "🐭",
			a = rgb(70, 130, 120),
			b = rgb(200, 180, 90),
		},
		{
			cf = CFrame.new(186, U + 6.4, NORTH) * FACE_SOUTH,
			size = Vector2.new(5, 6),
			title = "CHEESEMAKER WITH A JUG",
			art = "🥛",
			a = rgb(80, 110, 160),
			b = rgb(230, 200, 130),
		},
	}
	for _, art in arts do
		Exhibits.painting(m, art.cf, art.size, art.title, art.art, art.a, art.b)
	end

	-- where each doorway goes
	local function sign(cf: CFrame, width: number, text: string, colour: Color3)
		Props.wallSign(m, cf, Vector2.new(width, 1.5), text, colour, C.Cheese)
	end
	local toHall, toGiants, toTomb = D.HallToRotunda, D.RotundaToGiants, D.RotundaToTomb
	sign(CFrame.new(WEST, F + 15.1, toHall.z) * FACE_EAST, 11, "◀  HALL OF CHEESES", C.Navy)
	sign(CFrame.new(EAST, F + 15.1, toGiants.z) * FACE_WEST, 11, "HALL OF GIANTS  ▶", C.TealDark)
	sign(CFrame.new(toTomb.x, F + 14.6, NORTH) * FACE_SOUTH, 13, "TOMB OF TUTANCAMEMBERT", C.RedDark)
	sign(CFrame.new(D.RotundaToMould.x, U + 11, NORTH) * FACE_SOUTH, 11, "MODERN MOULD", C.Black)
	sign(CFrame.new(EAST, U + 10.6, D.RotundaToWalk.z) * FACE_WEST, 6.4, "CAFÉ  ▶", C.Red)
	-- and one in the Hall of Cheeses, over the way here
	sign(CFrame.new(ROOM.x0 - 0.5, F + 16.4, toHall.z) * FACE_WEST, 12, "NEW!  THE EAST WING", C.RedDark)

	for _, spot in { { 212, 1 }, { 328, 2 } } do
		Exhibits.bench(m, around(17.6, spot[1], 0) * yaw(90))
	end
	for i, corner in
		{
			Vector3.new(144, F, -42.5),
			Vector3.new(200, F, -42.5),
			Vector3.new(144, F, 6.4),
			Vector3.new(200, F, 6.4),
			Vector3.new(143.5, U, 6.6),
			Vector3.new(200.5, U, 6.6),
			Vector3.new(143.5, U, -42.6),
		}
	do
		Exhibits.palm(m, CFrame.new(corner), 60 + i)
	end
	for _, x in { 154, 190 } do
		Exhibits.bench(m, CFrame.new(x, U, SOUTH - 1.8))
	end
	Exhibits.securityCamera(m, CFrame.new(WEST, F + 13.4, -44) * FACE_EAST, -35)
	Exhibits.securityCamera(m, CFrame.new(EAST, F + 13.4, 8) * FACE_WEST, -35)

	-- light under the balcony and along it
	for _, spot in
		{
			Vector3.new(144.5, F + 11, -18),
			Vector3.new(199.5, F + 11, -18),
			Vector3.new(172, F + 11, 6),
			Vector3.new(150, U + 9, -40),
			Vector3.new(194, U + 9, -40),
			Vector3.new(150, U + 9, 4),
			Vector3.new(194, U + 9, 4),
		}
	do
		Wing.glow(m, spot, C.WarmLight, 26, 0.75)
	end
end

function Rotunda.build(parent: Instance)
	local rotunda = Build.model(parent, "Rotunda")
	structure(rotunda)
	stairs(rotunda)
	centrepiece(rotunda)
	openings(rotunda)
	dressing(rotunda)
	return rotunda
end

return Rotunda
