--!strict
-- Museum pieces: columns, exhibits on pedestals, display cases, paintings, cameras,
-- chandeliers, benches, plants, banners, doors and the cellar hatch.
-- Builders take a parent and a CFrame at floor level (bottom centre), facing -Z.

local Build = require(script.Parent.Build)

local C = Build.Palette
local box, wedge, cyl, ball, post = Build.box, Build.wedge, Build.cylinder, Build.ball, Build.post
local ALONG_Z = Build.ALONG_Z
local DECOR = { decor = true }

local Exhibits = {}

local MARBLE = Color3.fromRGB(240, 234, 222)
local MARBLE_DARK = Color3.fromRGB(206, 198, 184)
local GOLD = Color3.fromRGB(222, 178, 70)
local BRONZE = Color3.fromRGB(170, 120, 70)
local VELVET = Color3.fromRGB(150, 28, 40)

Exhibits.Colors = { Marble = MARBLE, MarbleDark = MARBLE_DARK, Gold = GOLD, Bronze = BRONZE, Velvet = VELVET }

local function at(base: CFrame, x: number, y: number, z: number): CFrame
	return base * CFrame.new(x, y, z)
end

---------------------------------------------------------------------------
-- Architecture pieces
---------------------------------------------------------------------------
-- Classical column from the floor up to `height`.
function Exhibits.column(parent: Instance, base: CFrame, height: number): Model
	local m = Build.model(parent, "Column")
	box(m, "Plinth", Vector3.new(3.6, 1, 3.6), at(base, 0, 0.5, 0), MARBLE_DARK)
	post(m, "Torus", 0.7, 3.3, at(base, 0, 1, 0), MARBLE)
	local shaftH = height - 4.2
	post(m, "Shaft", shaftH, 2.6, at(base, 0, 1.7, 0), MARBLE, { Material = Enum.Material.Marble })
	-- flutes: thin darker strips around the shaft
	for i = 0, 7 do
		local angle = math.rad(i * 45)
		box(
			m,
			"Flute",
			Vector3.new(0.18, shaftH - 1, 0.1),
			at(base, 0, 1.7 + shaftH / 2, 0) * CFrame.Angles(0, angle, 0) * CFrame.new(0, 0, -1.27),
			MARBLE_DARK,
			DECOR
		)
	end
	post(m, "Necking", 0.5, 3, at(base, 0, height - 2.5, 0), MARBLE_DARK, DECOR)
	post(m, "Echinus", 0.8, 3.4, at(base, 0, height - 2, 0), MARBLE)
	box(m, "Abacus", Vector3.new(4, 1.2, 4), at(base, 0, height - 0.6, 0), MARBLE_DARK)
	return m
end

---------------------------------------------------------------------------
-- Exhibits
---------------------------------------------------------------------------
-- Marble pedestal with a brass plaque, velvet ropes on three sides. Returns the top CFrame.
function Exhibits.pedestal(parent: Instance, base: CFrame, plaque: string, ropes: boolean?): (Model, CFrame)
	local m = Build.model(parent, "Pedestal")
	box(m, "Foot", Vector3.new(5.4, 0.6, 5.4), at(base, 0, 0.3, 0), MARBLE_DARK)
	box(
		m,
		"Body",
		Vector3.new(4.4, 3.2, 4.4),
		at(base, 0, 2.2, 0),
		MARBLE,
		{ Material = Enum.Material.Marble }
	)
	box(m, "Cap", Vector3.new(5, 0.4, 5), at(base, 0, 4, 0), MARBLE_DARK)
	local plate = box(
		m,
		"Plaque",
		Vector3.new(3.2, 1.2, 0.08),
		at(base, 0, 2.6, -2.24),
		GOLD,
		{ decor = true, Reflectance = 0.2 }
	)
	Build.text(
		plate,
		Enum.NormalId.Front,
		plaque,
		{ color = C.Black, font = Enum.Font.Merriweather, padding = 0.05 }
	)
	if ropes ~= false then
		local corners = {
			Vector3.new(-3.8, 0, -3.8),
			Vector3.new(3.8, 0, -3.8),
			Vector3.new(3.8, 0, 3.8),
			Vector3.new(-3.8, 0, 3.8),
		}
		for i, corner in corners do
			local p = at(base, corner.X, 0, corner.Z)
			post(m, "PostFoot", 0.2, 1.1, p, GOLD, { Reflectance = 0.15 })
			post(m, "Post", 3, 0.3, p, GOLD, { Reflectance = 0.15 })
			ball(m, "PostTop", 0.55, p * CFrame.new(0, 3.1, 0), GOLD, { decor = true, Reflectance = 0.15 })
			if i ~= 4 then
				local nextCorner = corners[i + 1]
				local a = (base * CFrame.new(corner.X, 2.6, corner.Z)).Position
				local b = (base * CFrame.new(nextCorner.X, 2.6, nextCorner.Z)).Position
				cyl(
					m,
					"Rope",
					(b - a).Magnitude - 0.3,
					0.22,
					CFrame.lookAt((a + b) / 2, b) * ALONG_Z,
					VELVET,
					DECOR
				)
			end
		end
	end
	return m, at(base, 0, 4.2, 0)
