--!strict
-- 4. The Stinky Room. Racks of aging cheese, the Ancient Brie under a glass dome, green stink
-- clouds and a Hall of Fame of the smelliest cheeses. Guards refuse to come in here.
-- In the north-east corner an old stone wall can be climbed (glove gadget, later) up to a
-- skylight that opens onto the roof walkway.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local Props = require(World.Props)

local C = Build.Palette
local box, cyl, ball, post = Build.box, Build.cylinder, Build.ball, Build.post
local ALONG_Z = Build.ALONG_Z
local DECOR = { decor = true }
local F = Layout.FLOOR
local ROOM = Layout.Stinky
local TOP = F + ROOM.height

local Stinky = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local WEST, EAST = ROOM.x0 + 0.5, ROOM.x1 - 0.5
local NORTH, SOUTH = ROOM.z0 + 0.5, ROOM.z1 - 0.5

local STINK = Color3.fromRGB(150, 200, 80)
local LAMP = Color3.fromRGB(214, 236, 150)
local WOOD = Color3.fromRGB(120, 86, 56)
local MOULD = { Color3.fromRGB(110, 150, 90), Color3.fromRGB(70, 110, 140), Color3.fromRGB(240, 240, 230) }

---------------------------------------------------------------------------
-- Stink: slow green clouds rising from a spot
---------------------------------------------------------------------------
local function stink(parent: Instance, cf: CFrame, size: Vector3, rate: number)
	local source = box(parent, "StinkSource", size, cf, STINK, { decor = true, Transparency = 1 })
	local e = Instance.new("ParticleEmitter")
	e.Name = "Stink"
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(Color3.fromRGB(170, 220, 90), Color3.fromRGB(110, 150, 60))
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.25, 0.55),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.8), NumberSequenceKeypoint.new(1, 4.5) })
	e.Lifetime = NumberRange.new(4, 7)
	e.Rate = rate
	e.Speed = NumberRange.new(0.4, 1.2)
	e.SpreadAngle = Vector2.new(35, 35)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-25, 25)
	e.Acceleration = Vector3.new(0, 0.25, 0)
	e.LightEmission = 0.15
	e.LightInfluence = 0.5
	e.EmissionDirection = Enum.NormalId.Top
	e.Parent = source
	return source
end

-- A few flies buzzing around something smelly.
local function flies(parent: BasePart)
	local e = Instance.new("ParticleEmitter")
	e.Name = "Flies"
	e.Color = ColorSequence.new(Color3.fromRGB(25, 25, 25))
	e.LightEmission = 0
	e.LightInfluence = 1
	e.Size = NumberSequence.new(0.18)
	e.Lifetime = NumberRange.new(1.5, 2.5)
	e.Rate = 5
	e.Speed = NumberRange.new(2, 4)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Drag = 3
	e.Acceleration = Vector3.new(0, 0.5, 0)
	e.Parent = parent
end

-- An aging rack from Props, with stink drifting off its shelves.
local function rack(parent: Instance, base: CFrame, length: number, seed: number)
	local m = Props.agingRack(parent, base, length, seed)
	stink(m, base * CFrame.new(0, 4.5, -0.4), Vector3.new(length - 2, 0.5, 1), 0.8)
	return m
end

---------------------------------------------------------------------------
-- The Ancient Brie, under a glass dome on a pedestal, with a sickly green spotlight
---------------------------------------------------------------------------
local function ancientBrie(parent: Instance, base: CFrame)
	local m = Build.model(parent, "AncientBrie")
	local _, top = Exhibits.pedestal(m, base, "ANCIENT BRIE, c. 1302\nDo NOT lift the lid.")
	post(m, "Board", 0.3, 3.4, top, C.WoodLight, DECOR)
	local brie = top * CFrame.new(0, 0.3, 0)
	post(m, "Brie", 0.9, 2.8, brie, Color3.fromRGB(240, 232, 205), DECOR)
	post(m, "Bloom", 0.06, 2.7, brie * CFrame.new(0, 0.9, 0), Color3.fromRGB(196, 206, 170), DECOR)
	local rng = Random.new(1302)
	for _ = 1, 9 do
		local a = rng:NextNumber(0, math.pi * 2)
		local r = rng:NextNumber(0, 1.2)
		ball(
			m,
			"Mould",
			rng:NextNumber(0.3, 0.6),
			brie * CFrame.new(math.cos(a) * r, 0.92, math.sin(a) * r),
			MOULD[rng:NextInteger(1, 2)],
			DECOR
		)
	end
	-- the dome sits half inside the pedestal, so only its top half shows
	ball(m, "Dome", 4.2, top, Color3.fromRGB(200, 230, 210), {
		Material = Enum.Material.Glass,
		Transparency = 0.6,
		CastShadow = false,
	})
	ball(m, "DomeKnob", 0.6, top * CFrame.new(0, 2.25, 0), C.Brass, DECOR)
	local source = stink(m, top * CFrame.new(0, 1.4, 0), Vector3.new(2.6, 0.4, 2.6), 5)
	flies(source)
	-- a crack of stink escaping under the rim
	stink(m, top * CFrame.new(0, 0.1, 0), Vector3.new(4.4, 0.2, 4.4), 2)
	Exhibits.spot(
		m,
		(top * CFrame.new(0, 1, 0)).Position,
		(base * CFrame.new(0, TOP - F - 0.15, 4)).Position,
		STINK,
		3
	)
	return m
