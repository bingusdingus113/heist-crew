--!strict
-- Everything outside the museum: the loading dock (spawn and getaway van), the front plaza with
-- the columned portico and a fountain, the side path, the back alley behind the staff wing, the
-- service yard, the street with a row of shops across it, the fence around it all, and the roofs
-- (rooftop units and the catwalk from the Stinky Room skylight to the Vault skylight).

local Build = require(script.Parent.Build)
local Arch = require(script.Parent.Arch)
local Exhibits = require(script.Parent.ExhibitProps)
local Layout = require(script.Parent.Layout)
local Props = require(script.Parent.Props)

local C = Build.Palette
local box, wedge, cyl, ball, post = Build.box, Build.wedge, Build.cylinder, Build.ball, Build.post
local DECOR = { decor = true }
local F = Layout.FLOOR
local GRASS = Layout.GRASS
local ROAD = Layout.ROAD

local Exterior = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local STONE = Color3.fromRGB(226, 214, 190)
local STONE_DARK = Color3.fromRGB(196, 184, 160)
local PAVING = Color3.fromRGB(214, 204, 184)
local LAMP_GREEN = Color3.fromRGB(40, 70, 56)
local FENCE = Color3.fromRGB(150, 110, 72)

-- A paved slab with its top at F, cut around holes.
local function paving(
	parent: Instance,
	name: string,
	rect: Arch.Rect,
	colour: Color3,
	material: Enum.Material,
	holes: { Arch.Rect }?
)
	Arch.slab(parent, name, rect, -0.5, F, colour, { Material = material }, holes)
end

---------------------------------------------------------------------------
-- Small outdoor props
---------------------------------------------------------------------------
local function plazaLamp(parent: Instance, base: CFrame)
	local m = Build.model(parent, "PlazaLamp")
	post(m, "Foot", 1.2, 1.4, base, LAMP_GREEN)
	post(m, "Pole", 11, 0.5, base, LAMP_GREEN)
	box(m, "CrossArm", Vector3.new(4, 0.3, 0.3), base * CFrame.new(0, 10.6, 0), LAMP_GREEN, DECOR)
	for _, x in { -2, 2 } do
		local globe = ball(m, "Globe", 1.4, base * CFrame.new(x, 11.5, 0), C.WarmLight, {
			decor = true,
			Material = Enum.Material.Neon,
		})
		post(m, "Cap", 0.3, 0.8, base * CFrame.new(x, 12.1, 0), LAMP_GREEN, DECOR)
		if x > 0 then
			Build.pointLight(globe, C.WarmLight, 24, 1.1, true)
		end
	end
	ball(m, "Finial", 0.5, base * CFrame.new(0, 11.3, 0), C.Brass, DECOR)
	return m
end

local function bench(parent: Instance, base: CFrame)
	local m = Build.model(parent, "ParkBench")
	for i = 0, 2 do
		box(m, "Slat", Vector3.new(6, 0.2, 0.5), base * CFrame.new(0, 1.8, -0.6 + i * 0.6), C.Wood)
	end
	for i = 0, 1 do
		box(
			m,
			"BackSlat",
			Vector3.new(6, 0.45, 0.15),
			base * CFrame.new(0, 2.6 + i * 0.6, 0.95) * CFrame.Angles(math.rad(-10), 0, 0),
			C.Wood,
			DECOR
		)
	end
	for _, x in { -2.6, 2.6 } do
		box(m, "Leg", Vector3.new(0.3, 1.8, 2), base * CFrame.new(x, 0.9, 0), C.Charcoal, DECOR)
		box(m, "Arm", Vector3.new(0.3, 0.2, 1.8), base * CFrame.new(x, 2.6, 0.1), C.Charcoal, DECOR)
	end
	return m
end

local function bin(parent: Instance, base: CFrame, colour: Color3)
	local m = Build.model(parent, "Bin")
	post(m, "Body", 2.8, 1.8, base, colour)
	post(m, "Lid", 0.3, 2, base * CFrame.new(0, 2.8, 0), C.Charcoal, DECOR)
	return m
end

local function planter(parent: Instance, base: CFrame, length: number, seed: number)
	local m = Build.model(parent, "Planter")
	local rng = Random.new(seed)
	box(m, "Box", Vector3.new(length, 1.8, 2.6), base * CFrame.new(0, 0.9, 0), STONE_DARK)
	box(m, "Soil", Vector3.new(length - 0.4, 0.1, 2.2), base * CFrame.new(0, 1.82, 0), C.Bark, DECOR)
	local x = -length / 2 + 0.8
	while x < length / 2 - 0.6 do
		ball(
			m,
			"Leaves",
			rng:NextNumber(1, 1.4),
			base * CFrame.new(x, 2.3, rng:NextNumber(-0.4, 0.4)),
			C.Leaf,
			DECOR
		)
		ball(
			m,
			"Flower",
			0.45,
			base * CFrame.new(x + 0.2, 2.9, rng:NextNumber(-0.5, 0.5)),
			({ C.Pink, C.Cheese, C.Red, C.White })[rng:NextInteger(1, 4)],
			DECOR
		)
		x += rng:NextNumber(0.9, 1.3)
	end
	return m
end

local function fence(parent: Instance, a: Vector3, b: Vector3, height: number)
	local m = Build.model(parent, "Fence")
	local flatA, flatB = Vector3.new(a.X, 0, a.Z), Vector3.new(b.X, 0, b.Z)
	local length = (flatB - flatA).Magnitude
	local dir = (flatB - flatA).Unit
	local rot = CFrame.lookAt(Vector3.zero, dir)
	local count = math.max(1, math.floor(length / 8))
	for i = 0, count do
		local p = flatA:Lerp(flatB, i / count)
		box(
			m,
			"Post",
			Vector3.new(0.6, height + 0.4, 0.6),
			CFrame.new(p.X, GRASS + (height + 0.4) / 2, p.Z) * rot,
			C.WoodDark
		)
	end
	local mid = (flatA + flatB) / 2
	for _, y in { 1.2, height - 0.6 } do
		box(
			m,
			"Rail",
			Vector3.new(0.3, 0.4, length),
			CFrame.new(mid.X, GRASS + y, mid.Z) * rot,
			C.WoodDark,
			DECOR
		)
	end
	box(
		m,
		"Boards",
		Vector3.new(0.2, height - 0.2, length),
		CFrame.new(mid.X, GRASS + height / 2, mid.Z) * rot,
		FENCE,
		{
			Material = Enum.Material.WoodPlanks,
		}
	)
	return m
end

-- A low stone wall with iron railings between stone piers, along Z at `x`.
local function railing(parent: Instance, x: number, z0: number, z1: number)
	local m = Build.model(parent, "Railing")
	local length = z1 - z0
	local mid = (z0 + z1) / 2
	box(m, "LowWall", Vector3.new(1.2, 1.6, length), CFrame.new(x, F + 0.8, mid), STONE)
	box(m, "WallCap", Vector3.new(1.5, 0.3, length + 0.2), CFrame.new(x, F + 1.75, mid), STONE_DARK, DECOR)
	local piers = math.max(1, math.floor(length / 9))
	for i = 0, piers do
		local z = z0 + length * i / piers
		box(m, "Pier", Vector3.new(1.8, 5.2, 1.8), CFrame.new(x, F + 2.6, z), STONE)
		box(m, "PierCap", Vector3.new(2.2, 0.4, 2.2), CFrame.new(x, F + 5.4, z), STONE_DARK, DECOR)
		ball(m, "PierBall", 1, CFrame.new(x, F + 6.1, z), STONE_DARK, DECOR)
	end
	box(m, "TopRail", Vector3.new(0.25, 0.25, length), CFrame.new(x, F + 4.6, mid), C.Black, DECOR)
	local bars = math.floor(length / 1.2)
	for i = 1, bars - 1 do
		local z = z0 + length * i / bars
		local nearPier = math.abs((z - z0) / length * piers - math.floor((z - z0) / length * piers + 0.5))
			* (length / piers)
		if nearPier > 1.1 then
			box(m, "Bar", Vector3.new(0.18, 2.9, 0.18), CFrame.new(x, F + 3.2, z), C.Black, DECOR)
		end
	end
	return m
end

