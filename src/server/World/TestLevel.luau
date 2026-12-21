--!strict
-- Builds the test level when you press Play: the Big Cheese Museum's gift shop, its loading dock
-- with the getaway van, and a bit of street. Stand-in until the real map is built in Studio.
--
-- Layout (top view, north is -Z):
--   z -30..10   gift shop (60 x 40, walls 16 high), door in the middle of the south wall
--   z  10..46   loading dock with the van and the spawn
--   z  46..52   sidewalk;  z 52..76 road;  grass everywhere else

local Lighting = game:GetService("Lighting")
local Workspace = game:GetService("Workspace")

local Build = require(script.Parent.Build)
local Props = require(script.Parent.Props)

local C = Build.Palette
local box, wedge = Build.box, Build.wedge
local DECOR = { decor = true }

local LEVEL_NAME = "TestLevel"
local FLOOR = 1.0 -- top of the shop floor and the dock
local GRASS_TOP = 0.2 -- sits just above the Baseplate so the two never flicker
local ROAD_TOP = 0.45
local WALL_HEIGHT = 16

local TestLevel = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end

-- Facing helpers for things mounted on a wall (props face their local -Z).
local FACE_EAST = yaw(-90) -- looks toward +X
local FACE_WEST = yaw(90) -- looks toward -X
local FACE_SOUTH = yaw(180) -- looks toward +Z

---------------------------------------------------------------------------
-- Walls: brick outside, cream plaster inside, teal wainscot with trims.
---------------------------------------------------------------------------
local function wallPiece(
	parent: Instance,
	a: Vector3,
	b: Vector3,
	inward: Vector3,
	y0: number,
	y1: number,
	decorate: boolean
)
	local length = (b - a).Magnitude
	local mid = (a + b) / 2
	local rot = CFrame.lookAt(Vector3.zero, (b - a).Unit)
	local height = y1 - y0
	local function piece(
		name: string,
		offset: number,
		thickness: number,
		ya: number,
		yb: number,
		color: Color3,
		props: Build.Props?
	)
		local pos = mid + inward * offset + Vector3.new(0, (ya + yb) / 2, 0)
		return box(parent, name, Vector3.new(thickness, yb - ya, length), CFrame.new(pos) * rot, color, props)
	end
	piece("WallOuter", -0.25, 0.5, y0, y1, C.Brick, { Material = Enum.Material.Brick })
	piece("WallInner", 0.25, 0.5, y0, y1, C.Cream)
	if decorate then
		piece("Wainscot", 0.56, 0.12, y0, y0 + 4.6, C.Teal, DECOR)
		piece("ChairRail", 0.6, 0.25, y0 + 4.5, y0 + 4.85, C.WoodDark, DECOR)
		piece("Baseboard", 0.62, 0.25, y0, y0 + 0.7, C.TealDark, DECOR)
		piece("Crown", 0.62, 0.3, y0 + height - 0.6, y0 + height, C.WoodDark, DECOR)
	end
	-- outside: stone plinth at the bottom
	piece("Plinth", -0.6, 0.3, y0, y0 + 1.4, C.Concrete, DECOR)
end

local function cornice(parent: Instance, a: Vector3, b: Vector3)
	local length = (b - a).Magnitude + 1.6
	local mid = (a + b) / 2
	local rot = CFrame.lookAt(Vector3.zero, (b - a).Unit)
	local y = FLOOR + WALL_HEIGHT
	box(
		parent,
		"Cornice",
		Vector3.new(1.8, 0.8, length),
		CFrame.new(mid + Vector3.new(0, y + 0.4, 0)) * rot,
		C.BrickDark
	)
	box(
		parent,
		"CorniceTrim",
		Vector3.new(2.0, 0.3, length + 0.2),
		CFrame.new(mid + Vector3.new(0, y - 0.15, 0)) * rot,
		C.Cream,
		DECOR
	)
end

