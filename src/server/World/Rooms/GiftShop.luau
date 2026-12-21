--!strict
-- 2. Gift Shop. Gary's room: shelves of cheesy souvenirs, the counter he guards (with the
-- fuse box behind it), the broken claw machine and the doors to the Hall and the Stinky Room.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)

-- the shop's face on the loading dock (tools/sculpt/props_facade.py)
local Meshes = {
	GlassDoorLeaf = require(World.Meshes.GlassDoorLeaf) :: MeshKit.ModelData,
	GlassDoorLeafMirror = require(World.Meshes.GlassDoorLeafMirror) :: MeshKit.ModelData,
	GiftShopSign = require(World.Meshes.GiftShopSign) :: MeshKit.ModelData,
}
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }

local C = Build.Palette
local box, wedge, cyl, post = Build.box, Build.wedge, Build.cylinder, Build.post
local DECOR = { decor = true }
local F = Layout.FLOOR

local GiftShop = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local function fuseBox(parent: Instance, base: CFrame)
	local m = Build.model(parent, "FuseBox")
	box(m, "Cabinet", Vector3.new(3, 4, 0.8), base * CFrame.new(0, 0, -0.4), Color3.fromRGB(120, 126, 136))
	box(
		m,
		"Door",
		Vector3.new(2.7, 3.7, 0.1),
		base * CFrame.new(0, 0, -0.85),
		Color3.fromRGB(140, 146, 156),
		DECOR
	)
	local warn =
		box(m, "Warning", Vector3.new(1.4, 1.2, 0.05), base * CFrame.new(0, 0.9, -0.92), C.Stripe, DECOR)
	Build.text(warn, Enum.NormalId.Front, "⚡\nDANGER", { color = C.Black, font = Enum.Font.GothamBlack })
	box(m, "Handle", Vector3.new(0.2, 0.8, 0.2), base * CFrame.new(1.05, -0.3, -0.95), C.Charcoal, DECOR)
	for i = -1, 1 do
		box(m, "Conduit", Vector3.new(0.3, 8, 0.3), base * CFrame.new(i * 0.8, 6, -0.25), C.Steel, DECOR)
	end
	local lamp =
		Build.ball(m, "StatusLight", 0.3, base * CFrame.new(-0.9, 1.6, -0.95), Color3.fromRGB(80, 255, 120), {
			decor = true,
			Material = Enum.Material.Neon,
		})
	Build.pointLight(lamp, Color3.fromRGB(80, 255, 120), 4, 0.5)
	local label =
		box(m, "Label", Vector3.new(2.4, 0.5, 0.05), base * CFrame.new(0, -1.5, -0.92), C.White, DECOR)
	Build.text(label, Enum.NormalId.Front, "MUSEUM POWER", { color = C.Black, font = Enum.Font.GothamBold })
	return m
end

-- Souvenir T-shirts pinned to a slatwall on the west wall, under a sign.
local function shirtWall(parent: Instance)
	local m = Build.model(parent, "ShirtWall")
	local wall = -29.5 -- the west wall's inside face
	box(
		m,
		"Slatwall",
		Vector3.new(0.12, 4.6, 9.6),
		CFrame.new(wall + 0.06, F + 7.4, -1.9),
		C.WoodLight,
		{ decor = true, Material = Enum.Material.WoodPlanks }
	)
	local header = box(
		m,
		"ShirtSign",
		Vector3.new(0.14, 1.1, 6.4),
		CFrame.new(wall + 0.07, F + 10.35, -1.9),
		C.RedDark,
		DECOR
	)
	Build.text(header, Enum.NormalId.Right, "T-SHIRTS · 2 FOR 1 · (OR 1 FOR 2)", { color = C.Cheese })
	local shirts = {
		{ z = -5.1, colour = C.White, ink = C.Red, print = "I ❤️\nCHEESE" },
		{ z = -1.9, colour = C.Navy, ink = C.Cheese, print = "GOUDA\nVIBES\nONLY" },
		{ z = 1.3, colour = C.Cheese, ink = C.Navy, print = "BRIE-ZY\nDOES IT" },
	}
	for _, shirt in shirts do
		local frame = CFrame.new(wall + 0.19, F + 7.1, shirt.z) * FACE_EAST
		local body = box(m, "Shirt", Vector3.new(2.1, 2.4, 0.14), frame, shirt.colour, DECOR)
		Build.text(
			body,
			Enum.NormalId.Front,
			shirt.print,
			{ color = shirt.ink, font = Enum.Font.GothamBlack }
		)
		for _, side in { -1, 1 } do
			box(
				m,
				"Sleeve",
				Vector3.new(0.95, 0.72, 0.12),
				frame * CFrame.new(side * 1.3, 0.8, 0.01) * CFrame.Angles(0, 0, math.rad(-side * 30)),
				shirt.colour,
				DECOR
			)
		end
		box(
			m,
			"Neckline",
			Vector3.new(0.7, 0.14, 0.2),
			frame * CFrame.new(0, 1.15, 0),
			shirt.colour:Lerp(C.Black, 0.25),
			DECOR
		)
		box(m, "Hook", Vector3.new(0.1, 0.4, 0.1), frame * CFrame.new(0, 1.4, 0.02), C.Chrome, DECOR)
	end
	return m