local function fountain(parent: Instance, centre: CFrame)
	local m = Build.model(parent, "Fountain")
	-- the pool: a ring of stone segments round a sunken basin, so the water shows
	local segments = 20
	for i = 0, segments - 1 do
		local around = centre * CFrame.Angles(0, i * 2 * math.pi / segments, 0)
		box(m, "Rim", Vector3.new(2.1, 1.6, 0.7), around * CFrame.new(0, 0.8, -6.15), STONE, {
			Material = Enum.Material.Limestone,
		})
		box(m, "RimTop", Vector3.new(2.22, 0.3, 1.0), around * CFrame.new(0, 1.65, -6.2), STONE_DARK, DECOR)
	end
	post(m, "Basin", 0.25, 11.8, centre * CFrame.new(0, 0.02, 0), Color3.fromRGB(56, 92, 112))
	post(m, "Water", 0.1, 11.8, centre * CFrame.new(0, 1.15, 0), Color3.fromRGB(90, 170, 210), {
		decor = true,
		Material = Enum.Material.Glass,
		Transparency = 0.35,
		Reflectance = 0.25,
	})
	post(m, "Column", 4.5, 1.4, centre, STONE)
	post(m, "Bowl", 0.8, 4.4, centre * CFrame.new(0, 4.3, 0), STONE)
	post(m, "BowlWater", 0.1, 4, centre * CFrame.new(0, 5.05, 0), Color3.fromRGB(90, 170, 210), {
		decor = true,
		Material = Enum.Material.Glass,
		Transparency = 0.3,
	})
	-- a golden cheese wedge on top
	local wedgeTop = centre * CFrame.new(0, 6.4, 0) * yaw(30)
	wedge(m, "GoldenCheese", Vector3.new(1.6, 2.2, 3), wedgeTop, Exhibits.Colors.Gold, { Reflectance = 0.25 })
	-- holes: flat discs on the wedge's triangular sides
	for _, p in
		{
			Vector3.new(0.81, -0.3, 0.6),
			Vector3.new(-0.81, 0.2, 0.9),
			Vector3.new(0.81, 0.5, 1.2),
			Vector3.new(-0.81, -0.6, -0.4),
		}
	do
		cyl(m, "Hole", 0.06, 0.5, wedgeTop * CFrame.new(p), Color3.fromRGB(170, 128, 40), DECOR)
	end
	local spout = box(m, "Spout", Vector3.new(0.4, 0.4, 0.4), centre * CFrame.new(0, 7.8, 0), C.Sky, {
		decor = true,
		Transparency = 1,
	})
	local water = Instance.new("ParticleEmitter")
	water.Name = "Spray"
	water.Color = ColorSequence.new(Color3.fromRGB(200, 230, 255))
	water.LightEmission = 0.3
	water.Size =
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0.15) })
	water.Transparency =
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 0.9) })
	water.Lifetime = NumberRange.new(0.9, 1.2)
	water.Rate = 70
	water.Speed = NumberRange.new(5, 6.5)
	water.SpreadAngle = Vector2.new(22, 22)
	water.Acceleration = Vector3.new(0, -16, 0)
	water.EmissionDirection = Enum.NormalId.Top
	water.Parent = spout
	local glow = box(
		m,
		"Glow",
		Vector3.new(0.2, 0.2, 0.2),
		centre * CFrame.new(0, 1.4, 0),
		C.Sky,
		{ decor = true, Transparency = 1 }
	)
	Build.pointLight(glow, Color3.fromRGB(120, 190, 255), 12, 0.8)
	return m
end

-- A plump town pigeon. Faces -Z.
local function pigeon(parent: Instance, base: CFrame)
	local m = Build.model(parent, "Pigeon")
	local grey = Color3.fromRGB(128, 132, 146)
	ball(m, "Body", 0.75, base * CFrame.new(0, 0.42, 0.05), grey, DECOR)
	ball(m, "Neck", 0.46, base * CFrame.new(0, 0.7, -0.22), Color3.fromRGB(96, 124, 120), DECOR)
	ball(m, "Head", 0.4, base * CFrame.new(0, 0.92, -0.32), grey:Lerp(C.Black, 0.15), DECOR)
	box(m, "Beak", Vector3.new(0.08, 0.08, 0.2), base * CFrame.new(0, 0.9, -0.56), C.Charcoal, DECOR)
	box(
		m,
		"Tail",
		Vector3.new(0.34, 0.08, 0.5),
		base * CFrame.new(0, 0.42, 0.55) * CFrame.Angles(math.rad(15), 0, 0),
		grey:Lerp(C.Black, 0.3),
		DECOR
	)
	for _, side in { -1, 1 } do
		box(
			m,
			"Wing",
			Vector3.new(0.06, 0.4, 0.6),
			base * CFrame.new(side * 0.36, 0.48, 0.12),
			grey:Lerp(C.Black, 0.2),
			DECOR
		)
		post(m, "Leg", 0.12, 0.06, base * CFrame.new(side * 0.12, 0, 0), C.Orange, DECOR)
	end
	return m
end

-- A ginger cat asleep in a loaf. Faces -Z.
local function sleepingCat(parent: Instance, base: CFrame)
	local m = Build.model(parent, "SleepingCat")
	local fur = Color3.fromRGB(226, 140, 62)
	ball(m, "Body", 1.25, base * CFrame.new(0, 0.5, 0.1), fur, DECOR)
	ball(m, "Haunch", 1.05, base * CFrame.new(0, 0.45, 0.72), fur, DECOR)
	ball(m, "Head", 0.82, base * CFrame.new(0.05, 0.55, -0.62), fur, DECOR)
	for _, side in { -1, 1 } do
		box(
			m,
			"Ear",
			Vector3.new(0.26, 0.26, 0.08),
			base * CFrame.new(0.05 + side * 0.22, 0.92, -0.62) * CFrame.Angles(0, 0, math.rad(45)),
			fur,
			DECOR
		)
		box(
			m,
			"ClosedEye",
			Vector3.new(0.18, 0.04, 0.05),
			base * CFrame.new(0.05 + side * 0.17, 0.6, -1.0),
			C.Black,
			DECOR
		)
	end
	ball(m, "Nose", 0.12, base * CFrame.new(0.05, 0.48, -1.02), C.Pink, DECOR)
	for _, spot in { Vector3.new(0.1, 0.98, 0.15), Vector3.new(-0.15, 0.85, 0.75) } do
		ball(m, "Patch", 0.45, base * CFrame.new(spot), Color3.fromRGB(176, 96, 40), DECOR)
	end
	cyl(
		m,
		"Tail",
		1.5,
		0.24,
		base * CFrame.new(0.58, 0.14, 0.25) * Build.ALONG_Z,
		Color3.fromRGB(196, 112, 48),
		DECOR
	)
	return m
end

local function ticketBooth(parent: Instance, base: CFrame)
	local m = Build.model(parent, "TicketBooth")
	box(m, "Body", Vector3.new(6, 6.5, 5), base * CFrame.new(0, 3.25, 0), C.Teal)
	box(m, "Roof", Vector3.new(7.4, 0.8, 6.4), base * CFrame.new(0, 6.9, 0), C.TealDark)
	box(m, "Counter", Vector3.new(4.6, 0.3, 1), base * CFrame.new(0, 3.2, -2.9), C.WoodLight, DECOR)
	box(m, "Shutter", Vector3.new(4.4, 2.6, 0.1), base * CFrame.new(0, 4.6, -2.53), C.Steel, DECOR)
	for i = 0, 6 do
		box(
			m,
			"ShutterLine",
			Vector3.new(4.4, 0.06, 0.05),
			base * CFrame.new(0, 3.5 + i * 0.36, -2.6),
			C.Charcoal,
			DECOR
		)
	end
	local sign = box(m, "Sign", Vector3.new(5, 1.2, 0.3), base * CFrame.new(0, 8, -2.6), C.Cheese)
	Build.text(sign, Enum.NormalId.Front, "TICKETS", { color = C.Navy })
	local closed =
		box(m, "Closed", Vector3.new(2.4, 0.9, 0.05), base * CFrame.new(0, 4.6, -2.62), C.White, DECOR)
	Build.text(closed, Enum.NormalId.Front, "CLOSED", { color = C.Red, font = Enum.Font.GothamBlack })
	local price =
		box(m, "Prices", Vector3.new(1.6, 2.2, 0.05), base * CFrame.new(2.2, 1.6, -2.53), C.Cream, DECOR)
	Build.text(
		price,
		Enum.NormalId.Front,
		"ADULT $5\nKIDS $2\nMICE FREE",
		{ color = C.Black, font = Enum.Font.GothamBold }
	)
	return m
end

local function dumpster(parent: Instance, base: CFrame, label: string)
	local m = Build.model(parent, "Dumpster")
	local green = Color3.fromRGB(46, 110, 70)
	box(
		m,
		"Body",
		Vector3.new(7, 4.4, 4),
		base * CFrame.new(0, 2.6, 0),
		green,
		{ Material = Enum.Material.Metal }
	)
	for _, x in { -1.8, 1.8 } do
		box(
			m,
			"Lid",
			Vector3.new(3.4, 0.25, 4.2),
			base * CFrame.new(x, 4.95, 0.1) * CFrame.Angles(math.rad(if x < 0 then 0 else -8), 0, 0),
			Color3.fromRGB(36, 40, 44),
			DECOR
		)
	end
	for _, x in { -3, 3 } do
		for _, z in { -1.6, 1.6 } do
			ball(m, "Wheel", 0.8, base * CFrame.new(x, 0.4, z), C.Black, DECOR)
		end
	end
	local sign = box(m, "Label", Vector3.new(4, 1, 0.05), base * CFrame.new(0, 3, -2.03), C.White, DECOR)
	Build.text(sign, Enum.NormalId.Front, label, { color = C.Black, font = Enum.Font.GothamBlack })
	box(m, "Bag", Vector3.new(1.6, 1.4, 1.6), base * CFrame.new(2.2, 5.6, 0.2) * yaw(20), C.Black, DECOR)
	return m
