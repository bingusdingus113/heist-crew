--!strict
-- 2. Gift Shop. Gary's room: shelves of cheesy souvenirs, the counter he guards (with the
-- fuse box behind it), the broken claw machine and the doors to the Hall and the Stinky Room.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)

-- the shop's face on the loading dock (tools/sculpt/props_facade.py) and its fittings
-- (tools/sculpt/props_shop2.py)
local Meshes = {
	GlassDoorLeaf = require(World.Meshes.GlassDoorLeaf) :: MeshKit.ModelData,
	GlassDoorLeafMirror = require(World.Meshes.GlassDoorLeafMirror) :: MeshKit.ModelData,
	GiftShopSign = require(World.Meshes.GiftShopSign) :: MeshKit.ModelData,
	CeilingPanel = require(World.Meshes.CeilingPanel) :: MeshKit.ModelData,
	CheeseFridge = require(World.Meshes.CheeseFridge) :: MeshKit.ModelData,
	FuseBox = require(World.Meshes.FuseBox) :: MeshKit.ModelData,
	HangingSign = require(World.Meshes.HangingSign) :: MeshKit.ModelData,
	PhotoBoard = require(World.Meshes.PhotoBoard) :: MeshKit.ModelData,
	PlushBin = require(World.Meshes.PlushBin) :: MeshKit.ModelData,
	ShirtWall = require(World.Meshes.ShirtWall) :: MeshKit.ModelData,
}
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
-- an invisible holder for a light that glows inside a sculpted model
local GLOW = { decor = true, Transparency = 1, CastShadow = false }

local C = Build.Palette
local box, post = Build.box, Build.post
local DECOR = { decor = true }
local F = Layout.FLOOR

local GiftShop = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)
local FACE_DOWN = CFrame.Angles(math.rad(-90), 0, 0) -- a model's front (-Z) turned to face the floor

-- The fuse box Gary guards. `base` is the middle of the cabinet's back on the wall, facing -Z.
local function fuseBox(parent: Instance, base: CFrame)
	local m = Build.model(parent, "FuseBox")
	box(m, "Cabinet", Vector3.new(3, 4, 0.9), base * CFrame.new(0, 0, -0.45), C.Steel, HIDDEN)
	MeshKit.place(m, Meshes.FuseBox, base)
	local lamp = box(
		m,
		"StatusLight",
		Vector3.new(0.2, 0.2, 0.2),
		MeshKit.at(Meshes.FuseBox, "Lamp", base),
		C.White,
		GLOW
	)
	Build.pointLight(lamp, Color3.fromRGB(80, 255, 120), 4, 0.5)
	Exhibits.writeOn(m, Meshes.FuseBox, "Label", base, "MUSEUM POWER", {
		color = C.Black,
		font = Enum.Font.GothamBold,
	})
	return m
end

-- Souvenir T-shirts on hangers on a slatwall on the west wall, under a sign.
local function shirtWall(parent: Instance)
	local m = Build.model(parent, "ShirtWall")
	local base = CFrame.new(-29.5, F + 7.4, -1.9) * FACE_EAST
	MeshKit.place(m, Meshes.ShirtWall, base)
	Exhibits.writeOn(m, Meshes.ShirtWall, "Header", base, "T-SHIRTS · 2 FOR 1 · (OR 1 FOR 2)", {
		color = C.Cheese,
		font = Enum.Font.GothamBlack,
	})
	-- the white, navy and cheese-yellow shirts, south to north
	local prints = {
		{ text = "I ❤️\nCHEESE", ink = C.Red },
		{ text = "GOUDA\nVIBES\nONLY", ink = C.Cheese },
		{ text = "BRIE-ZY\nDOES IT", ink = C.Navy },
	}
	for k, shirt in prints do
		Exhibits.writeOn(m, Meshes.ShirtWall, "Print" .. k, base, shirt.text, {
			color = shirt.ink,
			font = Enum.Font.GothamBlack,
		})
	end
	return m
end

-- A stand-in board: a cartoon cheese with a hole to put your face through.
local function photoBoard(parent: Instance, base: CFrame)
	local m = Build.model(parent, "PhotoBoard")
	-- invisible boards round the face hole, so you can still stick your head through it
	for _, piece in
		{
			{ Vector3.new(5, 4.23, 0.28), Vector3.new(0, 2.115, 0.14) },
			{ Vector3.new(1.65, 1.44, 0.28), Vector3.new(-1.675, 4.95, 0.14) },
			{ Vector3.new(1.65, 1.44, 0.28), Vector3.new(1.675, 4.95, 0.14) },
			{ Vector3.new(5, 2.53, 0.28), Vector3.new(0, 6.935, 0.14) },
		}
	do
		box(m, "Board", piece[1], base * CFrame.new(piece[2]), C.Cheese, HIDDEN)
	end
	MeshKit.place(m, Meshes.PhotoBoard, base)
	Exhibits.writeOn(m, Meshes.PhotoBoard, "Banner", base, "I MET THE\nBIG CHEESE!", {
		color = C.White,
		font = Enum.Font.GothamBlack,
	})
	return m
