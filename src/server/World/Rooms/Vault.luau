--!strict
-- 5. The laser corridor and the Vault. A steel corridor criss-crossed by red lasers leads from
-- the Hall to the vault door, swung open for the night. Inside: the Grand Gouda on its pressure
-- plate right under the skylight, walls of safety deposit boxes, gold-wrapped cheese and Cash.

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
local CORRIDOR = Layout.Corridor
local VAULT = Layout.Vault
local GOLD = Exhibits.Colors.Gold
local VELVET = Exhibits.Colors.Velvet

local Vault = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local LASER = Color3.fromRGB(255, 40, 40)
local STEEL_DARK = Color3.fromRGB(86, 92, 104)
local STEEL = Color3.fromRGB(150, 156, 168)
local CASH = Color3.fromRGB(96, 170, 96)

---------------------------------------------------------------------------
-- Laser corridor
---------------------------------------------------------------------------
-- A laser beam between two points, with an emitter at each end.
local function laser(parent: Instance, a: Vector3, b: Vector3)
	local length = (b - a).Magnitude
	-- vertical beams need another "up" for lookAt
	local up = if math.abs((b - a).Unit.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	box(parent, "Laser", Vector3.new(0.1, 0.1, length), CFrame.lookAt((a + b) / 2, b, up), LASER, {
		decor = true,
		Material = Enum.Material.Neon,
		CastShadow = false,
	})
	for _, p in { a, b } do
		local inward = (if p == a then b - a else a - b).Unit
		local cf = CFrame.lookAt(p, p + inward, up)
		box(parent, "Emitter", Vector3.new(0.5, 0.5, 0.5), cf * CFrame.new(0, 0, 0.1), C.Black, DECOR)
		box(parent, "Lens", Vector3.new(0.25, 0.25, 0.1), cf * CFrame.new(0, 0, -0.18), LASER, {
			decor = true,
			Material = Enum.Material.Neon,
		})
	end
end

local function corridor(parent: Instance)
	local m = Build.model(parent, "LaserCorridor")
	local x0, x1 = CORRIDOR.x0, CORRIDOR.x1
	local cx = (x0 + x1) / 2
	local top = F + CORRIDOR.height

	-- four laser gates
	local function across(z: number, y: number)
		laser(m, Vector3.new(x0 + 0.25, y, z), Vector3.new(x1 - 0.25, y, z))
	end
	across(-50, F + 1.2)
	across(-50, F + 3.4)
	across(-50, F + 5.8)
	laser(m, Vector3.new(x0 + 0.25, F + 0.8, -54.5), Vector3.new(x1 - 0.25, F + 7.5, -54.5))
	laser(m, Vector3.new(x0 + 0.25, F + 7.5, -54.5), Vector3.new(x1 - 0.25, F + 0.8, -54.5))
	across(-54.5, F + 9.5)
	for _, x in { cx - 3, cx, cx + 3 } do
		laser(m, Vector3.new(x, F + 0.15, -59), Vector3.new(x, top - 0.25, -59))
	end
	across(-63.5, F + 2.2)
	across(-63.5, F + 4.8)
	laser(m, Vector3.new(x0 + 0.25, F + 9, -63.5), Vector3.new(x1 - 0.25, F + 6.5, -63.5))

	-- a red glow per gate, and hazard stripes on the floor
	for _, z in { -50, -54.5, -59, -63.5 } do
		local glow = box(m, "Glow", Vector3.new(0.2, 0.2, 0.2), CFrame.new(cx, F + 4, z), LASER, {
			decor = true,
			Transparency = 1,
		})
		Build.pointLight(glow, LASER, 11, 0.7)
		for i = 0, 5 do
			box(
				m,
				"Hazard",
				Vector3.new(0.9, 0.04, 0.5),
				CFrame.new(x0 + 1 + i * 2, F + 0.02, z) * CFrame.Angles(0, math.rad(40), 0),
				C.Stripe,
				DECOR
			)
		end
	end

	-- ceiling strip light and caged alarm beacons
	local strip = box(
		m,
		"StripLight",
		Vector3.new(1, 0.2, 18),
		CFrame.new(cx, top - 0.1, -56),
		Color3.fromRGB(200, 220, 255),
		{
			decor = true,
			Material = Enum.Material.Neon,
		}
	)
	local stripLight = Instance.new("SurfaceLight")
	stripLight.Face = Enum.NormalId.Bottom
	stripLight.Color = Color3.fromRGB(190, 210, 255)
	stripLight.Range = 14
	stripLight.Angle = 110
	stripLight.Brightness = 0.5
	stripLight.Parent = strip
	for _, z in { -48, -65 } do
		for _, x in { x0 + 0.3, x1 - 0.3 } do
			local beacon = CFrame.new(x, top - 1.2, z) * (if x < cx then FACE_EAST else FACE_WEST)
			box(
				m,
				"BeaconBase",
				Vector3.new(0.8, 0.4, 0.6),
				beacon * CFrame.new(0, -0.4, -0.3),
				C.Charcoal,
				DECOR
			)
			ball(m, "Beacon", 0.7, beacon * CFrame.new(0, 0, -0.3), Color3.fromRGB(200, 60, 40), {
				decor = true,
				Material = Enum.Material.Glass,
				Transparency = 0.2,
			})
		end
	end

	-- signs and the laser control panel at the Hall end
	Props.wallSign(
		m,
		CFrame.new(x0, F + 8.5, -47.5) * FACE_EAST,
		Vector2.new(3.2, 2),
		"⚠ LASER\nSECURITY",
		C.Stripe,
		C.Black,
		Enum.Font.GothamBlack
	)
	Props.wallSign(
		m,
		CFrame.new(x1, F + 8.5, -47.5) * FACE_WEST,
		Vector2.new(3.2, 2),
		"DO NOT\nCROSS BEAMS",
		C.Red,
		C.White,
		Enum.Font.GothamBlack
	)
	local panel = CFrame.new(x1, F + 4.5, -47.6) * FACE_WEST
	box(m, "Panel", Vector3.new(2, 2.8, 0.4), panel * CFrame.new(0, 0, -0.2), STEEL_DARK, DECOR)
	local screen =
		box(m, "Screen", Vector3.new(1.6, 0.7, 0.05), panel * CFrame.new(0, 0.8, -0.42), C.Black, DECOR)
	Build.text(screen, Enum.NormalId.Front, "LASERS: ARMED", { color = LASER, font = Enum.Font.Code })
	for row = 0, 2 do
		for col = -1, 1 do
			box(
				m,
				"Key",
				Vector3.new(0.35, 0.3, 0.08),
				panel * CFrame.new(col * 0.45, -0.1 - row * 0.4, -0.43),
				C.Chrome,
				DECOR
			)
		end
	end
	ball(
		m,
		"ArmedLight",
		0.3,
		panel * CFrame.new(0.7, 1.2, -0.42),
		LASER,
		{ decor = true, Material = Enum.Material.Neon }
	)
	return m
end

---------------------------------------------------------------------------
-- The vault door: a huge round door, swung open into the vault on a hinge east of the doorway
---------------------------------------------------------------------------
local function vaultDoor(parent: Instance)
	local m = Build.model(parent, "VaultDoor")
	local door = Layout.Doors.CorridorToVault
	local radius = 6.6
	local hinge = CFrame.new(door.x + radius, F + door.height / 2, door.z)
	local cf = hinge * yaw(-100) * CFrame.new(-radius, 0, 0) -- door centre; local Z is its axis
	local thick = 2.6
	-- the disc and its stepped faces (front = +Z, the side that faced the corridor)
	cyl(m, "Disc", thick, radius * 2, cf * ALONG_Z, STEEL, { Material = Enum.Material.Metal })
	for i, d in { 11.4, 9.2, 6.6 } do
		cyl(
			m,
			"Ring",
			0.3,
			d,
			cf * CFrame.new(0, 0, thick / 2 + 0.1 + i * 0.05) * ALONG_Z,
			if i % 2 == 1 then C.Chrome else STEEL,
			DECOR
		)
	end
	-- locking bolts around the rim
	for i = 0, 11 do
		local a = math.rad(i * 30 + 15)
		cyl(
			m,
			"Bolt",
			1.6,
			0.7,
			cf * CFrame.Angles(0, 0, a) * CFrame.new(radius + 0.5, 0, 0),
			C.Chrome,
			{ decor = true, Reflectance = 0.25 }
		)
	end
	-- the wheel handle and the combination dial
	local face = cf * CFrame.new(0, 0, thick / 2 + 0.5)
	cyl(m, "Hub", 1, 1.6, face * ALONG_Z, C.Chrome, DECOR)
	for i = 0, 2 do
		box(
			m,
			"Spoke",
			Vector3.new(0.35, 5.6, 0.35),
			face * CFrame.new(0, 0, 0.5) * CFrame.Angles(0, 0, math.rad(i * 60)),
			C.Chrome,
			{ decor = true, Reflectance = 0.25 }
		)
	end
	for i = 0, 5 do
		ball(
			m,
			"Knob",
			0.6,
			face * CFrame.new(0, 0, 0.5) * CFrame.Angles(0, 0, math.rad(i * 60)) * CFrame.new(0, 2.8, 0),
			C.Chrome,
			DECOR
		)
	end
	cyl(m, "Dial", 0.4, 1.5, face * CFrame.new(-3.6, 2.6, 0) * ALONG_Z, C.Black, DECOR)
	box(m, "DialMark", Vector3.new(0.1, 0.5, 0.05), face * CFrame.new(-3.6, 3.1, 0.22), C.White, DECOR)
	local plate = box(m, "Nameplate", Vector3.new(4, 0.9, 0.1), face * CFrame.new(0, -4.2, 0), GOLD, {
		decor = true,
		Reflectance = 0.2,
	})
	Build.text(
		plate,
		Enum.NormalId.Back,
		"GOUDA-PROOF SAFE CO. 1903",
		{ color = C.Black, font = Enum.Font.Merriweather }
	)
	-- the inner face shows the bolt mechanism
	local back = cf * CFrame.new(0, 0, -thick / 2 - 0.2)
	box(m, "Mechanism", Vector3.new(8, 8, 0.4), back, STEEL_DARK, DECOR)
	for _, y in { -2.4, 0, 2.4 } do
		box(m, "BoltBar", Vector3.new(11, 0.5, 0.4), back * CFrame.new(0, y, -0.3), C.Chrome, DECOR)
	end
	for _, p in { Vector3.new(-2.2, 1.2, -0.5), Vector3.new(2.2, -1.2, -0.5), Vector3.new(0, 0, -0.6) } do
		cyl(m, "Gear", 0.3, 2.2, back * CFrame.new(p) * ALONG_Z, C.Brass, DECOR)
	end
	-- the hinge: arms from the door edge into the wall
	for _, y in { -3.5, 3.5 } do
		box(m, "HingeArm", Vector3.new(2.2, 1, 1.2), hinge * CFrame.new(-0.6, y, -1.6), STEEL_DARK)
		cyl(m, "HingePin", 2, 1, hinge * CFrame.new(0, y, -1.6) * Build.UPRIGHT, C.Chrome, DECOR)
	end
	-- heavy steel frame lining the doorway on the vault side
	local wallFace = door.z - Layout.THICK / 2 -- -70
	for _, side in { -1, 1 } do
		box(
			m,
			"Frame",
			Vector3.new(1.4, door.height, 0.8),
			CFrame.new(door.x + side * (door.width / 2 + 0.65), F + door.height / 2, wallFace - 0.4),
			STEEL_DARK
		)
	end
	box(
		m,
		"FrameTop",
		Vector3.new(door.width + 2.8, 1.4, 0.8),
		CFrame.new(door.x, F + door.height + 0.65, wallFace - 0.4),
		STEEL_DARK,
		DECOR
	)
	for i = 0, 7 do
		for _, side in { -1, 1 } do
			ball(
				m,
				"Rivet",
				0.3,
				CFrame.new(door.x + side * (door.width / 2 + 0.7), F + 0.8 + i * 1.5, wallFace - 0.85),
				C.Chrome,
				DECOR
			)
		end
	end
	box(
		m,
		"Threshold",
		Vector3.new(door.width, 0.12, Layout.THICK),
		CFrame.new(door.x, F + 0.04, door.z),
		C.Stripe,
		{ decor = true, Material = Enum.Material.DiamondPlate }
	)
	return m
end

---------------------------------------------------------------------------
-- Inside the vault
---------------------------------------------------------------------------
-- A grid of safety deposit boxes on a wall. `base` is the wall surface at the grid's bottom
-- centre, facing out (-Z). A few drawers hang open.
local function depositBoxes(parent: Instance, base: CFrame, cols: number, rows: number, seed: number)
	local m = Build.model(parent, "DepositBoxes")
	local rng = Random.new(seed)
	local w, h = 2, 1.5
	local width = cols * w
	box(
		m,
		"Backing",
		Vector3.new(width + 0.6, rows * h + 0.6, 0.3),
		base * CFrame.new(0, rows * h / 2, -0.15),
		STEEL_DARK
	)
	for c = 0, cols - 1 do
		for r = 0, rows - 1 do
			local cell = base * CFrame.new(-width / 2 + w / 2 + c * w, 0.3 + h / 2 + r * h, 0)
			local open = rng:NextNumber() < 0.06
			if open then
				box(m, "Drawer", Vector3.new(w - 0.3, h - 0.3, 1.6), cell * CFrame.new(0, 0, -1.1), STEEL)
				box(
					m,
					"Inside",
					Vector3.new(w - 0.5, 0.1, 1.3),
					cell * CFrame.new(0, -0.45, -1.1),
					C.Black,
					DECOR
				)
				if rng:NextNumber() < 0.5 then
					box(m, "Cash", Vector3.new(1, 0.4, 0.6), cell * CFrame.new(0, -0.2, -1.2), CASH, DECOR)
				else
					wedge(
						m,
						"CheeseWedge",
						Vector3.new(0.8, 0.6, 0.9),
						cell * CFrame.new(0, -0.1, -1.2),
						C.Cheese,
						DECOR
					)
				end
			else
				box(
					m,
					"BoxDoor",
					Vector3.new(w - 0.15, h - 0.15, 0.2),
					cell * CFrame.new(0, 0, -0.4),
					if (c + r) % 2 == 0 then Color3.fromRGB(200, 170, 96) else Color3.fromRGB(184, 154, 84),
					{ decor = true, Reflectance = 0.15 }
				)
				ball(m, "Keyhole", 0.22, cell * CFrame.new(0.55, 0, -0.52), C.Black, DECOR)
			end
		end
	end
	return m
end

local function goldStack(parent: Instance, base: CFrame)
	local m = Build.model(parent, "GoldCheeseStack")
	Props.pallet(m, base)
	local bar = Vector3.new(1.8, 0.7, 0.9)
	for layer = 0, 3 do
		local count = 4 - layer
		for i = 0, count - 1 do
			for j = 0, 1 do
				local x = (i - (count - 1) / 2) * 1.9
				local z = (j - 0.5) * (if layer % 2 == 0 then 1.0 else 0.9)
				box(
					m,
					"GoldCheese",
					bar,
					base * CFrame.new(x, 0.95 + layer * 0.72, z),
					GOLD,
					{ Reflectance = 0.3, Material = Enum.Material.Foil }
				)
			end
		end
	end
	local tag = box(m, "Tag", Vector3.new(1.8, 0.6, 0.05), base * CFrame.new(0, 0.3, -2.3), C.White, DECOR)
	Build.text(
		tag,
		Enum.NormalId.Front,
		"GOLD-WRAPPED CHEDDAR",
		{ color = C.Black, font = Enum.Font.GothamBold }
	)
	return m
end

local function cashTable(parent: Instance, base: CFrame)
	local m = Build.model(parent, "CashTable")
	box(m, "Top", Vector3.new(7, 0.4, 3.4), base * CFrame.new(0, 3.2, 0), STEEL)
	for _, x in { -3.1, 3.1 } do
		for _, z in { -1.4, 1.4 } do
			box(m, "Leg", Vector3.new(0.35, 3, 0.35), base * CFrame.new(x, 1.5, z), STEEL_DARK)
		end
	end
	local rng = Random.new(5)
	for i = 0, 9 do
		local x = -2.6 + (i % 5) * 1.3
		local z = if i < 5 then -0.6 else 0.7
		for layer = 0, rng:NextInteger(0, 2) do
			local bundle = base * CFrame.new(x, 3.55 + layer * 0.32, z) * yaw(rng:NextNumber(-8, 8))
			box(m, "Cash", Vector3.new(1.1, 0.3, 0.55), bundle, CASH, DECOR)
			box(m, "Band", Vector3.new(0.25, 0.32, 0.57), bundle, C.Cream, DECOR)
		end
	end
	local sign = box(
		m,
		"Sign",
		Vector3.new(2.6, 1, 0.08),
		base * CFrame.new(0, 4.4, 1.2) * CFrame.Angles(math.rad(-15), 0, 0),
		C.Cream,
		DECOR
	)
	Build.text(
		sign,
		Enum.NormalId.Front,
		"GIFT SHOP TAKINGS\n(do not count)",
		{ color = C.Black, font = Enum.Font.PermanentMarker }
	)
	return m
end

-- The Grand Gouda: a giant wheel standing on its edge, on a velvet cushion, on a round platform
-- with a pressure plate, behind a ring of laser posts.
local function grandGouda(parent: Instance, centre: Vector3)
	local m = Build.model(parent, "GrandGouda")
	local base = CFrame.new(centre.X, F, centre.Z)
	post(m, "PlatformRing", 1.1, 11.4, base, GOLD, { Reflectance = 0.25 })
	post(m, "Platform", 1.2, 10.6, base, Color3.fromRGB(60, 64, 76), { Material = Enum.Material.Marble })
	local plateTop = base * CFrame.new(0, 1.2, 0)
	box(m, "PressurePlate", Vector3.new(6, 0.15, 4.4), plateTop * CFrame.new(0, 0.07, 0), C.Charcoal)
	for i = -3, 3 do
		box(
			m,
			"PlateStripe",
			Vector3.new(0.5, 0.17, 5.4),
			plateTop * CFrame.new(i * 0.85, 0.07, 0) * CFrame.Angles(0, math.rad(40), 0),
			C.Stripe,
			DECOR
		)
	end
	box(m, "Cushion", Vector3.new(5.4, 0.8, 3.8), plateTop * CFrame.new(0, 0.55, 0), VELVET, {
		Material = Enum.Material.Fabric,
	})
	for _, x in { -2.7, 2.7 } do
		for _, z in { -1.9, 1.9 } do
			ball(m, "Tassel", 0.45, plateTop * CFrame.new(x, 0.6, z), GOLD, DECOR)
		end
	end
	-- the wheel itself, standing on its edge and facing the vault door
	local radius = 4.6
	local wheel = plateTop * CFrame.new(0, 0.95 + radius, 0)
	cyl(m, "Gouda", 3.4, radius * 2, wheel * ALONG_Z, Color3.fromRGB(255, 196, 50), { Reflectance = 0.05 })
	cyl(m, "Wax", 3.5, radius * 2 + 0.15, wheel * ALONG_Z, Color3.fromRGB(214, 140, 30), DECOR)
	cyl(m, "Face", 3.42, radius * 2 - 0.6, wheel * ALONG_Z, Color3.fromRGB(255, 210, 80), DECOR)
	local label = box(m, "Label", Vector3.new(4, 4, 0.05), wheel * CFrame.new(0, 0, 1.75), C.Cream, {
		decor = true,
		Transparency = 1,
	})
	Build.text(
		label,
		Enum.NormalId.Back,
		"GRAND\nGOUDA",
		{ color = Color3.fromRGB(150, 70, 20), font = Enum.Font.Merriweather }
	)
	-- a tiny gold crown, slightly tilted
	local crown = wheel * CFrame.new(0.6, radius + 0.1, 0) * CFrame.Angles(0, 0, math.rad(-12))
	post(m, "Crown", 0.6, 1.6, crown, GOLD, { decor = true, Reflectance = 0.3 })
	for i = 0, 4 do
		box(
			m,
			"CrownPoint",
			Vector3.new(0.25, 0.6, 0.25),
			crown * CFrame.Angles(0, math.rad(i * 72), 0) * CFrame.new(0, 0.85, -0.65),
			GOLD,
			DECOR
		)
	end
	ball(
		m,
		"Jewel",
		0.35,
		crown * CFrame.new(0, 0.3, 0.8),
		C.Red,
		{ decor = true, Material = Enum.Material.Neon }
	)
	-- sparkles
	local sparkle = Instance.new("ParticleEmitter")
	sparkle.Name = "Sparkles"
	sparkle.Color = ColorSequence.new(Color3.fromRGB(255, 230, 140))
	sparkle.LightEmission = 1
	sparkle.Size =
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0) })
	sparkle.Lifetime = NumberRange.new(1, 2)
	sparkle.Rate = 6
	sparkle.Speed = NumberRange.new(0.5, 1.5)
	sparkle.SpreadAngle = Vector2.new(180, 180)
	sparkle.Parent = m:FindFirstChild("Gouda")
	-- laser posts around the platform
	for i = 0, 5 do
		local a = math.rad(i * 60 + 30)
		local p = base * CFrame.new(math.cos(a) * 7.4, 0, math.sin(a) * 7.4)
		post(m, "LaserPost", 3.4, 0.5, p, C.Charcoal)
		ball(
			m,
			"LaserTop",
			0.5,
			p * CFrame.new(0, 3.5, 0),
			LASER,
			{ decor = true, Material = Enum.Material.Neon }
		)
		local a2 = math.rad((i + 1) * 60 + 30)
		local q = base * CFrame.new(math.cos(a2) * 7.4, 0, math.sin(a2) * 7.4)
		for _, y in { 1.2, 2.6 } do
			local from = (p * CFrame.new(0, y, 0)).Position
			local to = (q * CFrame.new(0, y, 0)).Position
			box(
				m,
				"LaserRope",
				Vector3.new(0.08, 0.08, (to - from).Magnitude),
				CFrame.lookAt((from + to) / 2, to),
				LASER,
				{
					decor = true,
					Material = Enum.Material.Neon,
					CastShadow = false,
				}
			)
		end
	end
	-- placard in front
	local stand = base * CFrame.new(0, 0, 8.6) * FACE_SOUTH
	post(m, "PlacardPost", 3, 0.3, stand, GOLD)
	local card = box(
		m,
		"Placard",
		Vector3.new(3.4, 1.8, 0.1),
		stand * CFrame.new(0, 3.3, 0) * CFrame.Angles(math.rad(-20), 0, 0),
		C.Navy,
		DECOR
	)
	Build.text(
		card,
		Enum.NormalId.Front,
		"THE GRAND GOUDA\nPriceless. Please do not sit on it.",
		{ color = C.Cheese, font = Enum.Font.Merriweather }
	)
	return m