end

-- Overhead spotlight that makes a pool of light on an exhibit. `top` is where it hangs from.
function Exhibits.spot(parent: Instance, target: Vector3, top: Vector3, color: Color3?, brightness: number?)
	local m = Build.model(parent, "Spotlight")
	box(m, "Mount", Vector3.new(1, 0.3, 1), CFrame.new(top), C.Charcoal, DECOR)
	local cf = CFrame.lookAt(top - Vector3.new(0, 1, 0), target)
	local can = cyl(
		m,
		"Can",
		1.6,
		1.2,
		cf * CFrame.new(0, 0, -0.3) * CFrame.Angles(0, math.rad(90), 0),
		C.Charcoal,
		DECOR
	)
	local lens = box(m, "Lens", Vector3.new(0.9, 0.9, 0.1), cf * CFrame.new(0, 0, -1.1), C.WarmLight, {
		decor = true,
		Material = Enum.Material.Neon,
	})
	local light = Instance.new("SpotLight")
	light.Face = Enum.NormalId.Front
	light.Color = color or C.WarmLight
	light.Range = math.min(60, (top - target).Magnitude + 8)
	light.Angle = 28
	light.Brightness = brightness or 4
	light.Shadows = true
	light.Parent = lens
	local _ = can
	return m
end

function Exhibits.swissWheel(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "SwissCheese")
	local pale = Color3.fromRGB(255, 228, 140)
	local hole = Color3.fromRGB(226, 186, 92)
	local wheel = at(top, 0, 2.3, 0) * ALONG_Z
	cyl(m, "Wheel", 1.8, 4.6, wheel, pale)
	box(m, "Stand", Vector3.new(2.6, 0.4, 1.4), at(top, 0, 0.2, 0), C.WoodDark)
	local rng = Random.new(42)
	for i = 1, 9 do
		local r = rng:NextNumber(0.3, 1.7)
		local angle = rng:NextNumber(0, math.pi * 2)
		local size = rng:NextNumber(0.45, 0.9)
		for _, face in { -0.92, 0.92 } do
			ball(m, "Hole", size, at(top, math.cos(angle) * r, 2.3 + math.sin(angle) * r, face), hole, DECOR)
		end
		local _ = i
	end
	return m
end

function Exhibits.blueWheel(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "BlueCheese")
	post(m, "Wheel", 3, 3.8, top, Color3.fromRGB(240, 234, 210))
	post(m, "Rind", 0.25, 3.9, at(top, 0, 2.9, 0), Color3.fromRGB(200, 186, 150), DECOR)
	local rng = Random.new(9)
	for i = 1, 14 do
		local angle = rng:NextNumber(0, math.pi * 2)
		local y = rng:NextNumber(0.4, 2.6)
		box(
			m,
			"Vein",
			Vector3.new(0.12, rng:NextNumber(0.5, 1.2), 0.06),
			at(top, 0, y, 0)
				* CFrame.Angles(0, angle, 0)
				* CFrame.new(0, 0, -1.9)
				* CFrame.Angles(0, 0, rng:NextNumber(-0.8, 0.8)),
			Color3.fromRGB(80, 110, 150),
			DECOR
		)
		local _ = i
	end
	for i = 1, 6 do
		local angle = rng:NextNumber(0, math.pi * 2)
		local r = rng:NextNumber(0, 1.5)
		box(
			m,
			"TopVein",
			Vector3.new(0.12, 0.06, rng:NextNumber(0.6, 1.4)),
			at(top, math.cos(angle) * r, 3.02, math.sin(angle) * r)
				* CFrame.Angles(0, rng:NextNumber(0, 3), 0),
			Color3.fromRGB(80, 110, 150),
			DECOR
		)
		local _ = i
	end
	return m
