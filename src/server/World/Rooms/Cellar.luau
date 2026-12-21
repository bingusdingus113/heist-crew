--!strict
-- 6. The cellar under the Hall (down the hatch ladder) and the Security Room at its back.
-- Brick pillars, beams, pipes, a boiler, aging racks, barrels and dusty storage, lit by a few
-- bare bulbs. The north-west corner stays dark: a Prize spot hides under the rack there.
-- The Security Room has the camera monitors and the big switch that turns the cameras off.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local Props = require(World.Props)

local C = Build.Palette
local box, wedge, cyl, ball, post = Build.box, Build.wedge, Build.cylinder, Build.ball, Build.post
local ALONG_Z = Build.ALONG_Z
local DECOR = { decor = true }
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
local BRICK = Color3.fromRGB(150, 82, 64)
local COPPER = Color3.fromRGB(196, 116, 70)

---------------------------------------------------------------------------
-- Pieces
---------------------------------------------------------------------------
local function pillar(parent: Instance, x: number, z: number)
	local m = Build.model(parent, "Pillar")
	local h = CEILING - CY
	box(
		m,
		"Brick",
		Vector3.new(2.4, h, 2.4),
		CFrame.new(x, CY + h / 2, z),
		BRICK,
		{ Material = Enum.Material.Brick }
	)
	box(m, "Foot", Vector3.new(3, 0.8, 3), CFrame.new(x, CY + 0.4, z), Color3.fromRGB(120, 112, 100), DECOR)
	box(
		m,
		"Cap",
		Vector3.new(3, 0.62, 3),
		CFrame.new(x, CEILING - 0.29, z),
		Color3.fromRGB(120, 112, 100),
		DECOR
	)
	return m
end

local function bulb(parent: Instance, x: number, z: number, drop: number, shadows: boolean)
	local m = Build.model(parent, "Bulb")
	local at = Vector3.new(x, CEILING - drop, z)
	box(
		m,
		"Cord",
		Vector3.new(0.08, drop, 0.08),
		CFrame.new(at + Vector3.new(0, drop / 2, 0)),
		C.Black,
		DECOR
	)
	post(m, "Socket", 0.4, 0.4, CFrame.new(at + Vector3.new(0, 0.2, 0)), C.Charcoal, DECOR)
	local glass = ball(m, "Glass", 0.6, CFrame.new(at), BULB, { decor = true, Material = Enum.Material.Neon })
	Build.pointLight(glass, BULB, 18, 1.1, shadows)
	return m
end

-- Wooden barrel lying on its side in a cradle; `base` at floor level, the barrel runs along X.
local function barrel(parent: Instance, base: CFrame, label: string?)
	local m = Build.model(parent, "Barrel")
	local wood = Color3.fromRGB(140, 96, 58)
	for _, x in { -1, 1 } do
		box(m, "Cradle", Vector3.new(0.5, 1, 3), base * CFrame.new(x * 1.2, 0.5, 0), C.WoodDark)
	end
	local body = base * CFrame.new(0, 2.2, 0)
	cyl(m, "Body", 3.6, 3.4, body, wood, { Material = Enum.Material.Wood })
	cyl(m, "Belly", 1.8, 3.7, body, wood, DECOR)
	for _, x in { -1.5, -0.6, 0.6, 1.5 } do
		cyl(
			m,
			"Hoop",
			0.2,
			if math.abs(x) > 1 then 3.5 else 3.8,
			body * CFrame.new(x, 0, 0),
			C.Charcoal,
			DECOR
		)
	end
	cyl(m, "Lid", 0.1, 3.2, body * CFrame.new(-1.82, 0, 0), Color3.fromRGB(170, 120, 74), DECOR)
	post(m, "Tap", 0.6, 0.3, body * CFrame.new(-1.95, -0.9, 0), C.Brass, DECOR)
	if label then
		local tag =
			box(m, "Label", Vector3.new(0.05, 1, 1.8), body * CFrame.new(-1.88, 0.4, 0), C.Cream, DECOR)
		Build.text(tag, Enum.NormalId.Left, label, { color = C.Black, font = Enum.Font.PermanentMarker })
	end
	return m
end

