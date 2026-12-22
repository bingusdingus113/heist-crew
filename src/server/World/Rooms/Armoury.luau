--!strict
-- 9. The Armoury of the Knights of the Round Cheese. The table itself stands in the middle, with
-- the sword Excalibrie stuck in it; mouse knights in plate guard every door, Sir Rindsworth
-- charges past on his hamster, and King Cheddar's throne and a loaded Trebucheese share the far
-- end, either side of a stained-glass window.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)
local Wing = require(World.WingProps)

-- the sculpted models (tools/sculpt/props_armoury.py)
local Meshes = {
	CandleWheel = require(World.Meshes.CandleWheel) :: MeshKit.ModelData,
	CheddarThrone = require(World.Meshes.CheddarThrone) :: MeshKit.ModelData,
	GothicChair = require(World.Meshes.GothicChair) :: MeshKit.ModelData,
	HammerBeam = require(World.Meshes.HammerBeam) :: MeshKit.ModelData,
	Jouster = require(World.Meshes.Jouster) :: MeshKit.ModelData,
	MouseKnight = require(World.Meshes.MouseKnight) :: MeshKit.ModelData,
	Pillory = require(World.Meshes.Pillory) :: MeshKit.ModelData,
	RoundCheeseTable = require(World.Meshes.RoundCheeseTable) :: MeshKit.ModelData,
	ShieldTrophy = require(World.Meshes.ShieldTrophy) :: MeshKit.ModelData,
	StainedGlass = require(World.Meshes.StainedGlass) :: MeshKit.ModelData,
	Trebucheese = require(World.Meshes.Trebucheese) :: MeshKit.ModelData,
	WeaponRack = require(World.Meshes.WeaponRack) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, post = Build.box, Build.post
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
local F = Layout.FLOOR
local ROOM = Layout.Armoury
local TOP = F + ROOM.height
local D = Layout.Doors

local Armoury = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local WEST, EAST = ROOM.x0 + 0.5, ROOM.x1 - 0.5
local NORTH, SOUTH = ROOM.z0 + 0.5, ROOM.z1 - 0.5
local MID = (ROOM.x0 + ROOM.x1) / 2

-- the knights' colours
local RED = Color3.fromRGB(178, 38, 46)
local BLUE = Color3.fromRGB(44, 76, 146)
local GREEN = Color3.fromRGB(46, 112, 72)
local PURPLE = Color3.fromRGB(104, 58, 138)
local BLACK = Color3.fromRGB(44, 44, 52)
local YELLOW = Color3.fromRGB(250, 206, 70)

---------------------------------------------------------------------------
-- Roof trusses, candle wheels, the window, the carpet
---------------------------------------------------------------------------
local function structure(parent: Instance)
	local m = Build.model(parent, "Structure")
	for _, z in { -53, -65, -87, -99 } do
		MeshKit.place(m, Meshes.HammerBeam, CFrame.new(MID, TOP, z), { shadows = false })
	end
	for _, spot in
		{ Vector2.new(217, -59), Vector2.new(237, -59), Vector2.new(214, -93), Vector2.new(240, -93) }
	do
		local ceiling = CFrame.new(spot.X, TOP, spot.Y)
		MeshKit.place(m, Meshes.CandleWheel, ceiling, { shadows = false })
		Wing.glow(
			m,
			MeshKit.at(Meshes.CandleWheel, "Light", ceiling).Position,
			Color3.fromRGB(255, 196, 120),
			28,
			1.1
		)
	end
	local window = Layout.ArmouryWindow
	Wing.window(
		m,
		Meshes.StainedGlass,
		CFrame.new(window.x, F + window.bottom, ROOM.z0) * FACE_SOUTH,
		window.width,
		window.height
	)
	-- moonlight through the coloured glass
	Wing.glow(m, Vector3.new(window.x, F + 9, NORTH + 4), Color3.fromRGB(150, 180, 255), 18, 0.8)

	-- a red runner from the door to the table, its gold edges
	local z0, z1 = -69, SOUTH - 0.4
	local middle, long = (z0 + z1) / 2, z1 - z0
	local x = D.GiantsToArmoury.x
	box(
		m,
		"Carpet",
		Vector3.new(5.4, 0.06, long),
		CFrame.new(x, F + 0.03, middle),
		Color3.fromRGB(140, 28, 36),
		{ Material = Enum.Material.Fabric, decor = true }
	)
	for _, side in { -1, 1 } do
		box(
			m,
			"CarpetEdge",
			Vector3.new(0.3, 0.07, long),
			CFrame.new(x + side * 2.4, F + 0.036, middle),
			C.Cheese,
			{ Material = Enum.Material.Fabric, decor = true }
		)
	end
end

---------------------------------------------------------------------------
-- The table and the knights
---------------------------------------------------------------------------
local function roundTable(parent: Instance)
	local m = Build.model(parent, "RoundTable")
	local base = CFrame.new(MID, F, -83.5) * FACE_SOUTH
	post(m, "Table", 3.1, 13.6, base, C.Cheese, HIDDEN)
	MeshKit.place(m, Meshes.RoundCheeseTable, base)
	Exhibits.writeOn(m, Meshes.RoundCheeseTable, "Plaque", base, "THE ROUND TABLE", {
		color = C.Black,
		font = Enum.Font.Merriweather,
	})
	for k = 0, 9 do
		local seat = base * yaw(36 * k + 18) * CFrame.new(0, 0, -9.1) * FACE_SOUTH
		box(m, "Chair", Vector3.new(2.4, 5, 2.3), seat * CFrame.new(0, 2.5, 0), C.Wood, HIDDEN)
		MeshKit.place(m, Meshes.GothicChair, seat, { shadows = false })
	end
	Exhibits.spot(m, base.Position + Vector3.new(0, 6, 0), Vector3.new(MID, TOP - 0.1, -76), nil, 4)
	Wing.lectern(
		m,
		CFrame.new(MID + 5.4, F, -70.4) * yaw(165),
		"EXCALIBRIE\nWhoever pulls it from the cheese\nmust also do the washing up."
	)
end

local function knights(parent: Instance)
	local m = Build.model(parent, "Knights")
	local guards: { { cf: CFrame, field: Color3, plume: Color3 } } = {
		{ cf = CFrame.new(D.GiantsToArmoury.x - 6.6, F, SOUTH - 2), field = RED, plume = RED },
		{ cf = CFrame.new(D.GiantsToArmoury.x + 6.6, F, SOUTH - 2), field = BLUE, plume = BLUE },
		{ cf = CFrame.new(WEST + 2, F, -69.6) * FACE_EAST, field = GREEN, plume = YELLOW },
		{ cf = CFrame.new(WEST + 2, F, -82.4) * FACE_EAST, field = PURPLE, plume = PURPLE },
		{ cf = CFrame.new(EAST - 2, F, -69.6) * FACE_WEST, field = BLACK, plume = RED },
		{ cf = CFrame.new(EAST - 2, F, -82.4) * FACE_WEST, field = BLUE, plume = YELLOW },
		{ cf = CFrame.new(MID - 7.6, F, NORTH + 2) * FACE_SOUTH, field = BLACK, plume = PURPLE },
		{ cf = CFrame.new(MID + 7.6, F, NORTH + 2) * FACE_SOUTH, field = RED, plume = GREEN },
	}
	for _, guard in guards do
		box(m, "Knight", Vector3.new(3.6, 9, 3), guard.cf * CFrame.new(0, 4.5, -0.2), C.Steel, HIDDEN)
		MeshKit.place(m, Meshes.MouseKnight, guard.cf, {
			colors = { Field = guard.field, Plume = guard.plume },
		})
	end

	-- Sir Rindsworth, charging the way in
	local rider = CFrame.new(214, F, -56.4) * yaw(-84)
	box(m, "Jouster", Vector3.new(5, 7, 10), rider * CFrame.new(0, 3.5, 0), C.Wood, HIDDEN)
	box(m, "Rider", Vector3.new(3, 4, 3), rider * CFrame.new(0, 8.4, 0.5), C.Steel, HIDDEN)
	MeshKit.place(m, Meshes.Jouster, rider)
	Wing.lectern(
		m,
		CFrame.new(209.6, F, -49.6) * yaw(200),
		"SIR RINDSWORTH THE ROUND\nand his war hamster, Gerald.\nUndefeated (nobody else entered)."
	)
end

---------------------------------------------------------------------------
-- Throne, trebuchet, stocks, racks and shields
---------------------------------------------------------------------------
local function finds(parent: Instance)
	local m = Build.model(parent, "Finds")
	local throne = CFrame.new(210.8, F, -98.6) * yaw(222)
	box(m, "ThroneBase", Vector3.new(8, 0.5, 6.8), throne * CFrame.new(0, 0.25, -0.3), C.Concrete, HIDDEN)
	box(m, "ThroneBase", Vector3.new(6.6, 0.5, 5.4), throne * CFrame.new(0, 0.75, 0.05), C.Concrete, HIDDEN)
	box(m, "Throne", Vector3.new(4, 8.6, 3.2), throne * CFrame.new(0, 5.2, 0.3), C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.CheddarThrone, throne)
	Wing.lectern(
		m,
		CFrame.new(216.6, F, -100.6) * yaw(200),
		"KING CHEDDAR'S THRONE\nMature. Extra mature.\nKeep off."
	)

	local engine = CFrame.new(243, F, -94.4) * yaw(188)
	box(m, "Trebuchet", Vector3.new(5.4, 2, 11.6), engine * CFrame.new(0, 1, 0), C.Wood, HIDDEN)
	box(m, "Trebuchet", Vector3.new(3.6, 10, 3.6), engine * CFrame.new(0, 6, 0), C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.Trebucheese, engine)
	Wing.lectern(
		m,
		CFrame.new(238.4, F, -87) * yaw(150),
		"THE TREBUCHEESE\nRange: 300 paces.\nSmell: 900 paces."
	)

	local stocks = CFrame.new(240.6, F, -54.6) * yaw(200)
	box(m, "Stocks", Vector3.new(5, 0.4, 3), stocks * CFrame.new(0, 0.2, 0), C.Wood, HIDDEN)
	box(m, "Stocks", Vector3.new(5, 2.2, 0.6), stocks * CFrame.new(0, 4.3, -0.3), C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.Pillory, stocks)
	Exhibits.writeOn(m, Meshes.Pillory, "Sign", stocks, "CHEESE THIEVES", {
		color = Color3.fromRGB(130, 36, 30),
		font = Enum.Font.Merriweather,
	})

	local rack = CFrame.new(EAST, F, -60.6) * FACE_WEST
	box(m, "Rack", Vector3.new(9, 6.4, 1.4), rack * CFrame.new(0, 3.2, -0.7), C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.WeaponRack, rack)

	local shields: { { cf: CFrame, field: Color3, chief: Color3 } } = {
		{ cf = CFrame.new(WEST, F + 10.4, -59) * FACE_EAST, field = BLUE, chief = YELLOW },
		{ cf = CFrame.new(WEST, F + 10.4, -93) * FACE_EAST, field = RED, chief = C.White },
		{ cf = CFrame.new(EAST, F + 11, -60.6) * FACE_WEST, field = GREEN, chief = YELLOW },
		{ cf = CFrame.new(EAST, F + 10.4, -93) * FACE_WEST, field = PURPLE, chief = C.White },
		{ cf = CFrame.new(211.6, F + 10.4, SOUTH), field = BLACK, chief = RED },
		{ cf = CFrame.new(242.4, F + 10.4, SOUTH), field = RED, chief = YELLOW },
	}
	for _, shield in shields do
		MeshKit.place(m, Meshes.ShieldTrophy, shield.cf, {
			colors = { Field = shield.field, Chief = shield.chief },
			shadows = false,
		})
	end
	for _, spec in { { -1, "COURAGE", RED }, { 1, "CRACKERS", BLUE } } do
		Exhibits.banner(
			m,
			CFrame.new(MID + (spec[1] :: number) * 13.4, F + 14.2, NORTH + 0.6) * FACE_SOUTH,
			3.4,
			8,
			spec[2] :: string,
			spec[3] :: Color3,
			C.Cheese
		)
	end
end

local function signs(parent: Instance)
	local m = Build.model(parent, "Signs")
	local function sign(cf: CFrame, width: number, text: string, colour: Color3)
		Props.wallSign(m, cf, Vector2.new(width, 1.3), text, colour, C.Cheese)
	end
	sign(CFrame.new(WEST, F + 12.3, D.TombToArmoury.z) * FACE_EAST, 8, "◀  THE TOMB", C.Navy)
	sign(CFrame.new(EAST, F + 12.3, D.ArmouryToMoon.z) * FACE_WEST, 8, "THE MOON  ▶", C.Navy)
	sign(CFrame.new(D.GiantsToArmoury.x, F + 12.3, SOUTH), 10, "HALL OF GIANTS", C.TealDark)
	Exhibits.securityCamera(m, CFrame.new(WEST, F + 13.4, -103) * FACE_EAST, -40)
	Exhibits.securityCamera(m, CFrame.new(EAST, F + 13.4, -49) * FACE_WEST, -40)
end

function Armoury.build(parent: Instance)
	local armoury = Build.model(parent, "Armoury")
	structure(armoury)
	roundTable(armoury)
	knights(armoury)
	finds(armoury)
	signs(armoury)
	return armoury
end

return Armoury