end

function Exhibits.edam(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "Edam")
	box(m, "Board", Vector3.new(4, 0.3, 3), at(top, 0, 0.15, 0), C.WoodLight)
	ball(m, "WaxBall", 3, at(top, -0.4, 1.75, 0.2), C.Wax, { Reflectance = 0.08 })
	wedge(
		m,
		"Slice",
		Vector3.new(0.9, 1.2, 1.6),
		at(top, 1.3, 0.9, -0.4) * CFrame.Angles(0, math.rad(-70), 0),
		C.Cheese,
		DECOR
	)
	box(
		m,
		"SliceWax",
		Vector3.new(0.95, 1.2, 0.12),
		at(top, 1.3, 0.9, -0.4) * CFrame.Angles(0, math.rad(-70), 0) * CFrame.new(0, 0, 0.8),
		C.Wax,
		DECOR
	)
	return m
end

function Exhibits.cheddarBlock(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "Cheddar")
	local orange = Color3.fromRGB(246, 150, 40)
	box(m, "Block", Vector3.new(3.6, 2.6, 2.6), at(top, 0, 1.3, 0), orange)
	box(m, "Cloth", Vector3.new(3.7, 0.7, 2.7), at(top, 0, 1.6, 0), Color3.fromRGB(236, 222, 190), DECOR)
	box(m, "Ribbon", Vector3.new(0.4, 2.7, 2.7), at(top, 0.8, 1.3, 0), C.RedDark, DECOR)
	box(
		m,
		"Tag",
		Vector3.new(0.8, 0.5, 0.05),
		at(top, 0.8, 2.0, -1.4) * CFrame.Angles(0, 0, math.rad(12)),
		C.Cream,
		DECOR
	)
	return m
end

-- "Sir Cheddington": a cheese bust with a monocle and a top hat.
function Exhibits.bust(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "CheeseBust")
	local cheese = Color3.fromRGB(255, 196, 64)
	box(m, "Shoulders", Vector3.new(3.6, 1.4, 1.8), at(top, 0, 0.7, 0), cheese)
	wedge(
		m,
		"ChestL",
		Vector3.new(0.9, 1.4, 1.8),
		at(top, -2.2, 0.7, 0) * CFrame.Angles(0, math.rad(-90), 0),
		cheese
	)
	wedge(
		m,
		"ChestR",
		Vector3.new(0.9, 1.4, 1.8),
		at(top, 2.2, 0.7, 0) * CFrame.Angles(0, math.rad(90), 0),
		cheese
	)
	post(m, "Neck", 0.8, 1.1, at(top, 0, 1.3, 0), cheese)
	ball(m, "Head", 2.4, at(top, 0, 3.1, 0), cheese)
	ball(m, "Nose", 0.6, at(top, 0, 3.0, -1.15), Color3.fromRGB(240, 170, 50), DECOR)
	for _, side in { -1, 1 } do
		box(
			m,
			"Moustache",
			Vector3.new(0.9, 0.22, 0.3),
			at(top, side * 0.45, 2.6, -1.1) * CFrame.Angles(0, 0, math.rad(side * -18)),
			Color3.fromRGB(120, 76, 30),
			DECOR
		)
		ball(m, "Eye", 0.28, at(top, side * 0.45, 3.45, -1.05), C.Black, DECOR)
	end
	cyl(m, "Monocle", 0.08, 0.6, at(top, 0.45, 3.45, -1.15) * ALONG_Z, GOLD, DECOR)
	box(m, "MonocleChain", Vector3.new(0.05, 1.1, 0.05), at(top, 0.75, 2.9, -1.05), GOLD, DECOR)
	post(m, "HatBrim", 0.15, 2.6, at(top, 0, 4.15, 0), C.Black, DECOR)
	post(m, "Hat", 1.4, 1.7, at(top, 0, 4.25, 0), C.Black, DECOR)
	post(m, "HatBand", 0.3, 1.74, at(top, 0, 4.35, 0), C.RedDark, DECOR)
	-- holes, because it is cheese
	for _, p in
		{
			Vector3.new(-0.9, 3.4, -0.7),
			Vector3.new(1.0, 2.8, 0.5),
			Vector3.new(-1.2, 0.6, -0.8),
			Vector3.new(1.1, 1.0, -0.85),
		}
	do
		ball(m, "Hole", 0.35, at(top, p.X, p.Y, p.Z), Color3.fromRGB(230, 160, 40), DECOR)
	end
	return m
