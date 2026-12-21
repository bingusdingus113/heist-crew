--!strict
-- Detailed props for the test level, built from parts.
-- Every builder takes a parent and a CFrame at floor level (the bottom centre of the prop),
-- facing -Z (Roblox "forward"). Turn the CFrame to turn the prop.

local Build = require(script.Parent.Build)

local C = Build.Palette
local box, wedge, cyl, ball, post = Build.box, Build.wedge, Build.cylinder, Build.ball, Build.post
local ALONG_Z = Build.ALONG_Z
local DECOR = { decor = true }

local Props = {}

local function at(base: CFrame, x: number, y: number, z: number): CFrame
	return base * CFrame.new(x, y, z)
end

---------------------------------------------------------------------------
-- Getaway van: a chunky cartoon delivery van with a cheese on the roof.
-- About 16 long, 7.6 wide, 9.5 tall. Front faces -Z.
---------------------------------------------------------------------------
function Props.van(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "GetawayVan")

	-- Underbody and wheels
	box(m, "Underbody", Vector3.new(6.4, 0.8, 14.6), at(base, 0, 1.4, 0.3), C.Black)
	for _, z in { -4.9, 4.9 } do
		for _, side in { -1, 1 } do
			local hub = at(base, side * 3.3, 1.65, z)
			cyl(m, "WheelArch", 0.4, 4, at(base, side * 3.42, 1.9, z), C.Black, DECOR)
			cyl(m, "Tyre", 1.15, 3.3, hub, C.Black)
			cyl(m, "Rim", 1.2, 1.9, hub, C.Chrome, DECOR)
			cyl(m, "HubCap", 1.26, 0.8, hub, C.Steel, DECOR)
		end
	end

	-- Body: cargo box, cab, hood and windscreen
	local body = box(m, "CargoBody", Vector3.new(7, 6.1, 10.6), at(base, 0, 4.55, 2.8), C.Ivory)
	box(m, "RoofCap", Vector3.new(6.6, 0.35, 10.2), at(base, 0, 7.75, 2.8), C.Ivory)
	box(m, "CabLower", Vector3.new(7, 3.1, 4.2), at(base, 0, 3.05, -4.6), C.Ivory)
	box(m, "Cabin", Vector3.new(7, 2.7, 2), at(base, 0, 5.95, -3.5), C.Ivory)
	wedge(m, "Hood", Vector3.new(7, 0.6, 1.7), at(base, 0, 4.9, -5.85), C.Ivory)
	wedge(m, "WindscreenFrame", Vector3.new(7, 2.7, 1.6), at(base, 0, 5.95, -5.3), C.Ivory)
	do
		-- glass laid on the windscreen slope
		local bottom = Vector3.new(0, 4.6, -6.1)
		local top = Vector3.new(0, 7.3, -4.5)
		local mid = (bottom + top) / 2
		local up = (top - bottom).Unit
		local normal = Vector3.xAxis:Cross(up) * -1
		local cf = base * CFrame.fromMatrix(mid + normal * 0.06, Vector3.xAxis, up)
		box(m, "Windscreen", Vector3.new(6.2, (top - bottom).Magnitude * 0.82, 0.1), cf, C.Glass, {
			decor = true,
			Material = Enum.Material.Glass,
			Reflectance = 0.15,
		})
	end

	-- Side details (both sides)
	for _, side in { -1, 1 } do
		local x = side * 3.53
		box(m, "SideWindow", Vector3.new(0.08, 1.9, 1.7), at(base, x, 6.05, -3.5), C.Glass, {
			decor = true,
			Material = Enum.Material.Glass,
			Reflectance = 0.15,
		})
		box(m, "DoorLineFront", Vector3.new(0.06, 5.1, 0.08), at(base, x, 4.7, -5.75), C.Charcoal, DECOR)
		box(m, "DoorLineBack", Vector3.new(0.06, 5.1, 0.08), at(base, x, 4.7, -2.45), C.Charcoal, DECOR)
		box(
			m,
			"DoorHandle",
			Vector3.new(0.12, 0.25, 0.7),
			at(base, x + side * 0.04, 4.6, -3.0),
			C.Chrome,
			DECOR
		)
		box(m, "Stripe", Vector3.new(0.06, 0.9, 15.4), at(base, x, 3.3, 0.2), C.Red, DECOR)
		box(m, "Pinstripe", Vector3.new(0.06, 0.2, 15.4), at(base, x, 3.95, 0.2), C.Stripe, DECOR)
		box(m, "Skirt", Vector3.new(0.1, 0.5, 15), at(base, side * 3.48, 1.73, 0.3), C.Charcoal, DECOR)
		-- mirror on a little arm
		box(m, "MirrorArm", Vector3.new(0.7, 0.15, 0.15), at(base, side * 3.85, 5.3, -4.7), C.Charcoal, DECOR)
		box(m, "Mirror", Vector3.new(0.3, 1.1, 0.7), at(base, side * 4.25, 5.4, -4.7), C.Charcoal, DECOR)
		-- side lettering
		local panel = box(m, "SignPanel", Vector3.new(0.05, 3, 8.6), at(base, x, 5.75, 2.9), C.Ivory, DECOR)
		Build.text(
			panel,
			if side > 0 then Enum.NormalId.Right else Enum.NormalId.Left,
			"TOTALLY LEGIT\nCHEESE DELIVERY",
			{
				color = C.RedDark,
				pixelsPerStud = 40,
			}
		)
	end

	-- Front: grille, headlights, bumper, plate
	box(m, "Grille", Vector3.new(3.4, 1.4, 0.2), at(base, 0, 3.0, -6.75), C.Charcoal, DECOR)
	for i = -1, 1 do
		box(m, "GrilleBar", Vector3.new(3.2, 0.14, 0.1), at(base, 0, 3.0 + i * 0.4, -6.88), C.Chrome, DECOR)
	end
	for _, side in { -1, 1 } do
		local light = at(base, side * 2.6, 3.1, -6.72) * ALONG_Z
		cyl(m, "HeadlightRim", 0.2, 1.5, light, C.Chrome, DECOR)
		local lamp = cyl(m, "Headlight", 0.3, 1.15, light * CFrame.new(-0.08, 0, 0), C.WarmLight, {
			decor = true,
			Material = Enum.Material.Neon,
		})
		Build.spotLight(lamp, Enum.NormalId.Left, C.WarmLight, 24, 50, 1.2)
		box(m, "Indicator", Vector3.new(0.6, 0.3, 0.1), at(base, side * 2.6, 2.1, -6.75), C.Orange, {
			decor = true,
			Material = Enum.Material.Neon,
		})
	end
	box(m, "FrontBumper", Vector3.new(7.4, 0.8, 0.7), at(base, 0, 1.8, -6.95), C.Charcoal)
	local frontPlate =
		box(m, "FrontPlate", Vector3.new(2, 0.5, 0.06), at(base, 0, 1.8, -7.33), C.White, DECOR)
	Build.text(frontPlate, Enum.NormalId.Front, "GOUDA 1", { color = C.Navy, font = Enum.Font.GothamBlack })

	-- Rear: doors, lights, bumper, plate
	box(m, "RearDoorSplit", Vector3.new(0.08, 5.6, 0.06), at(base, 0, 4.6, 8.12), C.Charcoal, DECOR)
	for _, side in { -1, 1 } do
		box(m, "RearHandle", Vector3.new(0.15, 0.8, 0.12), at(base, side * 0.4, 4.4, 8.15), C.Chrome, DECOR)
		box(m, "RearWindow", Vector3.new(2.4, 1.6, 0.06), at(base, side * 1.75, 6.3, 8.12), C.Glass, {
			decor = true,
			Material = Enum.Material.Glass,
		})
		box(m, "TailLight", Vector3.new(0.6, 1.5, 0.12), at(base, side * 3.05, 3.4, 8.12), C.Red, {
			decor = true,
			Material = Enum.Material.Neon,
		})
	end
	box(m, "RearBumper", Vector3.new(7.4, 0.8, 0.7), at(base, 0, 1.8, 8.25), C.Charcoal)
	local rearPlate = box(m, "RearPlate", Vector3.new(2, 0.5, 0.06), at(base, 0, 1.8, 8.63), C.White, DECOR)
	Build.text(rearPlate, Enum.NormalId.Back, "GOUDA 1", { color = C.Navy, font = Enum.Font.GothamBlack })

	-- Roof rack and the mascot: a giant cheese wedge
	for _, side in { -1, 1 } do
		box(m, "RackRail", Vector3.new(0.2, 0.2, 8.4), at(base, side * 2.6, 8.15, 2.8), C.Charcoal, DECOR)
	end
	for _, z in { -0.8, 2.8, 6.4 } do
		box(m, "RackBar", Vector3.new(5.4, 0.2, 0.2), at(base, 0, 8.15, z), C.Charcoal, DECOR)
	end
	local cheeseCf = at(base, 0, 9.3, 2.8) * CFrame.Angles(0, math.rad(90), 0)
	wedge(m, "RoofCheese", Vector3.new(2.2, 2.2, 4.6), cheeseCf, C.Cheese, DECOR)
	for _, hole in
		{
			Vector3.new(1.12, -0.4, -0.6),
			Vector3.new(1.12, 0.3, 0.9),
			Vector3.new(-1.12, -0.5, 0.4),
			Vector3.new(-1.12, 0.2, -1.2),
		}
	do
		ball(m, "CheeseHole", 0.6, cheeseCf * CFrame.new(hole), C.Rind, DECOR)
	end

	m.PrimaryPart = body
	return m
