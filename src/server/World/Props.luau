--!strict
-- Detailed props for the test level, built from parts.
-- Every builder takes a parent and a CFrame at floor level (the bottom centre of the prop),
-- facing -Z (Roblox "forward"). Turn the CFrame to turn the prop.

local Build = require(script.Parent.Build)
local Exhibits = require(script.Parent.ExhibitProps)
local MeshKit = require(script.Parent.MeshKit)

-- the sculpted models (tools/sculpt), each a MeshKit.ModelData
local Meshes = {
	GetawayVan = require(script.Parent.Meshes.GetawayVan) :: MeshKit.ModelData,
	TrafficCone = require(script.Parent.Meshes.TrafficCone) :: MeshKit.ModelData,
	Bollard = require(script.Parent.Meshes.Bollard) :: MeshKit.ModelData,
	StreetLamp = require(script.Parent.Meshes.StreetLamp) :: MeshKit.ModelData,
	LittleGouda = require(script.Parent.Meshes.LittleGouda) :: MeshKit.ModelData,
	ShopCounter = require(script.Parent.Meshes.ShopCounter) :: MeshKit.ModelData,
	Till = require(script.Parent.Meshes.Till) :: MeshKit.ModelData,
	ServiceBell = require(script.Parent.Meshes.ServiceBell) :: MeshKit.ModelData,
	SandwichPlate = require(script.Parent.Meshes.SandwichPlate) :: MeshKit.ModelData,
	Stool = require(script.Parent.Meshes.Stool) :: MeshKit.ModelData,
	-- the gift shop's shelves and what's on them
	GiftShelf = require(script.Parent.Meshes.GiftShelf) :: MeshKit.ModelData,
	CheeseWedge = require(script.Parent.Meshes.CheeseWedge) :: MeshKit.ModelData,
	SpreadJar = require(script.Parent.Meshes.SpreadJar) :: MeshKit.ModelData,
	CrackerBox = require(script.Parent.Meshes.CrackerBox) :: MeshKit.ModelData,
	SauceBottle = require(script.Parent.Meshes.SauceBottle) :: MeshKit.ModelData,
	GiftBox = require(script.Parent.Meshes.GiftBox) :: MeshKit.ModelData,
	GiftBoxTall = require(script.Parent.Meshes.GiftBoxTall) :: MeshKit.ModelData,
	GiftBoxFlat = require(script.Parent.Meshes.GiftBoxFlat) :: MeshKit.ModelData,
	GiftBasket = require(script.Parent.Meshes.GiftBasket) :: MeshKit.ModelData,
	MiniWheel = require(script.Parent.Meshes.MiniWheel) :: MeshKit.ModelData,
	CheeseMug = require(script.Parent.Meshes.CheeseMug) :: MeshKit.ModelData,
	SnowGlobe = require(script.Parent.Meshes.SnowGlobe) :: MeshKit.ModelData,
	PlushMouse = require(script.Parent.Meshes.PlushMouse) :: MeshKit.ModelData,
	ShirtStack = require(script.Parent.Meshes.ShirtStack) :: MeshKit.ModelData,
	-- odds and ends
	ClawMachine = require(script.Parent.Meshes.ClawMachine) :: MeshKit.ModelData,
	Crate = require(script.Parent.Meshes.Crate) :: MeshKit.ModelData,
	Pallet = require(script.Parent.Meshes.Pallet) :: MeshKit.ModelData,
	PottedPlant = require(script.Parent.Meshes.PottedPlant) :: MeshKit.ModelData,
	TreeA = require(script.Parent.Meshes.TreeA) :: MeshKit.ModelData,
	TreeB = require(script.Parent.Meshes.TreeB) :: MeshKit.ModelData,
	TreeC = require(script.Parent.Meshes.TreeC) :: MeshKit.ModelData,
	Bush = require(script.Parent.Meshes.Bush) :: MeshKit.ModelData,
	BushFlowers = require(script.Parent.Meshes.BushFlowers) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, wedge, cyl, ball, post = Build.box, Build.wedge, Build.cylinder, Build.ball, Build.post
local ALONG_Z = Build.ALONG_Z
local DECOR = { decor = true }
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }

local Props = {}

local function at(base: CFrame, x: number, y: number, z: number): CFrame
	return base * CFrame.new(x, y, z)
end