end

-- "The Mouse King": a bronze mouse in a crown, holding a cheese wedge.
function Exhibits.mouseStatue(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "MouseStatue")
	local props = { Reflectance = 0.12 }
	ball(m, "Body", 2.6, at(top, 0, 1.4, 0.2), BRONZE, props)
	ball(m, "Head", 1.9, at(top, 0, 3.1, -0.2), BRONZE, props)
	for _, side in { -1, 1 } do
		cyl(m, "Ear", 0.2, 1.3, at(top, side * 0.85, 3.9, -0.1) * ALONG_Z, BRONZE, props)
		cyl(
			m,
			"EarInner",
			0.22,
			0.85,
			at(top, side * 0.85, 3.9, -0.12) * ALONG_Z,
			Color3.fromRGB(196, 140, 90),
			DECOR
		)
		ball(m, "Eye", 0.25, at(top, side * 0.35, 3.3, -1.05), C.Black, DECOR)
		ball(m, "Foot", 0.7, at(top, side * 0.6, 0.3, -0.7), BRONZE, DECOR)
		ball(m, "Arm", 0.6, at(top, side * 0.7, 1.9, -0.95), BRONZE, DECOR)
	end
	ball(m, "Snout", 0.8, at(top, 0, 2.95, -1.05), BRONZE, props)
	ball(m, "Nose", 0.3, at(top, 0, 3.0, -1.45), Color3.fromRGB(240, 140, 150), DECOR)
	wedge(
		m,
		"HeldCheese",
		Vector3.new(0.8, 0.8, 1.2),
		at(top, 0, 1.95, -1.3) * CFrame.Angles(0, math.rad(90), 0),
		C.Cheese,
		DECOR
	)
	-- crown
	post(m, "CrownBand", 0.4, 1.2, at(top, 0, 3.95, -0.2), GOLD, { decor = true, Reflectance = 0.25 })
	for i = 0, 4 do
		local angle = math.rad(i * 72)
		box(
			m,
			"CrownSpike",
			Vector3.new(0.18, 0.5, 0.18),
			at(top, 0, 4.55, -0.2) * CFrame.Angles(0, angle, 0) * CFrame.new(0, 0, -0.5),
			GOLD,
			DECOR
		)
	end
	-- tail curling behind
	local tail = {
		Vector3.new(0, 0.5, 1.4),
		Vector3.new(0.5, 0.6, 1.9),
		Vector3.new(1.0, 1.0, 2.0),
		Vector3.new(1.3, 1.6, 1.8),
	}
	for i = 1, #tail - 1 do
		local a = (top * CFrame.new(tail[i])).Position
		local b = (top * CFrame.new(tail[i + 1])).Position
		cyl(m, "Tail", (b - a).Magnitude + 0.1, 0.25, CFrame.lookAt((a + b) / 2, b) * ALONG_Z, BRONZE, DECOR)
	end
	return m
end