end

-- Low plinth with one famously smelly cheese.
local function famousCheese(parent: Instance, base: CFrame, name: string, kind: number)
	local m = Build.model(parent, "SmellyCheese")
	box(m, "Plinth", Vector3.new(3, 3, 3), base * CFrame.new(0, 1.5, 0), Color3.fromRGB(80, 90, 70), {
		Material = Enum.Material.Slate,
	})
	box(m, "Cap", Vector3.new(3.4, 0.3, 3.4), base * CFrame.new(0, 3.15, 0), Color3.fromRGB(60, 66, 52))
	local label =
		box(m, "Label", Vector3.new(2.6, 0.8, 0.05), base * CFrame.new(0, 2.2, -1.53), C.Cream, DECOR)
	Build.text(label, Enum.NormalId.Front, name, { color = C.Black, font = Enum.Font.Merriweather })
	local top = base * CFrame.new(0, 3.3, 0)
	if kind == 1 then
		box(
			m,
			"Cheese",
			Vector3.new(1.8, 1, 1.2),
			top * CFrame.new(0, 0.5, 0),
			Color3.fromRGB(236, 214, 160),
			DECOR
		)
		box(
			m,
			"Rind",
			Vector3.new(1.85, 0.2, 1.25),
			top * CFrame.new(0, 0.95, 0),
			Color3.fromRGB(214, 150, 70),
			DECOR
		)
	elseif kind == 2 then
		post(m, "Box", 0.9, 2.1, top, C.WoodLight, DECOR)
		post(m, "Cheese", 0.3, 1.8, top * CFrame.new(0, 0.8, 0), Color3.fromRGB(230, 120, 50), DECOR)
	else
		post(m, "Cheese", 1, 2.2, top, Color3.fromRGB(226, 150, 110), DECOR)
		post(m, "Band", 0.25, 2.25, top * CFrame.new(0, 0.4, 0), C.WoodDark, DECOR)
	end
	stink(m, top * CFrame.new(0, 1, 0), Vector3.new(1.5, 0.3, 1.5), 1.2)
	return m
end

---------------------------------------------------------------------------
-- Wall pieces: gas masks, the Smell-o-Meter, a broken fan, signs, mould patches
---------------------------------------------------------------------------
local function gasMasks(parent: Instance, base: CFrame)
	local m = Build.model(parent, "GasMasks")
	box(m, "Board", Vector3.new(7, 1, 0.3), base * CFrame.new(0, 0, -0.15), WOOD, DECOR)
	local sign = box(m, "Sign", Vector3.new(4, 0.9, 0.05), base * CFrame.new(0, 1.2, -0.05), C.Stripe, DECOR)
	Build.text(
		sign,
		Enum.NormalId.Front,
		"TAKE ONE. TRUST US.",
		{ color = C.Black, font = Enum.Font.GothamBlack }
	)
	for i = -1, 1 do
		local hook = base * CFrame.new(i * 2.2, -0.2, -0.3)
		box(m, "Hook", Vector3.new(0.15, 0.15, 0.6), hook, C.Steel, DECOR)
		local mask = hook * CFrame.new(0, -1.2, -0.2)
		ball(m, "Mask", 1.3, mask, Color3.fromRGB(70, 84, 64), DECOR)
		for _, side in { -1, 1 } do
			ball(m, "Eye", 0.45, mask * CFrame.new(side * 0.3, 0.2, -0.5), Color3.fromRGB(170, 210, 220), {
				decor = true,
				Reflectance = 0.3,
			})
		end
		cyl(m, "Filter", 0.5, 0.6, mask * CFrame.new(0, -0.35, -0.65) * ALONG_Z, C.Charcoal, DECOR)
	end
	-- one hook is empty: somebody went in and did not come back
	return m
