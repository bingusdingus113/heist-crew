--!strict
-- Museum pieces: columns, exhibits on pedestals, display cases, paintings, cameras,
-- chandeliers, benches, plants, banners, doors and the cellar hatch.
-- Builders take a parent and a CFrame at floor level (bottom centre), facing -Z.

local Build = require(script.Parent.Build)
local MeshKit = require(script.Parent.MeshKit)

-- the sculpted models (tools/sculpt/props_hall.py)
local Meshes = {
	ColumnHall = require(script.Parent.Meshes.ColumnHall) :: MeshKit.ModelData,
	ColumnPortico = require(script.Parent.Meshes.ColumnPortico) :: MeshKit.ModelData,
	Pedestal = require(script.Parent.Meshes.Pedestal) :: MeshKit.ModelData,
	Stanchion = require(script.Parent.Meshes.Stanchion) :: MeshKit.ModelData,
	VelvetRope = require(script.Parent.Meshes.VelvetRope) :: MeshKit.ModelData,
	VelvetRopeShort = require(script.Parent.Meshes.VelvetRopeShort) :: MeshKit.ModelData,
	VelvetRopeShop = require(script.Parent.Meshes.VelvetRopeShop) :: MeshKit.ModelData,
	Bench = require(script.Parent.Meshes.Bench) :: MeshKit.ModelData,
	SwissWheel = require(script.Parent.Meshes.SwissWheel) :: MeshKit.ModelData,
	BlueWheel = require(script.Parent.Meshes.BlueWheel) :: MeshKit.ModelData,
	Edam = require(script.Parent.Meshes.Edam) :: MeshKit.ModelData,
	CheddarBlock = require(script.Parent.Meshes.CheddarBlock) :: MeshKit.ModelData,
	Bust = require(script.Parent.Meshes.Bust) :: MeshKit.ModelData,
	MouseKing = require(script.Parent.Meshes.MouseKing) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, wedge, cyl, ball, post = Build.box, Build.wedge, Build.cylinder, Build.ball, Build.post
local ALONG_Z = Build.ALONG_Z
local DECOR = { decor = true }
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }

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
	-- sculpted columns come in the two heights the museum uses
	local data = if math.abs(height - 21.8) < 0.05
		then Meshes.ColumnHall
		elseif math.abs(height - 18.8) < 0.05 then Meshes.ColumnPortico
		else nil
	if data then
		box(m, "Plinth", Vector3.new(3.6, 1, 3.6), at(base, 0, 0.5, 0), MARBLE_DARK, HIDDEN)
		post(m, "Shaft", height - 2, 2.7, at(base, 0, 1, 0), MARBLE, HIDDEN)
		box(m, "Abacus", Vector3.new(4, 1.1, 4), at(base, 0, height - 0.55, 0), MARBLE_DARK, HIDDEN)
		MeshKit.place(m, data, base)
		return m
	end
	box(m, "Plinth", Vector3.new(3.6, 1, 3.6), at(base, 0, 0.5, 0), MARBLE_DARK)
	post(m, "Torus", 0.7, 3.3, at(base, 0, 1, 0), MARBLE)
	local shaftH = height - 4.2
	post(m, "Shaft", shaftH, 2.6, at(base, 0, 1.7, 0), MARBLE, { Material = Enum.Material.Marble })
	post(m, "Echinus", 0.8, 3.4, at(base, 0, height - 2, 0), MARBLE)
	box(m, "Abacus", Vector3.new(4, 1.2, 4), at(base, 0, height - 0.6, 0), MARBLE_DARK)
	return m
end

---------------------------------------------------------------------------
-- Exhibits
---------------------------------------------------------------------------
-- One brass rope post standing at `spot` (floor level).
function Exhibits.ropePost(parent: Instance, spot: CFrame)
	post(parent, "Post", 3.3, 0.5, spot, GOLD, HIDDEN)
	MeshKit.place(parent, Meshes.Stanchion, spot)
end