end

-- Little hatchback, about 11 long. Front faces -Z.
local function car(parent: Instance, base: CFrame, colour: Color3, plate: string)
	local m = Build.model(parent, "Car")
	box(m, "Body", Vector3.new(5.4, 2.2, 10.6), base * CFrame.new(0, 2.1, 0), colour)
	box(m, "Cabin", Vector3.new(5, 2.2, 6), base * CFrame.new(0, 4.3, 0.9), colour)
	box(
		m,
		"Windscreen",
		Vector3.new(4.6, 1.8, 0.1),
		base * CFrame.new(0, 4.4, -2.12),
		Color3.fromRGB(150, 190, 220),
		{
			decor = true,
			Material = Enum.Material.Glass,
			Transparency = 0.2,
		}
	)
	for _, x in { -2.52, 2.52 } do
		box(
			m,
			"SideWindow",
			Vector3.new(0.1, 1.6, 5.2),
			base * CFrame.new(x, 4.4, 0.9),
			Color3.fromRGB(150, 190, 220),
			{
				decor = true,
				Material = Enum.Material.Glass,
				Transparency = 0.2,
			}
		)
		for _, z in { -3.4, 3.4 } do
			cyl(m, "Wheel", 1, 2.4, base * CFrame.new(x * 0.95, 1.2, z), C.Black, DECOR)
			cyl(m, "Hubcap", 1.05, 1.2, base * CFrame.new(x * 0.95, 1.2, z), C.Chrome, DECOR)
		end
	end
	for _, x in { -1.8, 1.8 } do
		box(m, "Headlight", Vector3.new(1, 0.6, 0.1), base * CFrame.new(x, 2.4, -5.32), C.WarmLight, DECOR)
		box(m, "Taillight", Vector3.new(0.9, 0.5, 0.1), base * CFrame.new(x, 2.5, 5.32), C.Red, DECOR)
	end
	local plateBox =
		box(m, "Plate", Vector3.new(2, 0.6, 0.06), base * CFrame.new(0, 1.6, 5.33), C.White, DECOR)
	Build.text(plateBox, Enum.NormalId.Back, plate, { color = C.Navy, font = Enum.Font.GothamBlack })
	return m
end

-- The town's only police car, parked for the night with its lights off.
local function policeCar(parent: Instance, base: CFrame)
	local m = car(parent, base, C.White, "COP 1")
	m.Name = "PoliceCar"
	box(m, "LightBarRed", Vector3.new(1.8, 0.5, 1), base * CFrame.new(-0.9, 5.65, 0.6), C.RedDark, DECOR)
	box(m, "LightBarBlue", Vector3.new(1.8, 0.5, 1), base * CFrame.new(0.9, 5.65, 0.6), C.Navy, DECOR)
	box(m, "Bonnet", Vector3.new(5.44, 0.1, 3.2), base * CFrame.new(0, 3.22, -3.6), C.Navy, DECOR)
	for _, side in { -1, 1 } do
		local panel = box(
			m,
			"DoorPanel",
			Vector3.new(0.06, 1, 4.2),
			base * CFrame.new(side * 2.73, 2.3, 0.4),
			C.Navy,
			DECOR
		)
		Build.text(
			panel,
			if side > 0 then Enum.NormalId.Right else Enum.NormalId.Left,
			"POLICE",
			{ color = C.White, font = Enum.Font.GothamBlack }
		)
	end
	local note = box(m, "Note", Vector3.new(2.2, 0.06, 1.4), base * CFrame.new(0, 5.42, 2.6), C.Stripe, DECOR)
	Build.text(note, Enum.NormalId.Top, "BACK AT 9\nzzz", { color = C.Black, font = Enum.Font.GothamBlack })
	return m
end

local function forklift(parent: Instance, base: CFrame)
	local m = Build.model(parent, "Forklift")
	box(m, "Body", Vector3.new(4, 2.6, 6), base * CFrame.new(0, 2.1, 0.6), C.Orange)
	box(m, "Counterweight", Vector3.new(4.2, 2.2, 1.4), base * CFrame.new(0, 2.4, 3.8), C.Charcoal)
	box(m, "Seat", Vector3.new(1.8, 1.4, 1.6), base * CFrame.new(0, 4, 1.4), C.Black, DECOR)
	for _, x in { -1.8, 1.8 } do
		box(m, "CagePost", Vector3.new(0.25, 4, 0.25), base * CFrame.new(x, 5.4, -0.6), C.Charcoal, DECOR)
		box(m, "CagePost", Vector3.new(0.25, 4, 0.25), base * CFrame.new(x, 5.4, 2.8), C.Charcoal, DECOR)
		box(m, "Mast", Vector3.new(0.4, 8, 0.5), base * CFrame.new(x * 0.6, 4.4, -2.6), C.Charcoal, DECOR)
		box(m, "Fork", Vector3.new(0.4, 0.2, 4), base * CFrame.new(x * 0.5, 0.5, -4.6), C.Steel, DECOR)
		for _, z in { -1.4, 2.6 } do
			cyl(m, "Wheel", 0.9, 2, base * CFrame.new(x * 1.05, 1, z), C.Black, DECOR)
		end
	end
	box(m, "CageTop", Vector3.new(3.9, 0.25, 3.7), base * CFrame.new(0, 7.4, 1.1), C.Charcoal, DECOR)
	box(
		m,
		"Steering",
		Vector3.new(0.9, 0.12, 0.9),
		base * CFrame.new(0, 4.4, 0.2) * CFrame.Angles(math.rad(-30), 0, 0),
		C.Black,
		DECOR
	)
	return m
end

local function acUnit(parent: Instance, base: CFrame)
	local m = Build.model(parent, "AirCon")
	box(m, "Body", Vector3.new(5, 3, 4), base * CFrame.new(0, 1.5, 0), Color3.fromRGB(196, 200, 206))
	cyl(m, "FanRing", 0.3, 3, base * CFrame.new(0, 3.1, 0) * Build.UPRIGHT, C.Charcoal, DECOR)
	for i = 0, 2 do
		box(
			m,
			"Blade",
			Vector3.new(0.6, 0.08, 1.3),
			base * CFrame.new(0, 3.2, 0) * yaw(i * 120 + 15) * CFrame.new(0, 0, -0.65),
			C.Steel,
			DECOR
		)
	end
	for i = 0, 4 do
		box(
			m,
			"Grille",
			Vector3.new(0.1, 1.8, 0.05),
			base * CFrame.new(-2 + i, 1.5, -2.03),
			C.Charcoal,
			DECOR
		)
	end
	box(m, "Pipe", Vector3.new(0.4, 0.4, 3), base * CFrame.new(2.2, 0.4, 2.6), C.Steel, DECOR)
	return m
end

local function vent(parent: Instance, base: CFrame)
	local m = Build.model(parent, "Vent")
	post(m, "Stack", 2.2, 1.2, base, C.Steel)
	post(m, "Cap", 0.5, 2, base * CFrame.new(0, 2.4, 0), C.Steel, DECOR)
	return m
end

local function wallLamp(parent: Instance, base: CFrame)
	local m = Build.model(parent, "WallLamp")
	box(m, "Plate", Vector3.new(0.9, 1.2, 0.2), base * CFrame.new(0, 0, -0.1), C.Charcoal, DECOR)
	box(m, "Arm", Vector3.new(0.2, 0.2, 1.2), base * CFrame.new(0, 0.5, -0.6), C.Charcoal, DECOR)
	post(m, "Shade", 0.5, 1.4, base * CFrame.new(0, 0.6, -1.2), C.Charcoal, DECOR)
	local bulb = ball(
		m,
		"Bulb",
		0.6,
		base * CFrame.new(0, 0.4, -1.2),
		C.WarmLight,
		{ decor = true, Material = Enum.Material.Neon }
	)
	Build.spotLight(bulb, Enum.NormalId.Bottom, C.WarmLight, 20, 90, 1.6)
	return m
end

local function drainpipe(parent: Instance, x: number, z: number, top: number)
	cyl(parent, "Drainpipe", top - F, 0.6, CFrame.new(x, (F + top) / 2, z) * Build.UPRIGHT, C.Charcoal, DECOR)
	box(parent, "DrainShoe", Vector3.new(0.7, 0.6, 1.2), CFrame.new(x, F + 0.3, z), C.Charcoal, DECOR)
end

local function floodlight(parent: Instance, base: CFrame, target: Vector3)
	local m = Build.model(parent, "Floodlight")
	box(m, "Foot", Vector3.new(1, 0.4, 1), base * CFrame.new(0, 0.2, 0), C.Charcoal, DECOR)
	local head = CFrame.lookAt((base * CFrame.new(0, 0.9, 0)).Position, target)
	local lamp = box(m, "Head", Vector3.new(1.2, 1, 0.8), head, C.Charcoal, DECOR)
	box(m, "Lens", Vector3.new(1, 0.8, 0.05), head * CFrame.new(0, 0, -0.42), C.WarmLight, {
		decor = true,
		Material = Enum.Material.Neon,
	})
	local light = Build.spotLight(lamp, Enum.NormalId.Front, Color3.fromRGB(255, 226, 180), 40, 45, 2.2)
	light.Shadows = false
	return m