-- A statue under a dust sheet. A tail pokes out from under one of them.
local function coveredStatue(parent: Instance, base: CFrame, seed: number, tail: boolean)
	local m = Build.model(parent, "CoveredStatue")
	local rng = Random.new(seed)
	local sheet = Color3.fromRGB(226, 222, 210)
	box(m, "Plinth", Vector3.new(3.6, 2.4, 3.6), base * CFrame.new(0, 1.2, 0), Color3.fromRGB(180, 174, 160))
	local h = rng:NextNumber(4, 5.5)
	box(
		m,
		"Sheet",
		Vector3.new(3.2, h, 3.2),
		base * CFrame.new(0, 2.4 + h / 2, 0),
		sheet,
		{ Material = Enum.Material.Fabric }
	)
	ball(
		m,
		"SheetTop",
		3.4,
		base * CFrame.new(0, 2.4 + h, 0),
		sheet,
		{ decor = true, Material = Enum.Material.Fabric }
	)
	for i = 0, 3 do
		wedge(
			m,
			"Drape",
			Vector3.new(3.8, h * 0.7, 0.9),
			base * CFrame.Angles(0, math.rad(i * 90), 0) * CFrame.new(0, 2.4 + h * 0.35, -1.9),
			sheet,
			{ decor = true, Material = Enum.Material.Fabric }
		)
	end
	if tail then
		local a = (base * CFrame.new(1.2, 0.3, -2.4)).Position
		local b = (base * CFrame.new(2.6, 0.2, -3.6)).Position
		cyl(
			m,
			"Tail",
			(b - a).Magnitude,
			0.25,
			CFrame.lookAt((a + b) / 2, b) * ALONG_Z,
			Exhibits.Colors.Bronze,
			DECOR
		)
	end
	return m
end

local function boiler(parent: Instance, base: CFrame)
	local m = Build.model(parent, "Boiler")
	post(m, "Tank", 7, 5, base, Color3.fromRGB(110, 116, 110), { Material = Enum.Material.Metal })
	ball(m, "Dome", 5, base * CFrame.new(0, 7, 0), Color3.fromRGB(110, 116, 110), DECOR)
	for _, y in { 1, 4, 6.4 } do
		post(m, "Band", 0.3, 5.15, base * CFrame.new(0, y, 0), C.Charcoal, DECOR)
	end
	local door = box(
		m,
		"Firebox",
		Vector3.new(1.6, 1.2, 0.3),
		base * CFrame.new(0, 1.8, -2.45),
		Color3.fromRGB(255, 120, 40),
		{
			decor = true,
			Material = Enum.Material.Neon,
		}
	)
	Build.pointLight(door, Color3.fromRGB(255, 130, 60), 12, 1.2)
	box(m, "FireboxFrame", Vector3.new(2.2, 1.8, 0.2), base * CFrame.new(0, 1.8, -2.4), C.Charcoal, DECOR)
	for i, x in { -0.9, 0.9 } do
		cyl(m, "Gauge", 0.2, 0.9, base * CFrame.new(x, 5, -2.5) * ALONG_Z, C.Cream, DECOR)
		box(
			m,
			"Needle",
			Vector3.new(0.06, 0.4, 0.05),
			base * CFrame.new(x, 5, -2.62) * CFrame.Angles(0, 0, math.rad(if i == 1 then -40 else 70)),
			C.Red,
			DECOR
		)
	end
	cyl(m, "Valve", 0.2, 1.4, base * CFrame.new(2.7, 3.5, 0), C.Red, DECOR)
	post(m, "Flue", -CY + CEILING - 8.5, 1, base * CFrame.new(0, 9, 0), C.Charcoal, DECOR)
	return m
end

local function mouseHole(parent: Instance, base: CFrame)
	local m = Build.model(parent, "MouseHole")
	cyl(m, "Hole", 0.2, 1.6, base * CFrame.new(0, 0, -0.05) * ALONG_Z, C.Black, DECOR)
	box(m, "HoleBottom", Vector3.new(1.6, 0.8, 0.22), base * CFrame.new(0, -0.4, -0.05), C.Black, DECOR)
	box(m, "Door", Vector3.new(0.7, 0.9, 0.06), base * CFrame.new(0.15, -0.3, -0.18) * yaw(-35), C.Red, DECOR)
	ball(m, "Knob", 0.1, base * CFrame.new(0.35, -0.3, -0.4), C.Brass, DECOR)
	box(m, "Mat", Vector3.new(0.9, 0.03, 0.5), base * CFrame.new(0, -0.79, -0.45), C.Teal, DECOR)
	local sign = box(m, "Sign", Vector3.new(1.2, 0.4, 0.05), base * CFrame.new(0, 1.1, -0.06), C.Cream, DECOR)
	Build.text(sign, Enum.NormalId.Front, "NO CATS", { color = C.RedDark, font = Enum.Font.PermanentMarker })
	return m