end

local function smellOMeter(parent: Instance, base: CFrame)
	local m = Build.model(parent, "SmellOMeter")
	local dial = cyl(m, "Dial", 0.3, 4, base * CFrame.new(0, 0, -0.15) * ALONG_Z, C.Cream, DECOR)
	cyl(m, "Rim", 0.25, 4.4, base * CFrame.new(0, 0, -0.1) * ALONG_Z, C.Brass, DECOR)
	local face = box(m, "Face", Vector3.new(3, 1.2, 0.05), base * CFrame.new(0, 0.6, -0.32), C.Cream, DECOR)
	Build.text(
		face,
		Enum.NormalId.Front,
		"OK · BAD · RUN",
		{ color = C.RedDark, font = Enum.Font.GothamBlack }
	)
	box(
		m,
		"Needle",
		Vector3.new(0.12, 1.7, 0.06),
		base * CFrame.new(0, 0, -0.36) * CFrame.Angles(0, 0, math.rad(-62)) * CFrame.new(0, 0.85, 0),
		C.Red,
		DECOR
	)
	ball(m, "Pin", 0.3, base * CFrame.new(0, 0, -0.36), C.Charcoal, DECOR)
	local label = box(m, "Label", Vector3.new(4.6, 0.9, 0.1), base * CFrame.new(0, -2.8, -0.1), C.Navy, DECOR)
	Build.text(label, Enum.NormalId.Front, "SMELL-O-METER", { color = C.Cheese })
	local _ = dial
	return m
end

local function brokenFan(parent: Instance, base: CFrame)
	local m = Build.model(parent, "Fan")
	box(m, "Housing", Vector3.new(5, 5, 0.6), base * CFrame.new(0, 0, -0.3), C.Steel, DECOR)
	cyl(m, "Ring", 0.4, 4.4, base * CFrame.new(0, 0, -0.65) * ALONG_Z, C.Charcoal, DECOR)
	for i = 0, 3 do
		box(
			m,
			"Blade",
			Vector3.new(0.9, 1.9, 0.08),
			base * CFrame.new(0, 0, -0.8) * CFrame.Angles(0, 0, math.rad(i * 90 + 20)) * CFrame.new(0, 1, 0),
			Color3.fromRGB(176, 180, 186),
			DECOR
		)
	end
	ball(m, "Hub", 0.8, base * CFrame.new(0, 0, -0.85), C.Charcoal, DECOR)
	-- a cobweb, and the note
	box(
		m,
		"Web",
		Vector3.new(1.6, 1.6, 0.02),
		base * CFrame.new(1.6, 1.6, -0.9) * CFrame.Angles(0, 0, math.rad(45)),
		C.White,
		{
			decor = true,
			Transparency = 0.6,
		}
	)
	local note =
		box(m, "Note", Vector3.new(4.4, 1.2, 0.05), base * CFrame.new(0, -3.2, -0.05), C.Cream, DECOR)
	Build.text(
		note,
		Enum.NormalId.Front,
		"VENTILATION\nout of order since 1998",
		{ color = C.Black, font = Enum.Font.PermanentMarker }
	)
	return m
end

-- Industrial cage lamp hanging on a chain.
local function cageLamp(parent: Instance, ceiling: Vector3, drop: number, shadows: boolean)
	local m = Build.model(parent, "CageLamp")
	local bulbAt = ceiling - Vector3.new(0, drop, 0)
	box(
		m,
		"Chain",
		Vector3.new(0.12, drop - 0.6, 0.12),
		CFrame.new(ceiling - Vector3.new(0, (drop - 0.6) / 2, 0)),
		C.Charcoal,
		DECOR
	)
	post(m, "Shade", 0.6, 2.2, CFrame.new(bulbAt + Vector3.new(0, 0.3, 0)), Color3.fromRGB(70, 90, 60), DECOR)
	local bulb =
		ball(m, "Bulb", 0.8, CFrame.new(bulbAt), LAMP, { decor = true, Material = Enum.Material.Neon })
	for i = 0, 3 do
		box(
			m,
			"Cage",
			Vector3.new(0.08, 1.1, 0.08),
			CFrame.new(bulbAt) * CFrame.Angles(0, math.rad(i * 90), 0) * CFrame.new(0, -0.2, -0.55),
			C.Charcoal,
			DECOR
		)
	end
	Build.pointLight(bulb, LAMP, 22, 0.9, shadows)
	return m