end

---------------------------------------------------------------------------
-- Loading dock: van, spawn, crates, forklift
---------------------------------------------------------------------------
local function dock(parent: Instance)
	local m = Build.model(parent, "LoadingDock")
	local d = Layout.Dock
	paving(m, "DockSlab", { x0 = d.x0, x1 = d.x1, z0 = 10.5, z1 = d.z1 }, C.Concrete, Enum.Material.Concrete)
	for x = -28, 56, 14 do
		box(
			m,
			"Joint",
			Vector3.new(0.15, 0.04, d.z1 - 10.5),
			CFrame.new(x, F + 0.01, (10.5 + d.z1) / 2),
			C.Charcoal,
			DECOR
		)
	end
	for _, x in { 3, 17 } do
		box(m, "BayLine", Vector3.new(0.5, 0.05, 14), CFrame.new(x, F + 0.02, 30), C.Stripe, DECOR)
	end
	box(m, "BayLineBack", Vector3.new(14.5, 0.05, 0.5), CFrame.new(10, F + 0.02, 23), C.Stripe, DECOR)
	local zone =
		box(m, "LoadingZone", Vector3.new(14, 0.05, 3), CFrame.new(10, F + 0.02, 39.5), C.Concrete, DECOR)
	Build.text(
		zone,
		Enum.NormalId.Top,
		"LOADING ZONE",
		{ color = C.Stripe, font = Enum.Font.GothamBlack, pixelsPerStud = 30 }
	)
	for i = 0, 9 do
		box(
			m,
			"Hazard",
			Vector3.new(1.4, 0.05, 1),
			CFrame.new(-27 + i * 6, F + 0.02, 11.2) * yaw(35),
			C.Stripe,
			DECOR
		)
	end
	-- keep the escape door clear
	local escape = Layout.Doors.HallEscape
	local red = Color3.fromRGB(176, 52, 46)
	local markW, markD = escape.width + 2, 8
	for _, side in { -1, 1 } do
		box(
			m,
			"KeepClearLine",
			Vector3.new(markW, 0.05, 0.5),
			CFrame.new(escape.x, F + 0.025, 15 + side * (markD / 2 - 0.25)),
			red,
			DECOR
		)
		box(
			m,
			"KeepClearLine",
			Vector3.new(0.5, 0.05, markD - 1),
			CFrame.new(escape.x + side * (markW / 2 - 0.25), F + 0.025, 15),
			red,
			DECOR
		)
	end
	local clear = box(
		m,
		"KeepClearText",
		Vector3.new(escape.width, 0.07, 3),
		CFrame.new(escape.x, F + 0.03, 16.5),
		C.Concrete,
		{ decor = true, Transparency = 1 }
	)
	Build.text(
		clear,
		Enum.NormalId.Top,
		"KEEP CLEAR",
		{ color = Color3.fromRGB(176, 52, 46), font = Enum.Font.GothamBlack, pixelsPerStud = 30 }
	)

	Props.van(m, CFrame.new(10, F, 31.5) * FACE_SOUTH)
	Props.cone(m, CFrame.new(3.5, F, 21.5))
	Props.cone(m, CFrame.new(17, F, 21.5))
	Props.bollard(m, CFrame.new(-7.5, F, 12.5))
	Props.bollard(m, CFrame.new(7.5, F, 12.5))
	Props.pallet(m, CFrame.new(-34, F, 20))
	Props.crate(m, CFrame.new(-35, F + 0.6, 19) * yaw(5), 4, "CHEESE")
	Props.crate(m, CFrame.new(-31, F + 0.6, 21) * yaw(-10), 3.4, nil)
	Props.crate(m, CFrame.new(-34.5, F + 4.6, 19.3) * yaw(20), 3, "THIS SIDE UP")
	Props.pallet(m, CFrame.new(-36, F, 30) * yaw(10))
	Props.crate(m, CFrame.new(-36, F + 0.6, 30) * yaw(14), 4, "AGED")
	Props.crate(m, CFrame.new(-26, F, 37) * yaw(-25), 3.2, nil)
	Props.cone(m, CFrame.new(-21, F, 31))
	forklift(m, CFrame.new(32, F, 30) * yaw(-150))
	Props.pallet(m, CFrame.new(38, F, 22) * yaw(4))
	Props.crate(m, CFrame.new(38, F + 0.6, 22) * yaw(6), 3.6, "GOUDA\nFRAGILE")
	Props.crate(m, CFrame.new(41.5, F, 25) * yaw(-12), 3, nil)
	bin(m, CFrame.new(-20, F, 12.6), Color3.fromRGB(60, 110, 160))
	bin(m, CFrame.new(-17.6, F, 12.6), Color3.fromRGB(60, 140, 80))
	Props.wallSign(
		m,
		CFrame.new(-24, F + 13.4, 10.5) * FACE_SOUTH,
		Vector2.new(8, 1.6),
		"LOADING DOCK",
		C.Charcoal,
		C.Stripe
	)

	-- the spawn pad, painted like the bay lines
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "Spawn"
	spawn.Anchored = true
	spawn.Neutral = true
	spawn.Duration = 0
	spawn.Size = Vector3.new(6, 0.1, 6)
	spawn.CFrame = CFrame.new(-10, F + 0.05, 28)
	spawn.Transparency = 1
	spawn.CanCollide = false
	spawn.Parent = m
	for _, offset in { Vector3.new(0, 0, -3), Vector3.new(0, 0, 3) } do
		box(
			m,
			"SpawnEdge",
			Vector3.new(6.4, 0.06, 0.4),
			CFrame.new(-10, F + 0.03, 28) + offset,
			C.Stripe,
			DECOR
		)
	end
	for _, offset in { Vector3.new(-3, 0, 0), Vector3.new(3, 0, 0) } do
		box(
			m,
			"SpawnEdge",
			Vector3.new(0.4, 0.06, 6.4),
			CFrame.new(-10, F + 0.03, 28) + offset,
			C.Stripe,
			DECOR
		)
	end

	-- divider between the dock and the front plaza: a low wall with hedges and a gap
	for _, span in { { 10.5, 26 }, { 34, Layout.Dock.z1 - 1 } } do
		local z0, z1 = span[1], span[2]
		box(
			m,
			"LowWall",
			Vector3.new(1.6, 2.6, z1 - z0),
			CFrame.new(Layout.Dock.x1, F + 1.3, (z0 + z1) / 2),
			C.Brick,
			{
				Material = Enum.Material.Brick,
			}
		)
		box(
			m,
			"WallCap",
			Vector3.new(2, 0.3, z1 - z0 + 0.2),
			CFrame.new(Layout.Dock.x1, F + 2.75, (z0 + z1) / 2),
			STONE,
			DECOR
		)
		local z = z0 + 1.5
		local seed = math.floor(z0)
		while z < z1 - 1 do
			seed += 1
			Props.bush(m, CFrame.new(Layout.Dock.x1 - 2.2, F, z) * yaw(90), seed)
			z += 4.5
		end
	end
	Props.wallSign(
		m,
		CFrame.new(Layout.Dock.x1 + 0.8, F + 1.4, 20) * FACE_EAST,
		Vector2.new(5, 1.2),
		"DELIVERIES ONLY",
		C.Charcoal,
		C.White
	)
	return m
end