---------------------------------------------------------------------------
-- Striped awning sticking out of the south facade (outside is +Z).
---------------------------------------------------------------------------
local function awning(parent: Instance, centreX: number, width: number, topY: number, wallZ: number)
	local m = Build.model(parent, "Awning")
	local stripes = math.floor(width / 2)
	local depth, drop = 4.2, 1.8
	for i = 0, stripes - 1 do
		local x = centreX - width / 2 + 1 + i * 2
		local colour = if i % 2 == 0 then C.Red else C.White
		-- slope falls away from the wall: high side at the wall (-Z), so turn the wedge around
		wedge(
			m,
			"Stripe",
			Vector3.new(2, drop, depth),
			CFrame.new(x, topY - drop / 2, wallZ + depth / 2) * yaw(180),
			colour
		)
		box(
			m,
			"Valance",
			Vector3.new(2, 0.9, 0.12),
			CFrame.new(x, topY - drop - 0.4, wallZ + depth),
			colour,
			DECOR
		)
	end
	box(
		m,
		"Rail",
		Vector3.new(width, 0.25, 0.25),
		CFrame.new(centreX, topY + 0.1, wallZ + 0.15),
		C.Charcoal,
		DECOR
	)
	return m
end

---------------------------------------------------------------------------
-- The gift shop building
---------------------------------------------------------------------------
local function buildShop(root: Instance)
	local shop = Build.model(root, "GiftShop")

	-- Checkerboard tile floor (each tile is a 4 x 4 slab)
	local floor = Build.folder(shop, "Floor")
	for ix = 0, 14 do
		for iz = 0, 9 do
			local x = -28 + ix * 4
			local z = -28 + iz * 4
			local colour = if (ix + iz) % 2 == 0 then C.Ivory else Color3.fromRGB(222, 196, 150)
			box(floor, "Tile", Vector3.new(4, 1, 4), CFrame.new(x, FLOOR - 0.5, z), colour)
		end
	end

	-- Walls
	local walls = Build.folder(shop, "Walls")
	local top = FLOOR + WALL_HEIGHT
	local doorTop = FLOOR + 10
	wallPiece(
		walls,
		Vector3.new(-30, 0, -30),
		Vector3.new(30, 0, -30),
		Vector3.new(0, 0, 1),
		FLOOR,
		top,
		true
	) -- north
	wallPiece(
		walls,
		Vector3.new(-30, 0, -30.5),
		Vector3.new(-30, 0, 10.5),
		Vector3.new(1, 0, 0),
		FLOOR,
		top,
		true
	) -- west
	wallPiece(
		walls,
		Vector3.new(30, 0, -30.5),
		Vector3.new(30, 0, 10.5),
		Vector3.new(-1, 0, 0),
		FLOOR,
		top,
		true
	) -- east
	wallPiece(
		walls,
		Vector3.new(-30.5, 0, 10),
		Vector3.new(-5, 0, 10),
		Vector3.new(0, 0, -1),
		FLOOR,
		top,
		true
	) -- south, west of door
	wallPiece(walls, Vector3.new(5, 0, 10), Vector3.new(30.5, 0, 10), Vector3.new(0, 0, -1), FLOOR, top, true) -- south, east of door
	wallPiece(
		walls,
		Vector3.new(-5, 0, 10),
		Vector3.new(5, 0, 10),
		Vector3.new(0, 0, -1),
		doorTop,
		top,
		false
	) -- above the door
	cornice(walls, Vector3.new(-30, 0, -30), Vector3.new(30, 0, -30))
	cornice(walls, Vector3.new(-30, 0, -30), Vector3.new(-30, 0, 10))
	cornice(walls, Vector3.new(30, 0, -30), Vector3.new(30, 0, 10))
	cornice(walls, Vector3.new(-30, 0, 10), Vector3.new(30, 0, 10))

	-- Roof: flat outside with a couple of vents, plaster ceiling with panel lights inside.
	-- With a roof the shop is lit by its own lamps, which gives the dark, sneaky pools of light.
	local roof = Build.model(shop, "Roof")
	box(roof, "Roof", Vector3.new(61, 0.8, 41), CFrame.new(0, top + 0.4, -10), C.Charcoal)
	box(roof, "Ceiling", Vector3.new(59, 0.1, 39), CFrame.new(0, top - 0.05, -10), C.Cream, DECOR)
	for _, spot in { Vector3.new(-14, 0, -20), Vector3.new(16, 0, -4) } do
		box(roof, "Vent", Vector3.new(4, 2, 3), CFrame.new(spot.X, top + 1.8, spot.Z), C.Steel)
		box(
			roof,
			"VentGrille",
			Vector3.new(3.4, 1.2, 0.1),
			CFrame.new(spot.X, top + 1.8, spot.Z - 1.55),
			C.Charcoal,
			DECOR
		)
	end
	for _, x in { -15, 0, 15 } do
		for _, z in { -22, -9, 3 } do
			box(roof, "PanelTrim", Vector3.new(4.6, 0.12, 2.6), CFrame.new(x, top - 0.12, z), C.Chrome, DECOR)
			local panel =
				box(roof, "LightPanel", Vector3.new(4, 0.14, 2), CFrame.new(x, top - 0.14, z), C.WarmLight, {
					decor = true,
					Material = Enum.Material.Neon,
				})
			local light = Instance.new("SurfaceLight")
			light.Face = Enum.NormalId.Bottom
			light.Color = C.WarmLight
			light.Range = 20
			light.Angle = 120
			light.Brightness = 0.9
			light.Parent = panel
		end
	end

	-- Door frame and two glass doors swung open against the facade
	local facade = Build.model(shop, "Facade")
	for _, side in { -1, 1 } do
		box(facade, "DoorPost", Vector3.new(0.8, 10, 1.4), CFrame.new(side * 5.2, FLOOR + 5, 10), C.WoodDark)
		local leaf = CFrame.new(side * 7.6, FLOOR + 4.8, 10.75)
		box(facade, "DoorLeaf", Vector3.new(4.4, 9.4, 0.3), leaf, C.WoodDark)
		box(facade, "DoorGlass", Vector3.new(3.4, 7.6, 0.34), leaf * CFrame.new(0, 0.4, 0), C.Glass, {
			decor = true,
			Material = Enum.Material.Glass,
			Transparency = 0.3,
		})
		box(
			facade,
			"DoorHandle",
			Vector3.new(0.2, 1.4, 0.3),
			leaf * CFrame.new(-side * 1.7, -0.5, 0.25),
			C.Brass,
			DECOR
		)
	end
	box(facade, "DoorHeader", Vector3.new(11.2, 0.8, 1.4), CFrame.new(0, doorTop + 0.4, 10), C.WoodDark)

	-- Shop windows: lit and glowing outside, dark night glass inside
	for _, x in { -18, 18 } do
		Props.window(facade, CFrame.new(x, FLOOR + 6.8, 10.5) * FACE_SOUTH, 10, 6.5, true)
		Props.window(facade, CFrame.new(x, FLOOR + 6.8, 9.38), 10, 6.5, false)
		awning(facade, x, 12, FLOOR + 12.2, 10.5)
	end
	awning(facade, 0, 14, FLOOR + 12.6, 10.5)

	-- Signs
	local shopSign =
		box(facade, "ShopSign", Vector3.new(11, 2, 0.4), CFrame.new(0, FLOOR + 14.3, 10.8), C.Navy)
	box(
		facade,
		"ShopSignTrim",
		Vector3.new(11.6, 2.6, 0.3),
		CFrame.new(0, FLOOR + 14.3, 10.65),
		C.Cheese,
		DECOR
	)
	Build.text(shopSign, Enum.NormalId.Back, "GIFT SHOP", { color = C.Cheese })

	local big = Build.model(facade, "MuseumSign")
	for _, x in { -12, 12 } do
		box(big, "SignLeg", Vector3.new(0.6, 3, 0.6), CFrame.new(x, top + 2.3, 9.6), C.Charcoal)
	end
	local board = box(big, "Board", Vector3.new(32, 4.4, 0.6), CFrame.new(0, top + 5.4, 9.8), C.Navy)
	box(big, "BoardTrim", Vector3.new(33, 5.4, 0.4), CFrame.new(0, top + 5.4, 9.6), C.Cheese)
	Build.text(board, Enum.NormalId.Back, "THE BIG CHEESE MUSEUM", { color = C.Cheese, stroke = C.RedDark })
	box(big, "Glow", Vector3.new(32, 0.25, 0.2), CFrame.new(0, top + 3.0, 10.15), C.Cheese, {
		decor = true,
		Material = Enum.Material.Neon,
	})
	local logo = CFrame.new(19.5, top + 5.6, 9.8) * yaw(90)
	wedge(big, "LogoCheese", Vector3.new(1.2, 4.2, 5.5), logo, C.Cheese)
	Build.ball(big, "LogoHole", 1.1, logo * CFrame.new(0.55, -0.6, 0.5), C.Rind, DECOR)
	Build.ball(big, "LogoHole", 0.8, logo * CFrame.new(0.55, 0.5, 1.4), C.Rind, DECOR)
	Build.pointLight(board, C.WarmLight, 18, 1.2)

	-- Interior furniture
	local inside = Build.model(shop, "Interior")
	Props.shelf(inside, CFrame.new(-15, FLOOR, -2), "CHEESY GIFTS", 1)
	Props.shelf(inside, CFrame.new(15, FLOOR, -2), "SOUVENIRS", 2)
	Props.shelf(inside, CFrame.new(-15, FLOOR, -14), "SPREADS", 3)
	Props.shelf(inside, CFrame.new(15, FLOOR, -14), "MINI WHEELS", 4)
	Props.cheeseDisplay(inside, CFrame.new(0, FLOOR, -9), "THE LITTLE GOUDA\n(replica, please don't)")
	Props.counter(inside, CFrame.new(0, FLOOR, -24) * FACE_SOUTH)
	Props.clawMachine(inside, CFrame.new(24, FLOOR, -25) * yaw(155))
	Props.plant(inside, CFrame.new(-8.5, FLOOR, 6.5))
	Props.plant(inside, CFrame.new(8.5, FLOOR, 6.5))
	Props.crate(inside, CFrame.new(-25, FLOOR, -25) * yaw(12), 3.5, "FRAGILE")
	Props.crate(inside, CFrame.new(-21.5, FLOOR, -26) * yaw(-8), 3, nil)

	local mat =
		box(inside, "WelcomeMat", Vector3.new(8, 0.08, 3.6), CFrame.new(0, FLOOR + 0.04, 7), C.RedDark, DECOR)
	Build.text(mat, Enum.NormalId.Top, "WELCOME, CHEESE FANS", { color = C.Cheese, pixelsPerStud = 30 })

	-- Wall lamps
	for _, z in { -22, -8, 4 } do
		Props.sconce(inside, CFrame.new(-29.42, FLOOR + 9, z) * FACE_EAST)
		Props.sconce(inside, CFrame.new(29.42, FLOOR + 9, z) * FACE_WEST)
	end
	for _, x in { -16, 16 } do
		Props.sconce(inside, CFrame.new(x, FLOOR + 9, -29.42) * FACE_SOUTH)
	end
	-- Posters with cheese puns
	Props.poster(
		inside,
		CFrame.new(-29.4, FLOOR + 8.5, -15) * FACE_EAST,
		Vector2.new(5, 6.5),
		"BRIE-LIEVE\nIN YOURSELF",
		C.Sky,
		C.White
	)
	Props.poster(
		inside,
		CFrame.new(29.4, FLOOR + 8.5, -15) * FACE_WEST,
		Vector2.new(5, 6.5),
		"STAY\nGOUDA",
		C.Purple,
		C.Cheese
	)
	Props.poster(
		inside,
		CFrame.new(-6, FLOOR + 9.5, -29.4) * FACE_SOUTH,
		Vector2.new(7, 4.5),
		"CHEESE OF THE MONTH:\nGOUDA",
		C.Cheese,
		C.RedDark
	)
	Props.poster(
		inside,
		CFrame.new(6, FLOOR + 9.5, -29.4) * FACE_SOUTH,
		Vector2.new(6, 4.5),
		"NO TOUCHING\nTHE GOUDA!",
		C.Red,
		C.White
	)
	Props.poster(
		inside,
		CFrame.new(-18, FLOOR + 12.5, 9.4),
		Vector2.new(6, 2.4),
		"GOUDA BYE!",
		C.Teal,
		C.Cheese
	)
