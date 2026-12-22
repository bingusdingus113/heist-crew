--!strict
-- Museum pieces: columns, exhibits on pedestals, display cases, paintings, cameras,
-- chandeliers, benches, plants, banners, doors and the cellar hatch.
-- Builders take a parent and a CFrame at floor level (bottom centre), facing -Z.

local Build = require(script.Parent.Build)
local MeshKit = require(script.Parent.MeshKit)

-- the sculpted models (tools/sculpt/props_hall.py)
local Meshes = {
	ColumnHall = require(script.Parent.Meshes.ColumnHall) :: MeshKit.ModelData,
	BannerFacade = require(script.Parent.Meshes.BannerFacade) :: MeshKit.ModelData,
	BannerGouda = require(script.Parent.Meshes.BannerGouda) :: MeshKit.ModelData,
	BannerHall = require(script.Parent.Meshes.BannerHall) :: MeshKit.ModelData,
	BannerWelcome = require(script.Parent.Meshes.BannerWelcome) :: MeshKit.ModelData,
	DoorChain = require(script.Parent.Meshes.DoorChain) :: MeshKit.ModelData,
	DoorPull = require(script.Parent.Meshes.DoorPull) :: MeshKit.ModelData,
	GrandDoorLeaf = require(script.Parent.Meshes.GrandDoorLeaf) :: MeshKit.ModelData,
	TapedNotice = require(script.Parent.Meshes.TapedNotice) :: MeshKit.ModelData,
	SafetyRailBay = require(script.Parent.Meshes.SafetyRailBay) :: MeshKit.ModelData,
	SafetyRailPost = require(script.Parent.Meshes.SafetyRailPost) :: MeshKit.ModelData,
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
	-- tools/sculpt/props_gallery.py
	DisplayCase = require(script.Parent.Meshes.DisplayCase) :: MeshKit.ModelData,
	CheeseGrater = require(script.Parent.Meshes.CheeseGrater) :: MeshKit.ModelData,
	Mousetrap = require(script.Parent.Meshes.Mousetrap) :: MeshKit.ModelData,
	AncientCracker = require(script.Parent.Meshes.AncientCracker) :: MeshKit.ModelData,
	Chandelier = require(script.Parent.Meshes.Chandelier) :: MeshKit.ModelData,
	Palm = require(script.Parent.Meshes.Palm) :: MeshKit.ModelData,
	CameraMount = require(script.Parent.Meshes.CameraMount) :: MeshKit.ModelData,
	CameraHead = require(script.Parent.Meshes.CameraHead) :: MeshKit.ModelData,
	SpotYoke = require(script.Parent.Meshes.SpotYoke) :: MeshKit.ModelData,
	SpotCan = require(script.Parent.Meshes.SpotCan) :: MeshKit.ModelData,
	-- tools/sculpt/props_merch.py (small enough to go in a display case)
	MiniWheel = require(script.Parent.Meshes.MiniWheel) :: MeshKit.ModelData,
	CheeseWedge = require(script.Parent.Meshes.CheeseWedge) :: MeshKit.ModelData,
	SpreadJar = require(script.Parent.Meshes.SpreadJar) :: MeshKit.ModelData,
	CheeseMug = require(script.Parent.Meshes.CheeseMug) :: MeshKit.ModelData,
}