---------------------------------------------------------------------------
-- Front plaza and the portico
---------------------------------------------------------------------------
local function portico(parent: Instance)
	local m = Build.model(parent, "Portico")
	local main = Layout.Doors.HallMain
	local cx = main.x
	local x0, x1 = cx - 18, cx + 18
	local face = Layout.Hall.z1 + 0.5 -- outside face of the Hall's front wall
	local front = 22
	local podium = F + 1.2
	-- stepped podium
	for i, spec in { { grow = 2, top = F + 0.4 }, { grow = 1, top = F + 0.8 }, { grow = 0, top = podium } } do
		local g = spec.grow
		box(
			m,
			"Step",
			Vector3.new(x1 - x0 + g * 2, spec.top - F + 0.5, front - face + g),
			CFrame.new(cx, (F - 0.5 + spec.top) / 2, (face + front + g) / 2),
			if i == 3 then STONE else STONE_DARK,
			{ Material = Enum.Material.Limestone }
		)
	end
	-- six columns, entablature with the museum's name, and the pediment
	local colTop = F + 20
	for i = -2.5, 2.5 do
		Exhibits.column(m, CFrame.new(cx + i * 6.4, podium, front - 2), colTop - podium)
	end
	local entTop = colTop + 2.6
	local frieze = box(
		m,
		"Entablature",
		Vector3.new(x1 - x0, entTop - colTop, front - face),
		CFrame.new(cx, (colTop + entTop) / 2, (face + front) / 2),
		STONE,
		{ Material = Enum.Material.Limestone }
	)
	Build.text(frieze, Enum.NormalId.Back, "THE BIG CHEESE MUSEUM", {
		color = Color3.fromRGB(120, 90, 50),
		font = Enum.Font.Merriweather,
		pixelsPerStud = 30,
	})
	box(
		m,
		"EntablatureTrim",
		Vector3.new(x1 - x0 + 1, 0.5, front - face + 1),
		CFrame.new(cx, entTop + 0.25, (face + front + 1) / 2 - 0.5),
		STONE_DARK,
		DECOR
	)
	box(
		m,
		"Architrave",
		Vector3.new(x1 - x0 + 0.4, 0.6, front - face + 0.4),
		CFrame.new(cx, colTop + 0.25, (face + front) / 2),
		STONE_DARK,
		DECOR
	)
	local rise = 7
	local half = (x1 - x0) / 2
	local depth = front - face
	for _, side in { -1, 1 } do
		wedge(
			m,
			"Pediment",
			Vector3.new(depth, rise, half),
			CFrame.new(cx + side * half / 2, entTop + 0.5 + rise / 2, (face + front) / 2) * yaw(-90 * side),
			STONE,
			{ Material = Enum.Material.Limestone }
		)
		-- raking cornice along each sloping edge
		local length = math.sqrt(half * half + rise * rise)
		local angle = math.atan2(rise, half)
		box(
			m,
			"RakingCornice",
			Vector3.new(length + 0.6, 0.6, depth + 1.2),
			CFrame.new(cx + side * half / 2, entTop + 0.5 + rise / 2 + 0.25, (face + front) / 2 + 0.1)
				* CFrame.Angles(0, 0, -side * angle),
			STONE_DARK
		)
	end
	-- a big cheese wedge in the pediment
	local emblem = CFrame.new(cx, entTop + 3, front + 0.2) * yaw(90)
	wedge(m, "PedimentCheese", Vector3.new(0.8, 3.6, 6), emblem, C.Cheese, { Reflectance = 0.1 })
	ball(m, "PedimentHole", 1, emblem * CFrame.new(0.3, -0.6, 0.8), C.Rind, DECOR)
	ball(m, "PedimentHole", 0.7, emblem * CFrame.new(0.3, 0.4, 1.8), C.Rind, DECOR)
	-- uplights at the column bases
	for i = -2.5, 2.5, 1 do
		local base = CFrame.new(cx + i * 6.4, podium, front + 0.6)
		local lamp =
			box(m, "Uplight", Vector3.new(0.8, 0.3, 0.8), base * CFrame.new(0, 0.15, 0), C.WarmLight, {
				decor = true,
				Material = Enum.Material.Neon,
			})
		local light = Build.spotLight(lamp, Enum.NormalId.Top, Color3.fromRGB(255, 220, 170), 24, 40, 1.6)
		light.Shadows = false
	end
	return m
end

local function plaza(parent: Instance)
	local m = Build.model(parent, "FrontPlaza")
	local p = Layout.Plaza
	paving(m, "PlazaSlab", { x0 = p.x0, x1 = p.x1, z0 = 10.5, z1 = p.z1 }, PAVING, Enum.Material.Pavement)
	-- paving pattern: a darker border and a path to the portico
	box(m, "Path", Vector3.new(16, 0.04, p.z1 - 24), CFrame.new(102, F + 0.02, (24 + p.z1) / 2), STONE_DARK, {
		decor = true,
		Material = Enum.Material.Pavement,
	})
	portico(m)
	fountain(m, CFrame.new(102, F, 34))
	-- pigeons after a cheese crumb, and one on the fountain's rim
	wedge(
		m,
		"Crumb",
		Vector3.new(0.3, 0.25, 0.4),
		CFrame.new(95.3, F + 0.12, 42.2) * yaw(40),
		C.Cheese,
		DECOR
	)
	pigeon(m, CFrame.new(94.4, F, 41.4) * yaw(-40))
	pigeon(m, CFrame.new(96.3, F, 43) * yaw(150))
	pigeon(m, CFrame.new(108.6, F, 26.8) * yaw(120))
	pigeon(m, CFrame.new(95.8, F + 1.8, 34) * yaw(90))
	for _, spec in { { x = 91, face = FACE_EAST }, { x = 113, face = FACE_WEST } } do
		bench(m, CFrame.new(spec.x, F, 34) * spec.face)
	end
	for _, x in { 80, 124 } do
		plazaLamp(m, CFrame.new(x, F, 30))
	end
	ticketBooth(m, CFrame.new(135, F, 32) * yaw(-20))
	planter(m, CFrame.new(76, F, 13.5), 14, 1)
	planter(m, CFrame.new(128, F, 13.5), 14, 2)
	planter(m, CFrame.new(147, F, 26) * yaw(90), 18, 3)
	-- the plaza's east edge: railings looking over at the diner
	railing(m, 152.5, 10, Layout.Street.frontNorth - 0.2)
	bin(m, CFrame.new(118, F, 43), C.Navy)
	-- big banners on the facade either side of the portico
	for _, x in { 76, 127 } do
		Exhibits.banner(
			m,
			CFrame.new(x, F + 21, Layout.Hall.z1 + 0.9),
			4,
			12,
			"THE GRAND GOUDA\n·\nONE NIGHT ONLY",
			C.RedDark,
			C.Cheese
		)
	end
	-- a poster board for the Grand Gouda, read by anyone walking over from the street or the dock
	local board = CFrame.new(70, F, 40) * yaw(155)
	for _, x in { -2.4, 2.4 } do
		post(m, "BoardLeg", 5, 0.4, board * CFrame.new(x, 0, 0), C.Charcoal)
	end
	local poster = box(m, "PosterBoard", Vector3.new(6, 4, 0.3), board * CFrame.new(0, 6.4, 0), C.Navy)
	Build.text(
		poster,
		Enum.NormalId.Front,
		"🧀 THE GRAND GOUDA 🧀\nOne night only!\nDo NOT steal.",
		{ color = C.Cheese }
	)
	Build.text(
		poster,
		Enum.NormalId.Back,
		"THE BIG CHEESE MUSEUM\nOpen 9 till 5\n(closed at night, obviously)",
		{ color = C.Cream }
	)
	-- floodlights washing the facade
	for _, x in { 70, 140 } do
		floodlight(m, CFrame.new(x, F, 22), Vector3.new(if x < 100 then 84 else 120, F + 16, 10.5))
	end
	return m
end