end

---------------------------------------------------------------------------
-- Loading dock, street and greenery
---------------------------------------------------------------------------
local function buildOutside(root: Instance)
	local outside = Build.model(root, "Outside")

	box(outside, "Grass", Vector3.new(1024, 1, 1024), CFrame.new(0, GRASS_TOP - 0.5, 0), C.Grass)

	-- Dock slab with expansion joints and painted lines
	local dock = Build.model(outside, "LoadingDock")
	box(dock, "Slab", Vector3.new(84, 1.4, 36), CFrame.new(0, FLOOR - 0.7, 28), C.Concrete)
	box(dock, "Footing", Vector3.new(62, 1.4, 42), CFrame.new(0, FLOOR - 0.75, -10), C.Concrete) -- under the shop
	for _, x in { -28, -14, 14, 28 } do
		box(dock, "Joint", Vector3.new(0.15, 0.04, 36), CFrame.new(x, FLOOR + 0.01, 28), C.Charcoal, DECOR)
	end
	for _, x in { 3, 17 } do
		box(dock, "BayLine", Vector3.new(0.5, 0.05, 14), CFrame.new(x, FLOOR + 0.02, 30), C.Stripe, DECOR)
	end
	box(dock, "BayLineBack", Vector3.new(14.5, 0.05, 0.5), CFrame.new(10, FLOOR + 0.02, 23), C.Stripe, DECOR)
	local zone = box(
		dock,
		"LoadingZone",
		Vector3.new(14, 0.05, 3),
		CFrame.new(10, FLOOR + 0.02, 39.5),
		C.Concrete,
		DECOR
	)
	Build.text(
		zone,
		Enum.NormalId.Top,
		"LOADING ZONE",
		{ color = C.Stripe, font = Enum.Font.GothamBlack, pixelsPerStud = 30 }
	)
	-- hazard stripes along the dock edge by the shop
	for i = 0, 9 do
		box(
			dock,
			"Hazard",
			Vector3.new(1.4, 0.05, 1),
			CFrame.new(-27 + i * 6, FLOOR + 0.02, 11.2) * yaw(35),
			C.Stripe,
			DECOR
		)
	end

	Props.van(dock, CFrame.new(10, FLOOR, 31.5) * FACE_SOUTH) -- backed up to the shop, ready to go
	Props.cone(dock, CFrame.new(3.5, FLOOR, 21.5))
	Props.cone(dock, CFrame.new(17, FLOOR, 21.5))
	Props.bollard(dock, CFrame.new(-7.5, FLOOR, 12.5))
	Props.bollard(dock, CFrame.new(7.5, FLOOR, 12.5))

	-- crates and pallets on the west side
	Props.pallet(dock, CFrame.new(-32, FLOOR, 20))
	Props.crate(dock, CFrame.new(-33, FLOOR + 0.6, 19) * yaw(5), 4, "CHEESE")
	Props.crate(dock, CFrame.new(-29, FLOOR + 0.6, 21) * yaw(-10), 3.4, nil)
	Props.crate(dock, CFrame.new(-32.5, FLOOR + 4.6, 19.3) * yaw(20), 3, "THIS SIDE UP")
	Props.pallet(dock, CFrame.new(-34, FLOOR, 30) * yaw(10))
	Props.crate(dock, CFrame.new(-34, FLOOR + 0.6, 30) * yaw(14), 4, "AGED")
	Props.crate(dock, CFrame.new(-24, FLOOR, 36) * yaw(-25), 3.2, nil)
	Props.cone(dock, CFrame.new(-20, FLOOR, 30))

	-- spawn pad, painted like the bay lines
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "Spawn"
	spawn.Anchored = true
	spawn.Neutral = true
	spawn.Duration = 0
	spawn.Size = Vector3.new(6, 0.1, 6)
	spawn.CFrame = CFrame.new(-10, FLOOR + 0.05, 28)
	spawn.Color = C.Concrete
	spawn.Material = Enum.Material.SmoothPlastic
	spawn.Transparency = 1
	spawn.CanCollide = false
	spawn.Parent = dock
	box(dock, "SpawnMark", Vector3.new(6, 0.05, 6), CFrame.new(-10, FLOOR + 0.02, 28), C.Concrete, DECOR)
	for _, offset in { Vector3.new(0, 0, -3), Vector3.new(0, 0, 3) } do
		box(
			dock,
			"SpawnEdge",
			Vector3.new(6.4, 0.06, 0.4),
			CFrame.new(-10, FLOOR + 0.03, 28) + offset,
			C.Stripe,
			DECOR
		)
	end
	for _, offset in { Vector3.new(-3, 0, 0), Vector3.new(3, 0, 0) } do
		box(
			dock,
			"SpawnEdge",
			Vector3.new(0.4, 0.06, 6.4),
			CFrame.new(-10, FLOOR + 0.03, 28) + offset,
			C.Stripe,
			DECOR
		)
	end

	-- Street: sidewalk, curb, road with lane markings, far sidewalk
	local street = Build.model(outside, "Street")
	box(street, "Sidewalk", Vector3.new(600, 1.4, 6), CFrame.new(0, FLOOR - 0.7, 49), C.ConcreteLight)
	box(street, "Curb", Vector3.new(600, 1.5, 0.8), CFrame.new(0, FLOOR - 0.7, 52.2), C.Concrete)
	box(street, "Road", Vector3.new(600, 1, 24), CFrame.new(0, ROAD_TOP - 0.5, 64.5), C.Asphalt)
	for x = -290, 290, 12 do
		box(
			street,
			"LaneDash",
			Vector3.new(5, 0.04, 0.5),
			CFrame.new(x, ROAD_TOP + 0.02, 64.5),
			C.White,
			DECOR
		)
	end
	for _, z in { 53.6, 75.4 } do
		box(
			street,
			"EdgeLine",
			Vector3.new(600, 0.04, 0.35),
			CFrame.new(0, ROAD_TOP + 0.02, z),
			C.White,
			DECOR
		)
	end
	box(street, "FarCurb", Vector3.new(600, 1.5, 0.8), CFrame.new(0, FLOOR - 0.7, 76.8), C.Concrete)
	box(street, "FarSidewalk", Vector3.new(600, 1.4, 6), CFrame.new(0, FLOOR - 0.7, 80.2), C.ConcreteLight)

	for _, x in { -38, 38 } do
		Props.lampPost(street, CFrame.new(x, FLOOR, 48))
	end
	for _, x in { -60, 0, 60 } do
		Props.lampPost(street, CFrame.new(x, FLOOR, 81) * yaw(180))
	end

	-- Greenery
	local green = Build.model(outside, "Greenery")
	local seed = 10
	for _, spot in
		{
			Vector2.new(-50, -24),
			Vector2.new(-52, 0),
			Vector2.new(-49, 24),
			Vector2.new(50, -22),
			Vector2.new(53, 4),
			Vector2.new(49, 28),
			Vector2.new(-20, -44),
			Vector2.new(14, -46),
		}
	do
		seed += 1
		Props.tree(green, CFrame.new(spot.X, GRASS_TOP, spot.Y), seed)
	end
	for x = -70, 70, 22 do
		seed += 1
		Props.tree(green, CFrame.new(x + (seed % 5), GRASS_TOP, 92 + (seed % 3) * 2), seed)
	end
	for z = -26, 6, 8 do
		seed += 1
		Props.bush(green, CFrame.new(-33, GRASS_TOP, z) * yaw(90), seed)
		Props.bush(green, CFrame.new(33, GRASS_TOP, z) * yaw(90), seed + 50)
	end
	for x = -24, 24, 8 do
		seed += 1
		Props.bush(green, CFrame.new(x, GRASS_TOP, -33.5), seed)
	end