end

-- A stand-in board: a cartoon cheese with a hole to put your face through.
local function photoBoard(parent: Instance, base: CFrame)
	local m = Build.model(parent, "PhotoBoard")
	local cheese = C.Cheese
	box(m, "BoardLow", Vector3.new(5, 3.9, 0.25), base * CFrame.new(0, 2.25, 0), cheese)
	box(m, "BoardLeft", Vector3.new(1.75, 1.4, 0.25), base * CFrame.new(-1.625, 4.9, 0), cheese)
	box(m, "BoardRight", Vector3.new(1.75, 1.4, 0.25), base * CFrame.new(1.625, 4.9, 0), cheese)
	box(m, "BoardTop", Vector3.new(5, 2.6, 0.25), base * CFrame.new(0, 6.9, 0), cheese)
	for _, x in { -1.8, 1.8 } do
		box(m, "Foot", Vector3.new(0.4, 0.3, 1.8), base * CFrame.new(x, 0.15, 0.2), C.WoodDark, DECOR)
		box(
			m,
			"Brace",
			Vector3.new(0.2, 2.4, 0.2),
			base * CFrame.new(x, 1.4, 0.55) * CFrame.Angles(math.rad(-20), 0, 0),
			C.WoodDark,
			DECOR
		)
	end
	-- a rind outline round the face hole, cheese holes, waving arms with white gloves
	for _, piece in
		{
			{ Vector3.new(1.8, 0.16, 0.06), Vector3.new(0, 5.68, -0.15) },
			{ Vector3.new(1.8, 0.16, 0.06), Vector3.new(0, 4.12, -0.15) },
			{ Vector3.new(0.16, 1.6, 0.06), Vector3.new(-0.83, 4.9, -0.15) },
			{ Vector3.new(0.16, 1.6, 0.06), Vector3.new(0.83, 4.9, -0.15) },
		}
	do
		box(m, "HoleRim", piece[1], base * CFrame.new(piece[2]), C.Rind, DECOR)
	end
	for _, spot in
		{
			Vector3.new(-1.5, 2.1, 0.9),
			Vector3.new(1.2, 1.2, 0.7),
			Vector3.new(0.6, 3.1, 0.5),
			Vector3.new(-1.9, 6.4, 0.6),
			Vector3.new(1.7, 6.9, 0.8),
			Vector3.new(-0.4, 0.9, 0.45),
		}
	do
		cyl(
			m,
			"CheeseHole",
			0.06,
			spot.Z,
			base * CFrame.new(spot.X, spot.Y, -0.14) * Build.ALONG_Z,
			C.Rind,
			DECOR
		)
	end
	for _, side in { -1, 1 } do
		box(
			m,
			"Arm",
			Vector3.new(1.8, 0.22, 0.2),
			base * CFrame.new(side * 3.2, 3.9, 0) * CFrame.Angles(0, 0, math.rad(side * 35)),
			C.Black,
			DECOR
		)
		Build.ball(m, "Glove", 0.7, base * CFrame.new(side * 3.95, 4.45, 0), C.White, DECOR)
	end
	local banner =
		box(m, "Banner", Vector3.new(4.4, 1.2, 0.1), base * CFrame.new(0, 7.55, -0.18), C.RedDark, DECOR)
	Build.text(
		banner,
		Enum.NormalId.Front,
		"I MET THE\nBIG CHEESE!",
		{ color = C.White, font = Enum.Font.GothamBlack }
	)
	return m
end