---------------------------------------------------------------------------
-- Side path, back alley, service yard, east path, fences
---------------------------------------------------------------------------
local function backAreas(parent: Instance)
	local m = Build.model(parent, "BackAreas")
	local side = Layout.SidePath
	local alley = Layout.BackAlley
	paving(
		m,
		"SidePath",
		{ x0 = side.x0, x1 = side.x1, z0 = alley.z1, z1 = 10.5 },
		Color3.fromRGB(150, 146, 138),
		Enum.Material.Pebble
	)
	paving(
		m,
		"Alley",
		{ x0 = alley.x0, x1 = alley.x1, z0 = alley.z0, z1 = alley.z1 },
		C.Asphalt,
		Enum.Material.Asphalt,
		{
			{ x0 = 92, x1 = 144, z0 = -110, z1 = alley.z1 },
		}
	)
	paving(
		m,
		"EastPath",
		{ x0 = 140.5, x1 = alley.x1, z0 = alley.z1, z1 = 10.5 },
		Color3.fromRGB(150, 146, 138),
		Enum.Material.Pebble,
		{
			{ x0 = 140.5, x1 = 144, z0 = -110, z1 = -46.5 },
		}
	)
	paving(m, "ServiceYard", { x0 = 112, x1 = 144, z0 = -66, z1 = -46.5 }, C.Concrete, Enum.Material.Concrete)

	-- side path: wall lamps, drainpipes, bins, bushes
	for _, z in { -10, -50, -90 } do
		wallLamp(m, CFrame.new(-30.5, F + 10, z) * FACE_WEST)
	end
	for _, z in { 8, -28, -80 } do
		drainpipe(m, -31, z, F + 16)
	end
	for i, z in { -100, -104, -108 } do
		bin(m, CFrame.new(-41.5, F, z), ({ C.Navy, Color3.fromRGB(60, 140, 80), C.Charcoal })[i])
	end
	for z = -20, -70, -12 do
		Props.bush(m, CFrame.new(-42, F, z) * yaw(90), math.floor(-z))
	end

	-- back alley: dumpsters, staff parking, the back door's lamp and keypad, a broken ladder
	local back = Layout.Doors.StaffBack
	dumpster(m, CFrame.new(42, F, -86.5), "CHEESE WASTE ONLY")
	sleepingCat(m, CFrame.new(40.2, F + 5.08, -86.3) * yaw(75))
	dumpster(m, CFrame.new(32, F, -86.5) * yaw(8), "RECYCLING")
	for i = 0, 2 do
		bin(
			m,
			CFrame.new(70 + i * 2.4, F, -84.6),
			({ C.Navy, Color3.fromRGB(60, 140, 80), C.Charcoal })[i + 1]
		)
	end
	wallLamp(m, CFrame.new(back.x, F + back.height + 3, -82.5))
	local keypad = CFrame.new(back.x + back.width / 2 + 1.4, F + 4.6, -82.5)
	box(m, "Keypad", Vector3.new(0.9, 1.3, 0.3), keypad * CFrame.new(0, 0, -0.15), C.Charcoal, DECOR)
	ball(m, "KeypadLight", 0.2, keypad * CFrame.new(0.25, 0.45, -0.32), Color3.fromRGB(80, 255, 120), {
		decor = true,
		Material = Enum.Material.Neon,
	})
	Props.wallSign(
		m,
		CFrame.new(back.x, F + back.height + 1.3, -82.5),
		Vector2.new(6, 1.2),
		"STAFF ENTRANCE",
		C.Navy,
		C.White
	)
	for i = 0, 2 do
		box(
			m,
			"ParkingLine",
			Vector3.new(0.4, 0.04, 10),
			CFrame.new(66 + i * 8, F + 0.02, -100),
			C.White,
			DECOR
		)
	end
	local parking =
		box(m, "ParkingText", Vector3.new(7, 0.05, 2.4), CFrame.new(70, F + 0.03, -94), C.Asphalt, DECOR)
	Build.text(
		parking,
		Enum.NormalId.Top,
		"STAFF ONLY",
		{ color = C.White, font = Enum.Font.GothamBlack, pixelsPerStud = 30 }
	)
	car(m, CFrame.new(70, F, -101) * FACE_SOUTH, Color3.fromRGB(120, 170, 220), "GARY 1")
	-- the roof ladder, with its bottom section taken away
	local ladderX = 40
	for _, x in { -0.9, 0.9 } do
		box(
			m,
			"LadderRail",
			Vector3.new(0.25, 8, 0.25),
			CFrame.new(ladderX + x, F + 11, -83.1),
			C.Steel,
			DECOR
		)
	end
	for y = F + 7.6, F + 14.6, 1.2 do
		box(m, "LadderRung", Vector3.new(1.8, 0.18, 0.18), CFrame.new(ladderX, y, -83.1), C.Steel, DECOR)
	end
	Props.wallSign(
		m,
		CFrame.new(ladderX, F + 6, -82.5),
		Vector2.new(4, 1.4),
		"ROOF ACCESS\nREMOVED",
		C.Stripe,
		C.Black
	)
	-- graffiti on the vault's back wall
	local tag = box(
		m,
		"Graffiti",
		Vector3.new(14, 4, 0.05),
		CFrame.new(118, F + 6, -110.1),
		C.White,
		{ decor = true, Transparency = 1 }
	)
	Build.text(
		tag,
		Enum.NormalId.Front,
		"BRIE FREE",
		{ color = Color3.fromRGB(240, 90, 160), font = Enum.Font.PermanentMarker, pixelsPerStud = 20 }
	)
	for _, x in { 10, 100 } do
		Props.lampPost(m, CFrame.new(x, F, -128) * FACE_SOUTH)
	end
	post(
		m,
		"Puddle",
		0.03,
		4,
		CFrame.new(20, F, -105),
		Color3.fromRGB(60, 80, 100),
		{ decor = true, Reflectance = 0.5 }
	)
	post(
		m,
		"Puddle",
		0.03,
		2.6,
		CFrame.new(84, F, -120),
		Color3.fromRGB(60, 80, 100),
		{ decor = true, Reflectance = 0.5 }
	)
	Props.pallet(m, CFrame.new(0, F, -86) * yaw(10))
	Props.crate(m, CFrame.new(0, F + 0.6, -86) * yaw(14), 3.4, "EMPTY\n(sadly)")

	-- service yard: rooftop-style units on the ground, a generator, a gate
	for i, z in { -62, -55 } do
		acUnit(m, CFrame.new(118 + i * 6, F, z) * FACE_SOUTH)
	end
	local gen = CFrame.new(136, F, -60) * FACE_WEST
	box(m, "Generator", Vector3.new(6, 4, 3.4), gen * CFrame.new(0, 2, 0), C.Stripe)
	local genLabel =
		box(m, "GeneratorLabel", Vector3.new(3, 0.8, 0.05), gen * CFrame.new(0, 2.6, -1.73), C.Black, DECOR)
	Build.text(
		genLabel,
		Enum.NormalId.Front,
		"BACKUP POWER",
		{ color = C.Stripe, font = Enum.Font.GothamBlack }
	)
	cyl(m, "Exhaust", 3, 0.5, gen * CFrame.new(2.2, 5, 0.6) * Build.UPRIGHT, C.Charcoal, DECOR)
	for i = 0, 2 do
		box(m, "GasMeter", Vector3.new(1, 1.4, 0.6), CFrame.new(114 + i * 1.4, F + 3, -46.9), C.Steel, DECOR)
	end

	-- fences around the grounds
	local fences = Build.model(m, "Fences")
	fence(fences, Vector3.new(-44.5, 0, alley.z0), Vector3.new(-44.5, 0, Layout.Street.frontNorth - 0.2), 7)
	fence(fences, Vector3.new(-44.5, 0, alley.z0), Vector3.new(152.5, 0, alley.z0), 7)
	fence(fences, Vector3.new(152.5, 0, alley.z0), Vector3.new(152.5, 0, 10), 7)
	return m
end

---------------------------------------------------------------------------
-- Street and the shops across it
---------------------------------------------------------------------------
type Shop = { x: number, width: number, height: number, colour: Color3, name: string, awning: Color3 }

local function shopFront(parent: Instance, spec: Shop, z: number)
	local m = Build.model(parent, "Shop")
	local depth = 16
	box(
		m,
		"Body",
		Vector3.new(spec.width, spec.height, depth),
		CFrame.new(spec.x, F + spec.height / 2, z + depth / 2),
		spec.colour,
		{
			Material = Enum.Material.Brick,
		}
	)
	box(
		m,
		"Cornice",
		Vector3.new(spec.width + 1, 1, depth + 1),
		CFrame.new(spec.x, F + spec.height + 0.5, z + depth / 2),
		STONE_DARK
	)
	local frontFace = CFrame.new(spec.x, F, z) * FACE_SOUTH * yaw(180) -- facing the street (-Z)
	-- door, shop window and sign
	box(
		m,
		"Door",
		Vector3.new(3, 6.5, 0.2),
		frontFace * CFrame.new(-spec.width / 2 + 3.5, 3.25, -0.1),
		C.WoodDark,
		DECOR
	)
	Props.window(m, frontFace * CFrame.new(2, 4.2, 0), math.min(spec.width - 10, 12), 4.6, true)
	local sign =
		box(m, "Sign", Vector3.new(spec.width - 4, 1.8, 0.3), frontFace * CFrame.new(0, 8.6, -0.2), C.Cream)
	Build.text(sign, Enum.NormalId.Front, spec.name, { color = C.Navy })
	Props.awning(m, frontFace * CFrame.new(2, 7.4, 0), math.min(spec.width - 6, 14), spec.awning, C.White)
	-- upper floor windows, some lit
	local rng = Random.new(math.floor(spec.x))
	for i = 0, math.floor((spec.width - 4) / 6) - 1 do
		local x = -spec.width / 2 + 5 + i * 6
		if spec.height > 14 then
			Props.window(m, frontFace * CFrame.new(x, 13, 0), 3, 3.6, rng:NextNumber() < 0.4)
		end
	end
	return m
end

