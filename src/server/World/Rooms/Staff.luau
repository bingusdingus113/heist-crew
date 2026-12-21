--!strict
-- 7. The staff wing, behind the Hall: a corridor from the Hall to the back door (the back
-- entrance, propped open with a cheese), the break room, the guards' locker room, the curator's
-- office (with a museum map on the wall) and a storage room.

local World = script.Parent.Parent
local Arch = require(World.Arch)
local Build = require(World.Build)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)
local Shell = require(World.Shell)
local Exhibits = require(World.ExhibitProps)

-- sculpted models (tools/sculpt/props_staff.py)
local Meshes = {
	BackDoorLeaf = require(World.Meshes.BackDoorLeaf) :: MeshKit.ModelData,
	BirthdayCake = require(World.Meshes.BirthdayCake) :: MeshKit.ModelData,
	BreakChair = require(World.Meshes.BreakChair) :: MeshKit.ModelData,
	BreakTable = require(World.Meshes.BreakTable) :: MeshKit.ModelData,
	CheeseMug = require(World.Meshes.CheeseMug) :: MeshKit.ModelData,
	CheeseWedge = require(World.Meshes.CheeseWedge) :: MeshKit.ModelData,
	CoatStand = require(World.Meshes.CoatStand) :: MeshKit.ModelData,
	CoffeeMaker = require(World.Meshes.CoffeeMaker) :: MeshKit.ModelData,
	CorkBoard = require(World.Meshes.CorkBoard) :: MeshKit.ModelData,
	DoorLeaf = require(World.Meshes.DoorLeaf) :: MeshKit.ModelData,
	Extinguisher = require(World.Meshes.Extinguisher) :: MeshKit.ModelData,
	Fridge = require(World.Meshes.Fridge) :: MeshKit.ModelData,
	Kitchenette = require(World.Meshes.Kitchenette) :: MeshKit.ModelData,
	Microwave = require(World.Meshes.Microwave) :: MeshKit.ModelData,
	SlatBench5 = require(World.Meshes.SlatBench5) :: MeshKit.ModelData,
	Sofa = require(World.Meshes.Sofa) :: MeshKit.ModelData,
	SwingDoor = require(World.Meshes.SwingDoor) :: MeshKit.ModelData,
	TimeClock = require(World.Meshes.TimeClock) :: MeshKit.ModelData,
	VendingMachine = require(World.Meshes.VendingMachine) :: MeshKit.ModelData,
	WallClock = require(World.Meshes.WallClock) :: MeshKit.ModelData,
	WallTV = require(World.Meshes.WallTV) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, wedge, cyl, ball, post = Build.box, Build.wedge, Build.cylinder, Build.ball, Build.post
local ALONG_Z = Build.ALONG_Z
local DECOR = { decor = true }
-- invisible stand-ins that give a sculpted model its collisions
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
-- an invisible spot to hang a light or a label on
local SPOT = { decor = true, Transparency = 1, CastShadow = false }
local F = Layout.FLOOR
local ROOM = Layout.Staff
local TOP = F + ROOM.height

local Staff = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local function v(x: number, z: number): Vector3
	return Vector3.new(x, 0, z)
end
local EAST_DIR, WEST_DIR, SOUTH_DIR = v(1, 0), v(-1, 0), v(0, 1)

-- Inside faces of the wing's outer walls
local WEST, EAST = ROOM.x0 + 0.5, ROOM.x1
local NORTH, SOUTH = ROOM.z0 + 0.5, ROOM.z1 - 0.5

-- Partitions
local CORRIDOR_W, CORRIDOR_E = 54, 64 -- corridor walls (x)
local BREAK_Z = -66 -- break room | locker room
local OFFICE_Z = -64 -- office | storage
local PART = 0.6 -- partition thickness

local PANEL = Color3.fromRGB(236, 242, 255)
local METAL = Color3.fromRGB(120, 132, 150)

---------------------------------------------------------------------------
-- Shared bits
---------------------------------------------------------------------------
local function panelLight(parent: Instance, x: number, z: number, on: boolean)
	box(parent, "PanelTrim", Vector3.new(4.6, 0.12, 2.6), CFrame.new(x, TOP - 0.06, z), C.Chrome, DECOR)
	local panel = box(
		parent,
		"LightPanel",
		Vector3.new(4, 0.14, 2),
		CFrame.new(x, TOP - 0.1, z),
		if on then PANEL else C.ConcreteLight,
		{
			decor = true,
			Material = if on then Enum.Material.Neon else Enum.Material.SmoothPlastic,
		}
	)
	if on then
		local light = Instance.new("SurfaceLight")
		light.Face = Enum.NormalId.Bottom
		light.Color = PANEL
		light.Range = 16
		light.Angle = 120
		light.Brightness = 0.55
		light.Parent = panel
	end
end

-- A door leaf standing open: hinged at `hinge` (floor level) and reaching out along `dir`.
-- The sculpted leaf is 4.8 x 8.4; `colour` paints it.
local function openLeaf(
	parent: Instance,
	hinge: Vector3,
	dir: Vector3,
	width: number,
	height: number,
	colour: Color3
)
	local centre = hinge + dir * (width / 2) + Vector3.new(0, height / 2, 0)
	box(
		parent,
		"DoorLeaf",
		Vector3.new(0.3, height, width),
		CFrame.lookAt(centre, centre + dir),
		colour,
		HIDDEN
	)
	MeshKit.place(parent, Meshes.DoorLeaf, CFrame.lookAt(hinge, hinge + dir), { colors = { Leaf = colour } })
end

-- Words that glow on a screen or display, whatever the room's light.
local function glowing(board: Part)
	local gui = board:FindFirstChildOfClass("SurfaceGui")
	if gui then
		gui.LightInfluence = 0
	end
end

local function clock(parent: Instance, base: CFrame)
	MeshKit.place(parent, Meshes.WallClock, base)
end

local function extinguisher(parent: Instance, base: CFrame)
	local m = Build.model(parent, "Extinguisher")
	MeshKit.place(m, Meshes.Extinguisher, base)
	Exhibits.writeOn(
		m,
		Meshes.Extinguisher,
		"Sign",
		base,
		"FIRE",
		{ color = C.White, font = Enum.Font.GothamBlack }
	)
	return m
end

-- A teal stacking chair, its back toward +Z.
local function breakChair(parent: Instance, base: CFrame)
	box(parent, "Seat", Vector3.new(1.8, 0.3, 1.8), base * CFrame.new(0, 1.95, 0), C.Teal, HIDDEN)
	MeshKit.place(parent, Meshes.BreakChair, base)
end

local function chair(parent: Instance, base: CFrame, colour: Color3)
	box(parent, "Seat", Vector3.new(1.8, 0.3, 1.8), base * CFrame.new(0, 2, 0), colour)
	box(parent, "Back", Vector3.new(1.8, 2, 0.25), base * CFrame.new(0, 3.1, 0.8), colour, DECOR)
	for _, x in { -0.75, 0.75 } do
		for _, z in { -0.75, 0.75 } do
			box(parent, "Leg", Vector3.new(0.2, 1.9, 0.2), base * CFrame.new(x, 0.95, z), C.Charcoal, DECOR)
		end
	end
end

---------------------------------------------------------------------------
-- Partition walls with doorways
---------------------------------------------------------------------------
local function partitions(parent: Instance)
	local m = Build.model(parent, "Partitions")
	local fin = Shell.Finish.Staff
	local doorH = 8.5
	-- corridor west wall: doors into the break room and the locker room
	Arch.wall(m, v(CORRIDOR_W, SOUTH), v(CORRIDOR_W, NORTH), EAST_DIR, F, ROOM.height, PART, fin, fin, {
		{ at = SOUTH - -56, width = 5, height = doorH },
		{ at = SOUTH - -74, width = 5, height = doorH },
	}, { ext0 = 0, ext1 = 0 })
	-- corridor east wall: doors into the office and the storage room
	Arch.wall(m, v(CORRIDOR_E, SOUTH), v(CORRIDOR_E, NORTH), WEST_DIR, F, ROOM.height, PART, fin, fin, {
		{ at = SOUTH - -52, width = 5, height = doorH },
		{ at = SOUTH - -74, width = 5, height = doorH },
	}, { ext0 = 0, ext1 = 0 })
	Arch.wall(
		m,
		v(WEST, BREAK_Z),
		v(CORRIDOR_W - PART / 2, BREAK_Z),
		SOUTH_DIR,
		F,
		ROOM.height,
		PART,
		fin,
		fin,
		nil,
		{
			ext0 = 0,
			ext1 = 0,
		}
	)
	Arch.wall(
		m,
		v(CORRIDOR_E + PART / 2, OFFICE_Z),
		v(EAST, OFFICE_Z),
		SOUTH_DIR,
		F,
		ROOM.height,
		PART,
		fin,
		fin,
		nil,
		{
			ext0 = 0,
			ext1 = 0,
		}
	)
	-- door leaves standing open into the rooms
	openLeaf(m, Vector3.new(CORRIDOR_W - 0.45, F, -58.4), WEST_DIR, 4.8, doorH - 0.1, C.WoodLight)
	openLeaf(m, Vector3.new(CORRIDOR_W - 0.45, F, -76.4), WEST_DIR, 4.8, doorH - 0.1, C.WoodLight)
	openLeaf(m, Vector3.new(CORRIDOR_E + 0.45, F, -54.4), EAST_DIR, 4.8, doorH - 0.1, C.WoodDark)
	openLeaf(m, Vector3.new(CORRIDOR_E + 0.45, F, -76.4), EAST_DIR, 4.8, doorH - 0.1, C.WoodLight)
	-- door signs
	for _, spec in
		{
			{ x = CORRIDOR_W, z = -56, face = FACE_EAST, text = "BREAK ROOM" },
			{ x = CORRIDOR_W, z = -74, face = FACE_EAST, text = "LOCKERS" },
			{ x = CORRIDOR_E, z = -52, face = FACE_WEST, text = "CURATOR" },
			{ x = CORRIDOR_E, z = -74, face = FACE_WEST, text = "STORAGE" },
		}
	do
		local offset = if spec.face == FACE_EAST then PART / 2 else -PART / 2
		Props.wallSign(
			m,
			CFrame.new(spec.x + offset, F + doorH + 1.6, spec.z) * spec.face,
			Vector2.new(4.4, 1),
			spec.text,
			C.Navy,
			C.White
		)
	end
	return m
end

---------------------------------------------------------------------------
-- Corridor and the back door
---------------------------------------------------------------------------
local function corridor(parent: Instance)
	local m = Build.model(parent, "StaffCorridor")
	local x0, x1 = CORRIDOR_W + PART / 2, CORRIDOR_E - PART / 2
	local cx = (x0 + x1) / 2

	-- the swing doors from the Hall, both pushed open
	local hallDoor = Layout.Doors.HallToStaff
	for _, side in { -1, 1 } do
		local hingeX = hallDoor.x + side * hallDoor.width / 2
		local leaf = CFrame.new(hingeX - side * 0.45, F + 4.6, SOUTH - 2.1) * yaw(side * 8)
		box(m, "SwingDoor", Vector3.new(0.3, 9, 3.8), leaf, Color3.fromRGB(150, 160, 176), HIDDEN)
		MeshKit.place(m, Meshes.SwingDoor, leaf)
	end

	-- the back door, propped open on the alley with a wedge of cheese
	local back = Layout.Doors.StaffBack
	local hinge = Vector3.new(back.x - back.width / 2 + 0.2, F, ROOM.z0 - 0.6)
	local swing = Vector3.new(math.cos(math.rad(70)), 0, -math.sin(math.rad(70)))
	local leafWidth, leafHeight = back.width - 0.4, back.height - 0.2
	local leafMid = hinge + swing * (leafWidth / 2) + Vector3.new(0, leafHeight / 2, 0)
	box(
		m,
		"BackDoor",
		Vector3.new(0.3, leafHeight, leafWidth),
		CFrame.lookAt(leafMid, leafMid + swing),
		Color3.fromRGB(70, 110, 96),
		HIDDEN
	)
	local leafBase = CFrame.lookAt(hinge, hinge + swing)
	MeshKit.place(m, Meshes.BackDoorLeaf, leafBase)
	Exhibits.writeOn(
		m,
		Meshes.BackDoorLeaf,
		"Sign",
		leafBase,
		"STAFF ONLY",
		{ color = C.RedDark, font = Enum.Font.GothamBlack }
	)
	-- the wedge's point goes under the door
	local stopAt = hinge + swing * (leafWidth - 0.4) + Vector3.new(0.9, 0, 0)
	local inward = (leafBase.RightVector * -1)
	wedge(
		m,
		"DoorstopCheese",
		Vector3.new(1.2, 1, 2),
		CFrame.lookAt(stopAt + Vector3.new(0, 0.5, 0), stopAt + Vector3.new(0, 0.5, 0) + swing),
		C.Cheese,
		HIDDEN
	)
	MeshKit.place(m, Meshes.CheeseWedge, CFrame.lookAt(stopAt, stopAt + inward) * yaw(90), { scale = 2.6 })
	Props.exitSign(m, CFrame.new(back.x, F + back.height + 1.4, NORTH) * FACE_SOUTH)
	Props.wallSign(
		m,
		CFrame.new(back.x, F + back.height + 3.2, NORTH) * FACE_SOUTH,
		Vector2.new(7, 1.2),
		"KEEP THIS DOOR SHUT!!!",
		C.Red,
		C.White,
		Enum.Font.GothamBlack
	)

	-- notice board, time clock, coat rack, extinguisher, bench, clock
	local board = CFrame.new(x0, F + 6, -62.4) * FACE_EAST
	MeshKit.place(m, Meshes.CorkBoard, board)
	local notes = {
		{ "STAFF MEETING\nWho keeps eating\nthe exhibits?", C.Cream, -1.6, 0.8 },
		{ "NIGHT SHIFT:\nGARY", C.Cheese, 1.5, 1 },
		{ "LOST: 1 sock", Color3.fromRGB(180, 220, 250), 1.4, -0.9 },
		{ "GRAND GOUDA\nARRIVES FRIDAY\n(do NOT tell anyone)", C.Pink, -1.4, -1 },
	}
	for i, note in notes do
		local paper = box(
			m,
			"Memo",
			Vector3.new(2.4, 1.6, 0.05),
			board
				* CFrame.new(note[3] :: number, note[4] :: number, -0.33)
				* CFrame.Angles(0, 0, math.rad((i % 2) * 6 - 3)),
			note[2] :: Color3,
			DECOR
		)
		Build.text(
			paper,
			Enum.NormalId.Front,
			note[1] :: string,
			{ color = C.Black, font = Enum.Font.PermanentMarker }
		)
	end
	local clockIn = CFrame.new(x1, F + 4.5, -60) * FACE_WEST
	MeshKit.place(m, Meshes.TimeClock, clockIn)
	glowing(
		Exhibits.writeOn(
			m,
			Meshes.TimeClock,
			"Face",
			clockIn,
			"03:14",
			{ color = C.Red, font = Enum.Font.Code }
		)
	)
	Exhibits.writeOn(
		m,
		Meshes.TimeClock,
		"Brand",
		clockIn,
		"PUNCH-O-MATIC",
		{ color = C.Black, font = Enum.Font.GothamBold }
	)
	extinguisher(m, CFrame.new(x1, F, -70) * FACE_WEST)
	clock(m, CFrame.new(x1, F + 10, -56) * FACE_WEST)
	-- the coat stand by the back door, the guard's coat facing into the corridor
	local rack = CFrame.new(x0 + 1.2, F, NORTH + 2) * FACE_EAST
	post(m, "CoatRack", 6.4, 0.6, rack, C.WoodDark, HIDDEN)
	MeshKit.place(m, Meshes.CoatStand, rack)
	local bench = CFrame.new(x0 + 1.1, F, -68) * FACE_EAST
	box(m, "Bench", Vector3.new(5, 0.4, 1.6), bench * CFrame.new(0, 1.6, 0), C.WoodLight, HIDDEN)
	MeshKit.place(m, Meshes.SlatBench5, bench)

	for _, z in { -52, -64, -76 } do
		panelLight(m, cx, z, z ~= -64)
	end
	return m
end

---------------------------------------------------------------------------
-- Break room
---------------------------------------------------------------------------
local function breakRoom(parent: Instance)
	local m = Build.model(parent, "BreakRoom")
	local north = BREAK_Z + PART / 2 -- inside face of the partition
	local east = CORRIDOR_W - PART / 2

	-- kitchenette along the partition, with the microwave and the coffee maker on it
	local counter = CFrame.new(38, F, north + 1.2) * FACE_SOUTH
	box(m, "Cabinets", Vector3.new(14.2, 3.3, 2.6), counter * CFrame.new(0, 1.65, -0.05), C.Cream, HIDDEN)
	MeshKit.place(m, Meshes.Kitchenette, counter)
	local oven = counter * CFrame.new(2, 3.3, 0.2)
	MeshKit.place(m, Meshes.Microwave, oven)
	glowing(
		Exhibits.writeOn(
			m,
			Meshes.Microwave,
			"Display",
			oven,
			"12:00",
			{ color = Color3.fromRGB(90, 255, 140), font = Enum.Font.Code }
		)
	)
	MeshKit.place(m, Meshes.CoffeeMaker, counter * CFrame.new(5.2, 3.3, 0.1))
	-- the fridge, with a note
	local fridge = CFrame.new(47.8, F, north + 1.4) * FACE_SOUTH
	box(m, "Fridge", Vector3.new(3, 7.2, 2.6), fridge * CFrame.new(0, 3.6, 0), C.White, HIDDEN)
	MeshKit.place(m, Meshes.Fridge, fridge)
	Exhibits.writeOn(
		m,
		Meshes.Fridge,
		"Note",
		fridge,
		"LABEL YOUR\nCHEESE!!",
		{ color = C.Black, font = Enum.Font.PermanentMarker }
	)
	-- the vending machine, glowing
	local vend = CFrame.new(east - 2.1, F, north + 1.5) * FACE_SOUTH
	box(m, "Vending", Vector3.new(4, 8, 2.8), vend * CFrame.new(0, 4, 0), C.RedDark, HIDDEN)
	MeshKit.place(m, Meshes.VendingMachine, vend)
	Exhibits.writeOn(
		m,
		Meshes.VendingMachine,
		"Logo",
		vend,
		"SNAX (cheese only)",
		{ color = C.RedDark, font = Enum.Font.GothamBlack }
	)
	local glow =
		box(m, "VendingGlow", Vector3.new(2.6, 5, 0.1), vend * CFrame.new(0.42, 4.6, -1.6), C.WarmLight, SPOT)
	Build.pointLight(glow, Color3.fromRGB(255, 230, 190), 9, 0.7)
	-- table, chairs and Gary's birthday cake
	local tableAt = CFrame.new(41, F, -55)
	box(m, "Table", Vector3.new(6, 0.3, 3.6), tableAt * CFrame.new(0, 3, 0), C.WoodLight, HIDDEN)
	post(m, "TableLeg", 2.85, 0.5, tableAt, C.Charcoal, HIDDEN)
	MeshKit.place(m, Meshes.BreakTable, tableAt)
	for _, spot in { Vector3.new(-1.6, 0, -2.6), Vector3.new(1.6, 0, -2.6) } do
		breakChair(m, tableAt * CFrame.new(spot) * FACE_SOUTH)
	end
	for _, spot in { Vector3.new(-1.6, 0, 2.6), Vector3.new(1.6, 0, 2.6) } do
		breakChair(m, tableAt * CFrame.new(spot))
	end
	local cake = tableAt * CFrame.new(0.6, 3.15, 0)
	MeshKit.place(m, Meshes.BirthdayCake, cake)
	local flame = box(
		m,
		"CandleLight",
		Vector3.new(0.2, 0.2, 0.2),
		MeshKit.at(Meshes.BirthdayCake, "Flame", cake),
		C.WarmLight,
		SPOT
	)
	Build.pointLight(flame, C.WarmLight, 6, 0.6)
	local card = box(
		m,
		"CakeCard",
		Vector3.new(1.6, 0.8, 0.05),
		tableAt * CFrame.new(-1.8, 3.6, 0) * CFrame.Angles(math.rad(-15), math.rad(20), 0),
		C.White,
		DECOR
	)
	Build.text(
		card,
		Enum.NormalId.Front,
		"HAPPY B-DAY GARY",
		{ color = C.RedDark, font = Enum.Font.PermanentMarker }
	)
	MeshKit.place(m, Meshes.CheeseMug, tableAt * CFrame.new(-2.2, 3.15, -1) * yaw(140), { scale = 1.1 })
	-- sofa against the west wall, TV on the corridor wall
	local sofa = CFrame.new(WEST + 1.6, F, -52) * FACE_EAST
	box(m, "SofaSeat", Vector3.new(6.9, 1.4, 2.5), sofa * CFrame.new(0, 1.4, 0.05), C.Purple, HIDDEN)
	box(m, "SofaBack", Vector3.new(7, 2.4, 0.8), sofa * CFrame.new(0, 2.8, 1.1), C.Purple, HIDDEN)
	for _, x in { -3.6, 3.6 } do
		box(m, "SofaArm", Vector3.new(0.8, 2.45, 2.6), sofa * CFrame.new(x, 1.875, 0), C.Purple, HIDDEN)
	end
	MeshKit.place(m, Meshes.Sofa, sofa)
	local tv = CFrame.new(east, F + 7, -49.9) * FACE_WEST
	MeshKit.place(m, Meshes.WallTV, tv)
	glowing(
		Exhibits.writeOn(m, Meshes.WallTV, "Screen", tv, 'CHEESE NEWS 24\n"Grand Gouda arrives at museum"', {
			color = C.White,
			background = Color3.fromRGB(30, 60, 120),
			font = Enum.Font.GothamBold,
		})
	)
	-- wall: employee of the month, a clock
	Props.poster(
		m,
		CFrame.new(40, F + 7.5, SOUTH),
		Vector2.new(4, 5),
		"EMPLOYEE OF THE MONTH\n😐\nGARY\n(again)",
		C.Cream,
		C.Navy
	)
	clock(m, CFrame.new(46, F + 10, SOUTH))
	panelLight(m, 38, -56, true)
	panelLight(m, 46, -60, false)
	return m
end

---------------------------------------------------------------------------
-- Locker room
---------------------------------------------------------------------------
-- One locker, 1.8 wide, 1.8 deep, 7 tall, front facing -Z. An open one shows a guard's stuff.
local function locker(parent: Instance, base: CFrame, number: number, open: boolean)
	local m = Build.model(parent, "Locker")
	local door = Color3.fromRGB(140, 152, 170)
	if open then
		box(m, "Back", Vector3.new(1.8, 7, 0.1), base * CFrame.new(0, 3.5, 0.85), METAL)
		for _, x in { -0.85, 0.85 } do
			box(m, "Side", Vector3.new(0.1, 7, 1.8), base * CFrame.new(x, 3.5, 0), METAL)
		end
		box(m, "Top", Vector3.new(1.8, 0.1, 1.8), base * CFrame.new(0, 6.95, 0), METAL)
		box(m, "Shelf", Vector3.new(1.6, 0.1, 1.6), base * CFrame.new(0, 5.6, 0), METAL, DECOR)
		local hinge = base * CFrame.new(-0.9, 3.5, -0.9) * yaw(-105)
		box(m, "Door", Vector3.new(1.7, 6.8, 0.1), hinge * CFrame.new(0.85, 0, 0), door)
		box(m, "Uniform", Vector3.new(1.2, 2.6, 0.5), base * CFrame.new(0, 3.6, 0.3), C.Navy, DECOR)
		box(m, "Badge", Vector3.new(0.3, 0.3, 0.05), base * CFrame.new(0.3, 4.4, 0.02), C.Brass, DECOR)
		post(m, "Hat", 0.4, 1.1, base * CFrame.new(0, 5.65, 0), C.Navy, DECOR)
		-- a rubber chicken, obviously
		local chicken = base * CFrame.new(0.2, 0.4, -0.2)
		ball(m, "ChickenBody", 0.7, chicken, C.Stripe, DECOR)
		ball(m, "ChickenHead", 0.4, chicken * CFrame.new(0, 0.55, -0.3), C.Stripe, DECOR)
		ball(m, "ChickenBeak", 0.15, chicken * CFrame.new(0, 0.55, -0.55), C.Orange, DECOR)
	else
		box(m, "Body", Vector3.new(1.8, 7, 1.8), base * CFrame.new(0, 3.5, 0), METAL)
		box(m, "Door", Vector3.new(1.65, 6.8, 0.06), base * CFrame.new(0, 3.5, -0.92), door, DECOR)
		for i = 0, 2 do
			box(
				m,
				"Vent",
				Vector3.new(1, 0.08, 0.05),
				base * CFrame.new(0, 6.2 - i * 0.25, -0.96),
				C.Charcoal,
				DECOR
			)
		end
		box(m, "Handle", Vector3.new(0.15, 0.6, 0.12), base * CFrame.new(0.55, 3.6, -0.98), C.Chrome, DECOR)
		local plate =
			box(m, "Number", Vector3.new(0.6, 0.4, 0.05), base * CFrame.new(0, 5.2, -0.96), C.White, DECOR)
		Build.text(
			plate,
			Enum.NormalId.Front,
			tostring(number),
			{ color = C.Black, font = Enum.Font.GothamBold }
		)
	end
	return m
end

local function lockerRoom(parent: Instance)
	local m = Build.model(parent, "LockerRoom")
	local south = BREAK_Z - PART / 2
	local east = CORRIDOR_W - PART / 2
	local n = 0
	for i = 0, 6 do
		n += 1
		locker(m, CFrame.new(WEST + 0.9, F, -80 + i * 1.85) * FACE_EAST, n, false)
	end
	for i = 0, 7 do
		n += 1
		locker(m, CFrame.new(33.6 + i * 1.85, F, NORTH + 0.9), n, n == 11)
	end
	-- bench down the middle
	local bench = CFrame.new(42, F, -73)
	box(m, "Bench", Vector3.new(9, 0.4, 1.6), bench * CFrame.new(0, 1.6, 0), C.WoodLight)
	for _, x in { -3.8, 0, 3.8 } do
		box(m, "BenchLeg", Vector3.new(0.3, 1.4, 1.2), bench * CFrame.new(x, 0.7, 0), C.Charcoal, DECOR)
	end
	box(m, "Towel", Vector3.new(1.6, 0.2, 1.2), bench * CFrame.new(2, 1.9, 0) * yaw(12), C.White, DECOR)
	post(m, "Boot", 1.2, 0.8, bench * CFrame.new(-2.6, 0, 1.4), C.Black, DECOR)
	post(m, "Boot", 1.2, 0.8, bench * CFrame.new(-1.6, 0, 1.6), C.Black, DECOR)
	-- mirror and sink on the corridor wall, caps on the partition
	local mirror = CFrame.new(east, F + 5.6, -69) * FACE_WEST
	box(
		m,
		"Mirror",
		Vector3.new(3, 3.4, 0.1),
		mirror * CFrame.new(0, 0, -0.06),
		Color3.fromRGB(200, 220, 230),
		{
			decor = true,
			Reflectance = 0.6,
		}
	)
	box(m, "Basin", Vector3.new(2.6, 0.6, 1.6), mirror * CFrame.new(0, -2.6, -0.8), C.White)
	local caps = CFrame.new(44, F + 6.4, south)
	box(m, "HookRail", Vector3.new(6, 0.4, 0.2), caps * CFrame.new(0, 0, -0.1), C.WoodDark, DECOR)
	for i = -1, 1 do
		post(m, "Cap", 0.5, 1.2, caps * CFrame.new(i * 2, -0.9, -0.5), C.Navy, DECOR)
		box(m, "CapPeak", Vector3.new(1.2, 0.1, 0.6), caps * CFrame.new(i * 2, -0.85, -1.1), C.Black, DECOR)
	end
	Props.wallSign(
		m,
		CFrame.new(36, F + 9.5, south),
		Vector2.new(6, 1.2),
		"GUARDS ONLY. YES, GARY, YOU.",
		C.Navy,
		C.White
	)
	panelLight(m, 42, -74, true)
	return m
end

---------------------------------------------------------------------------
-- Curator's office
---------------------------------------------------------------------------
local function museumMap(parent: Instance, base: CFrame)
	-- a cork board with the museum plan pinned to it. North is up.
	local m = Build.model(parent, "MuseumMap")
	local w, h = 9, 6.4
	box(
		m,
		"Cork",
		Vector3.new(w, h, 0.2),
		base * CFrame.new(0, 0, -0.1),
		Color3.fromRGB(196, 150, 100),
		DECOR
	)
	box(m, "Frame", Vector3.new(w + 0.4, h + 0.4, 0.15), base * CFrame.new(0, 0, -0.05), C.WoodDark, DECOR)
	box(
		m,
		"Paper",
		Vector3.new(w - 0.8, h - 0.8, 0.05),
		base * CFrame.new(0, 0, -0.23),
		Color3.fromRGB(60, 100, 170),
		DECOR
	)
	local scale = (w - 1.4) / 180
	local cx, cz = 57, -50
	local function room(name: string, r: Layout.Room, colour: Color3)
		local x = ((r.x0 + r.x1) / 2 - cx) * scale
		local y = -(((r.z0 + r.z1) / 2) - cz) * scale
		local part = box(
			m,
			"Room",
			Vector3.new((r.x1 - r.x0) * scale - 0.05, (r.z1 - r.z0) * scale - 0.05, 0.05),
			base * CFrame.new(x, y, -0.27),
			colour,
			DECOR
		)
		Build.text(
			part,
			Enum.NormalId.Front,
			name,
			{ color = C.White, font = Enum.Font.GothamBold, pixelsPerStud = 60 }
		)
	end
	room("GIFT SHOP", Layout.GiftShop, Color3.fromRGB(80, 130, 200))
	room("HALL", Layout.Hall, Color3.fromRGB(80, 130, 200))
	room("STINKY", Layout.Stinky, Color3.fromRGB(90, 150, 110))
	room("STAFF", Layout.Staff, Color3.fromRGB(80, 120, 180))
	room("VAULT", Layout.Vault, Color3.fromRGB(200, 70, 70))
	-- a red circle around the vault, and a note
	local vx = ((Layout.Vault.x0 + Layout.Vault.x1) / 2 - cx) * scale
	local vy = -(((Layout.Vault.z0 + Layout.Vault.z1) / 2) - cz) * scale
	cyl(
		m,
		"Circle",
		0.05,
		2.4,
		base * CFrame.new(vx, vy, -0.3) * ALONG_Z,
		C.Red,
		{ decor = true, Transparency = 0.5 }
	)
	local note = box(
		m,
		"Note",
		Vector3.new(2.4, 1.2, 0.05),
		base * CFrame.new(-2.6, -2.2, -0.3) * CFrame.Angles(0, 0, 0.06),
		C.Cheese,
		DECOR
	)
	Build.text(
		note,
		Enum.NormalId.Front,
		"GRAND GOUDA\n→ VAULT\n(tell NO ONE)",
		{ color = C.Black, font = Enum.Font.PermanentMarker }
	)
	return m
end

local function office(parent: Instance)
	local m = Build.model(parent, "CuratorOffice")
	local west = CORRIDOR_E + PART / 2
	local north = OFFICE_Z + PART / 2
	-- rug, desk, chairs
	box(m, "Rug", Vector3.new(12, 0.08, 10), CFrame.new(80, F + 0.04, -55.5), Color3.fromRGB(140, 40, 50), {
		decor = true,
		Material = Enum.Material.Fabric,
	})
	box(m, "RugBorder", Vector3.new(12.6, 0.06, 10.6), CFrame.new(80, F + 0.03, -55.5), C.Brass, {
		decor = true,
		Material = Enum.Material.Fabric,
	})
	local desk = CFrame.new(83, F, -55.5) * FACE_WEST
	box(
		m,
		"Desk",
		Vector3.new(7, 2.9, 3.4),
		desk * CFrame.new(0, 1.6, 0),
		C.WoodDark,
		{ Material = Enum.Material.Wood }
	)
	box(m, "DeskTop", Vector3.new(7.4, 0.25, 3.8), desk * CFrame.new(0, 3.15, 0), Color3.fromRGB(90, 56, 36))
	box(
		m,
		"Leather",
		Vector3.new(4, 0.05, 2),
		desk * CFrame.new(0, 3.3, 0),
		Color3.fromRGB(40, 90, 60),
		DECOR
	)
	for _, x in { -2.4, 2.4 } do
		for y = 0, 2 do
			box(
				m,
				"Drawer",
				Vector3.new(1.6, 0.7, 0.05),
				desk * CFrame.new(x, 0.7 + y * 0.85, -1.73),
				C.Wood,
				DECOR
			)
		end
	end
	-- banker's lamp: the only light on in here
	local lamp = desk * CFrame.new(-2.6, 3.3, 0.6)
	post(m, "LampBase", 0.2, 0.8, lamp, C.Brass, DECOR)
	post(m, "LampStem", 1.2, 0.15, lamp, C.Brass, DECOR)
	local shade = box(
		m,
		"LampShade",
		Vector3.new(1.6, 0.4, 0.7),
		lamp * CFrame.new(0, 1.4, -0.2),
		Color3.fromRGB(30, 120, 70),
		{
			decor = true,
			Material = Enum.Material.Glass,
			Transparency = 0.15,
		}
	)
	Build.pointLight(shade, C.WarmLight, 14, 1.2, true)
	box(m, "Papers", Vector3.new(1.4, 0.15, 1.8), desk * CFrame.new(0.6, 3.35, -0.2) * yaw(8), C.White, DECOR)
	local trophy = desk * CFrame.new(2.4, 3.3, 0.6)
	post(m, "TrophyBase", 0.4, 0.8, trophy, C.WoodDark, DECOR)
	cyl(
		m,
		"TrophyGouda",
		0.5,
		1.2,
		trophy * CFrame.new(0, 1.1, 0) * ALONG_Z,
		Exhibits.Colors.Gold,
		{ decor = true, Reflectance = 0.3 }
	)
	local plate =
		box(m, "Nameplate", Vector3.new(3, 0.6, 0.3), desk * CFrame.new(0, 3.55, -1.6), C.Brass, DECOR)
	Build.text(
		plate,
		Enum.NormalId.Front,
		"PROF. CAMEMBERT, CURATOR",
		{ color = C.Black, font = Enum.Font.Merriweather }
	)
	-- chairs: leather one behind, two for visitors
	local boss = CFrame.new(86.2, F, -55.5) * FACE_WEST
	box(m, "BossSeat", Vector3.new(2.6, 0.6, 2.4), boss * CFrame.new(0, 2, 0), Color3.fromRGB(90, 40, 30))
	box(
		m,
		"BossBack",
		Vector3.new(2.6, 3.6, 0.6),
		boss * CFrame.new(0, 4, 1.1),
		Color3.fromRGB(90, 40, 30),
		DECOR
	)
	post(m, "BossPost", 1.8, 0.4, boss, C.Charcoal, DECOR)
	for _, z in { -57.6, -53.4 } do
		chair(m, CFrame.new(78.4, F, z) * FACE_EAST, Color3.fromRGB(140, 40, 50))
	end
	-- bookshelves behind the desk
	for _, z in { -50, -61 } do
		local shelf = CFrame.new(EAST - 1.2, F, z) * FACE_WEST
		box(m, "Bookcase", Vector3.new(6, 10, 2.2), shelf * CFrame.new(0, 5, 0.1), C.WoodDark)
		local rng = Random.new(math.floor(-z))
		for y = 0, 3 do
			local x = -2.6
			while x < 2.5 do
				local bw = rng:NextNumber(0.3, 0.6)
				local bh = rng:NextNumber(1.2, 1.9)
				box(
					m,
					"Book",
					Vector3.new(bw, bh, 1.5),
					shelf * CFrame.new(x + bw / 2, 1 + y * 2.3 + bh / 2, -0.4),
					({ C.RedDark, C.Navy, C.LeafDark, C.Brass, C.Teal })[rng:NextInteger(1, 5)],
					DECOR
				)
				x += bw + 0.05
			end
		end
	end
	-- the globe, filing cabinets, the map, a portrait
	local globe = CFrame.new(89, F, -48.6)
	post(m, "GlobeStand", 3, 0.3, globe, C.WoodDark, DECOR)
	post(m, "GlobeFoot", 0.3, 1.6, globe, C.WoodDark)
	ball(m, "Globe", 2, globe * CFrame.new(0, 3.8, 0), C.Sky, DECOR)
	box(m, "Continent", Vector3.new(0.9, 1, 0.3), globe * CFrame.new(0.2, 3.9, -0.85), C.Leaf, DECOR)
	for i = 0, 1 do
		local cab = CFrame.new(EAST - 1.2, F, north + 1.4 + i * 2.2) * FACE_WEST
		box(m, "FilingCabinet", Vector3.new(2, 5, 2.4), cab * CFrame.new(0, 2.5, 0), C.Steel)
		for y = 0, 2 do
			box(
				m,
				"CabinetDrawer",
				Vector3.new(1.7, 1.3, 0.05),
				cab * CFrame.new(0, 0.9 + y * 1.6, -1.22),
				C.Chrome,
				DECOR
			)
		end
	end
	museumMap(m, CFrame.new(75, F + 7, SOUTH))
	Props.poster(
		m,
		CFrame.new(76, F + 8, north) * FACE_SOUTH,
		Vector2.new(4, 5),
		"THE CURATOR\n🧐",
		C.Cream,
		C.WoodDark
	)
	clock(m, CFrame.new(west, F + 9, -59) * FACE_EAST)
	panelLight(m, 78, -55, false)
	return m
end

---------------------------------------------------------------------------
-- Storage room
---------------------------------------------------------------------------
local function shelving(parent: Instance, base: CFrame, seed: number)
	local m = Build.model(parent, "Shelving")
	local rng = Random.new(seed)
	for _, x in { -2.9, 2.9 } do
		for _, z in { -0.9, 0.9 } do
			box(m, "Post", Vector3.new(0.25, 9, 0.25), base * CFrame.new(x, 4.5, z), C.Steel)
		end
	end
	for y = 0, 3 do
		box(m, "Shelf", Vector3.new(6, 0.15, 2), base * CFrame.new(0, 0.6 + y * 2.6, 0), C.Steel)
		local x = -2.4
		while x < 2.2 do
			local bw = rng:NextNumber(1, 1.8)
			local bh = rng:NextNumber(0.8, 1.8)
			box(
				m,
				"Box",
				Vector3.new(bw, bh, 1.5),
				base * CFrame.new(x + bw / 2, 0.68 + y * 2.6 + bh / 2, rng:NextNumber(-0.15, 0.15)),
				({ Color3.fromRGB(196, 156, 110), Color3.fromRGB(176, 136, 92), C.White })[rng:NextInteger(
					1,
					3
				)],
				DECOR
			)
			x += bw + rng:NextNumber(0.1, 0.5)
		end
	end
	return m
end

local function storage(parent: Instance)
	local m = Build.model(parent, "Storage")
	local south = OFFICE_Z - PART / 2
	for i, x in { 70, 78, 86 } do
		shelving(m, CFrame.new(x, F, NORTH + 1.2), i)
	end
	shelving(m, CFrame.new(EAST - 1.2, F, -72) * FACE_WEST, 4)
	-- janitor cart
	local cart = CFrame.new(70, F, -69) * yaw(20)
	box(m, "Cart", Vector3.new(3.6, 2.6, 1.8), cart * CFrame.new(0, 1.7, 0), C.Stripe)
	box(m, "Bin", Vector3.new(1.6, 2, 1.6), cart * CFrame.new(1, 3.6, 0), C.Charcoal, DECOR)
	for _, x in { -1.5, 1.5 } do
		for _, z in { -0.7, 0.7 } do
			ball(m, "Wheel", 0.5, cart * CFrame.new(x, 0.25, z), C.Black, DECOR)
		end
	end
	box(
		m,
		"Mop",
		Vector3.new(0.2, 6, 0.2),
		cart * CFrame.new(-1.2, 4, 0.5) * CFrame.Angles(0, 0, math.rad(8)),
		C.WoodLight,
		DECOR
	)
	-- stepladder
	local ladder = CFrame.new(80, F, -68) * yaw(-15)
	for _, side in { -1, 1 } do
		box(
			m,
			"LadderLeg",
			Vector3.new(1.8, 6, 0.2),
			ladder * CFrame.new(0, 2.9, side * 0.9) * CFrame.Angles(math.rad(side * 12), 0, 0),
			C.Steel,
			DECOR
		)
	end
	box(m, "LadderTop", Vector3.new(1.8, 0.3, 1), ladder * CFrame.new(0, 5.9, 0), C.Orange)
	-- lost & found, with the famous sock
	local lost = CFrame.new(88, F, -67) * yaw(10)
	box(m, "LostFound", Vector3.new(3, 2, 2.4), lost * CFrame.new(0, 1, 0), Color3.fromRGB(196, 156, 110))
	local label = box(
		m,
		"LostFoundLabel",
		Vector3.new(2.6, 0.8, 0.05),
		lost * CFrame.new(0, 1.2, -1.23),
		C.White,
		DECOR
	)
	Build.text(
		label,
		Enum.NormalId.Front,
		"LOST & FOUND",
		{ color = C.Black, font = Enum.Font.PermanentMarker }
	)
	box(
		m,
		"Sock",
		Vector3.new(0.5, 1.4, 0.4),
		lost * CFrame.new(0.6, 2.4, 0) * CFrame.Angles(0, 0, 0.4),
		C.Red,
		DECOR
	)
	for i = 0, 2 do
		post(
			m,
			"PaintCan",
			1,
			1,
			CFrame.new(74 + i * 1.1, F, south - 1),
			({ C.Sky, C.White, C.Cheese })[i + 1],
			DECOR
		)
	end
	Props.crate(m, CFrame.new(84, F, south - 2.2) * yaw(5), 3.4, "SPARE\nCHEESE")
	panelLight(m, 78, -73, false)
	local bulbPart = ball(m, "NightLight", 0.5, CFrame.new(66, TOP - 1, -70), C.WarmLight, {
		decor = true,
		Material = Enum.Material.Neon,
	})
	Build.pointLight(bulbPart, C.WarmLight, 14, 0.6)
	return m
end

function Staff.build(parent: Instance)
	local wing = Build.model(parent, "StaffWing")
	partitions(wing)
	corridor(wing)
	breakRoom(wing)
	lockerRoom(wing)
	office(wing)
	storage(wing)
	return wing
end

return Staff