-- A bin of plush Garys, with a price on a stick.
local function plushBin(parent: Instance, base: CFrame)
	local m = Build.model(parent, "PlushBin")
	post(m, "Bin", 2.2, 2.8, base, C.Red)
	post(m, "BinRim", 0.22, 3.0, base * CFrame.new(0, 2.1, 0), C.White, DECOR)
	local skin = Color3.fromRGB(236, 188, 150)
	local spots = {
		{ 0, 0, 0, 10 },
		{ 0.75, -0.3, 0.5, -25 },
		{ -0.7, -0.1, 0.55, 30 },
		{ 0.35, -0.2, -0.75, 15 },
		{ -0.55, -0.25, -0.6, -20 },
		{ 0.05, 0.45, 0.1, 5 },
	}
	for _, spot in spots do
		local p = base
			* CFrame.new(spot[1], 2.6 + spot[2], spot[3])
			* CFrame.Angles(math.rad(spot[4]), math.rad(spot[4] * 3), 0)
		Build.ball(m, "PlushBody", 0.9, p, Color3.fromRGB(150, 182, 222), DECOR)
		Build.ball(m, "PlushHead", 0.78, p * CFrame.new(0, 0.62, 0), skin, DECOR)
		post(m, "PlushCap", 0.26, 0.7, p * CFrame.new(0, 0.86, 0), Color3.fromRGB(32, 40, 70), DECOR)
		box(m, "PlushPeak", Vector3.new(0.5, 0.06, 0.3), p * CFrame.new(0, 0.9, -0.42), C.Black, DECOR)
	end
	post(m, "SignStick", 4.3, 0.12, base * CFrame.new(1.55, 0, 0.95), C.WoodDark, DECOR)
	local sign =
		box(m, "PriceSign", Vector3.new(2.4, 1.3, 0.1), base * CFrame.new(1.55, 4.8, 0.95), C.White, DECOR)
	Build.text(sign, Enum.NormalId.Front, "MINI GARY $5\n(softer than\nthe real one)", { color = C.Navy })
	return m
end