local function street(parent: Instance)
	local m = Build.model(parent, "Street")
	-- the street runs on past the roadworks to a cross street at each end (Backdrop.luau)
	local length = Layout.Street.x1 - Layout.Street.x0
	local mid = (Layout.Street.x0 + Layout.Street.x1) / 2
	box(m, "Sidewalk", Vector3.new(length, 1.5, 5.8), CFrame.new(mid, F - 0.75, 48.9), C.ConcreteLight)
	box(m, "Curb", Vector3.new(length, 1.5, 0.8), CFrame.new(mid, F - 0.75, 52.2), C.Concrete)
	box(
		m,
		"Road",
		Vector3.new(length, 1, 24),
		CFrame.new(mid, ROAD - 0.5, 64.5),
		C.Asphalt,
		{ Material = Enum.Material.Asphalt }
	)
	for x = Layout.Street.x0 + 8, Layout.Street.x1 - 4, 12 do
		box(m, "LaneDash", Vector3.new(5, 0.04, 0.5), CFrame.new(x, ROAD + 0.02, 64.5), C.White, DECOR)
	end
	for _, z in { 53.6, 75.4 } do
		box(m, "EdgeLine", Vector3.new(length, 0.04, 0.35), CFrame.new(mid, ROAD + 0.02, z), C.White, DECOR)
	end
	-- a crossing in front of the museum
	for i = 0, 7 do
		box(m, "Zebra", Vector3.new(1.4, 0.04, 20), CFrame.new(95 + i * 2, ROAD + 0.02, 64.5), C.White, DECOR)
	end
	box(m, "FarCurb", Vector3.new(length, 1.5, 0.8), CFrame.new(mid, F - 0.75, 76.8), C.Concrete)
	box(m, "FarSidewalk", Vector3.new(length, 1.5, 8), CFrame.new(mid, F - 0.75, 81.2), C.ConcreteLight)
	for _, x in { -40, 40, 160 } do
		Props.lampPost(m, CFrame.new(x, F, 48))
	end
	for _, x in { -60, 0, 60, 120, 180 } do
		Props.lampPost(m, CFrame.new(x, F, 83) * FACE_SOUTH)
	end
	-- fire hydrant, post box, bus stop
	local hydrant = CFrame.new(-30, F, 50.5)
	post(m, "Hydrant", 2, 1, hydrant, C.Red)
	ball(m, "HydrantCap", 1, hydrant * CFrame.new(0, 2, 0), C.Red, DECOR)
	cyl(m, "HydrantNozzle", 1.6, 0.5, hydrant * CFrame.new(0, 1.4, 0), C.Red, DECOR)
	local postbox = CFrame.new(150, F, 50)
	box(m, "PostBox", Vector3.new(2, 3.6, 2), postbox * CFrame.new(0, 1.8, 0), C.Navy)
	box(m, "PostBoxTop", Vector3.new(2.3, 0.4, 2.3), postbox * CFrame.new(0, 3.8, 0), C.Navy, DECOR)
	local stop = CFrame.new(40, F, 80) * FACE_SOUTH
	box(m, "ShelterRoof", Vector3.new(10, 0.4, 4), stop * CFrame.new(0, 8, 0.4), C.Charcoal)
	box(
		m,
		"ShelterBack",
		Vector3.new(10, 6, 0.2),
		stop * CFrame.new(0, 4.6, 2.2),
		Color3.fromRGB(170, 210, 230),
		{
			Material = Enum.Material.Glass,
			Transparency = 0.5,
		}
	)
	for _, x in { -4.8, 4.8 } do
		box(m, "ShelterPost", Vector3.new(0.3, 8, 0.3), stop * CFrame.new(x, 4, 2), C.Charcoal, DECOR)
	end
	local ad = box(m, "ShelterAd", Vector3.new(3.4, 4.6, 0.1), stop * CFrame.new(3, 4.4, 2.05), C.Navy, DECOR)
	Build.text(ad, Enum.NormalId.Front, "SEE THE\nGRAND GOUDA\n🧀\nTONIGHT ONLY", { color = C.Cheese })
	box(m, "ShelterBench", Vector3.new(6, 0.4, 1.4), stop * CFrame.new(-1.6, 1.8, 1.3), C.Wood)
	local busSign = box(m, "BusSign", Vector3.new(1.6, 1.6, 0.2), stop * CFrame.new(-5.6, 9.4, 0), C.White)
	Build.text(busSign, Enum.NormalId.Front, "🚌", { color = C.Navy })
	-- parked cars along both kerbs (the dock's entrance and the crossing are kept clear)
	for _, spot in
		{
			{ x = -78, colour = Color3.fromRGB(214, 90, 70), plate = "BRIE 4U" },
			{ x = 132, colour = Color3.fromRGB(90, 150, 110), plate = "CURD 22" },
			{ x = 172, colour = Color3.fromRGB(236, 196, 80), plate = "MOO 101" },
		}
	do
		car(m, CFrame.new(spot.x, ROAD, 55.6) * FACE_WEST, spot.colour, spot.plate)
	end
	for _, spot in
		{
			{ x = -30, colour = Color3.fromRGB(110, 130, 200), plate = "FETA 9" },
			{ x = 150, colour = Color3.fromRGB(170, 110, 180), plate = "EDAM 5" },
		}
	do
		car(m, CFrame.new(spot.x, ROAD, 73.4) * FACE_EAST, spot.colour, spot.plate)
	end
	policeCar(m, CFrame.new(115.5, ROAD, 73.4) * FACE_EAST)

	-- shops across the street
	local shops: { Shop } = {
		{
			x = -70,
			width = 26,
			height = 16,
			colour = Color3.fromRGB(180, 120, 100),
			name = "FONDUE IT YOURSELF",
			awning = C.Teal,
		},
		{
			x = -40,
			width = 22,
			height = 20,
			colour = Color3.fromRGB(200, 170, 120),
			name = "BRIE-LIEVE CAFÉ",
			awning = C.Red,
		},
		{
			x = -12,
			width = 24,
			height = 14,
			colour = Color3.fromRGB(150, 160, 190),
			name = "SWISS ARMY SURPLUS",
			awning = C.Navy,
		},
		{
			x = 16,
			width = 24,
			height = 22,
			colour = Color3.fromRGB(176, 96, 84),
			name = "HOTEL GOUDA NIGHT",
			awning = C.Purple,
		},
		{
			x = 46,
			width = 28,
			height = 16,
			colour = Color3.fromRGB(190, 180, 150),
			name = "THE MOLDY MUG",
			awning = C.LeafDark,
		},
		{
			x = 78,
			width = 26,
			height = 18,
			colour = Color3.fromRGB(160, 120, 160),
			name = "CURDS & WHEY BAKERY",
			awning = C.Pink,
		},
		{
			x = 108,
			width = 24,
			height = 14,
			colour = Color3.fromRGB(120, 150, 130),
			name = "POLICE (closed till 9)",
			awning = C.Navy,
		},
		{
			x = 136,
			width = 26,
			height = 20,
			colour = Color3.fromRGB(200, 150, 100),
			name = "CHEDDAR & SONS",
			awning = C.Orange,
		},
		{
			x = 166,
			width = 26,
			height = 16,
			colour = Color3.fromRGB(170, 170, 180),
			name = "GRATE EXPECTATIONS",
			awning = C.Teal,
		},
	}
	for _, spec in shops do
		shopFront(m, spec, Layout.Street.frontSouth)
	end
	-- locked gates across the narrow alleys between the shops
	for i = 1, #shops - 1 do
		local x0 = shops[i].x + shops[i].width / 2
		local x1 = shops[i + 1].x - shops[i + 1].width / 2
		if x1 - x0 > 0.5 then
			local z = Layout.Street.frontSouth + 0.6
			box(
				m,
				"AlleyGate",
				Vector3.new(x1 - x0, 6.6, 0.3),
				CFrame.new((x0 + x1) / 2, F + 3.3, z),
				C.WoodDark,
				{ Material = Enum.Material.WoodPlanks }
			)
			box(
				m,
				"GateTop",
				Vector3.new(x1 - x0, 0.4, 0.5),
				CFrame.new((x0 + x1) / 2, F + 6.8, z),
				C.Charcoal,
				DECOR
			)
		end
	end
	return m
end

---------------------------------------------------------------------------
-- Roofs: rooftop units and the catwalk from the Stinky skylight to the Vault skylight
---------------------------------------------------------------------------
local function catwalkDeck(
	parent: Instance,
	x0: number,
	x1: number,
	z0: number,
	z1: number,
	top: number,
	rails: { string }
)
	local deck = box(
		parent,
		"Catwalk",
		Vector3.new(x1 - x0, 0.3, z1 - z0),
		CFrame.new((x0 + x1) / 2, top - 0.15, (z0 + z1) / 2),
		C.Steel,
		{
			Material = Enum.Material.DiamondPlate,
		}
	)
	local _ = deck
	for _, side in rails do
		if side == "north" then
			Exhibits.railing(
				parent,
				Vector3.new(x0, 0, z0 + 0.2),
				Vector3.new(x1, 0, z0 + 0.2),
				top,
				C.Stripe
			)
		elseif side == "south" then
			Exhibits.railing(
				parent,
				Vector3.new(x0, 0, z1 - 0.2),
				Vector3.new(x1, 0, z1 - 0.2),
				top,
				C.Stripe
			)
		elseif side == "west" then
			Exhibits.railing(
				parent,
				Vector3.new(x0 + 0.2, 0, z0),
				Vector3.new(x0 + 0.2, 0, z1),
				top,
				C.Stripe
			)
		elseif side == "east" then
			Exhibits.railing(
				parent,
				Vector3.new(x1 - 0.2, 0, z0),
				Vector3.new(x1 - 0.2, 0, z1),
				top,
				C.Stripe
			)
		end
	end
end

-- A stone balustrade along the Hall's roof edge: a run of balusters between piers, from pier `a` to
-- pier `b` (both centres). `y` is the top of the cornice it stands on.
local function balustrade(parent: Instance, a: Vector3, b: Vector3, y: number, skipFirst: boolean?)
	local flatA = Vector3.new(a.X, 0, a.Z)
	local flatB = Vector3.new(b.X, 0, b.Z)
	local length = (flatB - flatA).Magnitude
	local dir = (flatB - flatA).Unit
	local rot = CFrame.lookAt(Vector3.zero, dir)
	local function at(s: number, height: number): CFrame
		local p = flatA + dir * s
		return CFrame.new(p.X, height, p.Z) * rot
	end
	local smooth = { decor = true }
	local base, railY = y + 0.45, y + 1.95 -- top of the base, bottom of the rail
	box(parent, "BalustradeBase", Vector3.new(1.1, 0.5, length), at(length / 2, y + 0.2), STONE, smooth)
	box(parent, "BalustradeRail", Vector3.new(1.2, 0.4, length), at(length / 2, railY + 0.2), STONE, smooth)
	local bays = math.max(1, math.round(length / 9.5))
	local bay = length / bays
	for i = 0, bays do
		if not (i == 0 and skipFirst) then
			local s = i * bay
			box(
				parent,
				"Pier",
				Vector3.new(1.3, railY + 0.4 - (y - 0.05), 1.3),
				at(s, (y - 0.05 + railY + 0.4) / 2),
				STONE,
				smooth
			)
			box(parent, "PierCap", Vector3.new(1.55, 0.25, 1.55), at(s, railY + 0.525), STONE_DARK, smooth)
		end
		if i < bays then
			local clear = bay - 1.3
			local count = math.max(1, math.floor(clear / 1.15))
			local step = clear / count
			for k = 1, count do
				local s = i * bay + 0.65 + step * (k - 0.5)
				post(parent, "Baluster", railY - base, 0.5, at(s, base), STONE, smooth)
			end
		end
	end
end

-- A stone urn on top of a balustrade pier (`top` is the top of the pier's cap).
local function urn(parent: Instance, x: number, z: number, top: number)
	local smooth = { decor = true }
	post(parent, "UrnFoot", 0.3, 0.75, CFrame.new(x, top, z), STONE_DARK, smooth)
	ball(parent, "Urn", 1.15, CFrame.new(x, top + 0.8, z), STONE, smooth)
	ball(parent, "UrnFinial", 0.4, CFrame.new(x, top + 1.5, z), STONE_DARK, smooth)
end

local function roofs(parent: Instance)
	local m = Build.model(parent, "Rooftops")
	local giftRoof = F + Layout.GiftShop.height + 0.9
	local hallRoof = F + Layout.Hall.height + 0.9
	local staffRoof = F + Layout.Staff.height + 0.9
	local vaultRoof = F + Layout.Vault.height + 0.9

	-- rooftop units
	acUnit(m, CFrame.new(-14, giftRoof, -18))
	acUnit(m, CFrame.new(-2, giftRoof, -18))
	vent(m, CFrame.new(16, giftRoof, -6))
	vent(m, CFrame.new(-22, giftRoof, -50))
	vent(m, CFrame.new(-6, giftRoof, -64))
	acUnit(m, CFrame.new(130, hallRoof, -38) * FACE_WEST)
	acUnit(m, CFrame.new(130, hallRoof, -26) * FACE_WEST)
	acUnit(m, CFrame.new(40, hallRoof, 2))
	vent(m, CFrame.new(130, hallRoof, 2))
	vent(m, CFrame.new(46, staffRoof, -56))
	vent(m, CFrame.new(76, staffRoof, -60))
	-- a balustrade all round the Hall's roof, broken only by the portico's pediment
	local rail = Build.model(m, "Balustrade")
	local corniceTop = F + Layout.Hall.height + 0.95
	local west, east, south, north = 29.7, 140.3, 10.3, -46.3
	local pedimentWest, pedimentEast = 82.9, 121.1
	-- (each run skips its first pier where the run before it already stands one there)
	balustrade(rail, Vector3.new(west, 0, south), Vector3.new(pedimentWest, 0, south), corniceTop, true)
	balustrade(rail, Vector3.new(pedimentEast, 0, south), Vector3.new(east, 0, south), corniceTop)
	balustrade(rail, Vector3.new(east, 0, south), Vector3.new(east, 0, north), corniceTop, true)
	balustrade(rail, Vector3.new(east, 0, north), Vector3.new(west, 0, north), corniceTop, true)
	balustrade(rail, Vector3.new(west, 0, north), Vector3.new(west, 0, south), corniceTop, true)
	local capTop = corniceTop + 2.6
	for _, spot in
		{
			{ west, south },
			{ east, south },
			{ east, north },
			{ west, north },
			{ pedimentWest, south },
			{ pedimentEast, south },
		}
	do
		urn(rail, spot[1], spot[2], capTop)
	end

	-- satellite dish on the gift shop
	local dish = CFrame.new(20, giftRoof, -24)
	post(m, "DishPost", 2, 0.4, dish, C.Steel)
	cyl(m, "Dish", 0.3, 3.4, dish * CFrame.new(0, 2.6, 0) * CFrame.Angles(0, 0, math.rad(60)), C.White, DECOR)
	-- antenna and a warning sign on the vault
	post(m, "Antenna", 8, 0.3, CFrame.new(138, vaultRoof, -104), C.Steel, DECOR)
	ball(
		m,
		"AntennaLight",
		0.5,
		CFrame.new(138, vaultRoof + 8.2, -104),
		C.Red,
		{ decor = true, Material = Enum.Material.Neon }
	)

	-- the catwalk: out of the Stinky skylight, east over the staff roof, up the stairs, over to the Vault skylight
	local walk = Build.model(m, "Catwalk")
	local z0, z1 = -79.2, -76.8
	local deckTop = staffRoof + 0.5
	catwalkDeck(walk, 30.8, 85.6, z0, z1, deckTop, { "north", "south" })
	for x = 33, 84, 6 do
		box(
			walk,
			"Support",
			Vector3.new(0.4, deckTop - staffRoof, 2.2),
			CFrame.new(x, (staffRoof + deckTop) / 2 - 0.15, (z0 + z1) / 2),
			C.Charcoal,
			DECOR
		)
	end
	-- stairs up to the vault roof
	local steps = 8
	local rise = (vaultRoof - deckTop) / steps
	for i = 1, steps do
		local x = 85.6 + (i - 0.5) * 0.8
		box(
			walk,
			"Step",
			Vector3.new(0.8, 0.25, z1 - z0),
			CFrame.new(x, deckTop + i * rise - 0.12, (z0 + z1) / 2),
			C.Steel,
			{
				Material = Enum.Material.DiamondPlate,
			}
		)
		box(
			walk,
			"Stringer",
			Vector3.new(0.7, i * rise - 0.05, 0.2),
			CFrame.new(x, deckTop + (i * rise - 0.05) / 2, z0),
			C.Charcoal,
			DECOR
		)
		box(
			walk,
			"Stringer",
			Vector3.new(0.7, i * rise - 0.05, 0.2),
			CFrame.new(x, deckTop + (i * rise - 0.05) / 2, z1),
			C.Charcoal,
			DECOR
		)
	end
	-- along the vault roof, then north to the skylight
	local sky = Layout.VaultSkylight
	local vx = (sky.x0 + sky.x1) / 2
	local top = vaultRoof + 0.3
	catwalkDeck(walk, 92.2, vx + 1.2, z0, z1, top, { "south" })
	catwalkDeck(walk, vx - 1.2, vx + 1.2, sky.z1 + 1, z0, top, { "west" })
	Exhibits.railing(walk, Vector3.new(92.2, 0, z0 + 0.2), Vector3.new(vx - 1.2, 0, z0 + 0.2), top, C.Stripe)
	Exhibits.railing(walk, Vector3.new(vx + 1, 0, sky.z1 + 1), Vector3.new(vx + 1, 0, z1), top, C.Stripe)
	local warn = CFrame.new(vx + 2.2, vaultRoof, sky.z1 + 2)
	post(walk, "WarnPost", 3.4, 0.3, warn, C.Charcoal, DECOR)
	local warnSign =
		box(walk, "WarnSign", Vector3.new(2.6, 1.6, 0.1), warn * CFrame.new(0, 3.6, 0), C.Stripe, DECOR)
	Build.text(
		warnSign,
		Enum.NormalId.Back,
		"SKYLIGHT\nDO NOT STEP",
		{ color = C.Black, font = Enum.Font.GothamBlack }
	)
	return m
end

---------------------------------------------------------------------------
-- Greenery around the grounds
---------------------------------------------------------------------------
local function greenery(parent: Instance)
	local m = Build.model(parent, "Greenery")
	local seed = 10
	for _, spot in
		{
			Vector2.new(-52, -110),
			Vector2.new(-54, -70),
			Vector2.new(-52, -30),
			Vector2.new(-55, 8),
			Vector2.new(160, -120),
			Vector2.new(162, -80),
			Vector2.new(160, -40),
			Vector2.new(163, -4),
			Vector2.new(-20, -142),
			Vector2.new(30, -146),
			Vector2.new(80, -142),
			Vector2.new(130, -146),
		}
	do
		seed += 1
		Props.tree(m, CFrame.new(spot.X, GRASS, spot.Y), seed)
	end
	for x = -80, 200, 24 do
		seed += 1
		Props.tree(m, CFrame.new(x + (seed % 5), GRASS, 118 + (seed % 3) * 3), seed)
	end
	for _, z in { -44, -20, 6 } do
		seed += 1
		Props.bush(m, CFrame.new(148, F, z) * yaw(90), seed)
	end
	return m
end

function Exterior.build(parent: Instance)
	local outside = Build.model(parent, "Outside")
	dock(outside)
	plaza(outside)
	backAreas(outside)
	street(outside)
	roofs(outside)
	greenery(outside)
	return outside
end

return Exterior