end

---------------------------------------------------------------------------
-- Gift shop gondola: a double-sided display shelf full of cheesy souvenirs.
-- 12 long (X), 3.4 deep, about 7.6 tall with its header sign.
---------------------------------------------------------------------------
function Props.shelf(parent: Instance, base: CFrame, title: string, seed: number): Model
	local m = Build.model(parent, "GiftShelf")
	local rng = Random.new(seed)

	local plinth = box(m, "Plinth", Vector3.new(11.8, 0.7, 3.2), at(base, 0, 0.35, 0), C.TealDark)
	for _, x in { -5.85, 5.85 } do
		box(m, "Upright", Vector3.new(0.3, 6.2, 3.4), at(base, x, 3.1, 0), C.Teal)
		box(m, "UprightCap", Vector3.new(0.5, 0.25, 3.6), at(base, x, 6.3, 0), C.TealDark)
	end
	box(m, "BackPanel", Vector3.new(11.4, 5.5, 0.25), at(base, 0, 3.45, 0), C.Teal)
	for _, y in { 2.0, 3.7, 5.4 } do
		box(m, "Board", Vector3.new(11.4, 0.2, 3.2), at(base, 0, y, 0), C.Cream)
		for _, z in { -1.62, 1.62 } do
			box(m, "PriceStrip", Vector3.new(11.4, 0.3, 0.06), at(base, 0, y - 0.05, z), C.White, DECOR)
		end
	end

	-- Header sign on a short stalk
	box(m, "SignStalk", Vector3.new(0.25, 0.8, 0.25), at(base, 0, 6.6, 0), C.TealDark, DECOR)
	local sign = box(m, "Sign", Vector3.new(6, 1.3, 0.3), at(base, 0, 7.5, 0), C.Cheese, DECOR)
	box(m, "SignTrim", Vector3.new(6.3, 1.6, 0.2), at(base, 0, 7.5, 0), C.RedDark, DECOR)
	for _, face in { Enum.NormalId.Front, Enum.NormalId.Back } do
		Build.text(sign, face, title, { color = C.RedDark })
	end

	-- Products on both sides of every shelf
	local productColors = { C.Red, C.Sky, C.Purple, C.Pink, C.Orange, C.Leaf }
	for _, y in { 0.7, 2.1, 3.8, 5.5 } do
		if y == 0.7 then
			continue -- the plinth itself stays clear, like a real kick plate
		end
		for _, side in { -1, 1 } do
			for i = -2, 2 do
				local x = i * 2.15 + rng:NextNumber(-0.2, 0.2)
				local z = side * 0.85
				local spot = at(base, x, y + 0.1, z)
				local kind = (i + side * 3 + math.floor(y)) % 4
				if kind == 0 then
					-- cheese wedge
					wedge(
						m,
						"CheeseWedge",
						Vector3.new(1.3, 0.9, 1.3),
						spot
							* CFrame.new(0, 0.45, 0)
							* CFrame.Angles(0, math.rad(rng:NextNumber(-30, 30) + 90), 0),
						C.Cheese,
						DECOR
					)
				elseif kind == 1 then
					-- jar of cheese spread with a red lid and a label
					post(m, "Jar", 1.0, 0.8, spot, C.CheeseLight, DECOR)
					post(m, "JarLid", 0.25, 0.85, spot * CFrame.new(0, 1.0, 0), C.Red, DECOR)
					post(m, "JarLabel", 0.4, 0.82, spot * CFrame.new(0, 0.3, 0), C.White, DECOR)
				elseif kind == 2 then
					-- gift box with a ribbon
					local colour = productColors[rng:NextInteger(1, #productColors)]
					local h = rng:NextNumber(0.8, 1.3)
					box(m, "GiftBox", Vector3.new(1.1, h, 0.9), spot * CFrame.new(0, h / 2, 0), colour, DECOR)
					box(
						m,
						"Ribbon",
						Vector3.new(0.18, h + 0.04, 0.94),
						spot * CFrame.new(0, h / 2, 0),
						C.Cheese,
						DECOR
					)
				else
					-- stack of mini cheese wheels
					for n = 0, 2 do
						post(
							m,
							"MiniWheel",
							0.32,
							1.0 - n * 0.12,
							spot * CFrame.new(0, n * 0.34, 0),
							if n % 2 == 0 then C.Wax else C.Cheese,
							DECOR
						)
					end
				end
			end
		end
	end

	m.PrimaryPart = plinth
	return m
end

---------------------------------------------------------------------------
-- Shop counter with a till, a bell and Gary's sandwich. Front faces -Z.
---------------------------------------------------------------------------
function Props.counter(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "ShopCounter")
	local body = box(
		m,
		"Body",
		Vector3.new(14, 2.9, 3),
		at(base, 0, 1.95, 0),
		C.Wood,
		{ Material = Enum.Material.WoodPlanks }
	)
	box(m, "Kick", Vector3.new(13.6, 0.5, 2.7), at(base, 0, 0.25, 0.1), C.Black)
	box(m, "Top", Vector3.new(14.6, 0.4, 3.6), at(base, 0, 3.6, 0), C.WoodDark)
	for i = -1, 1 do
		box(m, "Panel", Vector3.new(3.8, 1.9, 0.1), at(base, i * 4.4, 1.95, -1.52), C.WoodLight, DECOR)
		box(m, "PanelInset", Vector3.new(3.2, 1.4, 0.1), at(base, i * 4.4, 1.95, -1.56), C.Wood, DECOR)
	end
	local front = box(m, "FrontSign", Vector3.new(4, 0.8, 0.1), at(base, 0, 2.95, -1.6), C.Cheese, DECOR)
	Build.text(front, Enum.NormalId.Front, "PAY HERE", { color = C.RedDark })

	-- Till
	local till = at(base, 3.5, 3.8, 0.3)
	box(m, "TillBase", Vector3.new(2.4, 0.7, 2), till * CFrame.new(0, 0.35, 0), C.Charcoal)
	box(m, "TillDrawer", Vector3.new(2.2, 0.3, 0.1), till * CFrame.new(0, 0.3, -1.02), C.Steel, DECOR)
	wedge(
		m,
		"TillKeys",
		Vector3.new(2.2, 0.5, 1.2),
		till * CFrame.new(0, 0.95, 0.2) * CFrame.Angles(0, math.pi, 0),
		C.Steel,
		DECOR
	)
	box(m, "TillNeck", Vector3.new(0.3, 0.8, 0.3), till * CFrame.new(0, 1.3, 0.7), C.Charcoal, DECOR)
	local screen =
		box(m, "TillScreen", Vector3.new(1.6, 0.8, 0.15), till * CFrame.new(0, 1.9, 0.7), C.Black, DECOR)
	Build.text(
		screen,
		Enum.NormalId.Front,
		"$0.00",
		{ color = Color3.fromRGB(120, 255, 140), font = Enum.Font.RobotoMono }
	)

	-- Bell
	local bell = at(base, 0.8, 3.8, -0.4)
	post(m, "BellBase", 0.15, 0.9, bell, C.Black, DECOR)
	ball(m, "Bell", 0.7, bell * CFrame.new(0, 0.35, 0), C.Brass, { decor = true, Reflectance = 0.2 })

	-- Gary's sandwich on a plate
	local plate = at(base, -3.5, 3.8, 0)
	post(m, "Plate", 0.1, 2.2, plate, C.White, DECOR)
	local layers = {
		{ "BreadBottom", 0.25, C.WoodLight },
		{ "Lettuce", 0.1, C.LeafLight },
		{ "Cheese", 0.12, C.Cheese },
		{ "Tomato", 0.12, C.Red },
		{ "BreadTop", 0.3, C.WoodLight },
	}
	local y = 0.1
	for index, layer in layers do
		local name, h, colour = layer[1] :: string, layer[2] :: number, layer[3] :: Color3
		local width = if name == "Lettuce" or name == "Cheese" then 1.6 else 1.45
		box(
			m,
			name,
			Vector3.new(width, h, 1.1),
			plate * CFrame.new(0, y + h / 2, 0) * CFrame.Angles(0, math.rad(index * 4), 0),
			colour,
			DECOR
		)
		y += h
	end

	-- Stool behind the counter
	local stool = at(base, -1, 0, 3)
	for _, offset in
		{
			Vector3.new(-0.6, 0, -0.6),
			Vector3.new(0.6, 0, -0.6),
			Vector3.new(-0.6, 0, 0.6),
			Vector3.new(0.6, 0, 0.6),
		}
	do
		post(m, "StoolLeg", 3, 0.2, stool * CFrame.new(offset), C.Charcoal, DECOR)
	end
	post(m, "StoolSeat", 0.35, 2, stool * CFrame.new(0, 3, 0), C.Red)

	m.PrimaryPart = body
	return m
end

---------------------------------------------------------------------------
-- Cheese wheel on a marble plinth behind velvet ropes, with a brass plaque.
---------------------------------------------------------------------------
function Props.cheeseDisplay(parent: Instance, base: CFrame, plaque: string): Model
	local m = Build.model(parent, "CheeseDisplay")
	local plinth = box(m, "Plinth", Vector3.new(4.4, 3, 4.4), at(base, 0, 1.5, 0), C.Ivory)
	box(m, "PlinthBase", Vector3.new(5, 0.5, 5), at(base, 0, 0.25, 0), C.ConcreteLight)
	box(m, "PlinthTop", Vector3.new(4.9, 0.3, 4.9), at(base, 0, 3.15, 0), C.ConcreteLight)
	local brass = box(
		m,
		"Plaque",
		Vector3.new(2.6, 0.8, 0.08),
		at(base, 0, 2.1, -2.24),
		C.Brass,
		{ decor = true, Reflectance = 0.15 }
	)
	Build.text(brass, Enum.NormalId.Front, plaque, { color = C.Black, font = Enum.Font.Merriweather })

	-- the wheel stands on its edge facing the visitor, in a little wooden cradle
	box(m, "Cradle", Vector3.new(3, 0.4, 1.6), at(base, 0, 3.5, 0), C.WoodDark)
	for _, x in { -1.3, 1.3 } do
		box(m, "CradleArm", Vector3.new(0.4, 1.1, 1.6), at(base, x, 4.1, 0), C.WoodDark, DECOR)
	end
	local wheel = at(base, 0, 5.4, 0) * ALONG_Z
	cyl(m, "Rind", 1.8, 3.9, wheel, C.Rind)
	cyl(m, "Face", 1.86, 3.4, wheel, C.Cheese, DECOR)
	cyl(m, "Label", 1.9, 1.3, wheel, C.Wax, DECOR)

	-- rope posts and velvet ropes
	local corners = {
		Vector3.new(-3.6, 0, -3.6),
		Vector3.new(3.6, 0, -3.6),
		Vector3.new(3.6, 0, 3.6),
		Vector3.new(-3.6, 0, 3.6),
	}
	for i, corner in corners do
		local p = at(base, corner.X, 0, corner.Z)
		post(m, "PostFoot", 0.2, 1.1, p, C.Brass, { Reflectance = 0.15 })
		post(m, "Post", 3, 0.3, p, C.Brass, { Reflectance = 0.15 })
		ball(m, "PostTop", 0.55, p * CFrame.new(0, 3.1, 0), C.Brass, { decor = true, Reflectance = 0.15 })
		local nextCorner = corners[i % #corners + 1]
		if i ~= 4 then -- leave the back open
			local a = (base * CFrame.new(corner.X, 2.6, corner.Z)).Position
			local b = (base * CFrame.new(nextCorner.X, 2.6, nextCorner.Z)).Position
			cyl(
				m,
				"Rope",
				(b - a).Magnitude - 0.3,
				0.22,
				CFrame.lookAt((a + b) / 2, b) * ALONG_Z,
				C.RedDark,
				DECOR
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
	local cabinet = box(m, "Cabinet", Vector3.new(4, 3.4, 4), at(base, 0, 1.7, 0), C.Red)
	box(m, "CabinetTrim", Vector3.new(4.1, 0.25, 4.1), at(base, 0, 3.3, 0), C.Cheese)
	box(m, "Chute", Vector3.new(1.3, 1.1, 0.1), at(base, 1.1, 1.0, -2.02), C.Black, DECOR)
	box(m, "Panel", Vector3.new(3.2, 0.9, 0.6), at(base, 0, 3.0, -2.2), C.RedDark)
	post(m, "Joystick", 0.7, 0.15, at(base, -0.8, 3.45, -2.2), C.Charcoal, DECOR)
	ball(m, "JoystickBall", 0.45, at(base, -0.8, 4.2, -2.2), C.Cheese, DECOR)
	post(
		m,
		"Button",
		0.2,
		0.5,
		at(base, 0.7, 3.45, -2.2),
		C.Sky,
		{ decor = true, Material = Enum.Material.Neon }
	)

	-- glass box with corner posts
	for _, corner in
		{
			Vector3.new(-1.85, 0, -1.85),
			Vector3.new(1.85, 0, -1.85),
			Vector3.new(1.85, 0, 1.85),
			Vector3.new(-1.85, 0, 1.85),
		}
	do
		box(m, "GlassPost", Vector3.new(0.3, 4.2, 0.3), at(base, corner.X, 5.5, corner.Z), C.Cheese)
	end
	local glassProps = { Material = Enum.Material.Glass, Transparency = 0.55, Reflectance = 0.1 }
	box(m, "GlassFront", Vector3.new(3.5, 4.2, 0.1), at(base, 0, 5.5, -1.85), C.Glass, glassProps)
	box(m, "GlassBack", Vector3.new(3.5, 4.2, 0.1), at(base, 0, 5.5, 1.85), C.Glass, glassProps)
	box(m, "GlassLeft", Vector3.new(0.1, 4.2, 3.5), at(base, -1.85, 5.5, 0), C.Glass, glassProps)
	box(m, "GlassRight", Vector3.new(0.1, 4.2, 3.5), at(base, 1.85, 5.5, 0), C.Glass, glassProps)

	-- prize balls piled inside
	local rng = Random.new(7)
	local colours = { C.Pink, C.Sky, C.Cheese, C.Purple, C.Leaf, C.Orange }
	for i = 1, 16 do
		local x = rng:NextNumber(-1.3, 1.3)
		local z = rng:NextNumber(-1.3, 1.3)
		local yy = 3.85 + (if i > 9 then 0.7 else 0) + rng:NextNumber(0, 0.15)
		ball(
			m,
			"PrizeBall",
			rng:NextNumber(0.75, 0.95),
			at(base, x, yy, z),
			colours[rng:NextInteger(1, #colours)],
			DECOR
		)
	end

	-- the claw, dangling
	box(m, "ClawRail", Vector3.new(3.4, 0.15, 0.15), at(base, 0, 7.45, 0.3), C.Steel, DECOR)
	box(m, "ClawCable", Vector3.new(0.06, 1.3, 0.06), at(base, 0.5, 6.8, 0.3), C.Charcoal, DECOR)
	ball(m, "ClawHub", 0.45, at(base, 0.5, 6.1, 0.3), C.Steel, DECOR)
	for i = 0, 2 do
		local angle = math.rad(i * 120)
		box(
			m,
			"ClawProng",
			Vector3.new(0.12, 0.8, 0.12),
			at(base, 0.5, 5.75, 0.3)
				* CFrame.Angles(0, angle, 0)
				* CFrame.new(0, 0, 0.25)
				* CFrame.Angles(math.rad(25), 0, 0),
			C.Steel,
			DECOR
		)
	end

	-- header with lights
	local header = box(m, "Header", Vector3.new(4.2, 1.3, 4.2), at(base, 0, 8.25, 0), C.Red)
	Build.text(header, Enum.NormalId.Front, "CLAW-SOME!", { color = C.Cheese, stroke = C.RedDark })
	box(
		m,
		"HeaderGlow",
		Vector3.new(4.3, 0.15, 4.3),
		at(base, 0, 7.6, 0),
		C.Pink,
		{ decor = true, Material = Enum.Material.Neon }
	)
	Build.pointLight(header, C.Pink, 10, 0.8)

	-- taped-on sign
	local sorry = box(
		m,
		"OutOfOrder",
		Vector3.new(1.8, 1, 0.05),
		at(base, 0, 5.2, -1.92) * CFrame.Angles(0, 0, math.rad(-6)),
		C.White,
		DECOR
	)
	Build.text(
		sorry,
		Enum.NormalId.Front,
		"OUT OF ORDER\n(it bites)",
		{ color = C.Red, font = Enum.Font.PermanentMarker }
	)

	m.PrimaryPart = cabinet
	return m
end

---------------------------------------------------------------------------
-- Small props
---------------------------------------------------------------------------
function Props.crate(parent: Instance, base: CFrame, size: number, stencil: string?): Model
	local m = Build.model(parent, "Crate")
	local s = size
	local core = box(
		m,
		"Core",
		Vector3.new(s - 0.1, s - 0.1, s - 0.1),
		at(base, 0, s / 2, 0),
		C.WoodLight,
		{ Material = Enum.Material.WoodPlanks }
	)
	local t = 0.32
	for _, x in { -1, 1 } do
		for _, z in { -1, 1 } do
			box(m, "Corner", Vector3.new(t, s, t), at(base, x * (s - t) / 2, s / 2, z * (s - t) / 2), C.Wood)
		end
	end
	for _, y in { t / 2, s - t / 2 } do
		for _, z in { -1, 1 } do
			box(m, "Rail", Vector3.new(s, t, t), at(base, 0, y, z * (s - t) / 2), C.Wood)
		end
		for _, x in { -1, 1 } do
			box(m, "Rail", Vector3.new(t, t, s), at(base, x * (s - t) / 2, y, 0), C.Wood)
		end
	end
	-- diagonal brace on the front
	local diag = math.sqrt(2) * (s - 2 * t)
	box(
		m,
		"Brace",
		Vector3.new(diag, t, 0.1),
		at(base, 0, s / 2, -s / 2 + 0.02) * CFrame.Angles(0, 0, math.rad(45)),
		C.Wood,
		DECOR
	)
	if stencil then
		local face = box(
			m,
			"Stencil",
			Vector3.new(s * 0.7, s * 0.35, 0.05),
			at(base, 0, s * 0.72, s / 2 - 0.02),
			C.WoodLight,
			DECOR
		)
		Build.text(face, Enum.NormalId.Back, stencil, { color = C.WoodDark, font = Enum.Font.Arcade })
	end
	m.PrimaryPart = core
	return m
end

function Props.pallet(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "Pallet")
	for _, x in { -1.8, 0, 1.8 } do
		box(m, "Runner", Vector3.new(0.5, 0.45, 4.4), at(base, x, 0.225, 0), C.Wood)
	end
	for i = -3, 3 do
		box(m, "Slat", Vector3.new(4.4, 0.15, 0.5), at(base, 0, 0.53, i * 0.65), C.WoodLight, DECOR)
	end
	return m
end

function Props.cone(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "TrafficCone")
	box(m, "Foot", Vector3.new(1.6, 0.2, 1.6), at(base, 0, 0.1, 0), C.Orange)
	local sizes = { 1.15, 1.0, 0.85, 0.7, 0.55, 0.4 }
	for i, d in sizes do
		post(
			m,
			"Ring",
			0.4,
			d,
			at(base, 0, 0.2 + (i - 1) * 0.4, 0),
			if i == 3 or i == 4 then C.White else C.Orange,
			if i == 1 then nil else DECOR
		)
	end
	return m
end

function Props.bollard(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "Bollard")
	post(m, "Body", 3, 1, base, C.Stripe)
	post(m, "Band", 0.4, 1.04, base * CFrame.new(0, 2.1, 0), C.Black, DECOR)
	ball(m, "Cap", 1, base * CFrame.new(0, 3, 0), C.Stripe, DECOR)
	return m
end

function Props.lampPost(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "LampPost")
	post(m, "Foot", 0.8, 1.6, base, C.Charcoal)
	post(m, "Pole", 15, 0.6, base, C.Charcoal)
	box(m, "Arm", Vector3.new(0.4, 0.4, 3.4), at(base, 0, 14.6, -1.5), C.Charcoal, DECOR)
	box(m, "Head", Vector3.new(1.8, 0.7, 2.4), at(base, 0, 14.6, -3.4), C.Charcoal, DECOR)
	local lamp = box(m, "Lamp", Vector3.new(1.5, 0.15, 2.1), at(base, 0, 14.2, -3.4), C.WarmLight, {
		decor = true,
		Material = Enum.Material.Neon,
	})
	Build.spotLight(lamp, Enum.NormalId.Bottom, C.WarmLight, 34, 100, 2.2)
	return m
end

function Props.tree(parent: Instance, base: CFrame, seed: number): Model
	local m = Build.model(parent, "Tree")
	local rng = Random.new(seed)
	local height = rng:NextNumber(7, 10)
	post(m, "Trunk", height, 1.5, base, C.Bark)
	local greens = { C.Leaf, C.LeafDark, C.LeafLight }
	local top = base * CFrame.new(0, height, 0)
	ball(m, "Canopy", rng:NextNumber(8, 9.5), top * CFrame.new(0, 1.5, 0), greens[1])
	for i = 1, 4 do
		local angle = math.rad(i * 90 + rng:NextNumber(-25, 25))
		local offset = Vector3.new(math.cos(angle) * 3, rng:NextNumber(-0.5, 1.5), math.sin(angle) * 3)
		ball(
			m,
			"Canopy",
			rng:NextNumber(5, 6.5),
			top * CFrame.new(offset),
			greens[rng:NextInteger(1, 3)],
			DECOR
		)
	end
	ball(m, "CanopyTop", rng:NextNumber(5, 6), top * CFrame.new(0, 5, 0), C.LeafLight, DECOR)
	return m
end

function Props.bush(parent: Instance, base: CFrame, seed: number): Model
	local m = Build.model(parent, "Bush")
	local rng = Random.new(seed)
	for i = 1, 3 do
		local d = rng:NextNumber(2.6, 3.8)
		ball(
			m,
			"Leaves",
			d,
			base * CFrame.new((i - 2) * 1.6, d * 0.35, rng:NextNumber(-0.4, 0.4)),
			if i == 2 then C.LeafDark else C.Leaf,
			if i == 2 then nil else DECOR
		)
	end
	return m
end

function Props.plant(parent: Instance, base: CFrame): Model
	local m = Build.model(parent, "PottedPlant")
	post(m, "Pot", 2, 2, base, C.Brick)
	post(m, "PotRim", 0.35, 2.3, base * CFrame.new(0, 1.9, 0), C.BrickDark, DECOR)
	post(m, "Soil", 0.1, 1.9, base * CFrame.new(0, 2.0, 0), C.Bark, DECOR)
	ball(m, "Leaves", 2.6, base * CFrame.new(0, 3.3, 0), C.Leaf, DECOR)
	ball(m, "Leaves", 1.8, base * CFrame.new(0.7, 4.1, 0.2), C.LeafLight, DECOR)
	ball(m, "Leaves", 1.7, base * CFrame.new(-0.6, 3.9, -0.4), C.LeafDark, DECOR)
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