end

---------------------------------------------------------------------------
-- Climb wall and skylight
---------------------------------------------------------------------------
local function climbWall(parent: Instance)
	local m = Build.model(parent, "ClimbWall")
	local sky = Layout.StinkySkylight
	local cx = (sky.x0 + sky.x1) / 2
	local width = sky.x1 - sky.x0
	local h = ROOM.height
	-- old stonework showing through crumbling plaster
	box(
		m,
		"Stonework",
		Vector3.new(width, h, 0.36),
		CFrame.new(cx, F + h / 2, NORTH + 0.18),
		Color3.fromRGB(122, 118, 100),
		{
			Material = Enum.Material.Cobblestone,
		}
	)
	for _, x in { sky.x0 - 0.3, sky.x1 + 0.3 } do
		box(
			m,
			"PlasterEdge",
			Vector3.new(0.8, h, 0.4),
			CFrame.new(x, F + h / 2, NORTH + 0.2),
			Color3.fromRGB(150, 160, 124),
			DECOR
		)
	end
	local rng = Random.new(77)
	for _ = 1, 46 do
		box(
			m,
			"Handhold",
			Vector3.new(rng:NextNumber(0.6, 1.2), rng:NextNumber(0.4, 0.7), 0.5),
			CFrame.new(
				rng:NextNumber(sky.x0 + 0.8, sky.x1 - 0.8),
				F + rng:NextNumber(1, h - 0.5),
				NORTH + 0.45
			) * CFrame.Angles(0, 0, rng:NextNumber(-0.5, 0.5)),
			Color3.fromRGB(144, 138, 118),
			DECOR
		)
	end
	-- ivy creeping down from the skylight
	for i = 0, 5 do
		local x = sky.x0 + 1.5 + i * 1.8
		local length = rng:NextNumber(4, 9)
		box(
			m,
			"Ivy",
			Vector3.new(0.5, length, 0.2),
			CFrame.new(x, TOP - length / 2, NORTH + 0.5),
			C.LeafDark,
			DECOR
		)
		for j = 1, 3 do
			ball(
				m,
				"IvyLeaf",
				rng:NextNumber(0.6, 1),
				CFrame.new(x + rng:NextNumber(-0.4, 0.4), TOP - length * j / 3.5, NORTH + 0.6),
				if j % 2 == 0 then C.Leaf else C.LeafDark,
				DECOR
			)
		end
	end
	Props.wallSign(
		m,
		CFrame.new(cx, F + 3, NORTH + 0.5) * FACE_SOUTH,
		Vector2.new(4.6, 1.4),
		"NO CLIMBING\n(we mean it)",
		C.Red,
		C.White
	)
	-- the climbable surface: invisible trusses up through the skylight
	for x = sky.x0 + 2, sky.x1 - 2, 2 do
		local truss = Instance.new("TrussPart")
		truss.Name = "Climb"
		truss.Anchored = true
		truss.Size = Vector3.new(2, 18, 2)
		truss.CFrame = CFrame.new(x, F + 9, NORTH + 1)
		truss.Transparency = 1
		truss.Parent = m
	end
	return m
end