end

-- The vault skylight: a curb, glass panes and one pane lifted out (the way in from the roof).
local function skylight(parent: Instance)
	local m = Build.model(parent, "VaultSkylight")
	local sky = Layout.VaultSkylight
	local top = F + VAULT.height
	local roofTop = top + 0.9
	local curbTop = roofTop + 1
	local cx, cz = (sky.x0 + sky.x1) / 2, (sky.z0 + sky.z1) / 2
	local w, d = sky.x1 - sky.x0, sky.z1 - sky.z0
	-- curbs reach 0.05 into the opening so the roof's cut edge stays hidden behind them
	for _, z in { sky.z0 - 0.45, sky.z1 + 0.45 } do
		box(
			m,
			"Curb",
			Vector3.new(w + 2, curbTop - top - 0.15, 1),
			CFrame.new(cx, (top + 0.15 + curbTop) / 2, z),
			STEEL_DARK
		)
	end
	for _, x in { sky.x0 - 0.45, sky.x1 + 0.45 } do
		box(
			m,
			"Curb",
			Vector3.new(1, curbTop - top - 0.15, d + 0.1),
			CFrame.new(x, (top + 0.15 + curbTop) / 2, cz),
			STEEL_DARK
		)
	end
	-- three panes; the middle one has been lifted out and leans on the curb
	local paneW = w / 3
	for i = 0, 2 do
		local x = sky.x0 + paneW / 2 + i * paneW
		if i ~= 1 then
			box(
				m,
				"Pane",
				Vector3.new(paneW - 0.2, 0.15, d),
				CFrame.new(x, curbTop, cz),
				Color3.fromRGB(170, 210, 235),
				{
					Material = Enum.Material.Glass,
					Transparency = 0.55,
					CastShadow = false,
				}
			)
		end
		box(
			m,
			"Mullion",
			Vector3.new(0.3, 0.3, d),
			CFrame.new(sky.x0 + i * paneW, curbTop + 0.1, cz),
			C.White,
			DECOR
		)
	end
	box(m, "Mullion", Vector3.new(0.3, 0.3, d), CFrame.new(sky.x1, curbTop + 0.1, cz), C.White, DECOR)
	box(
		m,
		"LiftedPane",
		Vector3.new(paneW - 0.2, 0.15, d),
		CFrame.new(cx, curbTop + 1.2, sky.z1 + 2.6) * CFrame.Angles(math.rad(-70), 0, 0),
		Color3.fromRGB(170, 210, 235),
		{ decor = true, Material = Enum.Material.Glass, Transparency = 0.55, CastShadow = false }
	)
	-- a suction cup tool left on the lifted pane, and a rope tied to the frame
	post(m, "SuctionCup", 0.3, 1.2, CFrame.new(cx, curbTop + 1.4, sky.z1 + 2.2), C.Red, DECOR)
	box(
		m,
		"Rope",
		Vector3.new(0.2, 7, 0.2),
		CFrame.new(cx - 1.6, curbTop - 3.4, sky.z0 + 0.4),
		Color3.fromRGB(196, 170, 120),
		DECOR
	)
	box(
		m,
		"RopeKnot",
		Vector3.new(0.5, 0.5, 0.5),
		CFrame.new(cx - 1.6, curbTop + 0.2, sky.z0 + 0.4),
		Color3.fromRGB(196, 170, 120),
		DECOR
	)
	return m
