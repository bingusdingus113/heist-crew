--!strict
-- 8. The Tomb of Tutancamembert. An avenue of lotus columns and two mouse sphinxes lead to the
-- pharaoh's golden coffin on its steps, between obelisks and burning braziers under a painted sky.
-- Round the walls: the Great Pyramid of Cheeza, wall reliefs, canopic jars, a heap of treasure and
-- a mummy who was asleep until you came in.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)
local Wing = require(World.WingProps)

-- the sculpted models (tools/sculpt/props_tomb.py)
local Meshes = {
	Brazier = require(World.Meshes.Brazier) :: MeshKit.ModelData,
	CanopicJars = require(World.Meshes.CanopicJars) :: MeshKit.ModelData,
	CheesePyramid = require(World.Meshes.CheesePyramid) :: MeshKit.ModelData,
	LotusColumn = require(World.Meshes.LotusColumn) :: MeshKit.ModelData,
	MouseSphinx = require(World.Meshes.MouseSphinx) :: MeshKit.ModelData,
	MummyMouse = require(World.Meshes.MummyMouse) :: MeshKit.ModelData,
	Obelisk = require(World.Meshes.Obelisk) :: MeshKit.ModelData,
	PharaohCoffin = require(World.Meshes.PharaohCoffin) :: MeshKit.ModelData,
	ReliefProcession = require(World.Meshes.ReliefProcession) :: MeshKit.ModelData,
	ReliefWeighing = require(World.Meshes.ReliefWeighing) :: MeshKit.ModelData,
	StarCeiling = require(World.Meshes.StarCeiling) :: MeshKit.ModelData,
	TombDais = require(World.Meshes.TombDais) :: MeshKit.ModelData,
	TombPortal = require(World.Meshes.TombPortal) :: MeshKit.ModelData,
	TombTreasure = require(World.Meshes.TombTreasure) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, post = Build.box, Build.post
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
local F = Layout.FLOOR
local ROOM = Layout.Tomb
local TOP = F + ROOM.height
local D = Layout.Doors
local FIRE = Color3.fromRGB(255, 160, 70)
local SAND = Color3.fromRGB(224, 186, 126)

local Tomb = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local WEST, EAST = ROOM.x0 + 0.5, ROOM.x1 - 0.5
local NORTH, SOUTH = ROOM.z0 + 0.5, ROOM.z1 - 0.5
local AXIS = 178 -- the avenue's centre line, running north

---------------------------------------------------------------------------
-- Columns, painted sky, gateways
---------------------------------------------------------------------------
local function structure(parent: Instance)
	local m = Build.model(parent, "Structure")
	for _, x in { AXIS - 11, AXIS + 11 } do
		for i, z in { -56, -69, -83, -96 } do
			local spot = CFrame.new(x, F, z)
			post(m, "Column", 16, 2.8, spot, SAND, HIDDEN)
			MeshKit.place(m, Meshes.LotusColumn, spot * yaw(i * 45))
		end
	end
	-- the ceiling: night-blue panels between the beams, a sky of gold stars on them
	for _, x in { AXIS - 19, AXIS, AXIS + 19 } do
		local width = if x == AXIS then 19 else 13
		box(
			m,
			"Sky",
			Vector3.new(width, 0.12, 58.6),
			CFrame.new(x, TOP - 0.06, (ROOM.z0 + ROOM.z1) / 2),
			Color3.fromRGB(30, 48, 104),
			{ decor = true }
		)
		for i = 0, 4 do
			MeshKit.place(
				m,
				Meshes.StarCeiling,
				CFrame.new(x, TOP - 0.12, -100 + 12 * i) * yaw(90 * i),
				{ stretch = Vector3.new((width - 0.6) / 12, 1, 1), shadows = false }
			)
		end
	end
	for _, x in { AXIS - 11, AXIS + 11 } do
		box(
			m,
			"Beam",
			Vector3.new(2.6, 0.9, 58.8),
			CFrame.new(x, TOP - 0.45, (ROOM.z0 + ROOM.z1) / 2),
			SAND,
			{ Material = Enum.Material.Sandstone }
		)
	end

	-- temple gateways round the two doors
	local south, east = D.RotundaToTomb, D.TombToArmoury
	MeshKit.place(m, Meshes.TombPortal, CFrame.new(south.x, F, SOUTH), { shadows = false })
	MeshKit.place(m, Meshes.TombPortal, CFrame.new(EAST, F, east.z) * FACE_WEST, {
		stretch = Vector3.new(east.width / 10, east.height / 12, 1),
		shadows = false,
	})
end

---------------------------------------------------------------------------
-- The pharaoh, his guards and his fires
---------------------------------------------------------------------------
local function brazier(parent: Instance, spot: CFrame, bright: number)
	post(parent, "Brazier", 4.5, 2.4, spot, C.Wood, HIDDEN)
	MeshKit.place(parent, Meshes.Brazier, spot)
	Wing.glow(
		parent,
		MeshKit.at(Meshes.Brazier, "Flame", spot).Position + Vector3.new(0, 0.6, 0),
		FIRE,
		24,
		bright
	)
end

local function pharaoh(parent: Instance)
	local m = Build.model(parent, "Tutancamembert")
	local base = CFrame.new(AXIS, F, NORTH + 4.6) * FACE_SOUTH -- toward the visitors
	for i = 0, 2 do
		box(
			m,
			"Step",
			Vector3.new(15 - 1.5 * i, 0.5, 9 - 1.5 * i),
			base * CFrame.new(0, 0.25 + 0.5 * i, 0.75 * i),
			SAND,
			HIDDEN
		)
	end
	MeshKit.place(m, Meshes.TombDais, base)
	local coffin = base * CFrame.new(0, 1.5, 2)
	box(m, "Coffin", Vector3.new(4.6, 12, 3), coffin * CFrame.new(0, 6, 0), C.Cheese, HIDDEN)
	MeshKit.place(m, Meshes.PharaohCoffin, coffin)
	Exhibits.spot(m, (coffin * CFrame.new(0, 8, 0)).Position, Vector3.new(AXIS, TOP - 0.2, -90), nil, 4)
	for _, side in { -1, 1 } do
		local obelisk = CFrame.new(AXIS + side * 9.6, F, NORTH + 3)
		box(m, "Obelisk", Vector3.new(2.6, 12, 2.6), obelisk * CFrame.new(0, 6, 0), SAND, HIDDEN)
		MeshKit.place(m, Meshes.Obelisk, obelisk)
		brazier(m, CFrame.new(AXIS + side * 5.6, F, -92.6), 1.5)
		local sphinx = CFrame.new(AXIS + side * 6, F, -76) * FACE_SOUTH
		box(m, "Sphinx", Vector3.new(5, 1.3, 12), sphinx * CFrame.new(0, 0.65, 0), SAND, HIDDEN)
		box(m, "Sphinx", Vector3.new(3.6, 6, 8), sphinx * CFrame.new(0, 3.6, 1.2), SAND, HIDDEN)
		MeshKit.place(m, Meshes.MouseSphinx, sphinx)
	end
	-- ropes across the avenue before the steps
	local posts = {}
	for i = -1, 1 do
		local point = Vector3.new(AXIS + i * 3.8, F, -90.4)
		Exhibits.ropePost(m, CFrame.new(point))
		table.insert(posts, point)
	end
	Exhibits.rope(m, posts[1], posts[2])
	Exhibits.rope(m, posts[2], posts[3])
	Wing.lectern(
		m,
		CFrame.new(AXIS - 6.4, F, -87.6) * yaw(200),
		"TUTANCAMEMBERT\nThe boy king. Ruled for nine years\nand smelled for three thousand."
	)
end

---------------------------------------------------------------------------
-- Finds round the walls
---------------------------------------------------------------------------
local function finds(parent: Instance)
	local m = Build.model(parent, "Finds")
	-- the Great Pyramid of Cheeza, on the west side
	local pyramid = CFrame.new(159.2, F, -78) * FACE_EAST
	box(m, "Pyramid", Vector3.new(10.4, 3, 10.4), pyramid * CFrame.new(0, 1.5, 0), C.Cheese, HIDDEN)
	box(m, "Pyramid", Vector3.new(6.4, 4, 6.4), pyramid * CFrame.new(0, 5, 0), C.Cheese, HIDDEN)
	MeshKit.place(m, Meshes.CheesePyramid, pyramid)
	Wing.lectern(
		m,
		CFrame.new(166, F, -89) * yaw(-150),
		"GREAT PYRAMID OF CHEEZA\nBuilt by 20,000 mice.\nEaten by one."
	)
	-- canopic jars against the west wall
	local jars = CFrame.new(WEST + 1.6, F, -60) * FACE_EAST
	box(m, "Jars", Vector3.new(8.2, 4, 2.6), jars * CFrame.new(0, 2, 0), SAND, HIDDEN)
	MeshKit.place(m, Meshes.CanopicJars, jars)
	Wing.lectern(
		m,
		CFrame.new(WEST + 5.4, F, -53.6) * yaw(-60),
		"CANOPIC JARS\nContents: lungs, liver, stomach,\none olive."
	)
	-- grave goods in the north-east corner
	local treasure = CFrame.new(196.4, F, -99.2) * yaw(215)
	box(m, "Treasure", Vector3.new(9, 2, 5.4), treasure * CFrame.new(0, 1, 0.2), C.Cheese, HIDDEN)
	MeshKit.place(m, Meshes.TombTreasure, treasure, { scale = 1.25 })
	Wing.glow(m, treasure.Position + Vector3.new(-2, 5, 3), C.WarmLight, 16, 0.9)
	Wing.lectern(
		m,
		CFrame.new(189.8, F, -97.4) * yaw(100),
		"GRAVE GOODS\nGold, goblets, cheese and a duck.\nPlease stop counting the coins."
	)
	-- the mummy, by the east wall
	local mummy = CFrame.new(EAST - 1.4, F, -60) * FACE_WEST
	box(m, "Mummy", Vector3.new(4.8, 9.2, 2.6), mummy * CFrame.new(0, 4.6, 0.2), C.Wood, HIDDEN)
	box(m, "Lid", Vector3.new(2.6, 9, 2.4), mummy * CFrame.new(3.4, 4.5, -0.8), C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.MummyMouse, mummy)
	Wing.lectern(
		m,
		CFrame.new(EAST - 7.4, F, -53.8) * yaw(60),
		"UNKNOWN MUMMY\nAsleep since 1300 BC.\nPlease whisper."
	)

	-- painted reliefs on the walls
	local reliefs: { { model: MeshKit.ModelData, cf: CFrame } } = {
		{ model = Meshes.ReliefProcession, cf = CFrame.new(WEST, F + 3.4, -94) * FACE_EAST },
		{ model = Meshes.ReliefWeighing, cf = CFrame.new(WEST, F + 5.6, -61) * FACE_EAST },
		{ model = Meshes.ReliefProcession, cf = CFrame.new(EAST, F + 3.4, -90.4) * FACE_WEST },
		{ model = Meshes.ReliefWeighing, cf = CFrame.new(191, F + 3.4, SOUTH) },
	}
	for _, relief in reliefs do
		MeshKit.place(m, relief.model, relief.cf, { shadows = false })
	end
	for _, spot in { Vector3.new(157, F, -49), Vector3.new(200, F, -49), Vector3.new(157, F, -102) } do
		brazier(m, CFrame.new(spot), 1)
	end
	Exhibits.securityCamera(m, CFrame.new(WEST, F + 13, -68.5) * FACE_EAST, 0)
	Exhibits.securityCamera(m, CFrame.new(EAST, F + 13, -100) * FACE_WEST, 30)
	Props.wallSign(
		m,
		CFrame.new(EAST, F + 14.3, D.TombToArmoury.z) * FACE_WEST,
		Vector2.new(8, 1.3),
		"THE ARMOURY  ▶",
		C.RedDark,
		C.Cheese
	)
end

function Tomb.build(parent: Instance)
	local tomb = Build.model(parent, "Tomb")
	structure(tomb)
	pharaoh(tomb)
	finds(tomb)
	return tomb
end

return Tomb