---------------------------------------------------------------------------
-- Getaway van: a chunky cream delivery van with a melted-cheese roof and a giant cheese wedge
-- strapped to its roof rack (sculpted). About 16.6 long, 7 wide, 10.6 tall. Front faces -Z.
---------------------------------------------------------------------------
function Props.van(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "GetawayVan")
	local data = Meshes.GetawayVan
	-- what players bump into: the box, the cab and the nose
	local body = box(m, "Body", Vector3.new(7, 7.1, 11.55), at(base, 0, 4.55, 3.22), C.Ivory, HIDDEN)
	box(m, "Cab", Vector3.new(7, 7.05, 2.45), at(base, 0, 4.53, -3.78), C.Ivory, HIDDEN)
	box(m, "Nose", Vector3.new(7.4, 3.9, 2.74), at(base, 0, 2.85, -6.37), C.Ivory, HIDDEN)
	box(m, "RoofCheese", Vector3.new(2.6, 2.5, 5.2), at(base, 0, 9.85, 3.1), C.Cheese, HIDDEN)
	MeshKit.place(m, data, base)

	for _, side in { "SideR", "SideL" } do
		Exhibits.writeOn(m, data, side, base, "TOTALLY LEGIT\nCHEESE DELIVERY", {
			color = C.RedDark,
			font = Enum.Font.FredokaOne,
			pixelsPerStud = 40,
		})
	end
	for _, plate in { "PlateFront", "PlateBack" } do
		Exhibits.writeOn(m, data, plate, base, "GOUDA 1", { color = C.Navy, font = Enum.Font.GothamBlack })
	end
	Exhibits.writeOn(
		m,
		data,
		"Sticker",
		base,
		"HOW'S MY DRIVING?\nPLEASE DON'T CALL",
		{ color = C.Black, font = Enum.Font.GothamBold }
	)
	-- the engine's running: headlights on
	for _, name in { "HeadlightR", "HeadlightL" } do
		local lamp = box(
			m,
			name,
			Vector3.new(0.6, 0.6, 0.1),
			MeshKit.at(data, name, base),
			C.WarmLight,
			{ decor = true, Transparency = 1, CastShadow = false }
		)
		Build.spotLight(lamp, Enum.NormalId.Front, C.WarmLight, 24, 50, 1.2)
	end

	m.PrimaryPart = body
	return m
end

---------------------------------------------------------------------------
-- Gift shop shelving, double sided, stocked to match its sign. 11.8 long, 3.2 deep.
---------------------------------------------------------------------------

-- the tops of the deck and the three shelves, on both faces of a GiftShelf
local SHELF_TOPS = { 0.75, 2.25, 3.75, 5.25 }

type Stock = {
	model: MeshKit.ModelData,
	spacing: number, -- studs between copies along the shelf
	from: number?, -- the stretch of shelf to fill (default: all of it)
	to: number?,
	scale: number?,
	stack: number?, -- copies piled up at each spot
	height: number?, -- one copy's height, for piling
	deep: boolean?, -- a second row behind the first
	jitter: number?, -- random turn, in degrees
	turn: number?, -- a fixed turn, in degrees
	tints: { [string]: { Color3 } }?, -- part name -> colours to pick from
}

local WAX_COLOURS = {
	C.Wax,
	Color3.fromRGB(44, 44, 50),
	Color3.fromRGB(240, 190, 40),
	Color3.fromRGB(70, 150, 80),
	C.Orange,
}
local WRAP_COLOURS = { C.Red, C.Sky, C.Purple, C.Pink, C.Leaf, C.Teal, C.Orange }
local RIBBON_COLOURS = { C.Cheese, C.White, C.RedDark, Color3.fromRGB(250, 214, 110) }
local CLOTH_COLOURS = { C.Red, C.Sky, C.Purple, C.Leaf, C.Orange }