-- A velvet rope hung between the posts standing at floor points `a` and `b`. Ropes are sculpted
-- for the three spans the museum uses: 4 (by the main doors), 7.2 (round the Little Gouda) and
-- 7.6 (round the pedestals); other spans stretch the nearest one.
function Exhibits.rope(parent: Instance, a: Vector3, b: Vector3)
	local span = (b - a).Magnitude
	local data, made = Meshes.VelvetRope, 7.6
	if span < 5.6 then
		data, made = Meshes.VelvetRopeShort, 4
	elseif span < 7.4 then
		data, made = Meshes.VelvetRopeShop, 7.2
	end
	local mid = (a + b) / 2
	local base = CFrame.lookAt(mid, mid + (b - a).Unit) * CFrame.Angles(0, math.pi / 2, 0)
	MeshKit.place(parent, data, base, if math.abs(span - made) > 0.01 then { scale = span / made } else nil)
end

-- Marble pedestal with a brass plaque, velvet ropes on three sides. Returns the top CFrame.
function Exhibits.pedestal(parent: Instance, base: CFrame, plaque: string, ropes: boolean?): (Model, CFrame)
	local m = Build.model(parent, "Pedestal")
	box(m, "Body", Vector3.new(5.4, 4.2, 5.4), at(base, 0, 2.1, 0), MARBLE, HIDDEN)
	MeshKit.place(m, Meshes.Pedestal, base)
	local size = MeshKit.anchorSize(Meshes.Pedestal, "Plaque")
	local plate = box(
		m,
		"Plaque",
		Vector3.new(size[1], size[2], 0.02),
		MeshKit.at(Meshes.Pedestal, "Plaque", base),
		GOLD,
		{ decor = true, Transparency = 1, CastShadow = false }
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
			Exhibits.ropePost(m, at(base, corner.X, 0, corner.Z))
			if i ~= 4 then
				Exhibits.rope(
					m,
					(base * CFrame.new(corner)).Position,
					(base * CFrame.new(corners[i + 1])).Position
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
	box(m, "Wheel", Vector3.new(4.6, 4.9, 1.8), at(top, 0, 2.45, 0), C.Cheese, HIDDEN)
	MeshKit.place(m, Meshes.SwissWheel, top)
	return m
end

function Exhibits.blueWheel(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "BlueCheese")
	post(m, "Wheel", 3, 3.8, top, C.Cream, HIDDEN)
	MeshKit.place(m, Meshes.BlueWheel, top)
	return m
end

function Exhibits.edam(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "Edam")
	box(m, "Board", Vector3.new(4, 0.3, 3), at(top, 0, 0.15, 0), C.WoodLight, HIDDEN)
	ball(m, "WaxBall", 3, at(top, -0.35, 1.72, 0.2), C.Wax, HIDDEN)
	MeshKit.place(m, Meshes.Edam, top)
	return m
end

function Exhibits.cheddarBlock(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "Cheddar")
	box(m, "Block", Vector3.new(3.6, 2.7, 2.6), at(top, 0, 1.35, 0), C.Orange, HIDDEN)
	MeshKit.place(m, Meshes.CheddarBlock, top)
	return m
end

-- "Sir Cheddington": a cheese bust with a monocle and a top hat.
function Exhibits.bust(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "CheeseBust")
	box(m, "Body", Vector3.new(4, 5.5, 2.2), at(top, 0, 2.75, 0), C.Cheese, HIDDEN)
	MeshKit.place(m, Meshes.Bust, top)
	return m
end

-- "The Mouse King": a bronze mouse in a crown, holding a cheese wedge.
function Exhibits.mouseStatue(parent: Instance, top: CFrame): Model
	local m = Build.model(parent, "MouseStatue")
	box(m, "Body", Vector3.new(2.6, 4.2, 2.6), at(top, 0, 2.1, 0), BRONZE, HIDDEN)
	MeshKit.place(m, Meshes.MouseKing, top)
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
	box(m, "Seat", Vector3.new(7.3, 2.25, 2.5), at(base, 0, 1.13, 0), VELVET, HIDDEN)
	MeshKit.place(m, Meshes.Bench, base)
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