end

---------------------------------------------------------------------------
-- Golden-hour lighting: warm low sun, soft haze, a little bloom.
---------------------------------------------------------------------------
local function effect<T>(className: string, name: string): T
	local existing = Lighting:FindFirstChildOfClass(className)
	if existing then
		return existing :: any
	end
	local instance = Instance.new(className)
	instance.Name = name
	instance.Parent = Lighting
	return instance :: any
end

local function applyLighting()
	Lighting.ClockTime = 17.9
	Lighting.GeographicLatitude = 30
	Lighting.Brightness = 2.4
	Lighting.Ambient = Color3.fromRGB(78, 70, 92)
	Lighting.OutdoorAmbient = Color3.fromRGB(132, 120, 150)
	Lighting.EnvironmentDiffuseScale = 0.6
	Lighting.EnvironmentSpecularScale = 0.5
	Lighting.ShadowSoftness = 0.25

	local atmosphere = effect("Atmosphere", "HeistAtmosphere") :: Atmosphere
	atmosphere.Density = 0.32
	atmosphere.Offset = 0.15
	atmosphere.Color = Color3.fromRGB(255, 206, 170)
	atmosphere.Decay = Color3.fromRGB(120, 96, 140)
	atmosphere.Glare = 0.35
	atmosphere.Haze = 1.4

	local grade = effect("ColorCorrectionEffect", "HeistGrade") :: ColorCorrectionEffect
	grade.Saturation = 0.15
	grade.Contrast = 0.08
	grade.Brightness = 0.02
	grade.TintColor = Color3.fromRGB(255, 247, 238)

	local bloom = effect("BloomEffect", "HeistBloom") :: BloomEffect
	bloom.Intensity = 0.55
	bloom.Size = 26
	bloom.Threshold = 1.4

	local rays = effect("SunRaysEffect", "HeistSunRays") :: SunRaysEffect
	rays.Intensity = 0.06
	rays.Spread = 0.6
end

function TestLevel.build()
	local old = Workspace:FindFirstChild(LEVEL_NAME)
	if old then
		old:Destroy()
	end
	-- Our spawn replaces any spawn already in the place.
	-- Hide it too, or it pokes up through the shop floor.
	for _, d in Workspace:GetDescendants() do
		if d:IsA("SpawnLocation") then
			d.Enabled = false
			d.Transparency = 1
			d.CanCollide = false
			for _, child in d:GetChildren() do
				if child:IsA("Decal") or child:IsA("Texture") then
					child.Transparency = 1
				end
			end
		end
	end

	local root = Build.model(Workspace, LEVEL_NAME)
	buildShop(root)
	buildOutside(root)
	applyLighting()

	local parts = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
		end
	end
	print(`[Heist Crew] Test level built ({parts} parts)`)
end

return TestLevel