end

local function cobweb(parent: Instance, cf: CFrame, size: number)
	wedge(parent, "Cobweb", Vector3.new(0.05, size, size), cf, C.White, { decor = true, Transparency = 0.65 })
end

---------------------------------------------------------------------------
-- The Security Room
---------------------------------------------------------------------------
local function monitor(parent: Instance, cf: CFrame, label: string)
	box(parent, "Monitor", Vector3.new(2.8, 1.9, 0.5), cf * CFrame.new(0, 0, 0.25), C.Charcoal)
	local screen = box(
		parent,
		"Screen",
		Vector3.new(2.5, 1.6, 0.05),
		cf * CFrame.new(0, 0, -0.03),
		Color3.fromRGB(20, 40, 70),
		DECOR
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
	gui.Parent = screen
end

local function securityRoom(parent: Instance)
	local m = Build.model(parent, "SecurityRoom")
	local x0, x1 = SEC.x0 + 0.5, SEC.x1
	local z0, z1 = SEC.z0, SEC.z1 - 0.5
	local midZ = (z0 + z1) / 2

	-- monitor desk on the east wall
	local desk = CFrame.new(x1 - 1.6, CY, midZ) * FACE_WEST
	box(m, "DeskTop", Vector3.new(11, 0.35, 3.2), desk * CFrame.new(0, 3, 0), C.WoodLight)
	box(
		m,
		"DeskBody",
		Vector3.new(11, 2.8, 2.8),
		desk * CFrame.new(0, 1.4, 0.2),
		Color3.fromRGB(120, 130, 140)
	)
	local cams = {
		"CAM 1\nHALL WEST",
		"CAM 2\nHALL EAST",
		"CAM 3\nVAULT",
		"CAM 4\nLOADING DOCK",
		"CAM 5\nGIFT SHOP",
		"CAM 6\nSTINKY ROOM\n(no signal)",
	}
	for i, label in cams do
		local col = (i - 1) % 3
		local row = if i <= 3 then 1 else 0
		monitor(m, CFrame.new(x1 - 0.6, CY + 4.6 + row * 2.1, midZ + (col - 1) * 3) * FACE_WEST, label)
	end
	local glow =
		box(m, "MonitorGlow", Vector3.new(0.2, 0.2, 0.2), CFrame.new(x1 - 2.5, CY + 5.5, midZ), C.Sky, {
			decor = true,
			Transparency = 1,
		})
	Build.pointLight(glow, Color3.fromRGB(130, 170, 255), 12, 0.8)
	-- keyboard, donuts, coffee
	box(m, "Keyboard", Vector3.new(3, 0.15, 1), desk * CFrame.new(0, 3.25, -0.5), C.Charcoal, DECOR)
	local donuts = desk * CFrame.new(3.6, 3.2, -0.2) * yaw(10)
	box(m, "DonutBox", Vector3.new(2.6, 0.5, 2.2), donuts * CFrame.new(0, 0.25, 0), C.Pink, DECOR)
	box(
		m,
		"DonutLid",
		Vector3.new(2.6, 0.1, 2.2),
		donuts * CFrame.new(0, 1.2, 1.3) * CFrame.Angles(math.rad(70), 0, 0),
		C.Pink,
		DECOR
	)
	for i = 0, 2 do
		local d = donuts * CFrame.new(-0.8 + i * 0.8, 0.55, 0)
		cyl(m, "Donut", 0.35, 0.7, d * Build.UPRIGHT, Color3.fromRGB(214, 160, 100), DECOR)
		cyl(
			m,
			"Icing",
			0.1,
			0.6,
			d * CFrame.new(0, 0.18, 0) * Build.UPRIGHT,
			if i == 1 then C.Pink else C.WoodDark,
			DECOR
		)
	end
	post(m, "Mug", 0.7, 0.6, desk * CFrame.new(-3.8, 3.2, -0.6), C.White, DECOR)
	post(m, "Coffee", 0.05, 0.5, desk * CFrame.new(-3.8, 3.86, -0.6), C.WoodDark, DECOR)
	-- office chair
	local chair = CFrame.new(x1 - 5, CY, midZ) * FACE_EAST
	post(m, "ChairBase", 0.3, 2.2, chair, C.Charcoal, DECOR)
	post(m, "ChairPost", 1.8, 0.3, chair, C.Charcoal, DECOR)
	box(m, "ChairSeat", Vector3.new(2, 0.4, 2), chair * CFrame.new(0, 2, 0), C.Navy)
	box(m, "ChairBack", Vector3.new(2, 2.4, 0.3), chair * CFrame.new(0, 3.4, 1), C.Navy, DECOR)

	-- THE switch: cameras on/off, on the north wall
	local panel = CFrame.new((x0 + x1) / 2 + 2, CY + 5, z0) * FACE_SOUTH
	box(
		m,
		"SwitchBox",
		Vector3.new(3.4, 4.4, 0.8),
		panel * CFrame.new(0, 0, -0.4),
		Color3.fromRGB(110, 120, 130)
	)
	local label =
		box(m, "SwitchLabel", Vector3.new(3, 0.8, 0.05), panel * CFrame.new(0, 1.6, -0.83), C.Stripe, DECOR)
	Build.text(label, Enum.NormalId.Front, "CAMERAS", { color = C.Black, font = Enum.Font.GothamBlack })
	local onOff =
		box(m, "OnOff", Vector3.new(1.2, 2.4, 0.05), panel * CFrame.new(1, -0.5, -0.83), C.White, DECOR)
	Build.text(onOff, Enum.NormalId.Front, "ON\n\n\nOFF", { color = C.Black, font = Enum.Font.GothamBold })
	box(m, "Slot", Vector3.new(0.3, 2.4, 0.1), panel * CFrame.new(-0.4, -0.5, -0.83), C.Black, DECOR)
	box(
		m,
		"Lever",
		Vector3.new(0.3, 2, 0.3),
		panel * CFrame.new(-0.4, 0.2, -1.4) * CFrame.Angles(math.rad(35), 0, 0),
		C.Steel,
		DECOR
	)
	ball(m, "LeverKnob", 0.8, panel * CFrame.new(-0.4, 1.05, -1.95), C.Red, DECOR)
	ball(m, "OnLight", 0.35, panel * CFrame.new(1.2, 1.6, -0.9), Color3.fromRGB(80, 255, 120), {
		decor = true,
		Material = Enum.Material.Neon,
	})

	-- key cabinet, the heist counter, a water cooler
	local keys = CFrame.new(x0 + 4, CY + 6, z0) * FACE_SOUTH
	box(m, "KeyCabinet", Vector3.new(2.6, 2.4, 0.5), keys * CFrame.new(0, 0, -0.25), C.WoodDark, DECOR)
	for i = 0, 5 do
		local hook = keys * CFrame.new(-0.9 + (i % 3) * 0.9, 0.5 - math.floor(i / 3) * 1, -0.6)
		box(m, "Key", Vector3.new(0.2, 0.5, 0.05), hook, if i == 4 then C.Red else C.Brass, DECOR)
	end
	Props.wallSign(
		m,
		CFrame.new(x1 - 3.2, CY + 9.2, z1),
		Vector2.new(5.6, 1.8),
		"DAYS WITHOUT A HEIST:\n3,650",
		C.Charcoal,
		Color3.fromRGB(120, 255, 140),
		Enum.Font.Code
	)
	local cooler = CFrame.new(x0 + 1.4, CY, z1 - 1.4)
	box(m, "CoolerBody", Vector3.new(1.4, 3.4, 1.4), cooler * CFrame.new(0, 1.7, 0), C.White)
	post(m, "Jug", 1.6, 1.2, cooler * CFrame.new(0, 3.4, 0), Color3.fromRGB(150, 200, 240), {
		decor = true,
		Material = Enum.Material.Glass,
		Transparency = 0.35,
	})

	-- ceiling tube light
	local tube = box(
		m,
		"TubeLight",
		Vector3.new(0.6, 0.3, 6),
		CFrame.new((x0 + x1) / 2, CEILING - 0.4, midZ),
		C.White,
		{
			decor = true,
			Material = Enum.Material.Neon,
		}
	)
	local light = Instance.new("SurfaceLight")
	light.Face = Enum.NormalId.Bottom
	light.Color = Color3.fromRGB(230, 240, 255)
	light.Range = 14
	light.Angle = 120
	light.Brightness = 0.7
	light.Parent = tube

	-- glass in the two windows onto the cellar, and the door swung open into the room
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
		Color3.fromRGB(120, 130, 140)
	)
	Props.wallSign(
		m,
		CFrame.new(SEC.x0 - 0.5, CY + 9.4, doorZ) * FACE_WEST,
		Vector2.new(5, 1.2),
		"SECURITY",
		C.Navy,
		C.White
	)
	return m
