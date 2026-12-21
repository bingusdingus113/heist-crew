--!strict
-- 2. Gift Shop. Gary's room: shelves of cheesy souvenirs, the counter he guards (with the
-- fuse box behind it), the broken claw machine and the doors to the Hall and the Stinky Room.

local World = script.Parent.Parent
local Build = require(World.Build)
local Layout = require(World.Layout)
local Props = require(World.Props)

local C = Build.Palette
local box = Build.box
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

function GiftShop.build(parent: Instance)
	local shop = Build.model(parent, "GiftShop")
	local top = F + 16

	-- Facade: glass doors swung open, lit shop windows, awnings, signs
	local facade = Build.model(shop, "Facade")
	for _, side in { -1, 1 } do
		local leaf = CFrame.new(side * 7.6, F + 4.8, 10.75)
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
	for _, x in { -18, 18 } do
		Props.window(facade, CFrame.new(x, F + 6.8, 10.5) * FACE_SOUTH, 10, 6.5, true)
		Props.window(facade, CFrame.new(x, F + 6.8, 9.38), 10, 6.5, false)
		Props.awning(facade, CFrame.new(x, F + 12.2, 10.5) * FACE_SOUTH, 12)
	end
	Props.awning(facade, CFrame.new(0, F + 12.6, 10.5) * FACE_SOUTH, 14)
	local shopSign = box(facade, "ShopSign", Vector3.new(11, 2, 0.4), CFrame.new(0, F + 14.3, 10.8), C.Navy)
	box(facade, "ShopSignTrim", Vector3.new(11.6, 2.6, 0.3), CFrame.new(0, F + 14.3, 10.65), C.Cheese, DECOR)
	Build.text(shopSign, Enum.NormalId.Back, "GIFT SHOP", { color = C.Cheese })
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