-- what goes on each shelf, by the shelf's sign: one list per level (deck first), each a list of
-- runs along the shelf
local STOCK: { [string]: { { Stock } } } = {
	SPREADS = {
		{
			{
				model = Meshes.CrackerBox,
				spacing = 1.4,
				jitter = 4,
				tints = { Box = { Color3.fromRGB(70, 120, 200), C.Red, C.Leaf, C.Orange } },
			},
		},
		{
			{
				model = Meshes.SpreadJar,
				spacing = 1.3,
				scale = 1.15,
				jitter = 25,
				tints = { Cloth = CLOTH_COLOURS },
			},
		},
		{
			{
				model = Meshes.SauceBottle,
				spacing = 0.85,
				jitter = 20,
				tints = { Cap = { C.Red, C.Leaf, C.Sky } },
			},
		},
		{ { model = Meshes.SpreadJar, spacing = 1.2, jitter = 30, tints = { Cloth = CLOTH_COLOURS } } },
	},
	["CHEESY GIFTS"] = {
		{ { model = Meshes.GiftBasket, spacing = 2.6, jitter = 8 } },
		{
			{
				model = Meshes.GiftBoxFlat,
				spacing = 1.6,
				stack = 2,
				height = 0.44,
				jitter = 6,
				tints = { Box = WRAP_COLOURS, Ribbon = RIBBON_COLOURS },
			},
		},
		{
			{
				model = Meshes.GiftBoxTall,
				spacing = 1.05,
				scale = 0.85,
				from = -5.1,
				to = 0,
				jitter = 10,
				tints = { Box = WRAP_COLOURS, Ribbon = RIBBON_COLOURS },
			},
			{
				model = Meshes.GiftBox,
				spacing = 1.25,
				from = 0,
				to = 5.1,
				jitter = 10,
				tints = { Box = WRAP_COLOURS, Ribbon = RIBBON_COLOURS },
			},
		},
		{
			{
				model = Meshes.GiftBox,
				spacing = 1.15,
				scale = 0.8,
				jitter = 15,
				tints = { Box = WRAP_COLOURS, Ribbon = RIBBON_COLOURS },
			},
		},
	},
	["MINI WHEELS"] = {
		{
			{
				model = Meshes.MiniWheel,
				spacing = 1.6,
				scale = 1.6,
				stack = 2,
				height = 0.34,
				tints = { Wax = WAX_COLOURS },
			},
		},
		{ { model = Meshes.CheeseWedge, spacing = 1.25, jitter = 20 } },
		{
			{
				model = Meshes.MiniWheel,
				spacing = 1.0,
				stack = 3,
				height = 0.34,
				jitter = 30,
				tints = { Wax = WAX_COLOURS },
			},
		},
		{
			{
				model = Meshes.MiniWheel,
				spacing = 1.0,
				stack = 2,
				height = 0.34,
				jitter = 30,
				tints = { Wax = WAX_COLOURS },
			},
		},
	},
	SOUVENIRS = {
		{
			{
				model = Meshes.ShirtStack,
				spacing = 1.4,
				stack = 2,
				height = 0.3,
				jitter = 5,
				tints = {
					Shirt1 = WRAP_COLOURS,
					Shirt2 = WRAP_COLOURS,
					Shirt3 = { C.White, C.Cream, C.Cheese },
				},
			},
		},
		{
			{
				model = Meshes.PlushMouse,
				spacing = 1.3,
				jitter = 15,
				tints = { Fur = { Color3.fromRGB(168, 168, 178), Color3.fromRGB(170, 128, 96), C.Ivory } },
			},
		},
		{
			{ model = Meshes.SnowGlobe, spacing = 0.95, from = -5.1, to = 0.6, jitter = 40 },
			{ model = Meshes.CheeseWedge, spacing = 1.3, from = 0.6, to = 5.1, scale = 1.4, jitter = 15 },
		},
		{ { model = Meshes.CheeseMug, spacing = 0.95, turn = 35, jitter = 15 } },
	},
}

