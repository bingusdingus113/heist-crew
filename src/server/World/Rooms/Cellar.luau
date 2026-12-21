--!strict
-- 6. The cellar under the Hall (down the hatch ladder) and the Security Room at its back.
-- Brick pillars, beams, pipes, a boiler, aging racks, barrels and dusty storage, lit by a few
-- bare bulbs. The north-west corner stays dark: a Prize spot hides under the rack there.
-- The Security Room has the camera monitors and the big switch that turns the cameras off.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)

-- sculpted models (tools/sculpt/props_cellar.py and props_security.py)
local Meshes = {
	Barrel = require(World.Meshes.Barrel) :: MeshKit.ModelData,
	BarrelLabelled = require(World.Meshes.BarrelLabelled) :: MeshKit.ModelData,
	Boiler = require(World.Meshes.Boiler) :: MeshKit.ModelData,
	CameraSwitch = require(World.Meshes.CameraSwitch) :: MeshKit.ModelData,
	CheeseMug = require(World.Meshes.CheeseMug) :: MeshKit.ModelData,
	DaysBoard = require(World.Meshes.DaysBoard) :: MeshKit.ModelData,
	DonutBox = require(World.Meshes.DonutBox) :: MeshKit.ModelData,
	GuardChair = require(World.Meshes.GuardChair) :: MeshKit.ModelData,
	KeyCabinet = require(World.Meshes.KeyCabinet) :: MeshKit.ModelData,
	SecurityDesk = require(World.Meshes.SecurityDesk) :: MeshKit.ModelData,
	SteelDoorLeaf = require(World.Meshes.SteelDoorLeaf) :: MeshKit.ModelData,
	SwitchLever = require(World.Meshes.SwitchLever) :: MeshKit.ModelData,
	TubeFitting = require(World.Meshes.TubeFitting) :: MeshKit.ModelData,
	WaterCooler = require(World.Meshes.WaterCooler) :: MeshKit.ModelData,
	BrickPillar = require(World.Meshes.BrickPillar) :: MeshKit.ModelData,
	CellarBulb = require(World.Meshes.CellarBulb) :: MeshKit.ModelData,
	CornerWeb = require(World.Meshes.CornerWeb) :: MeshKit.ModelData,
	CoveredBust = require(World.Meshes.CoveredBust) :: MeshKit.ModelData,
	CoveredMouse = require(World.Meshes.CoveredMouse) :: MeshKit.ModelData,
	Drain = require(World.Meshes.Drain) :: MeshKit.ModelData,
	LeaningPaintings = require(World.Meshes.LeaningPaintings) :: MeshKit.ModelData,
	MouseDoor = require(World.Meshes.MouseDoor) :: MeshKit.ModelData,
	PipeRun = require(World.Meshes.PipeRun) :: MeshKit.ModelData,
	PipeValve = require(World.Meshes.PipeValve) :: MeshKit.ModelData,
	WaterPuddle = require(World.Meshes.WaterPuddle) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, post = Build.box, Build.post
-- invisible stand-ins that give a sculpted model its collisions
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
-- an invisible spot to hang a light on
local SPOT = { decor = true, Transparency = 1, CastShadow = false }
local CY = Layout.CELLAR_FLOOR
local ROOM = Layout.Cellar
local SEC = Layout.Security
local CEILING = -1.05 -- underside of the beams

local Cellar = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local WEST, EAST = ROOM.x0, ROOM.x1
local NORTH, SOUTH = ROOM.z0, ROOM.z1
local BULB = Color3.fromRGB(255, 200, 130)

---------------------------------------------------------------------------
-- Pieces
---------------------------------------------------------------------------
-- A brick pillar up to the beams, turned a quarter at random so no two show the same bricks.
local function pillar(parent: Instance, x: number, z: number, turn: number)
	local m = Build.model(parent, "Pillar")
	local h = CEILING - CY
	local body = box(
		m,
		"Brick",
		Vector3.new(2.4, h, 2.4),
		CFrame.new(x, CY + h / 2, z),
		Color3.fromRGB(150, 82, 64),
		HIDDEN
	)
	box(m, "Foot", Vector3.new(3, 0.8, 3), CFrame.new(x, CY + 0.4, z), Color3.fromRGB(140, 132, 118), HIDDEN)
	MeshKit.place(m, Meshes.BrickPillar, CFrame.new(x, CY, z) * yaw(turn * 90))
	m.PrimaryPart = body
	return m
end

-- A bare Edison bulb hanging from the beams on its twisted flex.
local function bulb(parent: Instance, x: number, z: number, turn: number, shadows: boolean)
	local m = Build.model(parent, "Bulb")
	local base = CFrame.new(x, CEILING, z) * yaw(turn)
	MeshKit.place(m, Meshes.CellarBulb, base, { shadows = false })
	local glass =
		box(m, "Glow", Vector3.new(0.2, 0.2, 0.2), MeshKit.at(Meshes.CellarBulb, "Bulb", base), BULB, SPOT)
	Build.pointLight(glass, BULB, 18, 1.1, shadows)
	return m
end

-- An oak barrel lying on its side in its cradle; `base` at floor level, the barrel runs along X
-- with its tap (and label, if it has one) on the -X head.
local function barrel(parent: Instance, base: CFrame, label: string?)
	local m = Build.model(parent, "Barrel")
	local body = box(m, "Body", Vector3.new(3.8, 3.6, 3.6), base * CFrame.new(0, 2.05, 0), C.Wood, HIDDEN)
	local data = if label then Meshes.BarrelLabelled else Meshes.Barrel
	MeshKit.place(m, data, base)
	if label then
		Exhibits.writeOn(m, data, "Label", base, label, { color = C.Black, font = Enum.Font.PermanentMarker })
	end
	m.PrimaryPart = body
	return m
end

-- A statue under a dust sheet on its pedestal: a spare bust of the founder, or a mouse whose
-- bronze tail pokes out from under the sheet.
local function coveredStatue(parent: Instance, base: CFrame, tail: boolean)
	local m = Build.model(parent, "CoveredStatue")
	local plinth =
		box(m, "Plinth", Vector3.new(3.6, 2.4, 3.6), base * CFrame.new(0, 1.2, 0), C.Concrete, HIDDEN)
	local h = if tail then 3.4 else 5.2
	box(m, "Sheet", Vector3.new(2.8, h, 2.6), base * CFrame.new(0, 2.4 + h / 2, 0), C.Cream, HIDDEN)
	local data = if tail then Meshes.CoveredMouse else Meshes.CoveredBust
	MeshKit.place(m, data, base)
	if not tail then
		Exhibits.writeOn(m, data, "Tag", base, "SPARE\nCHEDDINGTON", {
			color = C.Black,
			font = Enum.Font.PermanentMarker,
		})
	end
	m.PrimaryPart = plinth
	return m
end

-- The old riveted boiler with its firebox glowing; the flue runs up into the beams.
local function boiler(parent: Instance, base: CFrame)
	local m = Build.model(parent, "Boiler")
	local data = Meshes.Boiler
	local tank = post(m, "Tank", 8.1, 5.1, base, Color3.fromRGB(74, 96, 80), HIDDEN)
	box(m, "Scuttle", Vector3.new(1.2, 0.8, 1.2), base * CFrame.new(-2.45, 0.4, -1.95), C.Charcoal, HIDDEN)
	MeshKit.place(m, data, base)
	local fire =
		box(m, "FireGlow", Vector3.new(0.2, 0.2, 0.2), MeshKit.at(data, "Fire", base), C.Orange, SPOT)
	Build.pointLight(fire, Color3.fromRGB(255, 130, 60), 12, 1.2)
	Exhibits.writeOn(m, data, "Plate", base, "CHEDDAR & SONS\nEST. 1911", {
		color = Color3.fromRGB(70, 48, 20),
		font = Enum.Font.Merriweather,
	})
	m.PrimaryPart = tank
	return m
end

---------------------------------------------------------------------------
-- The Security Room
---------------------------------------------------------------------------
-- A camera feed on one of the desk's CRTs: an invisible board at the screen's anchor with a
-- glowing picture (the camera's name and a blinking-red REC) on its front.
local function screen(parent: Instance, base: CFrame, anchor: string, label: string)
	local size = MeshKit.anchorSize(Meshes.SecurityDesk, anchor)
	local board = box(
		parent,
		"Screen",
		Vector3.new(size[1], size[2], 0.02),
		MeshKit.at(Meshes.SecurityDesk, anchor, base),
		Color3.fromRGB(20, 40, 70),
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 60
	gui.LightInfluence = 0
	local bg = Instance.new("Frame")
	bg.Size = UDim2.fromScale(1, 1)
	bg.BorderSizePixel = 0
	bg.BackgroundColor3 = Color3.fromRGB(26, 52, 84)
	local gradient = Instance.new("UIGradient")
	gradient.Color = ColorSequence.new(Color3.fromRGB(150, 190, 230), Color3.fromRGB(70, 100, 140))
	gradient.Rotation = 90
	gradient.Parent = bg
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.06, 0)
	corner.Parent = bg
	local text = Instance.new("TextLabel")
	text.BackgroundTransparency = 1
	text.Size = UDim2.fromScale(0.9, 0.35)
	text.Position = UDim2.fromScale(0.05, 0.05)
	text.TextScaled = true
	text.TextXAlignment = Enum.TextXAlignment.Left
	text.FontFace = Font.fromEnum(Enum.Font.Code)
	text.TextColor3 = Color3.fromRGB(200, 255, 200)
	text.Text = label
	text.Parent = bg
	local rec = Instance.new("TextLabel")
	rec.BackgroundTransparency = 1
	rec.Size = UDim2.fromScale(0.4, 0.25)
	rec.Position = UDim2.fromScale(0.55, 0.7)
	rec.TextScaled = true
	rec.FontFace = Font.fromEnum(Enum.Font.Code)
	rec.TextColor3 = Color3.fromRGB(255, 80, 80)
	rec.Text = "● REC"
	rec.Parent = bg
	bg.Parent = gui
	gui.Parent = board
end

local function securityRoom(parent: Instance)
	local m = Build.model(parent, "SecurityRoom")
	local x0, x1 = SEC.x0 + 0.5, SEC.x1
	local z0, z1 = SEC.z0, SEC.z1 - 0.5
	local midZ = (z0 + z1) / 2

	-- the guards' desk on the east wall, its rack of CRTs showing the camera feeds
	local desk = CFrame.new(x1 - 1.6, CY, midZ) * FACE_WEST
	local top = box(m, "Desk", Vector3.new(11, 3.2, 4), desk * CFrame.new(0, 1.6, -0.4), C.WoodLight, HIDDEN)
	box(m, "Monitors", Vector3.new(9.4, 4.7, 1.9), desk * CFrame.new(0, 5.45, 0.6), C.Charcoal, HIDDEN)
	MeshKit.place(m, Meshes.SecurityDesk, desk)
	local cams = {
		"CAM 1\nHALL WEST",
		"CAM 2\nHALL EAST",
		"CAM 3\nVAULT",
		"CAM 4\nLOADING DOCK",
		"CAM 5\nGIFT SHOP",
		"CAM 6\nSTINKY ROOM\n(no signal)",
	}
	for i, label in cams do
		screen(m, desk, `Screen{i}`, label)
	end
	Exhibits.writeOn(
		m,
		Meshes.SecurityDesk,
		"Log",
		desk,
		"GUARD LOG\n10pm all quiet\n11pm all quiet\n12am donut",
		{
			color = Color3.fromRGB(40, 50, 90),
			font = Enum.Font.PatrickHand,
		}
	)
	local glow =
		box(m, "MonitorGlow", Vector3.new(0.2, 0.2, 0.2), CFrame.new(x1 - 2.8, CY + 5.5, midZ), C.Sky, SPOT)
	Build.pointLight(glow, Color3.fromRGB(130, 170, 255), 12, 0.8)
	-- Gary's donuts and a mug of coffee gone cold
	local donuts = desk * CFrame.new(2.7, 3.1, -1.4) * yaw(8)
	MeshKit.place(m, Meshes.DonutBox, donuts)
	Exhibits.writeOn(m, Meshes.DonutBox, "Lid", donuts, "GARY'S\nDO NOT TOUCH", {
		color = C.White,
		font = Enum.Font.PermanentMarker,
	})
	MeshKit.place(m, Meshes.CheeseMug, desk * CFrame.new(-3.3, 3.1, -1.2) * yaw(30))
	-- the guard's chair, pushed back from the desk
	local chair = CFrame.new(x1 - 5.6, CY, midZ + 0.8) * FACE_EAST * yaw(-18)
	box(m, "Chair", Vector3.new(2, 2.1, 2), chair * CFrame.new(0, 1.05, 0), C.Navy, HIDDEN)
	MeshKit.place(m, Meshes.GuardChair, chair)

	-- THE switch: cameras on/off, on the north wall; its lever is a model of its own
	local panel = CFrame.new((x0 + x1) / 2 + 2, CY + 5, z0) * FACE_SOUTH
	box(m, "SwitchBox", Vector3.new(3.4, 4.4, 0.85), panel * CFrame.new(0, 0, -0.42), C.Steel, HIDDEN)
	MeshKit.place(m, Meshes.CameraSwitch, panel)
	Exhibits.writeOn(m, Meshes.CameraSwitch, "Label", panel, "CAMERAS", {
		color = C.Black,
		font = Enum.Font.GothamBlack,
	})
	Exhibits.writeOn(
		m,
		Meshes.CameraSwitch,
		"On",
		panel,
		"ON",
		{ color = C.Black, font = Enum.Font.GothamBold }
	)
	Exhibits.writeOn(
		m,
		Meshes.CameraSwitch,
		"Off",
		panel,
		"OFF",
		{ color = C.Black, font = Enum.Font.GothamBold }
	)
	Exhibits.writeOn(m, Meshes.CameraSwitch, "Note", panel, "DON'T\nTOUCH\n- Gary", {
		color = Color3.fromRGB(40, 40, 60),
		font = Enum.Font.PermanentMarker,
	})
	local lever = Build.model(m, "CameraLever")
	MeshKit.place(
		lever,
		Meshes.SwitchLever,
		panel * CFrame.new(-0.4, -0.5, -0.86) * CFrame.Angles(math.rad(-40), 0, 0)
	)

	-- the key cabinet (one key missing), the heist counter, a water cooler
	local keys = CFrame.new(x0 + 4, CY + 6, z0) * FACE_SOUTH
	box(m, "KeyCabinet", Vector3.new(2.6, 2.4, 0.5), keys * CFrame.new(0, 0, -0.25), C.WoodDark, HIDDEN)
	MeshKit.place(m, Meshes.KeyCabinet, keys)
	Exhibits.writeOn(
		m,
		Meshes.KeyCabinet,
		"Label",
		keys,
		"KEYS",
		{ color = C.Black, font = Enum.Font.Merriweather }
	)
	local days = CFrame.new(x1 - 3.2, CY + 9.2, z1)
	MeshKit.place(m, Meshes.DaysBoard, days)
	Exhibits.writeOn(m, Meshes.DaysBoard, "Header", days, "DAYS WITHOUT A HEIST", {
		color = C.White,
		font = Enum.Font.GothamBlack,
	})
	for i, digit in { "3", "6", "5", "0" } do
		Exhibits.writeOn(
			m,
			Meshes.DaysBoard,
			`Digit{i}`,
			days,
			digit,
			{ color = C.White, font = Enum.Font.GothamBlack }
		)
	end
	Exhibits.writeOn(m, Meshes.DaysBoard, "Note", days, "record: 3,651 (nice try Gary)", {
		color = C.Black,
		font = Enum.Font.PermanentMarker,
	})
	local cooler = CFrame.new(x0 + 1.4, CY, z1 - 1.4)
	box(m, "Cooler", Vector3.new(1.3, 3.3, 1.3), cooler * CFrame.new(0, 1.65, 0), C.White, HIDDEN)
	MeshKit.place(m, Meshes.WaterCooler, cooler)

	-- the ceiling tube light
	local tube = CFrame.new((x0 + x1) / 2, CEILING, midZ) * yaw(90)
	MeshKit.place(m, Meshes.TubeFitting, tube, { shadows = false })
	local lamp = box(m, "TubeLight", Vector3.new(6, 0.2, 0.6), tube * CFrame.new(0, -0.6, 0), C.White, SPOT)
	local light = Instance.new("SurfaceLight")
	light.Face = Enum.NormalId.Bottom
	light.Color = Color3.fromRGB(230, 240, 255)
	light.Range = 14
	light.Angle = 120
	light.Brightness = 0.7
	light.Parent = lamp

	-- glass in the two windows onto the cellar, and the steel door swung open into the room
	local glass = { Material = Enum.Material.Glass, Transparency = 0.5, CastShadow = false }
	box(
		m,
		"WindowGlass",
		Vector3.new(0.15, 4, 7),
		CFrame.new(SEC.x0, CY + 6, SEC.z0 + 5),
		Color3.fromRGB(170, 210, 230),
		glass
	)
	box(
		m,
		"WindowGlass",
		Vector3.new(10, 4, 0.15),
		CFrame.new(SEC.x0 + 12, CY + 6, SEC.z1),
		Color3.fromRGB(170, 210, 230),
		glass
	)
	local doorZ = SEC.z0 + 12
	box(
		m,
		"Door",
		Vector3.new(4.8, 7.8, 0.3),
		CFrame.new(SEC.x0 + 0.5 + 2.4, CY + 3.9, doorZ + 2.35),
		Color3.fromRGB(120, 130, 140),
		HIDDEN
	)
	local hinge = Vector3.new(SEC.x0 + 0.5, CY, doorZ + 2.35)
	local leaf = CFrame.lookAt(hinge, hinge + Vector3.xAxis)
	MeshKit.place(m, Meshes.SteelDoorLeaf, leaf)
	Exhibits.writeOn(m, Meshes.SteelDoorLeaf, "Plate", leaf, "SECURITY\nSTAFF ONLY", {
		color = C.RedDark,
		font = Enum.Font.GothamBlack,
	})
	Props.wallSign(
		m,
		CFrame.new(SEC.x0 - 0.5, CY + 9.4, doorZ) * FACE_WEST,
		Vector2.new(5, 1.2),
		"SECURITY",
		C.Navy,
		C.White
	)
	m.PrimaryPart = top
	return m
end

---------------------------------------------------------------------------
function Cellar.build(parent: Instance)
	local cellar = Build.model(parent, "Cellar")

	local structure = Build.model(cellar, "Structure")
	local turn = 0
	for _, x in { 52, 68, 84, 100 } do
		for _, z in { -28, -8 } do
			turn += 1
			pillar(structure, x, z, turn % 4)
		end
	end
	pillar(structure, 116, -8, 2)

	-- storage along the walls
	local storage = Build.model(cellar, "Storage")
	local seed = 70
	for _, x in { 46, 58, 70 } do
		seed += 1
		Props.agingRack(storage, CFrame.new(x, CY, NORTH + 1.5) * FACE_SOUTH, 10, seed)
	end
	seed += 1
	Props.agingRack(storage, CFrame.new(WEST + 1.5, CY, -28) * FACE_EAST, 10, seed)
	for i, x in { 52, 57, 62, 67 } do
		barrel(storage, CFrame.new(x, CY, SOUTH - 2) * yaw(-90), if i == 2 then "BRINE\n1987" else nil)
	end
	barrel(storage, CFrame.new(133.5, CY, 1.4), "GARY'S\nDO NOT")
	barrel(storage, CFrame.new(133.5, CY, -3.2), nil)
	-- old paintings leaning on the north wall, one turned to face it
	local paintings = CFrame.new(87.5, CY, NORTH) * FACE_SOUTH
	box(
		storage,
		"OldPaintings",
		Vector3.new(12.4, 4.4, 2.3),
		CFrame.new(87.5, CY + 2.2, NORTH + 1.15),
		C.Wood,
		HIDDEN
	)
	MeshKit.place(storage, Meshes.LeaningPaintings, paintings)
	Exhibits.writeOn(storage, Meshes.LeaningPaintings, "Label", paintings, "FAKE?\n(probably)", {
		color = C.Black,
		font = Enum.Font.PermanentMarker,
	})
	Props.crate(storage, CFrame.new(96, CY, NORTH + 2.5) * yaw(8), 4, "MUSEUM\nPROPERTY")
	Props.crate(storage, CFrame.new(101, CY, NORTH + 2.2) * yaw(-6), 3.4, nil)
	Props.crate(storage, CFrame.new(98.5, CY + 4, NORTH + 2.4) * yaw(20), 3, "SPARE\nHOLES")
	Props.crate(storage, CFrame.new(92, CY, -18) * yaw(30), 3.6, "FRAGILE")
	Props.crate(storage, CFrame.new(95.5, CY, -16) * yaw(-12), 3, nil)
	coveredStatue(storage, CFrame.new(60, CY, -18) * yaw(15), false)
	coveredStatue(storage, CFrame.new(76, CY, -18) * yaw(-20), true)

	-- the boiler and pipes along the south wall
	local services = Build.model(cellar, "Services")
	boiler(services, CFrame.new(WEST + 4, CY, SOUTH - 4) * yaw(-45))
	-- a copper and a steel pipe along the south wall under the beams, in 16-stud runs
	for x = WEST + 8, EAST - 8, 16 do
		MeshKit.place(services, Meshes.PipeRun, CFrame.new(x, CEILING, SOUTH))
	end
	MeshKit.place(services, Meshes.PipeValve, CFrame.new(86, CEILING - 2.15, SOUTH - 2))
	MeshKit.place(
		services,
		Meshes.WaterPuddle,
		CFrame.new(WEST + 9.5, CY, SOUTH - 8.5) * yaw(20),
		{ shadows = false }
	)
	MeshKit.place(services, Meshes.Drain, CFrame.new(WEST + 9, CY, SOUTH - 8), { shadows = false })

	-- details: mouse hole, cobwebs, signs, the Prize corner
	local details = Build.model(cellar, "Details")
	-- a mouse's front door in the foot of the west wall
	local door = CFrame.new(WEST + 0.26, CY, -12) * FACE_EAST -- stands proud of the skirting board
	MeshKit.place(details, Meshes.MouseDoor, door, { shadows = false })
	Exhibits.writeOn(details, Meshes.MouseDoor, "Sign", door, "NO CATS", {
		color = C.RedDark,
		font = Enum.Font.PermanentMarker,
	})
	-- cobwebs in the corners: each web's side wall is on its model's +X side
	for _, cf in
		{
			CFrame.new(WEST, CEILING, NORTH) * FACE_SOUTH,
			CFrame.new(WEST, CEILING, SOUTH) * FACE_EAST,
			CFrame.new(SEC.x0 - 0.5, CEILING, NORTH) * FACE_WEST,
			CFrame.new(EAST, CEILING, SOUTH),
		}
	do
		MeshKit.place(details, Meshes.CornerWeb, cf, { shadows = false })
	end
	Props.wallSign(
		details,
		CFrame.new(EAST, CY + 6, -12) * FACE_WEST,
		Vector2.new(5.4, 2.6),
		"CELLAR RULES\n1. No snacking\n2. No snacking\n3. Gary, no snacking",
		C.Cream,
		C.Black,
		Enum.Font.PermanentMarker
	)
	Props.wallSign(
		details,
		CFrame.new(EAST, CY + 9.6, -7.5) * FACE_WEST,
		Vector2.new(3, 1),
		"↑ HALL",
		C.Navy,
		C.White
	)
	box(details, "PrizeShadow", Vector3.new(9, 0.05, 2.4), CFrame.new(46, CY + 0.03, NORTH + 1.6), C.Black, {
		decor = true,
		Transparency = 0.4,
	})

	-- bare bulbs; the north-west corner is left dark on purpose
	local lights = Build.model(cellar, "Bulbs")
	for i, spot in
		{
			Vector2.new(60, -18),
			Vector2.new(76, -34),
			Vector2.new(76, -2),
			Vector2.new(92, -18),
			Vector2.new(108, -4),
			Vector2.new(104, -34),
		}
	do
		bulb(lights, spot.X, spot.Y, i * 47, i % 2 == 1)
	end

	securityRoom(cellar)
	return cellar
end

return Cellar