end

local function vaultRoom(parent: Instance)
	local m = Build.model(parent, "VaultRoom")
	local west, east = VAULT.x0, VAULT.x1
	local north, south = VAULT.z0, VAULT.z1
	local top = F + VAULT.height
	local sky = Layout.VaultSkylight
	local goudaAt = Vector3.new((sky.x0 + sky.x1) / 2, F, (sky.z0 + sky.z1) / 2)
	grandGouda(m, goudaAt)

	-- deposit boxes on three walls
	depositBoxes(m, CFrame.new(118, F, north) * FACE_SOUTH, 18, 7, 1)
	depositBoxes(m, CFrame.new(east, F, -89) * FACE_WEST, 12, 7, 2)
	depositBoxes(m, CFrame.new(west, F, -95) * FACE_EAST, 8, 7, 3)

	-- treasure
	goldStack(m, CFrame.new(134, F, -76) * yaw(-20))
	goldStack(m, CFrame.new(103, F, -100) * yaw(15))
	goldStack(m, CFrame.new(134, F, -101) * yaw(30))
	cashTable(m, CFrame.new(125, F, -76) * FACE_SOUTH)

	-- banner and signs
	Props.wallSign(
		m,
		CFrame.new(118, F + 14, north) * FACE_SOUTH,
		Vector2.new(20, 2.6),
		"THE GRAND GOUDA · ONE NIGHT ONLY",
		C.Navy,
		C.Cheese
	)
	Props.wallSign(
		m,
		CFrame.new(east, F + 14, -89) * FACE_WEST,
		Vector2.new(9, 1.6),
		"SAFETY DEPOSIT BOXES",
		STEEL_DARK,
		C.White
	)
	Props.fireShutter(
		m,
		CFrame.new(Layout.Doors.CorridorToVault.x, F + Layout.Doors.CorridorToVault.height + 0.7 + 0.8, south),
		Layout.Doors.CorridorToVault.width + 1.6
	)

	-- spotlights on the Gouda from the four corners of the skylight, and ceiling lights
	for _, offset in
		{ Vector3.new(-9, 0, -7), Vector3.new(9, 0, -7), Vector3.new(-9, 0, 7), Vector3.new(9, 0, 7) }
	do
		Exhibits.spot(
			m,
			goudaAt + Vector3.new(0, 7, 0),
			goudaAt + offset + Vector3.new(0, top - F - 0.15, 0),
			nil,
			2.2
		)
	end
	for _, spot in
		{ Vector2.new(104, -84), Vector2.new(104, -100), Vector2.new(134, -84), Vector2.new(134, -98) }
	do
		local can = box(
			m,
			"CeilingLight",
			Vector3.new(2.4, 0.3, 2.4),
			CFrame.new(spot.X, top - 0.15, spot.Y),
			Color3.fromRGB(220, 230, 255),
			{
				decor = true,
				Material = Enum.Material.Neon,
			}
		)
		local light = Instance.new("SurfaceLight")
		light.Face = Enum.NormalId.Bottom
		light.Color = Color3.fromRGB(200, 215, 255)
		light.Range = 22
		light.Angle = 100
		light.Brightness = 0.6
		light.Parent = can
	end
	-- red alarm beacons by the door (silent for now)
	for _, x in { 96.9, 107.2 } do
		ball(m, "AlarmBeacon", 0.9, CFrame.new(x, F + 16.6, south - 0.6), Color3.fromRGB(200, 60, 40), {
			decor = true,
			Material = Enum.Material.Glass,
			Transparency = 0.2,
		})
		box(
			m,
			"BeaconBase",
			Vector3.new(1, 0.4, 0.8),
			CFrame.new(x, F + 16.1, south - 0.4),
			C.Charcoal,
			DECOR
		)
	end
	-- floor inlay: a gold ring around the platform
	post(m, "FloorRing", 0.03, 17, CFrame.new(goudaAt), GOLD, { decor = true, Reflectance = 0.2 })
	post(m, "FloorRingInner", 0.035, 16.4, CFrame.new(goudaAt), Color3.fromRGB(64, 68, 80), DECOR)
	-- a little camera too
	Exhibits.securityCamera(m, CFrame.new(east, F + 15, south - 1) * FACE_WEST, 35)
	return m
end

function Vault.build(parent: Instance)
	local root = Build.model(parent, "Vault")
	corridor(root)
	vaultDoor(root)
	vaultRoom(root)
	skylight(root)
	return root
end

return Vault