local function stockRun(parent: Instance, base: CFrame, side: number, top: number, run: Stock, rng: Random)
	local scale = run.scale or 1
	local from, to = run.from or -5.1, run.to or 5.1
	local count = math.max(1, math.floor((to - from) / run.spacing))
	local first = (from + to) / 2 - (count - 1) * run.spacing / 2
	local rows = if run.deep then { 1.08, 0.45 } else { 0.82 }
	for row, depth in rows do
		local shift = if row == 2 then run.spacing / 2 else 0
		local last = if row == 2 then count - 2 else count - 1
		for i = 0, last do
			-- now and then a gap where something sold
			if rng:NextNumber() < 0.07 then
				continue
			end
			local x = first + i * run.spacing + shift + rng:NextNumber(-0.05, 0.05)
			for k = 0, (run.stack or 1) - 1 do
				local colors = {}
				for part, choices in run.tints or {} do
					colors[part] = choices[rng:NextInteger(1, #choices)]
				end
				local jitter = run.jitter or 4
				local turn = math.rad((run.turn or 0) + rng:NextNumber(-jitter, jitter))
				local facing = if side > 0 then math.pi else 0
				local y = top + k * (run.height or 0) * scale
				local spot = base * CFrame.new(x, y, side * depth) * CFrame.Angles(0, facing + turn, 0)
				-- small things on shelves cast no shadows: too small to see, and cheaper
				MeshKit.place(parent, run.model, spot, { scale = scale, colors = colors, shadows = false })
			end
		end
	end
end

function Props.shelf(parent: Instance, base: CFrame, title: string, seed: number): Model
	local m = Build.model(parent, "GiftShelf")
	local rng = Random.new(seed)
	local data = Meshes.GiftShelf
	-- what players bump into
	local body = box(m, "Body", Vector3.new(11.8, 6.6, 3.2), at(base, 0, 3.3, 0), C.Teal, HIDDEN)
	MeshKit.place(m, data, base)

	-- the sign, both ways
	local size = MeshKit.anchorSize(data, "SignFront")
	for _, name in { "SignFront", "SignBack" } do
		local face = box(
			m,
			name,
			Vector3.new(size[1], size[2], 0.02),
			MeshKit.at(data, name, base),
			C.Cheese,
			{ decor = true, Transparency = 1, CastShadow = false }
		)
		Build.text(face, Enum.NormalId.Front, title, { color = C.RedDark, font = Enum.Font.FredokaOne })
	end

	-- stock on both faces of every level
	local stock = STOCK[title] or STOCK.SOUVENIRS
	for level, runs in stock do
		for _, side in { -1, 1 } do
			for _, run in runs do
				stockRun(m, base, side, SHELF_TOPS[level], run, rng)
			end
		end
	end

	m.PrimaryPart = body
	return m
end

---------------------------------------------------------------------------
-- Shop counter with a till, a bell and Gary's sandwich. Front faces -Z.
---------------------------------------------------------------------------
function Props.counter(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "ShopCounter")
	local counter = Meshes.ShopCounter
	-- what players bump into: the counter and the stool, as plain boxes
	local body = box(m, "Body", Vector3.new(14.6, 3.8, 3.6), at(base, 0, 1.9, -0.08), C.Wood, HIDDEN)
	box(m, "StoolBody", Vector3.new(2, 3.35, 2), at(base, -1, 1.68, 3), C.Red, HIDDEN)
	MeshKit.place(m, counter, base)

	local plaque = box(
		m,
		"PayHere",
		Vector3.new(2.4, 0.62, 0.02),
		MeshKit.at(counter, "PayHere", base),
		C.Cheese,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.text(plaque, Enum.NormalId.Front, "PAY HERE", { color = C.RedDark, font = Enum.Font.FredokaOne })

	-- on the counter top: the till, the bell and Gary's spare sandwich
	local top = at(base, 0, 3.8, 0)
	local till = top * CFrame.new(3.5, 0, 0.3)
	MeshKit.place(m, Meshes.Till, till)
	local screen = box(
		m,
		"TillScreen",
		Vector3.new(1.25, 0.56, 0.02),
		MeshKit.at(Meshes.Till, "Screen", till),
		C.Black,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.text(
		screen,
		Enum.NormalId.Front,
		"$0.00",
		{ color = Color3.fromRGB(120, 255, 140), font = Enum.Font.RobotoMono }
	)
	MeshKit.place(m, Meshes.ServiceBell, top * CFrame.new(0.8, 0, -0.4))
	MeshKit.place(m, Meshes.SandwichPlate, top * CFrame.new(-3.5, 0, 0) * CFrame.Angles(0, math.rad(-15), 0))
	-- the stool behind the counter
	MeshKit.place(m, Meshes.Stool, at(base, -1, 0, 3))

	m.PrimaryPart = body
	return m
end

---------------------------------------------------------------------------
-- Cheese wheel on a marble plinth behind velvet ropes, with a brass plaque.
---------------------------------------------------------------------------
function Props.cheeseDisplay(parent: Instance, base: CFrame, plaque: string): Model
	local m = Build.model(parent, "CheeseDisplay")
	local data = Meshes.LittleGouda
	local plinth = box(m, "Plinth", Vector3.new(5, 3.3, 5), at(base, 0, 1.65, 0), C.Ivory, HIDDEN)
	box(m, "Wheel", Vector3.new(4, 4.2, 2), at(base, 0, 5.4, 0), C.Rind, HIDDEN)
	MeshKit.place(m, data, base)
	local size = MeshKit.anchorSize(data, "Plaque")
	local brass = box(
		m,
		"Plaque",
		Vector3.new(size[1], size[2], 0.02),
		MeshKit.at(data, "Plaque", base),
		C.Brass,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.text(brass, Enum.NormalId.Front, plaque, { color = C.Black, font = Enum.Font.Merriweather })
	local label = box(
		m,
		"Label",
		Vector3.new(1.1, 1.1, 0.02),
		MeshKit.at(data, "Label", base),
		C.Cream,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.text(label, Enum.NormalId.Front, "GOUDA", { color = C.RedDark, font = Enum.Font.FredokaOne })

	-- rope posts and velvet ropes, open at the back
	local corners = {
		Vector3.new(-3.6, 0, -3.6),
		Vector3.new(3.6, 0, -3.6),
		Vector3.new(3.6, 0, 3.6),
		Vector3.new(-3.6, 0, 3.6),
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

	m.PrimaryPart = plinth
	return m
end

---------------------------------------------------------------------------
-- A broken claw machine (a future Prize spot). Front faces -Z.
---------------------------------------------------------------------------
function Props.clawMachine(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "ClawMachine")
	local data = Meshes.ClawMachine
	-- what players bump into: the machine and its control panel
	local cabinet = box(m, "Cabinet", Vector3.new(4.2, 8.9, 4.2), at(base, 0, 4.45, 0), C.Red, HIDDEN)
	box(m, "Panel", Vector3.new(3.5, 0.9, 0.8), at(base, 0, 2.85, -2.35), C.RedDark, HIDDEN)
	MeshKit.place(m, data, base)

	-- the best prizes, sitting on the heap of capsules
	MeshKit.place(
		m,
		Meshes.PlushMouse,
		at(base, -0.8, 4.05, 0.45) * CFrame.Angles(0, math.rad(200), math.rad(8)),
		{ scale = 0.9 }
	)
	MeshKit.place(
		m,
		Meshes.PlushMouse,
		at(base, 0.45, 3.95, 0.85) * CFrame.Angles(math.rad(-12), math.rad(150), 0),
		{ scale = 0.8, colors = { Fur = Color3.fromRGB(170, 128, 96) } }
	)
	MeshKit.place(
		m,
		Meshes.CheeseWedge,
		at(base, -0.6, 4.15, -0.55) * CFrame.Angles(0, math.rad(35), math.rad(-14)),
		{
			scale = 1.2,
		}
	)

	local function textOn(anchor: string, text: string, options: { [string]: any })
		local size = MeshKit.anchorSize(data, anchor)
		local face = box(
			m,
			anchor,
			Vector3.new(size[1], size[2], 0.02),
			MeshKit.at(data, anchor, base),
			C.White,
			{ decor = true, Transparency = 1, CastShadow = false }
		)
		Build.text(face, Enum.NormalId.Front, text, options :: any)
		return face
	end
	local marquee = textOn("Marquee", "CLAW-SOME!", { color = C.RedDark, font = Enum.Font.FredokaOne })
	Build.pointLight(marquee, C.Pink, 10, 0.8)
	textOn("Sorry", "OUT OF ORDER\n(it bites)", { color = C.Red, font = Enum.Font.PermanentMarker })

	m.PrimaryPart = cabinet
	return m
end

---------------------------------------------------------------------------
-- Small props
---------------------------------------------------------------------------
function Props.crate(parent: Instance, base: CFrame, size: number, stencil: string?): Model
	local m = Build.model(parent, "Crate")
	local data = Meshes.Crate
	local scale = size / 4 -- the sculpted crate is 4 studs a side
	local core = box(m, "Core", Vector3.new(size, size, size), at(base, 0, size / 2, 0), C.WoodLight, HIDDEN)
	MeshKit.place(m, data, base, { scale = scale })
	if stencil then
		local area = MeshKit.anchorSize(data, "StencilFront")
		for _, name in { "StencilFront", "StencilBack" } do
			local face = box(
				m,
				name,
				Vector3.new(area[1] * scale, area[2] * scale, 0.02),
				MeshKit.at(data, name, base, scale),
				C.WoodLight,
				{ decor = true, Transparency = 1, CastShadow = false }
			)
			Build.text(face, Enum.NormalId.Front, stencil, { color = C.WoodDark, font = Enum.Font.Arcade })
		end
	end
	m.PrimaryPart = core
	return m
end

function Props.pallet(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "Pallet")
	local body = box(m, "Body", Vector3.new(4.4, 0.6, 4.4), at(base, 0, 0.3, 0), C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.Pallet, base)
	m.PrimaryPart = body
	return m
end

function Props.cone(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "TrafficCone")
	local foot = box(m, "Foot", Vector3.new(1.6, 0.2, 1.6), at(base, 0, 0.1, 0), C.Orange, HIDDEN)
	box(m, "Body", Vector3.new(0.9, 2.4, 0.9), at(base, 0, 1.4, 0), C.Orange, HIDDEN)
	MeshKit.place(m, Meshes.TrafficCone, base, { shadows = false })
	m.PrimaryPart = foot
	return m
end

function Props.bollard(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "Bollard")
	local body = post(m, "Body", 3.2, 1, base, C.Stripe, HIDDEN)
	MeshKit.place(m, Meshes.Bollard, base)
	m.PrimaryPart = body
	return m
end

-- Cast-iron street lamp, 15.6 tall, its lantern hanging over -Z.
function Props.lampPost(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "LampPost")
	local pole = post(m, "Pole", 15, 0.6, base, C.Charcoal, HIDDEN)
	post(m, "Foot", 2.4, 1.5, base, C.Charcoal, HIDDEN)
	local data = Meshes.StreetLamp
	MeshKit.place(m, data, base)
	local lamp = box(
		m,
		"Lamp",
		Vector3.new(1, 1, 0.1),
		MeshKit.at(data, "Lamp", base),
		C.WarmLight,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.spotLight(lamp, Enum.NormalId.Front, C.WarmLight, 34, 100, 2.2)
	m.PrimaryPart = pole
	return m
end

-- A round cartoon tree, 13 to 17 tall: one of three sculpted trees, sized and turned by `seed`.
function Props.tree(parent: Instance, base: CFrame, seed: number): Model
	local m = Build.model(parent, "Tree")
	local rng = Random.new(seed)
	local scale = rng:NextNumber(1.25, 1.55)
	local trees = { Meshes.TreeA, Meshes.TreeB, Meshes.TreeC }
	post(m, "Trunk", 5.5 * scale, 1.1 * scale, base, C.Bark, HIDDEN)
	MeshKit.place(
		m,
		trees[seed % 3 + 1],
		base * CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0),
		{ scale = scale }
	)
	return m
end

-- A low leafy bush about 5 long, in flower for even seeds.
function Props.bush(parent: Instance, base: CFrame, seed: number): Model
	local m = Build.model(parent, "Bush")
	box(m, "Leaves", Vector3.new(4.6, 2.2, 2.4), at(base, 0, 1.1, 0), C.Leaf, HIDDEN)
	local turned = if seed % 3 == 0 then base * CFrame.Angles(0, math.pi, 0) else base
	MeshKit.place(m, if seed % 2 == 0 then Meshes.BushFlowers else Meshes.Bush, turned)
	return m
end

function Props.plant(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "PottedPlant")
	local pot = box(m, "Pot", Vector3.new(2.1, 1.9, 2.1), at(base, 0, 0.95, 0), C.Brick, HIDDEN)
	MeshKit.place(m, Meshes.PottedPlant, base)
	m.PrimaryPart = pot
	return m
end

-- A cartoon mouse hole in a skirting board, with a sign for the neighbours. `base` sits on the
-- board's face at floor level, facing out into the room (-Z). The hole's lower half is under the floor.
function Props.mouseHole(parent: Instance, base: CFrame, withMouse: boolean?): Model
	local m = Build.model(parent, "MouseHole")
	cyl(m, "Hole", 0.04, 1.3, base * ALONG_Z, C.Black, DECOR)
	local sign = box(m, "Sign", Vector3.new(0.8, 0.3, 0.04), base * CFrame.new(0, 1.05, 0.08), C.Ivory, DECOR)
	Build.text(sign, Enum.NormalId.Front, "NO CATS", { color = C.RedDark, font = Enum.Font.GothamBlack })
	if withMouse then
		local grey = Color3.fromRGB(150, 150, 160)
		local head = base * CFrame.new(0.12, 0.17, -0.16)
		ball(m, "MouseHead", 0.34, head, grey, DECOR)
		for _, side in { -1, 1 } do
			ball(m, "MouseEar", 0.18, head * CFrame.new(side * 0.15, 0.15, 0.04), C.Pink, DECOR)
			ball(m, "MouseEye", 0.06, head * CFrame.new(side * 0.07, 0.05, -0.15), C.Black, DECOR)
		end
		ball(m, "MouseNose", 0.07, head * CFrame.new(0, -0.02, -0.19), C.Pink, DECOR)
	end
	return m
end

-- Wall lamp. `base` sits on the wall surface, facing out into the room (-Z).
function Props.sconce(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "Sconce")
	box(m, "Plate", Vector3.new(0.8, 1.2, 0.15), base, C.Brass, DECOR)
	box(m, "Arm", Vector3.new(0.15, 0.15, 0.8), base * CFrame.new(0, 0.1, -0.45), C.Brass, DECOR)
	local bulb = ball(
		m,
		"Bulb",
		0.5,
		base * CFrame.new(0, 0.3, -0.9),
		C.WarmLight,
		{ decor = true, Material = Enum.Material.Neon }
	)
	post(
		m,
		"Shade",
		0.7,
		1.1,
		base * CFrame.new(0, 0.25, -0.9),
		C.Cream,
		{ decor = true, Transparency = 0.15 }
	)
	Build.pointLight(bulb, C.WarmLight, 16, 1.1, true)
	return m
end

-- Framed poster. `base` sits on the wall surface, facing out into the room (-Z).
function Props.poster(
	parent: Instance,
	base: CFrame,
	size: Vector2,
	text: string,
	background: Color3,
	ink: Color3
): Model
	local m = Build.model(parent, "Poster")
	box(m, "Frame", Vector3.new(size.X + 0.4, size.Y + 0.4, 0.2), base, C.WoodDark, DECOR)
	local card =
		box(m, "Card", Vector3.new(size.X, size.Y, 0.06), base * CFrame.new(0, 0, -0.12), background, DECOR)
	Build.text(card, Enum.NormalId.Front, text, { color = ink, padding = 0.1 })
	return m
end

-- Window seen from one side. `base` sits on the wall surface, facing out (-Z).
-- `lit` makes the glass glow warm (a lit shop window seen from outside).
function Props.window(parent: Instance, base: CFrame, width: number, height: number, lit: boolean): Model
	local m = Build.model(parent, "Window")
	box(m, "Frame", Vector3.new(width + 0.8, height + 0.8, 0.25), base, C.WoodDark, DECOR)
	box(
		m,
		"Sill",
		Vector3.new(width + 1.4, 0.35, 0.8),
		base * CFrame.new(0, -height / 2 - 0.45, -0.3),
		C.Cream,
		DECOR
	)
	box(
		m,
		"Glass",
		Vector3.new(width, height, 0.1),
		base * CFrame.new(0, 0, -0.15),
		if lit then C.WarmLight else C.Navy,
		{
			decor = true,
			Material = if lit then Enum.Material.Neon else Enum.Material.Glass,
			Transparency = if lit then 0.35 else 0,
			Reflectance = if lit then 0 else 0.25,
		}
	)
	box(m, "MullionV", Vector3.new(0.25, height, 0.15), base * CFrame.new(0, 0, -0.22), C.WoodDark, DECOR)
	box(m, "MullionH", Vector3.new(width, 0.25, 0.15), base * CFrame.new(0, 0, -0.22), C.WoodDark, DECOR)
	return m
end

-- Striped shop awning. `base` sits on the wall at the awning's top edge, facing out (-Z).
function Props.awning(parent: Instance, base: CFrame, width: number, colorA: Color3?, colorB: Color3?): Model
	local m = Build.model(parent, "Awning")
	local stripes = math.max(1, math.floor(width / 2))
	local stripe = width / stripes
	local depth, drop = 4.2, 1.8
	for i = 0, stripes - 1 do
		local x = -width / 2 + stripe / 2 + i * stripe
		local colour = if i % 2 == 0 then (colorA or C.Red) else (colorB or C.White)
		wedge(
			m,
			"Stripe",
			Vector3.new(stripe, drop, depth),
			base * CFrame.new(x, -drop / 2, -depth / 2),
			colour
		)
		box(
			m,
			"Valance",
			Vector3.new(stripe, 0.9, 0.12),
			base * CFrame.new(x, -drop - 0.4, -depth),
			colour,
			DECOR
		)
	end
	box(m, "Rail", Vector3.new(width, 0.25, 0.25), base * CFrame.new(0, 0.1, -0.15), C.Charcoal, DECOR)
	return m
end

-- Rolled-up fire shutter above a doorway (it slams shut during the Escape, later).
-- `base` sits on the wall surface at the top centre of the doorway, facing out (-Z).
function Props.fireShutter(parent: Instance, base: CFrame, width: number): Model
	local m = Build.model(parent, "FireShutter")
	box(m, "Housing", Vector3.new(width + 1.2, 1.6, 1.2), base * CFrame.new(0, 1.3, -0.6), C.RedDark)
	box(m, "Lip", Vector3.new(width + 1.4, 0.25, 1.4), base * CFrame.new(0, 0.45, -0.7), C.Charcoal, DECOR)
	for i = 0, math.floor(width / 1.4) do
		box(
			m,
			"Hazard",
			Vector3.new(0.6, 1.4, 0.06),
			base * CFrame.new(-width / 2 + 0.2 + i * 1.4, 1.3, -1.22) * CFrame.Angles(0, 0, math.rad(35)),
			C.Stripe,
			DECOR
		)
	end
	for _, side in { -1, 1 } do
		box(
			m,
			"Guide",
			Vector3.new(0.4, 0.4, 0.5),
			base * CFrame.new(side * (width / 2 + 0.3), 0.3, -0.25),
			C.Charcoal,
			DECOR
		)
	end
	return m
end

-- Green running-man EXIT sign. `base` on the wall surface, facing out (-Z).
function Props.exitSign(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "ExitSign")
	box(m, "Case", Vector3.new(3.2, 1.2, 0.4), base * CFrame.new(0, 0, -0.2), C.White, DECOR)
	local face = box(
		m,
		"Face",
		Vector3.new(2.9, 0.95, 0.06),
		base * CFrame.new(0, 0, -0.42),
		Color3.fromRGB(40, 200, 90),
		{
			decor = true,
			Material = Enum.Material.Neon,
		}
	)
	Build.text(face, Enum.NormalId.Front, "EXIT", { color = C.White, font = Enum.Font.GothamBlack })
	Build.pointLight(face, Color3.fromRGB(60, 255, 120), 8, 0.6)
	return m
end

-- Simple wall sign with text. `base` on the wall surface, facing out (-Z).
function Props.wallSign(
	parent: Instance,
	base: CFrame,
	size: Vector2,
	text: string,
	background: Color3,
	ink: Color3,
	font: Enum.Font?
): Model
	local m = Build.model(parent, "Sign")
	local board =
		box(m, "Board", Vector3.new(size.X, size.Y, 0.15), base * CFrame.new(0, 0, -0.08), background, DECOR)
	Build.text(board, Enum.NormalId.Front, text, { color = ink, font = font, padding = 0.06 })
	return m
end

local RACK_WHEELS = {
	Color3.fromRGB(245, 236, 210), -- brie white
	Color3.fromRGB(236, 200, 120), -- aged gold
	Color3.fromRGB(220, 160, 70), -- washed orange rind
	Color3.fromRGB(200, 196, 160), -- grey bloom
	Color3.fromRGB(214, 222, 196), -- pale green
}
local RACK_MOULD =
	{ Color3.fromRGB(110, 150, 90), Color3.fromRGB(70, 110, 140), Color3.fromRGB(240, 240, 230) }
local RACK_TAGS = {
	"BATCH #13\n(stinky)",
	"AGING:\nDO NOT TOUCH",
	"NOT FOR\nEATING",
	"SMELLS FINE\nTO ME - Gary",
	"BAD BATCH\n(good smell)",
	"YEAR 4 OF 40",
}
local RACK_WOOD = Color3.fromRGB(120, 86, 56)

---------------------------------------------------------------------------
-- Aging rack: four shelves of cheese wheels in various states of mould. 10 tall, 2.6 deep;
-- the back board is on the +Z side (put that against a wall).
---------------------------------------------------------------------------
function Props.agingRack(parent: Instance, base: CFrame, length: number, seed: number): Model
	local m = Build.model(parent, "AgingRack")
	local rng = Random.new(seed)
	local depth, height = 2.6, 10
	for _, x in { -length / 2 + 0.25, 0, length / 2 - 0.25 } do
		for _, z in { -depth / 2 + 0.2, depth / 2 - 0.2 } do
			box(m, "Upright", Vector3.new(0.4, height, 0.4), base * CFrame.new(x, height / 2, z), RACK_WOOD)
		end
	end
	for _, y in { 0.6, 3.1, 5.6, 8.1 } do
		box(
			m,
			"Shelf",
			Vector3.new(length, 0.25, depth - 0.1),
			base * CFrame.new(0, y, 0),
			Color3.fromRGB(150, 110, 70),
			{ Material = Enum.Material.WoodPlanks }
		)
		local x = -length / 2 + 1.3
		while x < length / 2 - 1 do
			if rng:NextNumber() < 0.85 then
				local d = rng:NextNumber(1.5, 2.1)
				local h = rng:NextNumber(0.6, 1.0)
				local cf = base * CFrame.new(x, y + 0.125, rng:NextNumber(-0.3, 0.3))
				post(m, "Wheel", h, d, cf, RACK_WHEELS[rng:NextInteger(1, #RACK_WHEELS)], DECOR)
				for _ = 1, rng:NextInteger(0, 2) do
					local a = rng:NextNumber(0, math.pi * 2)
					ball(
						m,
						"Mould",
						rng:NextNumber(0.25, 0.5),
						cf * CFrame.new(math.cos(a) * d * 0.3, h, math.sin(a) * d * 0.3),
						RACK_MOULD[rng:NextInteger(1, #RACK_MOULD)],
						DECOR
					)
				end
			end
			x += rng:NextNumber(2.0, 2.5)
		end
	end
	box(
		m,
		"Top",
		Vector3.new(length + 0.1, 0.25, depth + 0.1),
		base * CFrame.new(0, height - 0.1, 0),
		RACK_WOOD,
		DECOR
	)
	box(
		m,
		"Back",
		Vector3.new(length - 0.1, height - 0.6, 0.12),
		base * CFrame.new(0, height / 2, depth / 2 + 0.06),
		Color3.fromRGB(100, 72, 48),
		{ Material = Enum.Material.WoodPlanks }
	)
	local tag = box(
		m,
		"Tag",
		Vector3.new(2.2, 0.9, 0.05),
		base
			* CFrame.new(rng:NextNumber(-2, 2), 9.1, -depth / 2 - 0.05)
			* CFrame.Angles(0, 0, rng:NextNumber(-0.1, 0.1)),
		C.Cream,
		DECOR
	)
	Build.text(
		tag,
		Enum.NormalId.Front,
		RACK_TAGS[rng:NextInteger(1, #RACK_TAGS)],
		{ color = C.Black, font = Enum.Font.PermanentMarker }
	)
	return m
end

return Props