-- Glass display case on a wooden cabinet, with small cheeses inside. A good hiding spot.
function Exhibits.displayCase(parent: Instance, base: CFrame, seed: number): Model
	local m = Build.model(parent, "DisplayCase")
	local rng = Random.new(seed)
	box(
		m,
		"Cabinet",
		Vector3.new(6, 3, 3),
		at(base, 0, 1.5, 0),
		C.WoodDark,
		{ Material = Enum.Material.Wood }
	)
	box(m, "Kick", Vector3.new(5.6, 0.4, 2.6), at(base, 0, 0.2, 0), C.Black, DECOR)
	box(m, "Panel", Vector3.new(5.2, 2, 0.08), at(base, 0, 1.6, -1.52), C.Wood, DECOR)
	box(m, "Deck", Vector3.new(5.8, 0.1, 2.8), at(base, 0, 3.05, 0), VELVET, DECOR)
	box(m, "Glass", Vector3.new(5.8, 2.4, 2.8), at(base, 0, 4.25, 0), C.Glass, {
		Material = Enum.Material.Glass,
		Transparency = 0.6,
	})
	for _, x in { -2.95, 2.95 } do
		for _, z in { -1.45, 1.45 } do
			box(m, "Edge", Vector3.new(0.12, 2.45, 0.12), at(base, x, 4.25, z), GOLD, DECOR)
		end
	end
	box(m, "Lid", Vector3.new(6, 0.15, 3), at(base, 0, 5.5, 0), C.WoodDark, DECOR)
	local colours =
		{ C.Cheese, C.Wax, Color3.fromRGB(246, 150, 40), C.CheeseLight, Color3.fromRGB(240, 234, 210) }
	for i = -1, 1 do
		local spot = at(base, i * 1.8, 3.1, rng:NextNumber(-0.4, 0.4))
		local kind = rng:NextInteger(1, 3)
		local colour = colours[rng:NextInteger(1, #colours)]
		if kind == 1 then
			wedge(
				m,
				"Wedge",
				Vector3.new(1, 0.8, 1.2),
				spot * CFrame.new(0, 0.4, 0) * CFrame.Angles(0, rng:NextNumber(0, 6), 0),
				colour,
				DECOR
			)
		elseif kind == 2 then
			post(m, "Wheel", 0.6, 1.3, spot, colour, DECOR)
		else
			ball(m, "Ball", 1.0, spot * CFrame.new(0, 0.5, 0), colour, DECOR)
		end
		box(
			m,
			"Card",
			Vector3.new(0.6, 0.35, 0.05),
			spot * CFrame.new(0, 0.15, -0.9) * CFrame.Angles(math.rad(-20), 0, 0),
			C.White,
			DECOR
		)
	end
	return m
end

-- Framed painting. `base` is the wall surface at the painting's centre, facing out (-Z).
function Exhibits.painting(
	parent: Instance,
	base: CFrame,
	size: Vector2,
	title: string,
	emoji: string,
	colorA: Color3,
	colorB: Color3
): Model
	local m = Build.model(parent, "Painting")
	box(
		m,
		"FrameOuter",
		Vector3.new(size.X + 1.4, size.Y + 1.4, 0.35),
		base * CFrame.new(0, 0, -0.18),
		GOLD,
		{ decor = true, Reflectance = 0.15 }
	)
	box(
		m,
		"FrameInner",
		Vector3.new(size.X + 0.5, size.Y + 0.5, 0.45),
		base * CFrame.new(0, 0, -0.2),
		Color3.fromRGB(170, 120, 50),
		DECOR
	)
	local canvas =
		box(m, "Canvas", Vector3.new(size.X, size.Y, 0.1), base * CFrame.new(0, 0, -0.45), colorA, DECOR)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	gui.LightInfluence = 0.8
	local bg = Instance.new("Frame")
	bg.Size = UDim2.fromScale(1, 1)
	bg.BorderSizePixel = 0
	bg.BackgroundColor3 = Color3.new(1, 1, 1)
	local gradient = Instance.new("UIGradient")
	gradient.Color = ColorSequence.new(colorA, colorB)
	gradient.Rotation = 90
	gradient.Parent = bg
	local art = Instance.new("TextLabel")
	art.BackgroundTransparency = 1
	art.Size = UDim2.fromScale(0.8, 0.8)
	art.Position = UDim2.fromScale(0.1, 0.1)
	art.TextScaled = true
	art.Text = emoji
	art.Parent = bg
	bg.Parent = gui
	gui.Parent = canvas
	local plaque = box(
		m,
		"Plaque",
		Vector3.new(math.min(size.X, 5), 0.8, 0.06),
		base * CFrame.new(0, -size.Y / 2 - 1.4, -0.04),
		GOLD,
		{
			decor = true,
			Reflectance = 0.2,
		}
	)
	Build.text(plaque, Enum.NormalId.Front, title, { color = C.Black, font = Enum.Font.Merriweather })
	return m
end

-- Wall-mounted security camera. `base` on the wall surface; the camera looks out (-Z) and down.
function Exhibits.securityCamera(parent: Instance, base: CFrame, turn: number?): Model
	local m = Build.model(parent, "SecurityCamera")
	box(m, "Plate", Vector3.new(1.2, 1.2, 0.2), base * CFrame.new(0, 0, -0.1), C.Charcoal, DECOR)
	box(m, "Arm", Vector3.new(0.3, 0.3, 1.4), base * CFrame.new(0, 0, -0.8), C.Charcoal, DECOR)
	local head = base
		* CFrame.new(0, -0.2, -1.6)
		* CFrame.Angles(0, math.rad(turn or 0), 0)
		* CFrame.Angles(math.rad(-25), 0, 0)
	box(m, "Body", Vector3.new(1.2, 1.1, 2.4), head * CFrame.new(0, 0, -0.6), C.White)
	box(m, "Hood", Vector3.new(1.4, 0.2, 2.8), head * CFrame.new(0, 0.65, -0.7), C.White, DECOR)
	cyl(m, "Lens", 0.3, 0.8, head * CFrame.new(0, 0, -1.9) * ALONG_Z, C.Black, DECOR)
	ball(
		m,
		"Glass",
		0.5,
		head * CFrame.new(0, 0, -2.0),
		Color3.fromRGB(60, 90, 140),
		{ decor = true, Reflectance = 0.4 }
	)
	local led = ball(
		m,
		"Led",
		0.22,
		head * CFrame.new(0.4, 0.35, -1.8),
		C.Red,
		{ decor = true, Material = Enum.Material.Neon }
	)
	Build.pointLight(led, C.Red, 3, 0.6)
	return m
end

-- Brass chandelier hanging from a ceiling point.
function Exhibits.chandelier(parent: Instance, ceiling: Vector3, drop: number, brightness: number?): Model
	local m = Build.model(parent, "Chandelier")
	local centre = ceiling - Vector3.new(0, drop, 0)
	box(m, "Rose", Vector3.new(1.2, 0.3, 1.2), CFrame.new(ceiling - Vector3.new(0, 0.15, 0)), GOLD, DECOR)
	box(
		m,
		"Chain",
		Vector3.new(0.15, drop - 1, 0.15),
		CFrame.new((ceiling + centre) / 2 + Vector3.new(0, 0.5, 0)),
		GOLD,
		DECOR
	)
	ball(m, "Hub", 1.4, CFrame.new(centre), GOLD, { decor = true, Reflectance = 0.2 })
	post(m, "Finial", 1.2, 0.4, CFrame.new(centre - Vector3.new(0, 1.6, 0)), GOLD, DECOR)
	for i = 0, 7 do
		local angle = math.rad(i * 45)
		local arm = CFrame.new(centre) * CFrame.Angles(0, angle, 0)
		box(m, "Arm", Vector3.new(0.18, 0.18, 2.6), arm * CFrame.new(0, -0.2, -1.3), GOLD, DECOR)
		local cup = arm * CFrame.new(0, -0.1, -2.6)
		post(m, "Cup", 0.25, 0.6, cup, GOLD, DECOR)
		post(m, "Candle", 0.6, 0.25, cup * CFrame.new(0, 0.25, 0), C.Ivory, DECOR)
		ball(
			m,
			"Flame",
			0.3,
			cup * CFrame.new(0, 1.0, 0),
			C.WarmLight,
			{ decor = true, Material = Enum.Material.Neon }
		)
	end
	-- crystal drops
	for i = 0, 11 do
		local angle = math.rad(i * 30 + 15)
		local p = CFrame.new(centre) * CFrame.Angles(0, angle, 0) * CFrame.new(0, -0.9, -1.6)
		ball(
			m,
			"Crystal",
			0.25,
			p,
			C.Glass,
			{ decor = true, Material = Enum.Material.Glass, Transparency = 0.2 }
		)
	end
	local hub = m:FindFirstChild("Hub") :: BasePart
	Build.pointLight(hub, C.WarmLight, 26, brightness or 1.3)
	return m
end

function Exhibits.bench(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "Bench")
	box(m, "Seat", Vector3.new(7, 0.6, 2.2), at(base, 0, 1.9, 0), VELVET)
	box(m, "Frame", Vector3.new(7.2, 0.3, 2.4), at(base, 0, 1.5, 0), C.WoodDark)
	for _, x in { -3.1, 3.1 } do
		box(m, "Leg", Vector3.new(0.4, 1.4, 2.0), at(base, x, 0.7, 0), C.WoodDark)
	end
	for i = -2, 2 do
		ball(m, "Button", 0.18, at(base, i * 1.3, 2.2, 0), Color3.fromRGB(110, 20, 30), DECOR)
	end
	return m
end

function Exhibits.palm(parent: Instance, base: CFrame, seed: number): Model
	local m = Build.model(parent, "Palm")
	local rng = Random.new(seed)
	post(m, "Pot", 2.4, 2.8, base, Color3.fromRGB(196, 176, 150))
	post(m, "Rim", 0.4, 3.1, at(base, 0, 2.3, 0), Color3.fromRGB(176, 156, 130), DECOR)
	local trunkTop = 2.4
	for i = 0, 3 do
		post(m, "Trunk", 1.3, 0.7 - i * 0.08, at(base, i * 0.12, 2.4 + i * 1.2, 0), C.Bark, DECOR)
		trunkTop = 2.4 + (i + 1) * 1.2
	end
	for i = 0, 6 do
		local angle = math.rad(i * (360 / 7) + rng:NextNumber(-12, 12))
		local frond = at(base, 0.4, trunkTop, 0)
			* CFrame.Angles(0, angle, 0)
			* CFrame.Angles(math.rad(-25), 0, 0)
			* CFrame.new(0, 0, -1.6)
		box(m, "Frond", Vector3.new(1.1, 0.12, 3.6), frond, if i % 2 == 0 then C.Leaf else C.LeafDark, DECOR)
		box(
			m,
			"FrondTip",
			Vector3.new(0.8, 0.12, 1.6),
			frond * CFrame.new(0, -0.35, -2.2) * CFrame.Angles(math.rad(-30), 0, 0),
			C.LeafLight,
			DECOR
		)
	end
	return m
end

-- Vertical cloth banner hanging from a rod. `base` is the rod's centre.
function Exhibits.banner(
	parent: Instance,
	base: CFrame,
	width: number,
	height: number,
	text: string,
	cloth: Color3,
	ink: Color3
): Model
	local m = Build.model(parent, "Banner")
	cyl(m, "Rod", width + 1, 0.3, base, GOLD, DECOR)
	for _, x in { -width / 2 - 0.5, width / 2 + 0.5 } do
		ball(m, "Finial", 0.5, base * CFrame.new(x, 0, 0), GOLD, DECOR)
	end
	local cloth1 = box(
		m,
		"Cloth",
		Vector3.new(width, height, 0.1),
		base * CFrame.new(0, -height / 2 - 0.2, 0),
		cloth,
		DECOR
	)
	Build.text(cloth1, Enum.NormalId.Front, text, { color = ink, padding = 0.1 })
	Build.text(cloth1, Enum.NormalId.Back, text, { color = ink, padding = 0.1 })
	-- swallow-tail bottom
	for _, side in { -1, 1 } do
		wedge(
			m,
			"Tail",
			Vector3.new(0.1, 1.2, width / 2),
			base
				* CFrame.new(side * width / 4, -height - 0.8, 0)
				* CFrame.Angles(0, math.rad(90 * side), math.rad(180)),
			cloth,
			DECOR
		)
	end
	box(m, "Fringe", Vector3.new(width, 0.25, 0.14), base * CFrame.new(0, -height - 0.2, 0), GOLD, DECOR)
	return m
end

-- Pair of tall closed doors filling a doorway, chained shut. `base` is the doorway's bottom centre
-- on the inside face of the wall, facing into the room (-Z is into the room).
function Exhibits.closedDoors(
	parent: Instance,
	base: CFrame,
	width: number,
	height: number,
	sign: string?
): Model
	local m = Build.model(parent, "ClosedDoors")
	for _, side in { -1, 1 } do
		local leaf = at(base, side * width / 4, height / 2, 0.2)
		box(
			m,
			"Leaf",
			Vector3.new(width / 2 - 0.1, height, 0.6),
			leaf,
			C.WoodDark,
			{ Material = Enum.Material.Wood }
		)
		for _, y in { -height / 4, height / 4 } do
			box(
				m,
				"Panel",
				Vector3.new(width / 2 - 1.6, height / 2 - 2, 0.1),
				leaf * CFrame.new(0, y, -0.32),
				C.Wood,
				DECOR
			)
		end
		box(
			m,
			"Handle",
			Vector3.new(0.3, 2.2, 0.3),
			leaf * CFrame.new(-side * (width / 4 - 0.8), -0.5, -0.45),
			GOLD,
			DECOR
		)
	end
	-- chain and padlock across the handles
	for i = -3, 3 do
		cyl(
			m,
			"ChainLink",
			0.5,
			0.35,
			at(base, i * 0.42, height / 2 - 0.5 + math.abs(i) * 0.08, -0.55),
			C.Steel,
			DECOR
		)
	end
	box(m, "Padlock", Vector3.new(0.8, 1, 0.4), at(base, 0, height / 2 - 1.2, -0.65), GOLD, DECOR)
	if sign then
		local card =
			box(m, "Sign", Vector3.new(4, 2, 0.06), at(base, 0, height / 2 + 2.2, -0.55), C.White, DECOR)
		Build.text(card, Enum.NormalId.Front, sign, { color = C.RedDark, font = Enum.Font.PermanentMarker })
	end
	return m
end

-- Ladder with an invisible truss so it can really be climbed. `base` at the bottom, ladder faces -Z.
function Exhibits.ladder(parent: Instance, base: CFrame, height: number): Model
	local m = Build.model(parent, "Ladder")
	for _, x in { -0.9, 0.9 } do
		box(m, "Rail", Vector3.new(0.25, height, 0.25), at(base, x, height / 2, 0), C.Steel)
	end
	for y = 0.8, height - 0.3, 1.2 do
		box(m, "Rung", Vector3.new(1.8, 0.18, 0.18), at(base, 0, y, 0), C.Steel, DECOR)
	end
	local truss = Instance.new("TrussPart")
	truss.Name = "Climb"
	truss.Anchored = true
	truss.Size = Vector3.new(2, height, 2)
	truss.CFrame = at(base, 0, height / 2, 0.6)
	truss.Transparency = 1
	truss.Parent = m
	return m
end

-- Railing between two floor points (y ignored), top at `height` above `y`.
function Exhibits.railing(parent: Instance, a: Vector3, b: Vector3, y: number, color: Color3?): Model
	local m = Build.model(parent, "Railing")
	local colour = color or C.Stripe
	local flatA, flatB = Vector3.new(a.X, y, a.Z), Vector3.new(b.X, y, b.Z)
	local length = (flatB - flatA).Magnitude
	local count = math.max(1, math.floor(length / 3))
	for i = 0, count do
		local p = flatA:Lerp(flatB, i / count)
		post(m, "Post", 3.2, 0.3, CFrame.new(p), colour)
	end
	for _, h in { 1.6, 3.1 } do
		local mid = (flatA + flatB) / 2 + Vector3.new(0, h, 0)
		cyl(m, "Rail", length, 0.22, CFrame.lookAt(mid, flatB + Vector3.new(0, h, 0)) * ALONG_Z, colour)
	end
	return m
end

return Exhibits