-- A glass-doored fridge of chilled cheese snacks. Front faces -Z.
local function cheeseFridge(parent: Instance, base: CFrame)
	local m = Build.model(parent, "CheeseFridge")
	local body = Color3.fromRGB(70, 150, 170)
	box(m, "Back", Vector3.new(4.2, 7, 0.2), base * CFrame.new(0, 3.5, 1.1), body)
	for _, side in { -1, 1 } do
		box(m, "Side", Vector3.new(0.2, 7, 2.4), base * CFrame.new(side * 2, 3.5, 0), body)
	end
	box(m, "Kick", Vector3.new(3.8, 0.8, 2.3), base * CFrame.new(0, 0.4, 0), C.Charcoal)
	local header = box(m, "Header", Vector3.new(4.2, 0.9, 2.4), base * CFrame.new(0, 6.55, 0), body)
	Build.text(
		header,
		Enum.NormalId.Front,
		"❄ CHILLED CHEESE ❄",
		{ color = C.White, font = Enum.Font.GothamBlack }
	)
	box(m, "Lining", Vector3.new(3.78, 5.3, 0.05), base * CFrame.new(0, 3.45, 0.975), C.Ivory, DECOR)
	local glow = box(
		m,
		"Glow",
		Vector3.new(3.6, 0.1, 0.2),
		base * CFrame.new(0, 5.95, -0.7),
		Color3.fromRGB(220, 240, 255),
		{
			decor = true,
			Material = Enum.Material.Neon,
		}
	)
	Build.pointLight(glow, Color3.fromRGB(210, 235, 255), 7, 0.7)
	local goods = {
		function(cf: CFrame)
			wedge(m, "Wedge", Vector3.new(0.6, 0.5, 0.8), cf * CFrame.new(0, 0.25, 0), C.Cheese, DECOR)
		end,
		function(cf: CFrame)
			post(m, "MiniWheel", 0.38, 0.75, cf, C.Wax, DECOR)
		end,
		function(cf: CFrame)
			box(m, "Pack", Vector3.new(0.7, 0.3, 0.5), cf * CFrame.new(0, 0.15, 0), C.CheeseLight, DECOR)
		end,
		function(cf: CFrame)
			post(m, "StringCheese", 0.75, 0.22, cf, C.Ivory, DECOR)
		end,
	}
	for row, y in { 1.1, 2.75, 4.4 } do
		box(m, "Shelf", Vector3.new(3.76, 0.1, 2.0), base * CFrame.new(0, y, 0), C.Chrome, DECOR)
		for k = 1, 4 do
			local item = goods[(row + k) % #goods + 1]
			item(base * CFrame.new(-1.35 + (k - 1) * 0.9, y + 0.05, -0.2 + (k % 2) * 0.35))
		end
	end
	box(
		m,
		"Door",
		Vector3.new(3.78, 5.2, 0.1),
		base * CFrame.new(0, 3.5, -1.15),
		Color3.fromRGB(190, 225, 240),
		{
			Material = Enum.Material.Glass,
			Transparency = 0.6,
		}
	)
	box(m, "Handle", Vector3.new(0.15, 2.2, 0.15), base * CFrame.new(1.6, 3.6, -1.3), C.Chrome, DECOR)
	return m
end

-- A sign hanging over the middle of the shop, a different joke on each side.
local function hangingSign(parent: Instance, at: Vector3, ceiling: number)
	local m = Build.model(parent, "HangingSign")
	local sign = box(m, "Sign", Vector3.new(6.4, 1.7, 0.2), CFrame.new(at), C.Navy, DECOR)
	box(m, "SignTrim", Vector3.new(6.7, 2.0, 0.14), CFrame.new(at), C.Cheese, DECOR)
	Build.text(sign, Enum.NormalId.Back, "★ GIFT SHOP ★\nEverything 0% off!", { color = C.Cheese })
	Build.text(sign, Enum.NormalId.Front, "THANK YOU FOR\nNOT STEALING", { color = C.Cheese })
	for _, x in { -2.6, 2.6 } do
		local length = ceiling - (at.Y + 0.85)
		box(
			m,
			"Cable",
			Vector3.new(0.06, length, 0.06),
			CFrame.new(at.X + x, at.Y + 0.85 + length / 2, at.Z),
			C.Charcoal,
			DECOR
		)
	end
	return m
end

function GiftShop.build(parent: Instance)
	local shop = Build.model(parent, "GiftShop")
	local top = F + 16

	-- Facade: glass doors swung open, lit shop windows, awnings, signs
	local facade = Build.model(shop, "Facade")
	for _, side in { -1, 1 } do
		-- folded back flat against the front, push bars toward the doorway
		local leaf = CFrame.new(side * 7.6, F + 4.8, 10.75) * FACE_SOUTH
		box(facade, "DoorLeaf", Vector3.new(4.4, 9.4, 0.3), leaf, C.WoodDark, HIDDEN)
		MeshKit.place(facade, if side < 0 then Meshes.GlassDoorLeafMirror else Meshes.GlassDoorLeaf, leaf)
	end
	for _, x in { -18, 18 } do
		Props.window(facade, CFrame.new(x, F + 6.8, 10.5) * FACE_SOUTH, 10, 6.5, true)
		Props.window(facade, CFrame.new(x, F + 6.8, 9.38), 10, 6.5, false)
		Props.awning(facade, CFrame.new(x, F + 12.2, 10.5) * FACE_SOUTH, 12)
	end
	Props.awning(facade, CFrame.new(0, F + 12.6, 10.5) * FACE_SOUTH, 14)
	local shopSign = CFrame.new(0, F + 14.3, 10.5) * FACE_SOUTH
	MeshKit.place(facade, Meshes.GiftShopSign, shopSign)
	Exhibits.writeOn(facade, Meshes.GiftShopSign, "Sign", shopSign, "GIFT SHOP", {
		color = C.Cheese,
		font = Enum.Font.GothamBlack,
	})
	Props.wallSign(
		facade,
		CFrame.new(-24, F + 3.4, 10.5) * FACE_SOUTH,
		Vector2.new(4.4, 1.6),
		"YOU BREAK IT,\nYOU BRIE IT",
		C.Cream,
		C.RedDark
	)

	-- Furniture
	local inside = Build.model(shop, "Interior")
	Props.shelf(inside, CFrame.new(-15, F, -2), "CHEESY GIFTS", 1)
	Props.shelf(inside, CFrame.new(15, F, -2), "SOUVENIRS", 2)
	Props.shelf(inside, CFrame.new(-15, F, -14), "SPREADS", 3)
	Props.shelf(inside, CFrame.new(15, F, -14), "MINI WHEELS", 4)
	Props.cheeseDisplay(inside, CFrame.new(0, F, -9), "THE LITTLE GOUDA\n(replica, please don't)")
	Props.counter(inside, CFrame.new(0, F, -24) * FACE_SOUTH)
	Props.clawMachine(inside, CFrame.new(24, F, -25) * yaw(155))
	Props.plant(inside, CFrame.new(-8.5, F, 6.5))
	Props.plant(inside, CFrame.new(8.5, F, 6.5))
	Props.crate(inside, CFrame.new(-25.5, F, -11) * yaw(12), 3.5, "FRAGILE")
	Props.crate(inside, CFrame.new(-25.8, F, -6.8) * yaw(-8), 3, nil)
	fuseBox(inside, CFrame.new(10, F + 4.5, -29.5) * FACE_SOUTH)
	shirtWall(inside)
	Props.mouseHole(inside, CFrame.new(-29.26, F, -24) * FACE_EAST)
	photoBoard(inside, CFrame.new(23.5, F, 4.6) * yaw(100))
	plushBin(inside, CFrame.new(12.6, F, 5.4))
	cheeseFridge(inside, CFrame.new(15, F, -28.2) * FACE_SOUTH)
	hangingSign(inside, Vector3.new(0, F + 12.2, -9.5), top)

	local mat =
		box(inside, "WelcomeMat", Vector3.new(8, 0.08, 3.6), CFrame.new(0, F + 0.04, 7), C.RedDark, DECOR)
	Build.text(mat, Enum.NormalId.Top, "WELCOME, CHEESE FANS", { color = C.Cheese, pixelsPerStud = 30 })

	-- Doorways to the Stinky Room (north) and the Hall (east)
	local toStinky = Layout.Doors.GiftToStinky
	Props.fireShutter(
		inside,
		CFrame.new(toStinky.x, F + toStinky.height + 0.7, -29.5) * FACE_SOUTH,
		toStinky.width
	)
	Props.wallSign(
		inside,
		CFrame.new(toStinky.x, F + toStinky.height + 3.2, -29.5) * FACE_SOUTH,
		Vector2.new(7, 1.4),
		"STINKY ROOM  ~ hold your nose ~",
		Color3.fromRGB(110, 140, 70),
		C.White
	)
	local toHall = Layout.Doors.GiftToHall
	Props.wallSign(
		inside,
		CFrame.new(29.5, F + toHall.height + 1.6, toHall.z) * FACE_WEST,
		Vector2.new(8, 1.4),
		"HALL OF CHEESES  →",
		C.Navy,
		C.Cheese
	)
	Props.fireShutter(
		inside,
		CFrame.new(0, F + Layout.Doors.GiftFront.height + 0.7, 9.5),
		Layout.Doors.GiftFront.width
	)

	-- Wall lamps
	for _, z in { -22, -8, 4 } do
		Props.sconce(inside, CFrame.new(-29.42, F + 9, z) * FACE_EAST)
	end
	for _, z in { -26, 4 } do
		Props.sconce(inside, CFrame.new(29.42, F + 9, z) * FACE_WEST)
	end
	for _, x in { -6, 16 } do
		Props.sconce(inside, CFrame.new(x, F + 9, -29.42) * FACE_SOUTH)
	end

	-- Ceiling panel lights
	for _, x in { -15, 0, 15 } do
		for _, z in { -22, -9, 3 } do
			box(
				inside,
				"PanelTrim",
				Vector3.new(4.6, 0.12, 2.6),
				CFrame.new(x, top - 0.06, z),
				C.Chrome,
				DECOR
			)
			local panel =
				box(inside, "LightPanel", Vector3.new(4, 0.14, 2), CFrame.new(x, top - 0.1, z), C.WarmLight, {
					decor = true,
					Material = Enum.Material.Neon,
				})
			if x == 0 or z == -9 then
				local light = Instance.new("SurfaceLight")
				light.Face = Enum.NormalId.Bottom
				light.Color = C.WarmLight
				light.Range = 20
				light.Angle = 120
				light.Brightness = 0.9
				light.Parent = panel
			end
		end
	end

	-- Posters with cheese puns
	Props.poster(
		inside,
		CFrame.new(-29.4, F + 8.5, -15) * FACE_EAST,
		Vector2.new(5, 6.5),
		"BRIE-LIEVE\nIN YOURSELF",
		C.Sky,
		C.White
	)
	Props.poster(
		inside,
		CFrame.new(29.4, F + 8.5, -19) * FACE_WEST,
		Vector2.new(5, 6.5),
		"STAY\nGOUDA",
		C.Purple,
		C.Cheese
	)
	Props.poster(
		inside,
		CFrame.new(-1, F + 9.5, -29.4) * FACE_SOUTH,
		Vector2.new(7, 4.5),
		"CHEESE OF THE MONTH:\nGOUDA",
		C.Cheese,
		C.RedDark
	)
	Props.poster(
		inside,
		CFrame.new(22, F + 10.5, -29.4) * FACE_SOUTH,
		Vector2.new(6, 4.5),
		"NO TOUCHING\nTHE GOUDA!",
		C.Red,
		C.White
	)
	Props.poster(inside, CFrame.new(-18, F + 12.5, 9.4), Vector2.new(6, 2.4), "GOUDA BYE!", C.Teal, C.Cheese)
	return shop
end

return GiftShop