-- The roof opening: a curb, a safety grating you step onto after climbing out, and a glass lid
-- propped open on its hinge.
local function skylight(parent: Instance)
	local m = Build.model(parent, "StinkySkylight")
	local sky = Layout.StinkySkylight
	local roofTop = TOP + 0.9
	local curbTop = roofTop + 0.9
	local cx, cz = (sky.x0 + sky.x1) / 2, (sky.z0 + sky.z1) / 2
	local w, d = sky.x1 - sky.x0, sky.z1 - sky.z0
	local curb = Color3.fromRGB(96, 100, 108)
	box(
		m,
		"Curb",
		Vector3.new(w + 2, curbTop - TOP - 0.15, 1),
		CFrame.new(cx, (TOP + 0.15 + curbTop) / 2, sky.z1 + 0.45),
		curb
	)
	for _, x in { sky.x0 - 0.45, sky.x1 + 0.45 } do
		box(
			m,
			"Curb",
			Vector3.new(1, curbTop - TOP - 0.15, d + 0.5),
			CFrame.new(x, (TOP + 0.15 + curbTop) / 2, cz - 0.25),
			curb
		)
	end
	-- grating over the south part of the opening; the climber comes up along the north edge
	local gz0 = NORTH + 2.9
	box(
		m,
		"Grating",
		Vector3.new(w, 0.2, sky.z1 - gz0),
		CFrame.new(cx, roofTop - 0.1, (gz0 + sky.z1) / 2),
		C.Steel,
		{
			Material = Enum.Material.DiamondPlate,
			Transparency = 0.35,
			CastShadow = false,
		}
	)
	for x = sky.x0 + 1, sky.x1 - 1, 1 do
		box(
			m,
			"GrateBar",
			Vector3.new(0.12, 0.3, sky.z1 - gz0 - 0.1),
			CFrame.new(x, roofTop - 0.18, (gz0 + sky.z1) / 2),
			C.Charcoal,
			DECOR
		)
	end
	box(m, "GrateEdge", Vector3.new(w, 0.4, 0.3), CFrame.new(cx, roofTop - 0.16, gz0), C.Stripe, DECOR)
	-- the glass lid, hinged along its south edge and flipped open past upright, so it rests open
	-- and leaves the climber's side (north) clear
	local hinge = CFrame.new(cx, curbTop, sky.z1 + 0.15)
	local lid = hinge * CFrame.Angles(math.rad(104), 0, 0) * CFrame.new(0, 0.1, -d / 2)
	box(m, "LidGlass", Vector3.new(w, 0.15, d), lid, Color3.fromRGB(170, 210, 235), {
		Material = Enum.Material.Glass,
		Transparency = 0.55,
		CastShadow = false,
	})
	for _, z in { -d / 2, 0, d / 2 } do
		box(m, "LidFrame", Vector3.new(w, 0.3, 0.3), lid * CFrame.new(0, 0, z), C.White, DECOR)
	end
	for _, x in { -w / 2, 0, w / 2 } do
		box(m, "LidFrame", Vector3.new(0.3, 0.3, d), lid * CFrame.new(x, 0, 0), C.White, DECOR)
	end
	for _, x in { -w / 2 + 1, w / 2 - 1 } do
		post(
			m,
			"Hinge",
			0.6,
			0.35,
			hinge * CFrame.new(x - 0.3, 0, 0) * CFrame.Angles(0, 0, math.rad(-90)),
			C.Steel,
			DECOR
		)
		-- stay arm that stops the lid from falling flat onto the roof
		local from = Vector3.new(cx + x, curbTop, sky.z1 + 0.6)
		local to = (lid * CFrame.new(x, 0, d / 4)).Position
		box(
			m,
			"Stay",
			Vector3.new(0.15, 0.15, (to - from).Magnitude),
			CFrame.lookAt((from + to) / 2, to),
			C.Steel,
			DECOR
		)
	end
	return m
end