end

---------------------------------------------------------------------------
function Cellar.build(parent: Instance)
	local cellar = Build.model(parent, "Cellar")

	local structure = Build.model(cellar, "Structure")
	for _, x in { 52, 68, 84, 100 } do
		for _, z in { -28, -8 } do
			pillar(structure, x, z)
		end
	end
	pillar(structure, 116, -8)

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
	-- old paintings leaning on the north wall
	for i = 0, 3 do
		local x = 84 + i * 0.6
		box(
			storage,
			"OldPainting",
			Vector3.new(5 - i * 0.4, 4 + i * 0.3, 0.3),
			CFrame.new(x + i * 1.6, CY + 2.2 + i * 0.15, NORTH + 0.8 + i * 0.35)
				* CFrame.Angles(math.rad(-12), 0, 0),
			if i % 2 == 0 then Exhibits.Colors.Gold else C.WoodDark,
			DECOR
		)
	end
	Props.crate(storage, CFrame.new(96, CY, NORTH + 2.5) * yaw(8), 4, "MUSEUM\nPROPERTY")
	Props.crate(storage, CFrame.new(101, CY, NORTH + 2.2) * yaw(-6), 3.4, nil)
	Props.crate(storage, CFrame.new(98.5, CY + 4, NORTH + 2.4) * yaw(20), 3, "SPARE\nHOLES")
	Props.crate(storage, CFrame.new(92, CY, -18) * yaw(30), 3.6, "FRAGILE")
	Props.crate(storage, CFrame.new(95.5, CY, -16) * yaw(-12), 3, nil)
	coveredStatue(storage, CFrame.new(60, CY, -18) * yaw(15), 1, false)
	coveredStatue(storage, CFrame.new(76, CY, -18) * yaw(-20), 2, true)

	-- the boiler and pipes along the south wall
	local services = Build.model(cellar, "Services")
	boiler(services, CFrame.new(WEST + 4, CY, SOUTH - 4) * yaw(-45))
	for i, spec in { { y = -2.2, d = 0.7, c = COPPER }, { y = -3.2, d = 0.9, c = C.Steel } } do
		local z = SOUTH - 0.8 - i * 0.6
		cyl(services, "Pipe", EAST - WEST, spec.d, CFrame.new((WEST + EAST) / 2, spec.y, z), spec.c, DECOR)
	end
	for x = WEST + 4, EAST - 4, 8 do
		box(
			services,
			"PipeBracket",
			Vector3.new(0.3, 2.2, 1.8),
			CFrame.new(x, -2.4, SOUTH - 1.5),
			C.Charcoal,
			DECOR
		)
	end
	cyl(services, "Valve", 0.2, 1.4, CFrame.new(80, -3.2, SOUTH - 2.6) * ALONG_Z, C.Red, DECOR)
	post(services, "Drain", 0.05, 1.6, CFrame.new(WEST + 9, CY, SOUTH - 8), C.Charcoal, DECOR)
	post(
		services,
		"Puddle",
		0.03,
		3.2,
		CFrame.new(WEST + 9.5, CY, SOUTH - 8.5),
		Color3.fromRGB(70, 90, 110),
		{
			decor = true,
			Reflectance = 0.4,
		}
	)

	-- details: mouse hole, cobwebs, signs, the Prize corner
	local details = Build.model(cellar, "Details")
	mouseHole(details, CFrame.new(WEST, CY + 0.8, -12) * FACE_EAST)
	for _, cf in
		{
			CFrame.new(WEST + 0.1, CEILING - 1.2, NORTH + 1.2),
			CFrame.new(WEST + 0.1, CEILING - 1.2, SOUTH - 1.2) * FACE_SOUTH,
			CFrame.new(SEC.x0 - 0.6, CEILING - 1.2, NORTH + 1.2),
			CFrame.new(EAST - 0.1, CEILING - 1.2, SOUTH - 1.2) * FACE_SOUTH,
		}
	do
		cobweb(details, cf, 2.4)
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
		bulb(lights, spot.X, spot.Y, 1.6, i % 2 == 1)
	end

	securityRoom(cellar)
	return cellar
end

return Cellar
