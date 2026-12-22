--!strict
-- 7. The Hall of Giants. Gorgonzilla, a tyrannosaur that never let go of its cheese, prowls down
-- the middle under a glass roof; the Woolly Mousemoth stands on its ice floe by the way in, Mount
-- Fondue bubbles in the far corner and a Pterobrie hangs overhead. An iron walkway runs along the
-- north side at balcony height, with a stair down at the far end by the fire exit.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)
local Wing = require(World.WingProps)

-- the sculpted models (tools/sculpt/props_giants.py, props_wing.py, props_doors.py)
local Meshes = {
	DigSite = require(World.Meshes.DigSite) :: MeshKit.ModelData,
	DinoPrint = require(World.Meshes.DinoPrint) :: MeshKit.ModelData,
	EggNest = require(World.Meshes.EggNest) :: MeshKit.ModelData,
	EvolutionMural = require(World.Meshes.EvolutionMural) :: MeshKit.ModelData,
	FireExitLeafL = require(World.Meshes.FireExitLeafL) :: MeshKit.ModelData,
	FireExitLeafR = require(World.Meshes.FireExitLeafR) :: MeshKit.ModelData,
	FossilSlab = require(World.Meshes.FossilSlab) :: MeshKit.ModelData,
	GalleryColumn = require(World.Meshes.GalleryColumn) :: MeshKit.ModelData,
	GalleryStair = require(World.Meshes.GalleryStair) :: MeshKit.ModelData,
	GiantsArch = require(World.Meshes.GiantsArch) :: MeshKit.ModelData,
	GiantsPlinth = require(World.Meshes.GiantsPlinth) :: MeshKit.ModelData,
	GiantsWindow = require(World.Meshes.GiantsWindow) :: MeshKit.ModelData,
	Gorgonzilla = require(World.Meshes.Gorgonzilla) :: MeshKit.ModelData,
	IcePlinth = require(World.Meshes.IcePlinth) :: MeshKit.ModelData,
	MountFondue = require(World.Meshes.MountFondue) :: MeshKit.ModelData,
	Mousemoth = require(World.Meshes.Mousemoth) :: MeshKit.ModelData,
	PrehistoricFern = require(World.Meshes.PrehistoricFern) :: MeshKit.ModelData,
	Pterobrie = require(World.Meshes.Pterobrie) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, post = Build.box, Build.post
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
local F, U = Layout.FLOOR, Layout.UPPER
local ROOM = Layout.Giants
local TOP = F + ROOM.height
local WALK = Layout.GiantsWalk
local STAIR = Layout.GiantsStair
local D = Layout.Doors

local Giants = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local WEST, EAST = ROOM.x0 + 0.5, ROOM.x1 - 0.5
local NORTH, SOUTH = ROOM.z0 + 0.5, ROOM.z1 - 0.5

---------------------------------------------------------------------------
-- Glass roof, iron arches, great windows, lamps
---------------------------------------------------------------------------
local function structure(parent: Instance)
	local m = Build.model(parent, "Structure")
	Wing.lantern(m, Layout.GiantsSkylight, TOP)
	for _, x in { 212, 220, 236, 252, 268, 284, 292 } do
		MeshKit.place(m, Meshes.GiantsArch, CFrame.new(x, TOP, (ROOM.z0 + ROOM.z1) / 2), { shadows = false })
	end
	local windows = Layout.GiantsWindows
	for _, x in windows.xs do
		Wing.window(
			m,
			Meshes.GiantsWindow,
			CFrame.new(x, F + windows.bottom, ROOM.z1),
			windows.width,
			windows.height
		)
	end
	-- lamps down both sides of the skylight
	for _, spot in
		{
			Vector2.new(212, -30),
			Vector2.new(212, 4),
			Vector2.new(244, 5),
			Vector2.new(268, 5),
			Vector2.new(292, -4),
			Vector2.new(292, -30),
		}
	do
		Wing.globeLamp(m, Vector3.new(spot.X, TOP, spot.Y), 0.9, 38)
	end
	-- a low light under the walkway
	for _, x in { 214, 251, 286 } do
		Wing.glow(m, Vector3.new(x, F + 11, -41), C.WarmLight, 24, 0.7)
	end
end

---------------------------------------------------------------------------
-- The walkway along the north side, and its stair
---------------------------------------------------------------------------
local function walkway(parent: Instance)
	local m = Build.model(parent, "Walkway")
	local edge = WALK.z1
	-- its floor: boards on an iron edge (the slab itself is part of the room's shell)
	box(
		m,
		"Boards",
		Vector3.new(EAST - WEST, 1, edge - NORTH),
		CFrame.new((WEST + EAST) / 2, U - 0.5, (NORTH + edge) / 2),
		Color3.fromRGB(120, 80, 54),
		{ Material = Enum.Material.WoodPlanks }
	)
	for _, y in { U - 0.12, U - 1.05 } do
		box(
			m,
			"EdgeRail",
			Vector3.new(EAST - WEST, 0.16, 0.34),
			CFrame.new((WEST + EAST) / 2, y, edge + 0.05),
			Color3.fromRGB(40, 44, 54),
			{ decor = true }
		)
	end
	box(
		m,
		"EdgeWeb",
		Vector3.new(EAST - WEST, 0.9, 0.12),
		CFrame.new((WEST + EAST) / 2, U - 0.58, edge + 0.06),
		Color3.fromRGB(56, 62, 74),
		{ decor = true }
	)
	Wing.galleryRail(m, Vector3.new(WEST, U, edge - 0.2), Vector3.new(STAIR.x0, U, edge - 0.2))
	for _, x in { 212, 233.4, 243, 259, 285 } do
		local spot = CFrame.new(x, F, edge - 0.9)
		post(m, "Column", 15.4, 1.1, spot, C.Charcoal, HIDDEN)
		MeshKit.place(m, Meshes.GalleryColumn, spot)
	end

	-- the stair down at the east end, open underneath
	local wide = STAIR.x1 - STAIR.x0
	local top = CFrame.new((STAIR.x0 + STAIR.x1) / 2, U, edge)
	MeshKit.place(m, Meshes.GalleryStair, top)
	local treads = STAIR.steps - 1
	local run, rise = (STAIR.z1 - STAIR.z0) / treads, (U - F) / STAIR.steps
	for i = 1, treads do
		box(
			m,
			"Tread",
			Vector3.new(wide - 0.4, 0.6, run + 0.05),
			top * CFrame.new(0, -rise * i - 0.3, run * (i - 0.5)),
			C.WoodDark,
			HIDDEN
		)
	end
	local slope = math.atan2(rise * treads, STAIR.z1 - STAIR.z0)
	local length = (STAIR.z1 - STAIR.z0) / math.cos(slope)
	for _, side in { -1, 1 } do
		box(
			m,
			"Guard",
			Vector3.new(0.3, 3, length),
			top
				* CFrame.new(side * (wide / 2 - 0.17), -(U - F) / 2 + 1.2, (STAIR.z1 - STAIR.z0) / 2)
				* CFrame.Angles(slope, 0, 0),
			C.Charcoal,
			HIDDEN
		)
	end
end

---------------------------------------------------------------------------
-- The giants
---------------------------------------------------------------------------
-- Velvet ropes along a run of floor points.
local function ropeLine(parent: Instance, points: { Vector3 })
	for i, point in points do
		Exhibits.ropePost(parent, CFrame.new(point))
		if i > 1 then
			Exhibits.rope(parent, points[i - 1], point)
		end
	end
end

local function gorgonzilla(parent: Instance)
	local m = Build.model(parent, "Gorgonzilla")
	local base = CFrame.new(256, F, -16)
	box(m, "Plinth", Vector3.new(47, 1.1, 16.4), base * CFrame.new(0, 0.55, 0), C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.GiantsPlinth, base)
	local feet = base * CFrame.new(-1, 1.12, 0)
	MeshKit.place(m, Meshes.Gorgonzilla, feet)
	for _, leg in { Vector3.new(-1, 5, -1.8), Vector3.new(1.5, 5, 1.8) } do
		box(m, "Leg", Vector3.new(4, 10, 2.4), feet * CFrame.new(leg), C.Cream, HIDDEN)
	end
	box(m, "Ribs", Vector3.new(11, 7, 6), feet * CFrame.new(-4, 11.5, 0), C.Cream, HIDDEN)
	box(m, "Skull", Vector3.new(8, 5, 5), feet * CFrame.new(-17.5, 18, -1.8), C.Cream, HIDDEN)
	Exhibits.spot(m, (feet * CFrame.new(-16, 17, -1)).Position, Vector3.new(228, TOP - 7, 2), nil, 3)
	Exhibits.spot(m, (feet * CFrame.new(4, 9, 0)).Position, Vector3.new(262, TOP - 7, 2), nil, 3)
	-- roped off at the head end, where the teeth are
	local x, z = base.X - 26, base.Z
	ropeLine(m, {
		Vector3.new(x + 7, F, z - 10.6),
		Vector3.new(x, F, z - 7.4),
		Vector3.new(x, F, z),
		Vector3.new(x, F, z + 7.4),
		Vector3.new(x + 7, F, z + 10.6),
	})
	Wing.lectern(
		m,
		CFrame.new(x - 0.6, F, z + 10.4) * yaw(110),
		"GORGONZILLA\n66 million years old.\nStill hasn't dropped the cheese."
	)
	Wing.lectern(
		m,
		base * CFrame.new(6, 0, 10.6) * FACE_SOUTH,
		"TINY ARMS, BIG FORK\nScientists are baffled."
	)
	-- painted claw prints lead in from the Rotunda
	for i = 0, 3 do
		local side = if i % 2 == 0 then -1.5 else 1.5
		MeshKit.place(
			m,
			Meshes.DinoPrint,
			CFrame.new(208.5 + i * 4.4, F + 0.005, -18 + side) * yaw(-90 + side * 5),
			{ shadows = false }
		)
	end
end

local function mousemoth(parent: Instance)
	local m = Build.model(parent, "Mousemoth")
	local base = CFrame.new(217.5, F, -2.5) * yaw(40)
	box(m, "Floe", Vector3.new(10.4, 0.95, 18.2), base * CFrame.new(0, 0.47, 0), C.White, HIDDEN)
	MeshKit.place(m, Meshes.IcePlinth, base, { scale = 0.86 })
	local feet = base * CFrame.new(0, 0.86, 2.2)
	MeshKit.place(m, Meshes.Mousemoth, feet)
	box(m, "Body", Vector3.new(6.6, 11, 9.4), feet * CFrame.new(0, 5.5, 1.2), C.Wood, HIDDEN)
	box(m, "Head", Vector3.new(4.6, 12, 4), feet * CFrame.new(0, 6, -4.4), C.Wood, HIDDEN)
	Exhibits.spot(
		m,
		(feet * CFrame.new(0, 9, -5)).Position,
		Vector3.new(209, TOP - 7, -12),
		Color3.fromRGB(200, 224, 255),
		3
	)
	Wing.lectern(
		m,
		CFrame.new(206.8, F, -9.6) * yaw(15),
		"THE WOOLLY MOUSEMOTH\nHalf mouse, half mammoth,\nall hungry. Extinct since lunch."
	)
end

local function fondue(parent: Instance)
	local m = Build.model(parent, "MountFondue")
	local base = CFrame.new(282.6, F, 1.8) * yaw(200)
	post(m, "Cone", 4, 11.4, base, C.Charcoal, HIDDEN)
	post(m, "Cone", 10.5, 6, base, C.Charcoal, HIDDEN)
	MeshKit.place(m, Meshes.MountFondue, base)
	local crater = MeshKit.at(Meshes.MountFondue, "Glow", base).Position
	Wing.glow(m, crater, Color3.fromRGB(255, 176, 60), 26, 1.6)
	Wing.glow(m, base.Position + Vector3.new(-6, 2.5, -5), Color3.fromRGB(255, 176, 60), 14, 0.8)
	Wing.lectern(
		m,
		CFrame.new(274.4, F, -4.2) * yaw(45),
		"MOUNT FONDUE\nLast erupted: 6:15.\nPlease do not dip."
	)
end

local function pterobrie(parent: Instance)
	local m = Build.model(parent, "Pterobrie")
	local base = CFrame.new(281, F + 21.5, -21) * CFrame.Angles(0, math.rad(70), math.rad(-9))
	MeshKit.place(m, Meshes.Pterobrie, base)
end

---------------------------------------------------------------------------
-- Smaller finds along the walls
---------------------------------------------------------------------------
local function finds(parent: Instance)
	local m = Build.model(parent, "Finds")
	-- the dig, under the walkway between the two doors
	local dig = CFrame.new(251, F, -41) * FACE_SOUTH
	box(m, "Tray", Vector3.new(14, 1.3, 8), dig * CFrame.new(0, 0.65, 0), C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.DigSite, dig)
	Wing.lectern(
		m,
		CFrame.new(254.6, F, -35.4) * yaw(170),
		"WORK IN PROGRESS\nWe have found a rib, a rib\nand another rib."
	)
	for _, x in { 238.2, 264.6 } do
		local slab = CFrame.new(x, F, -43.4) * FACE_SOUTH
		box(m, "Slab", Vector3.new(7.4, 8, 2.6), slab * CFrame.new(0, 4, 0.4), C.Charcoal, HIDDEN)
		MeshKit.place(m, Meshes.FossilSlab, slab)
	end
	-- the nest by the windows
	local nest = CFrame.new(259, F, 4) * yaw(20)
	post(m, "Nest", 1.6, 6.8, nest, C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.EggNest, nest)
	Wing.lectern(
		m,
		CFrame.new(253.6, F, 0.4) * yaw(45),
		"NEST OF EGGS\nOne of these is a cheese.\nDo not guess."
	)
	for i, spot in
		{
			Vector3.new(207.4, F, 6.6),
			Vector3.new(231, F, 6.4),
			Vector3.new(243, F, 6.8),
			Vector3.new(268.4, F, 6.8),
			Vector3.new(289.6, F, -30),
			Vector3.new(207.6, F, -42.6),
			Vector3.new(286, F, -42.4),
		}
	do
		post(m, "Fern", 1.8, 1.6, CFrame.new(spot), C.Wood, HIDDEN)
		MeshKit.place(m, Meshes.PrehistoricFern, CFrame.new(spot) * yaw(i * 53), {
			scale = 0.86 + 0.09 * (i % 4),
		})
	end
	for _, x in { 236, 248 } do
		Exhibits.bench(m, CFrame.new(x, F, 1.4))
	end
end

---------------------------------------------------------------------------
-- Doors, signs, banners, cameras
---------------------------------------------------------------------------
local function dressing(parent: Instance)
	local m = Build.model(parent, "Dressing")
	local rgb = Color3.fromRGB
	-- the fire exit onto the east path, shut (the sculpted leaves are made for a 10 by 11 doorway)
	local exit = D.GiantsExit
	local height = exit.height - 0.2
	for _, side in { -1, 1 } do
		local width = exit.width / 2 - 0.2
		local leaf = CFrame.new(exit.x, F + height / 2, exit.z)
			* FACE_WEST
			* CFrame.new(side * width / 2, 0, 0)
		box(m, "ExitLeaf", Vector3.new(width, height, 0.3), leaf, rgb(176, 52, 46), HIDDEN)
		MeshKit.place(m, if side < 0 then Meshes.FireExitLeafL else Meshes.FireExitLeafR, leaf)
	end
	Props.exitSign(m, CFrame.new(EAST, F + exit.height + 1.4, exit.z) * FACE_WEST)

	local function sign(cf: CFrame, width: number, text: string, colour: Color3)
		Props.wallSign(m, cf, Vector2.new(width, 1.5), text, colour, C.Cheese)
	end
	sign(CFrame.new(WEST, F + 15.1, D.RotundaToGiants.z) * FACE_EAST, 10, "◀  THE ROTUNDA", C.Navy)
	sign(CFrame.new(D.GiantsToArmoury.x, F + 12.2, NORTH) * FACE_SOUTH, 9, "THE ARMOURY", C.RedDark)
	sign(CFrame.new(D.GiantsToMoon.x, F + 14.2, NORTH) * FACE_SOUTH, 13, "THE MOON (IT'S CHEESE)", C.Navy)
	sign(CFrame.new(D.WalkToCafe.x, U + 10.7, NORTH) * FACE_SOUTH, 7, "CAFÉ", C.Red)
	sign(CFrame.new(WEST, U + 10.7, D.RotundaToWalk.z) * FACE_EAST, 6.4, "◀  BALCONY", C.Navy)
	MeshKit.place(m, Meshes.EvolutionMural, CFrame.new(WEST, F + 9.2, -34.4) * FACE_EAST)
	Props.wallSign(
		m,
		CFrame.new(WEST, F + 7, -4) * FACE_EAST,
		Vector2.new(6, 3.4),
		"DO NOT FEED\nTHE DINOSAUR\n(it's working on something)",
		C.Cheese,
		C.Black
	)
	Props.wallSign(
		m,
		CFrame.new(EAST, F + 6, -4.6) * FACE_WEST,
		Vector2.new(3, 4),
		"YOU MUST BE\nTHIS TALL\nTO BE EATEN",
		C.Red,
		C.White
	)

	-- banners down the piers between the great windows
	local banners = {
		{ 220, "BIG", rgb(150, 40, 48) },
		{ 236, "OLD", rgb(40, 92, 88) },
		{ 252, "BONY", rgb(150, 40, 48) },
		{ 268, "HUNGRY", rgb(40, 92, 88) },
		{ 284, "CHEESY", rgb(150, 40, 48) },
	}
	for _, spec in banners do
		Exhibits.banner(
			m,
			CFrame.new(spec[1] :: number, F + 19, SOUTH - 0.5),
			3.4,
			8,
			spec[2] :: string,
			spec[3] :: Color3,
			C.Cheese
		)
	end
	Exhibits.securityCamera(m, CFrame.new(WEST, F + 14, 6) * FACE_EAST, 35)
	Exhibits.securityCamera(m, CFrame.new(EAST, F + 14, -10) * FACE_WEST, 20)
	Exhibits.securityCamera(m, CFrame.new(251, U + 8, NORTH) * FACE_SOUTH, 0)
	-- posters along the walkway
	Props.poster(
		m,
		CFrame.new(214, U + 5.4, NORTH) * FACE_SOUTH,
		Vector2.new(4, 5.4),
		"THE LOST\nDELI\n🦕🥪",
		rgb(240, 226, 190),
		rgb(60, 90, 70)
	)
	Props.poster(
		m,
		CFrame.new(241, U + 5.4, NORTH) * FACE_SOUTH,
		Vector2.new(4, 5.4),
		"WHAT KILLED\nTHE GIANTS?\n☄️🧀\n(LACTOSE)",
		rgb(44, 48, 72),
		C.Cheese
	)
	Props.poster(
		m,
		CFrame.new(290, U + 5.4, NORTH) * FACE_SOUTH,
		Vector2.new(4, 5.4),
		"MIND THE\nPTEROBRIE\n🦴",
		rgb(190, 70, 50),
		C.White
	)
end

function Giants.build(parent: Instance)
	local giants = Build.model(parent, "HallOfGiants")
	structure(giants)
	walkway(giants)
	gorgonzilla(giants)
	mousemoth(giants)
	fondue(giants)
	pterobrie(giants)
	finds(giants)
	dressing(giants)
	return giants
end

return Giants
