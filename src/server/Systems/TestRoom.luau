--!strict
-- Builds a simple test room from code when you press Play, so there is somewhere to try sneaking.
-- It is a stand-in for the Gift Shop; the real museum will be built in Studio and replace it.
-- Layout: a loading dock with the van (where you spawn) and, through a doorway, the shop.

local Workspace = game:GetService("Workspace")

local TestRoom = {}

local MODEL_NAME = "TestRoom"
local FLOOR_TOP = 0.05 -- just above the Baseplate so the two never flicker

local Colors = {
	ShopFloor = Color3.fromRGB(196, 150, 104),
	DockFloor = Color3.fromRGB(120, 124, 132),
	Wall = Color3.fromRGB(240, 228, 205),
	Trim = Color3.fromRGB(120, 78, 52),
	Shelf = Color3.fromRGB(70, 110, 170),
	ShelfTop = Color3.fromRGB(95, 140, 205),
	Counter = Color3.fromRGB(180, 60, 60),
	Cheese = Color3.fromRGB(255, 200, 61),
	CheeseRind = Color3.fromRGB(235, 160, 40),
	Van = Color3.fromRGB(245, 245, 240),
	VanStripe = Color3.fromRGB(220, 70, 70),
	Glass = Color3.fromRGB(120, 170, 200),
	Tyre = Color3.fromRGB(35, 35, 40),
	Line = Color3.fromRGB(250, 210, 70),
}

local function part(
	parent: Instance,
	name: string,
	size: Vector3,
	cframe: CFrame,
	color: Color3,
	props: { [string]: any }?
): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Anchored = true
	p.Size = size
	p.CFrame = cframe
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	for key, value in props or {} do
		(p :: any)[key] = value
	end
	p.Parent = parent
	return p
end

local function model(parent: Instance, name: string): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

local function sign(parent: Instance, text: string, size: Vector3, cframe: CFrame)
	local board = part(parent, "Sign", size, cframe, Colors.Trim)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.TextScaled = true
	label.FontFace = Font.fromEnum(Enum.Font.FredokaOne)
	label.TextColor3 = Colors.Cheese
	label.Text = text
	label.Parent = gui
	gui.Parent = board
end

local function wall(parent: Instance, from: Vector3, to: Vector3, height: number)
	local mid = (from + to) / 2
	local length = (to - from).Magnitude
	local cf = CFrame.lookAt(
		Vector3.new(mid.X, FLOOR_TOP + height / 2, mid.Z),
		Vector3.new(to.X, FLOOR_TOP + height / 2, to.Z)
	)
	part(parent, "Wall", Vector3.new(1, height, length), cf, Colors.Wall)
	-- skirting board
	part(parent, "Trim", Vector3.new(1.3, 1, length), cf * CFrame.new(0, -height / 2 + 0.5, 0), Colors.Trim)
end

local function shelf(parent: Instance, position: Vector3, rotation: number)
	local m = model(parent, "Shelf")
	local base = CFrame.new(position) * CFrame.Angles(0, math.rad(rotation), 0)
	part(m, "Body", Vector3.new(12, 4.5, 3), base * CFrame.new(0, FLOOR_TOP + 2.25, 0), Colors.Shelf)
	part(m, "Top", Vector3.new(12.4, 0.4, 3.4), base * CFrame.new(0, FLOOR_TOP + 4.7, 0), Colors.ShelfTop)
	-- little cheese wedges for sale
	for i = -2, 2 do
		part(
			m,
			"CheeseWedge",
			Vector3.new(1.4, 1, 1.4),
			base * CFrame.new(i * 2.3, FLOOR_TOP + 5.4, 0) * CFrame.Angles(0, math.rad(i * 25), 0),
			Colors.Cheese
		)
	end
	m.PrimaryPart = m:FindFirstChild("Body") :: BasePart
end

local function cheeseWheel(parent: Instance, position: Vector3)
	local m = model(parent, "CheeseWheel")
	local cf = CFrame.new(position + Vector3.new(0, FLOOR_TOP + 1.2, 0)) * CFrame.Angles(0, 0, math.rad(90))
	part(m, "Rind", Vector3.new(2.4, 5, 5), cf, Colors.CheeseRind, { Shape = Enum.PartType.Cylinder })
	part(m, "Face", Vector3.new(2.5, 4.4, 4.4), cf, Colors.Cheese, { Shape = Enum.PartType.Cylinder })
end