---------------------------------------------------------------------------
function Stinky.build(parent: Instance)
	local room = Build.model(parent, "StinkyRoom")

	-- racks along the walls
	local racks = Build.model(room, "Racks")
	local seed = 40
	for _, z in { -40, -52, -64, -75.5 } do
		seed += 1
		rack(racks, CFrame.new(WEST + 1.5, F, z) * FACE_EAST, 10, seed)
	end
	for _, x in { -16, -4 } do
		seed += 1
		rack(racks, CFrame.new(x, F, NORTH + 1.5) * FACE_SOUTH, 10, seed)
	end
	for _, z in { -42, -66 } do
		seed += 1
		rack(racks, CFrame.new(EAST - 1.5, F, z) * FACE_WEST, 10, seed)
	end
	-- two free-standing double racks framing the Ancient Brie
	for _, x in { -12, 13 } do
		seed += 1
		rack(racks, CFrame.new(x - 1.45, F, -56) * FACE_WEST, 10, seed)
		seed += 1
		rack(racks, CFrame.new(x + 1.45, F, -56) * FACE_EAST, 10, seed)
	end

	ancientBrie(room, CFrame.new(0, F, -57) * FACE_SOUTH)
	local fame = Build.model(room, "HallOfFame")
	famousCheese(fame, CFrame.new(2, F, SOUTH - 2.5) * FACE_SOUTH, "LIMBURGER\nNo. 3 stinkiest", 1)
	famousCheese(fame, CFrame.new(9, F, SOUTH - 2.5) * FACE_SOUTH, "ÉPOISSES\nNo. 2 stinkiest", 2)
	famousCheese(fame, CFrame.new(16, F, SOUTH - 2.5) * FACE_SOUTH, "STINKING BISHOP\nNo. 1 (sorry)", 3)
	Props.wallSign(
		fame,
		CFrame.new(9, F + 7.5, SOUTH),
		Vector2.new(12, 1.8),
		"HALL OF FAME (HALL OF SHAME)",
		Color3.fromRGB(70, 90, 50),
		C.CheeseLight
	)

	-- walls: door signs, gas masks, the meter, the fan, mould
	local wall = Build.model(room, "WallDetails")
	local door = Layout.Doors.GiftToStinky
	Props.wallSign(
		wall,
		CFrame.new(door.x, F + door.height + 1.8, SOUTH),
		Vector2.new(8, 1.6),
		"⚠ CAUTION: STRONG ODOR ⚠",
		C.Stripe,
		C.Black,
		Enum.Font.GothamBlack
	)
	local note = box(
		wall,
		"GuardNote",
		Vector3.new(3, 2.2, 0.05),
		CFrame.new(door.x + 7.5, F + 6, SOUTH - 0.05) * CFrame.Angles(0, 0, math.rad(4)),
		C.White,
		DECOR
	)
	Build.text(
		note,
		Enum.NormalId.Front,
		"GUARDS DO NOT\nPATROL THIS ROOM.\nNot for any money.\n- Gary",
		{ color = C.Navy, font = Enum.Font.PermanentMarker }
	)
	box(
		wall,
		"Tape",
		Vector3.new(1.2, 0.3, 0.06),
		CFrame.new(door.x + 7.5, F + 7.1, SOUTH - 0.06),
		C.Cream,
		DECOR
	)
	gasMasks(wall, CFrame.new(door.x + 13, F + 7, SOUTH))
	smellOMeter(wall, CFrame.new(EAST, F + 9, -54) * FACE_WEST)
	brokenFan(wall, CFrame.new(6, F + 10, NORTH) * FACE_SOUTH)
	for i = 0, 2 do
		box(
			wall,
			"Threshold",
			Vector3.new(2.4, 0.04, 1),
			CFrame.new(door.x - 2.8 + i * 2.8, F + 0.02, SOUTH - 0.8) * CFrame.Angles(0, math.rad(35), 0),
			C.Stripe,
			DECOR
		)
	end
	local rng = Random.new(9)
	for _ = 1, 16 do
		local onWest = rng:NextNumber() < 0.5
		local size = Vector3.new(0.1, rng:NextNumber(1.5, 4), rng:NextNumber(2, 5))
		local y = F + rng:NextNumber(7, ROOM.height - 2)
		local cf = if onWest
			then CFrame.new(WEST + 0.05, y, rng:NextNumber(-78, -34))
			else CFrame.new(EAST - 0.05, y, rng:NextNumber(-78, -34))
		box(wall, "MouldPatch", size, cf, Color3.fromRGB(110, 140, 80), { decor = true, Transparency = 0.35 })
	end
	for _ = 1, 7 do
		post(
			wall,
			"Goo",
			0.04,
			rng:NextNumber(1.5, 3.5),
			CFrame.new(rng:NextNumber(-24, 24), F, rng:NextNumber(-76, -36)),
			Color3.fromRGB(150, 190, 70),
			{ decor = true, Reflectance = 0.2, Material = Enum.Material.Glass, Transparency = 0.2 }
		)
	end

	-- lighting: dim green-yellow cage lamps (the skylight lets the moon in too)
	local lamps = Build.model(room, "Lamps")
	for i, spot in
		{
			Vector2.new(-18, -43),
			Vector2.new(4, -42),
			Vector2.new(22, -50),
			Vector2.new(-20, -68),
			Vector2.new(2, -72),
		}
	do
		cageLamp(lamps, Vector3.new(spot.X, TOP, spot.Y), 5, i <= 2)
	end

	climbWall(room)
	skylight(room)
	return room
end

return Stinky