end

-- A bin of plush Garys, with a price on a stick.
local function plushBin(parent: Instance, base: CFrame)
	local m = Build.model(parent, "PlushBin")
	post(m, "Bin", 2.2, 2.8, base, C.Red, HIDDEN)
	MeshKit.place(m, Meshes.PlushBin, base)
	for _, face in { "PriceFront", "PriceBack" } do
		Exhibits.writeOn(m, Meshes.PlushBin, face, base, "MINI GARY $5\n(softer than\nthe real one)", {
			color = C.Navy,
		})
	end
	return m
end

-- A glass-doored fridge of chilled cheese snacks. Front faces -Z.
local function cheeseFridge(parent: Instance, base: CFrame)
	local m = Build.model(parent, "CheeseFridge")
	box(m, "Body", Vector3.new(4.2, 7, 2.4), base * CFrame.new(0, 3.5, 0), C.Teal, HIDDEN)
	MeshKit.place(m, Meshes.CheeseFridge, base)
	Exhibits.writeOn(m, Meshes.CheeseFridge, "Header", base, "❄ CHILLED CHEESE ❄", {
		color = C.White,
		font = Enum.Font.GothamBlack,
	})
	local glow = box(
		m,
		"Glow",
		Vector3.new(0.2, 0.2, 0.2),
		MeshKit.at(Meshes.CheeseFridge, "Glow", base),
		C.White,
		GLOW
	)
	Build.pointLight(glow, Color3.fromRGB(210, 235, 255), 7, 0.7)
	return m
end

-- A sign hanging over the middle of the shop, a different joke on each side. The model's
-- ceiling roses sit 3.8 studs above `base`.
local function hangingSign(parent: Instance, base: CFrame)
	local m = Build.model(parent, "HangingSign")
	MeshKit.place(m, Meshes.HangingSign, base)
	Exhibits.writeOn(m, Meshes.HangingSign, "Back", base, "★ GIFT SHOP ★\nEverything 0% off!", {
		color = C.Cheese,
	})
	Exhibits.writeOn(m, Meshes.HangingSign, "Front", base, "THANK YOU FOR\nNOT STEALING", {
		color = C.Cheese,
	})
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
	hangingSign(inside, CFrame.new(0, top - 3.8, -9.5))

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
		CFrame.new(toStinky.x, F + toStinky.height + 3.9, -29.5) * FACE_SOUTH, -- above the shutter housing
		Vector2.new(7, 1.4),
		"STINKY ROOM\n~ hold your nose ~",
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

	-- Ceiling panel lights: sculpted panels, some with a light behind them
	for _, x in { -15, 0, 15 } do
		for _, z in { -22, -9, 3 } do
			MeshKit.place(inside, Meshes.CeilingPanel, CFrame.new(x, top, z) * FACE_DOWN, { shadows = false })
			if x == 0 or z == -9 then
				local panel = box(
					inside,
					"LightPanel",
					Vector3.new(4, 0.02, 2),
					CFrame.new(x, top - 0.07, z),
					C.WarmLight,
					GLOW
				)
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
		CFrame.new(-29.5, F + 8.5, -15) * FACE_EAST,
		Vector2.new(5, 6.5),
		"BRIE-LIEVE\nIN YOURSELF",
		C.Sky,
		C.White
	)
	Props.poster(
		inside,
		CFrame.new(29.5, F + 8.5, -19) * FACE_WEST,
		Vector2.new(5, 6.5),
		"STAY\nGOUDA",
		C.Purple,
		C.Cheese
	)
	Props.poster(
		inside,
		CFrame.new(-1, F + 9.5, -29.5) * FACE_SOUTH,
		Vector2.new(7, 4.5),
		"CHEESE OF THE MONTH:\nGOUDA",
		C.Cheese,
		C.RedDark
	)
	Props.poster(
		inside,
		CFrame.new(22, F + 10.5, -29.5) * FACE_SOUTH,
		Vector2.new(6, 4.5),
		"NO TOUCHING\nTHE GOUDA!",
		C.Red,
		C.White
	)
	Props.poster(inside, CFrame.new(-18, F + 12.5, 9.5), Vector2.new(6, 2.4), "GOUDA BYE!", C.Teal, C.Cheese)
	return shop
end

return GiftShop