local function van(parent: Instance, cframe: CFrame)
	local m = model(parent, "GetawayVan")
	local y = FLOOR_TOP
	part(m, "Body", Vector3.new(7, 6, 12), cframe * CFrame.new(0, y + 4, 1), Colors.Van)
	part(m, "Cab", Vector3.new(7, 4.5, 4), cframe * CFrame.new(0, y + 3.25, -7), Colors.Van)
	part(m, "Windshield", Vector3.new(6, 2, 0.3), cframe * CFrame.new(0, y + 4.5, -9.05), Colors.Glass, {
		Material = Enum.Material.Glass,
		Transparency = 0.2,
	})
	part(m, "StripeL", Vector3.new(0.1, 1, 12), cframe * CFrame.new(-3.55, y + 4, 1), Colors.VanStripe)
	part(m, "StripeR", Vector3.new(0.1, 1, 12), cframe * CFrame.new(3.55, y + 4, 1), Colors.VanStripe)
	for _, offset in
		{
			Vector3.new(-3.3, 0, -6),
			Vector3.new(3.3, 0, -6),
			Vector3.new(-3.3, 0, 4.5),
			Vector3.new(3.3, 0, 4.5),
		}
	do
		part(
			m,
			"Wheel",
			Vector3.new(1.2, 2.6, 2.6),
			cframe * CFrame.new(offset + Vector3.new(0, y + 1.3, 0)),
			Colors.Tyre,
			{ Shape = Enum.PartType.Cylinder }
		)
	end
	m.PrimaryPart = m:FindFirstChild("Body") :: BasePart
end

function TestRoom.build()
	local old = Workspace:FindFirstChild(MODEL_NAME)
	if old then
		old:Destroy()
	end
	local root = model(Workspace, MODEL_NAME)

	-- Our spawn replaces any spawn already in the place.
	for _, d in Workspace:GetDescendants() do
		if d:IsA("SpawnLocation") then
			d.Enabled = false
		end
	end

	-- Loading dock (south): open concrete pad with the van.
	local dock = model(root, "LoadingDock")
	part(dock, "Floor", Vector3.new(60, 1, 30), CFrame.new(0, FLOOR_TOP - 0.5, 25), Colors.DockFloor)
	for i = -2, 2 do
		part(
			dock,
			"ParkingLine",
			Vector3.new(0.4, 0.05, 10),
			CFrame.new(i * 10, FLOOR_TOP + 0.03, 33),
			Colors.Line
		)
	end
	van(dock, CFrame.new(18, 0, 26) * CFrame.Angles(0, math.rad(180), 0))
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "Spawn"
	spawn.Anchored = true
	spawn.Neutral = true
	spawn.Duration = 0
	spawn.Size = Vector3.new(6, 0.2, 6)
	spawn.CFrame = CFrame.new(-10, FLOOR_TOP + 0.1, 28)
	spawn.Color = Colors.Line
	spawn.Material = Enum.Material.SmoothPlastic
	spawn.Parent = dock

	-- Gift shop (north): 60 x 40 room, doorway in the middle of the south wall.
	local shop = model(root, "GiftShop")
	local height = 14
	part(shop, "Floor", Vector3.new(60, 1, 40), CFrame.new(0, FLOOR_TOP - 0.5, -10), Colors.ShopFloor, {
		Material = Enum.Material.WoodPlanks,
	})
	wall(shop, Vector3.new(-30, 0, -30), Vector3.new(30, 0, -30), height) -- north
	wall(shop, Vector3.new(-30, 0, -30), Vector3.new(-30, 0, 10), height) -- west
	wall(shop, Vector3.new(30, 0, -30), Vector3.new(30, 0, 10), height) -- east
	wall(shop, Vector3.new(-30, 0, 10), Vector3.new(-5, 0, 10), height) -- south, left of door
	wall(shop, Vector3.new(5, 0, 10), Vector3.new(30, 0, 10), height) -- south, right of door
	part(shop, "DoorLintel", Vector3.new(10, 4, 1), CFrame.new(0, FLOOR_TOP + height - 2, 10), Colors.Wall)
	sign(
		shop,
		"GIFT SHOP",
		Vector3.new(12, 2.5, 0.4),
		CFrame.new(0, FLOOR_TOP + height - 2, 10.7) * CFrame.Angles(0, math.rad(180), 0)
	)

	shelf(shop, Vector3.new(-14, 0, -4), 0)
	shelf(shop, Vector3.new(14, 0, -4), 0)
	shelf(shop, Vector3.new(-14, 0, -16), 0)
	shelf(shop, Vector3.new(14, 0, -16), 0)
	-- the counter where Gary will eat his sandwich
	part(shop, "Counter", Vector3.new(14, 4, 3), CFrame.new(0, FLOOR_TOP + 2, -25), Colors.Counter)
	part(shop, "CounterTop", Vector3.new(14.4, 0.4, 3.4), CFrame.new(0, FLOOR_TOP + 4.2, -25), Colors.Trim)
	cheeseWheel(shop, Vector3.new(-24, 0, -25))
	cheeseWheel(shop, Vector3.new(24, 0, 4))

	-- A measured lane along the west wall: one yellow line every 4 studs, to feel the speed difference.
	for i = 0, 8 do
		part(
			shop,
			"LaneMark",
			Vector3.new(4, 0.05, 0.3),
			CFrame.new(-26, FLOOR_TOP + 0.03, 6 - i * 4),
			Colors.Line
		)
	end
	sign(
		shop,
		"32 STUD LANE: 2s walking, 4s sneaking",
		Vector3.new(14, 1.6, 0.4),
		CFrame.new(-29.3, FLOOR_TOP + 6, -10) * CFrame.Angles(0, math.rad(90), 0)
	)
end

return TestRoom