-- gilt picture frames, one for each canvas size the museum hangs ("width x height")
local Frames: { [string]: MeshKit.ModelData } = {
	["5x6"] = require(script.Parent.Meshes.Frame5x6) :: MeshKit.ModelData,
	["6x5"] = require(script.Parent.Meshes.Frame6x5) :: MeshKit.ModelData,
	["5x5"] = require(script.Parent.Meshes.Frame5x5) :: MeshKit.ModelData,
	["8x4"] = require(script.Parent.Meshes.Frame8x4) :: MeshKit.ModelData,
	["7x9"] = require(script.Parent.Meshes.Frame7x9) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, wedge, cyl, ball, post = Build.box, Build.wedge, Build.cylinder, Build.ball, Build.post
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

-- Text on a sculpted model's flat spot (a card, a plaque, a sign): an invisible board at the
-- model's anchor, sized to it, with the words on its front.
local function writeOn(
	parent: Instance,
	model: MeshKit.ModelData,
	anchor: string,
	base: CFrame,
	text: string,
	options: Build.TextOptions
): Part
	local size = MeshKit.anchorSize(model, anchor)
	local board = box(
		parent,
		anchor,
		Vector3.new(size[1], size[2], 0.02),
		MeshKit.at(model, anchor, base),
		C.White,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.text(board, Enum.NormalId.Front, text, options)
	return board
end

Exhibits.writeOn = writeOn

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
	-- the yoke hangs from the ceiling turned toward the target; the can tips down inside it
	local flat = Vector3.new(target.X - top.X, 0, target.Z - top.Z)
	local yoke = if flat.Magnitude > 0.01 then CFrame.lookAt(top, top + flat) else CFrame.new(top)
	MeshKit.place(m, Meshes.SpotYoke, yoke)
	local pivot = top - Vector3.new(0, 1, 0)
	local up = if math.abs((target - pivot).Unit.Y) > 0.99 then yoke.LookVector else Vector3.yAxis
	local can = CFrame.lookAt(pivot, target, up)
	MeshKit.place(m, Meshes.SpotCan, can)
	local lens = box(
		m,
		"Lens",
		Vector3.new(0.8, 0.8, 0.05),
		MeshKit.at(Meshes.SpotCan, "Lens", can),
		C.WarmLight,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	local light = Instance.new("SpotLight")
	light.Face = Enum.NormalId.Front
	light.Color = color or C.WarmLight
	light.Range = math.min(60, (top - target).Magnitude + 8)
	light.Angle = 28
	light.Brightness = brightness or 4
	light.Shadows = true
	light.Parent = lens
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

-- What can go in a display case: a small sculpted thing, how much to grow it, and its card.
type CaseItem = { model: MeshKit.ModelData, scale: number, card: string }
local CASE_ITEMS: { CaseItem } = {
	{ model = Meshes.MiniWheel, scale = 1.8, card = "BABY GOUDA\n1902" },
	{ model = Meshes.CheeseWedge, scale = 2, card = "EMMENTAL\n(holes extra)" },
	{ model = Meshes.CheeseGrater, scale = 1, card = "THE GRATER\n1887" },
	{ model = Meshes.SpreadJar, scale = 1.2, card = "ROYAL SPREAD\nc. 1700" },
	{ model = Meshes.CheeseMug, scale = 1.6, card = "THE KING'S MUG" },
	{ model = Meshes.Mousetrap, scale = 1.3, card = "MOUSETRAP\n(still set)" },
	{ model = Meshes.AncientCracker, scale = 1.2, card = "ANCIENT CRACKER\n(do not eat)" },
}

-- Glass display case on a panelled cabinet, with three small things on show, each with its
-- card. A good hiding spot. Cases with neighbouring seeds show different things.
function Exhibits.displayCase(parent: Instance, base: CFrame, seed: number): Model
	local m = Build.model(parent, "DisplayCase")
	local rng = Random.new(seed)
	local data = Meshes.DisplayCase
	box(m, "Case", Vector3.new(6.2, 5.8, 3.2), at(base, 0, 2.9, 0), C.WoodDark, HIDDEN)
	MeshKit.place(m, data, base)
	for i = 1, 3 do
		local item = CASE_ITEMS[(seed * 3 + i - 1) % #CASE_ITEMS + 1]
		local spot = at(base, (i - 2) * 1.8, 3.12, 0.15)
			* CFrame.Angles(0, math.rad(rng:NextNumber(-25, 25)), 0)
		MeshKit.place(m, item.model, spot, { scale = item.scale })
		writeOn(
			m,
			data,
			`Card{i}`,
			base,
			item.card,
			{ color = C.Black, font = Enum.Font.Merriweather, pixelsPerStud = 200 }
		)
	end
	return m
end

-- Framed painting. `base` is the wall surface at the painting's centre, facing out (-Z). The
-- canvas sizes the museum hangs each have a sculpted gilt frame (see Frames).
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
	local frame = Frames[`{size.X}x{size.Y}`]
	assert(frame, `no sculpted frame for a {size.X} x {size.Y} painting`)
	MeshKit.place(m, frame, base)
	-- the canvas sits just behind the frame's liner
	local canvas =
		box(m, "Canvas", Vector3.new(size.X, size.Y, 0.1), base * CFrame.new(0, 0, -0.15), colorA, DECOR)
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
	writeOn(m, frame, "Plaque", base, title, { color = C.Black, font = Enum.Font.Merriweather })
	return m
end

-- Wall-mounted security camera. `base` on the wall surface; the camera looks out (-Z) and down,
-- turned `turn` degrees to its left.
function Exhibits.securityCamera(parent: Instance, base: CFrame, turn: number?): Model
	local m = Build.model(parent, "SecurityCamera")
	MeshKit.place(m, Meshes.CameraMount, base)
	local head = base
		* CFrame.new(0, -0.2, -1.6)
		* CFrame.Angles(0, math.rad(turn or 0), 0)
		* CFrame.Angles(math.rad(-25), 0, 0)
	-- the camera's body, for the guards' and cameras' sight checks to come
	box(m, "Body", Vector3.new(1.2, 1.1, 2.4), head * CFrame.new(0, -0.15, -0.62), C.White, HIDDEN)
	MeshKit.place(m, Meshes.CameraHead, head)
	local led = box(
		m,
		"Led",
		Vector3.new(0.14, 0.14, 0.14),
		MeshKit.at(Meshes.CameraHead, "Led", head),
		C.Red,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.pointLight(led, C.Red, 3, 0.6)
	return m
end

-- Brass chandelier hanging from a ceiling point: eight candle arms, crystal drops, a chain. The
-- sculpted chain is 7 long, so `drop` only moves the light; keep it at 7.
function Exhibits.chandelier(parent: Instance, ceiling: Vector3, drop: number, brightness: number?): Model
	local m = Build.model(parent, "Chandelier")
	local centre = ceiling - Vector3.new(0, drop, 0)
	MeshKit.place(m, Meshes.Chandelier, CFrame.new(ceiling - Vector3.new(0, 7, 0)), { shadows = false })
	local hub = box(
		m,
		"Hub",
		Vector3.new(0.4, 0.4, 0.4),
		CFrame.new(centre + Vector3.new(0, 0.6, 0)),
		GOLD,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.pointLight(hub, C.WarmLight, 26, brightness or 1.3)
	return m
end

function Exhibits.bench(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "Bench")
	box(m, "Seat", Vector3.new(7.3, 2.25, 2.5), at(base, 0, 1.13, 0), VELVET, HIDDEN)
	MeshKit.place(m, Meshes.Bench, base)
	return m
end

-- Potted palm in a stone urn. `seed` turns it, so no two stand alike.
function Exhibits.palm(parent: Instance, base: CFrame, seed: number): Model
	local m = Build.model(parent, "Palm")
	local rng = Random.new(seed)
	post(m, "Pot", 2.4, 3.1, base, Color3.fromRGB(196, 176, 150), HIDDEN)
	local turned = base * CFrame.Angles(0, rng:NextNumber(0, math.pi * 2), 0)
	MeshKit.place(m, Meshes.Palm, turned, { scale = rng:NextNumber(0.92, 1.08) })
	return m
end

-- The banner sizes the museum uses are sculpted: cloth in soft folds, a gilt braid, tassels.
local BANNERS: { [string]: MeshKit.ModelData } = {
	["12x4.5"] = Meshes.BannerHall,
	["14x4"] = Meshes.BannerWelcome,
	["3.4x8"] = Meshes.BannerGouda,
	["4x12"] = Meshes.BannerFacade,
}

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
	local data = BANNERS[`{width}x{height}`]
	if data then
		MeshKit.place(m, data, base, { colors = { Cloth = cloth, Pocket = cloth } })
		for _, side in { "Front", "Back" } do
			writeOn(m, data, side, base, text, { color = ink, padding = 0.1 })
		end
		return m
	end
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
	-- two panelled leaves (solid stand-ins under the sculpted ones), long brass pulls, and a chain
	-- wrapped round the pulls and padlocked
	local stretch = Vector3.new((width / 2 - 0.1) / 7.9, height / 15, 1)
	for _, side in { -1, 1 } do
		local leaf = at(base, side * width / 4, height / 2, 0.2)
		box(m, "Leaf", Vector3.new(width / 2 - 0.1, height, 0.6), leaf, C.WoodDark, HIDDEN)
		MeshKit.place(m, Meshes.GrandDoorLeaf, leaf, { stretch = stretch })
		MeshKit.place(m, Meshes.DoorPull, at(base, side * 0.8, height / 2 - 0.5, -0.1), { shadows = false })
	end
	MeshKit.place(m, Meshes.DoorChain, at(base, 0, height / 2 - 0.5, -0.5), { shadows = false })
	if sign then
		-- a card taped across both leaves, clear of the panel mouldings
		local card = at(base, 0, height / 2 + 2.2, -0.27)
		MeshKit.place(m, Meshes.TapedNotice, card, { shadows = false })
		Exhibits.writeOn(m, Meshes.TapedNotice, "Text", card, sign, {
			color = C.RedDark,
			font = Enum.Font.PermanentMarker,
		})
	end
	return m
end

-- Railing between two floor points (y ignored), top at `height` above `y`.
function Exhibits.railing(parent: Instance, a: Vector3, b: Vector3, y: number, color: Color3?): Model
	local m = Build.model(parent, "Railing")
	local colour = color or C.Stripe
	local flatA, flatB = Vector3.new(a.X, y, a.Z), Vector3.new(b.X, y, b.Z)
	local length = (flatB - flatA).Magnitude
	local count = math.max(1, math.floor(length / 3))
	local rot = CFrame.lookAt(Vector3.zero, flatB - flatA)
	-- one invisible wall to lean on; the posts, rails and toe boards are sculpted
	local mid = (flatA + flatB) / 2
	box(
		m,
		"Guard",
		Vector3.new(0.3, 3.2, length),
		CFrame.new(mid + Vector3.new(0, 1.6, 0)) * rot,
		colour,
		HIDDEN
	)
	local paint = { Rail = colour, ToeBoard = colour }
	for i = 0, count do
		local p = flatA:Lerp(flatB, i / count)
		MeshKit.place(m, Meshes.SafetyRailPost, CFrame.new(p) * rot, { colors = paint, shadows = false })
		if i < count then
			local q = flatA:Lerp(flatB, (i + 0.5) / count)
			MeshKit.place(
				m,
				Meshes.SafetyRailBay,
				CFrame.new(q) * rot,
				{ colors = paint, stretch = Vector3.new(1, 1, length / count / 3) }
			)
		end
	end
	return m
end

return Exhibits
