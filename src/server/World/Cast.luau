--!strict
-- The heist's cast, standing where they are when the heist starts: Gary behind the gift shop
-- counter with his sandwich, and his cousins Barry and Larry in the Hall (from the design doc).
-- They are still models for now. The guard AI, built later, takes their places: each model carries
-- a GuardName attribute, and one invisible box stands in for its body so players bump into it.

local Build = require(script.Parent.Build)
local Layout = require(script.Parent.Layout)

local C = Build.Palette
local box, ball, cyl, post = Build.box, Build.ball, Build.cylinder, Build.post
local DECOR = { decor = true }
local F = Layout.FLOOR

local Cast = {}

local SHIRT = Color3.fromRGB(156, 186, 224)
local TROUSERS = Color3.fromRGB(38, 46, 78)
local CAP = Color3.fromRGB(32, 40, 70)
local SHOES = Color3.fromRGB(26, 26, 30)
local BREAD = Color3.fromRGB(226, 186, 120)
local HAM = Color3.fromRGB(236, 150, 150)
local LETTUCE = Color3.fromRGB(120, 190, 80)

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end

export type Pose = "sandwich" | "flashlight" | "behindBack"

export type Guard = {
	name: string,
	skin: Color3,
	hair: Color3,
	legs: number?, -- leg length, 1 is average
	width: number?, -- shoulder width
	belly: number?, -- belly size (no wider than the shoulders), nil for none
	mustache: ("thin" | "bushy")?,
	unibrow: boolean?,
	sleepy: boolean?,
	pose: Pose,
}

-- A box from a to b (points in the guard's own frame), `width` across and `depth` deep.
local function limb(
	parent: Instance,
	name: string,
	base: CFrame,
	a: Vector3,
	b: Vector3,
	width: number,
	depth: number,
	colour: Color3
)
	local up = (b - a).Unit
	local across = up:Cross(Vector3.zAxis)
	if across.Magnitude < 0.01 then
		across = Vector3.xAxis
	end
	across = across.Unit
	local frame = CFrame.fromMatrix((a + b) / 2, across, up, across:Cross(up))
	box(parent, name, Vector3.new(width, (b - a).Magnitude, depth), base * frame, colour, DECOR)
end

-- Builds one guard standing on `base` (bottom centre, facing -Z). Their right hand is on +X.
function Cast.guard(parent: Instance, base: CFrame, g: Guard): Model
	local m = Build.model(parent, "Guard_" .. g.name)
	m:SetAttribute("GuardName", g.name)
	local legs = 2 * (g.legs or 1)
	local w = g.width or 2.1
	local hip = 0.45 + legs -- top of the legs
	local sh = hip + 2.25 -- shoulders
	local hc = sh + 1.05 -- centre of the head
	local belly = g.belly
	-- the belly sits forward so its back stays inside the torso
	local bellyY, bellyZ = hip + 0.95, if belly then 0.52 - belly / 2 else 0
	local function at(x: number, y: number, z: number): CFrame
		return base * CFrame.new(x, y, z)
	end
	-- how far forward the shirt's front is at (x, y): the torso, or the belly where it sticks out
	local function chestZ(x: number, y: number): number
		local z = -0.55
		if belly then
			local r = belly / 2
			local reach = r * r - (y - bellyY) ^ 2 - x * x
			if reach > 0 then
				z = math.min(z, bellyZ - math.sqrt(reach))
			end
		end
		return z
	end

	-- feet, legs, belt
	for _, side in { -1, 1 } do
		box(m, "Shoe", Vector3.new(0.86, 0.45, 1.36), at(side * 0.52, 0.225, -0.18), SHOES, DECOR)
		box(m, "Leg", Vector3.new(0.82, legs, 0.86), at(side * 0.52, 0.45 + legs / 2, 0), TROUSERS, DECOR)
	end
	box(m, "Belt", Vector3.new(w + 0.04, 0.32, 1.16), at(0, hip + 0.1, 0), C.Black, DECOR)
	box(m, "Buckle", Vector3.new(0.44, 0.26, 0.08), at(0, hip + 0.1, -0.6), C.Brass, DECOR)
	-- walkie-talkie on the left hip, keys on the right
	box(m, "Radio", Vector3.new(0.3, 0.62, 0.26), at(-(w / 2 + 0.15), hip + 0.12, -0.15), C.Black, DECOR)
	post(m, "RadioAerial", 0.45, 0.08, at(-(w / 2 + 0.2), hip + 0.43, -0.08), C.Black, DECOR)
	ball(m, "Keys", 0.26, at(w / 2 + 0.08, hip - 0.05, -0.3), C.Brass, DECOR)

	-- body
	box(m, "Torso", Vector3.new(w, 2.0, 1.1), at(0, hip + 1.25, 0), SHIRT, DECOR)
	if belly then
		ball(m, "Belly", belly, at(0, bellyY, bellyZ), SHIRT, DECOR)
	else
		box(m, "Tie", Vector3.new(0.3, 1.25, 0.06), at(0, sh - 0.88, -0.58), TROUSERS, DECOR)
		box(m, "Collar", Vector3.new(0.9, 0.22, 0.08), at(0, sh - 0.12, -0.58), C.White, DECOR)
	end
	local badgeZ = chestZ(-0.52, sh - 0.5) - 0.03
	box(m, "Badge", Vector3.new(0.34, 0.4, 0.06), at(-0.52, sh - 0.5, badgeZ), C.Brass, {
		decor = true,
		Reflectance = 0.2,
	})
	local tag = box(
		m,
		"NameTag",
		Vector3.new(0.8, 0.26, 0.06),
		at(0.52, sh - 0.55, chestZ(0.52, sh - 0.55) - 0.03),
		C.White,
		DECOR
	)
	Build.text(
		tag,
		Enum.NormalId.Front,
		string.upper(g.name),
		{ color = C.Black, font = Enum.Font.GothamBold }
	)

	-- arms: shoulder, elbow, hand for each side
	local function arm(side: number, elbow: Vector3, hand: Vector3)
		local shoulder = Vector3.new(side * (w / 2 + 0.36), sh - 0.32, 0)
		limb(m, "Sleeve", base, shoulder + Vector3.new(0, 0.32, 0), elbow, 0.68, 0.72, SHIRT)
		ball(m, "Elbow", 0.6, base * CFrame.new(elbow), g.skin, DECOR)
		limb(m, "Forearm", base, elbow, hand, 0.58, 0.6, g.skin)
		ball(m, "Hand", 0.64, base * CFrame.new(hand), g.skin, DECOR)
	end
	local out = if belly then 0.18 else 0
	local function hang(side: number)
		local x = side * (w / 2 + 0.36 + out)
		arm(side, Vector3.new(x, sh - 1.3, 0.02), Vector3.new(x + side * 0.04, sh - 2.25, -0.08))
	end
	if g.pose == "sandwich" then
		hang(-1)
		local hand = Vector3.new(0.3, sh + 0.5, -1.02)
		arm(1, Vector3.new(1.0, sh - 0.5, -0.92), hand)
		-- ham, cheese and lettuce
		local s = at(hand.X, hand.Y + 0.12, hand.Z - 0.22) * CFrame.Angles(math.rad(-10), 0, math.rad(8))
		box(m, "Bread", Vector3.new(0.92, 0.14, 0.76), s * CFrame.new(0, -0.2, 0), BREAD, DECOR)
		box(m, "Lettuce", Vector3.new(0.98, 0.07, 0.8), s * CFrame.new(0, -0.1, 0), LETTUCE, DECOR)
		box(m, "Ham", Vector3.new(0.94, 0.1, 0.74), s * CFrame.new(0, -0.02, 0), HAM, DECOR)
		box(m, "CheeseSlice", Vector3.new(0.9, 0.06, 0.82), s * CFrame.new(0.03, 0.06, 0.02), C.Cheese, DECOR)
		box(m, "Bread", Vector3.new(0.92, 0.14, 0.76), s * CFrame.new(0, 0.16, 0), BREAD, DECOR)
	elseif g.pose == "flashlight" then
		hang(-1)
		local hand = Vector3.new(w / 2 + 0.2, sh - 1.05, -1.55)
		arm(1, Vector3.new(w / 2 + 0.3, sh - 0.9, -0.62), hand)
		local torch = at(hand.X, hand.Y + 0.05, hand.Z - 0.35)
		cyl(m, "Flashlight", 1.1, 0.3, torch * Build.ALONG_Z, C.Black, DECOR)
		cyl(m, "FlashlightHead", 0.36, 0.5, torch * CFrame.new(0, 0, -0.62) * Build.ALONG_Z, C.Black, DECOR)
		local lens =
			box(m, "Lens", Vector3.new(0.38, 0.38, 0.04), torch * CFrame.new(0, 0, -0.81), C.WarmLight, {
				decor = true,
				Material = Enum.Material.Neon,
			})
		Build.spotLight(lens, Enum.NormalId.Front, C.WarmLight, 22, 32, 2)
	else -- hands clasped behind the back
		for _, side in { -1, 1 } do
			arm(
				side,
				Vector3.new(side * (w / 2 + 0.26 + out), sh - 1.15, 0.52),
				Vector3.new(side * 0.3, sh - 1.8, 0.9)
			)
		end
	end

	-- head
	post(m, "Neck", 0.4, 0.72, at(0, sh - 0.08, 0), g.skin, DECOR)
	ball(m, "Head", 1.6, at(0, hc, 0), g.skin, DECOR)
	for _, side in { -1, 1 } do
		ball(m, "Ear", 0.42, at(side * 0.8, hc - 0.02, 0.05), g.skin, DECOR)
		box(m, "Sideburn", Vector3.new(0.14, 0.5, 0.36), at(side * 0.74, hc - 0.02, -0.12), g.hair, DECOR)
		ball(m, "Eye", 0.22, at(side * 0.3, hc + 0.12, -0.7), C.Black, DECOR)
		if g.sleepy then
			box(m, "Eyelid", Vector3.new(0.3, 0.12, 0.16), at(side * 0.3, hc + 0.2, -0.72), g.skin, DECOR)
		end
		if not g.unibrow then
			box(m, "Brow", Vector3.new(0.36, 0.1, 0.12), at(side * 0.3, hc + 0.38, -0.66), g.hair, DECOR)
		end
	end
	if g.unibrow then
		box(m, "Brow", Vector3.new(0.95, 0.12, 0.12), at(0, hc + 0.38, -0.66), g.hair, DECOR)
	end
	ball(m, "Nose", 0.5, at(0, hc - 0.1, -0.78), g.skin:Lerp(Color3.fromRGB(230, 90, 80), 0.2), DECOR)
	if g.mustache == "thin" then
		box(m, "Mustache", Vector3.new(0.8, 0.18, 0.2), at(0, hc - 0.36, -0.72), g.hair, DECOR)
	elseif g.mustache == "bushy" then
		box(m, "Mustache", Vector3.new(1.05, 0.3, 0.26), at(0, hc - 0.38, -0.7), g.hair, DECOR)
		for _, side in { -1, 1 } do
			ball(m, "MustacheEnd", 0.36, at(side * 0.55, hc - 0.44, -0.6), g.hair, DECOR)
		end
	else
		-- mid-yawn
		cyl(
			m,
			"Mouth",
			0.08,
			0.36,
			at(0, hc - 0.42, -0.72) * Build.ALONG_Z,
			Color3.fromRGB(90, 30, 34),
			DECOR
		)
	end
	-- peaked cap with a badge
	post(m, "CapBand", 0.45, 1.68, at(0, hc + 0.4, 0), CAP, DECOR)
	post(m, "CapTop", 0.22, 1.92, at(0, hc + 0.8, -0.04), CAP, DECOR)
	box(
		m,
		"CapPeak",
		Vector3.new(1.25, 0.1, 0.62),
		at(0, hc + 0.43, -0.98) * CFrame.Angles(math.rad(-12), 0, 0),
		C.Black,
		{ decor = true, Reflectance = 0.1 }
	)
	box(m, "CapBadge", Vector3.new(0.34, 0.3, 0.06), at(0, hc + 0.64, -0.85), C.Brass, DECOR)

	-- one invisible box so players bump into the guard rather than through it
	box(m, "Body", Vector3.new(w + 1, hc + 1, 1.6), at(0, (hc + 1) / 2, -0.1), C.White, {
		Transparency = 1,
		CanTouch = false,
		CanQuery = false,
		CastShadow = false,
	})
	return m
end

function Cast.build(parent: Instance)
	local cast = Build.model(parent, "Cast")
	-- Gary, behind the gift shop counter (his sandwich is ham and cheese; he feels guilty about it)
	Cast.guard(cast, CFrame.new(-1.8, F, -27.6) * yaw(180), {
		name = "Gary",
		skin = Color3.fromRGB(236, 188, 150),
		hair = Color3.fromRGB(96, 64, 42),
		belly = 2.1,
		mustache = "thin",
		pose = "sandwich",
	})
	-- Barry, tall and sleepy, between the pedestals with his flashlight
	Cast.guard(cast, CFrame.new(60, F, -21) * yaw(-90), {
		name = "Barry",
		skin = Color3.fromRGB(200, 142, 104),
		hair = Color3.fromRGB(40, 32, 28),
		legs = 1.15,
		width = 1.85,
		unibrow = true,
		sleepy = true,
		pose = "flashlight",
	})
	-- Larry, short and round, admiring the Portrait of a Cheddar
	Cast.guard(cast, CFrame.lookAt(Vector3.new(128.5, F, -25.5), Vector3.new(140, F, -30)), {
		name = "Larry",
		skin = Color3.fromRGB(246, 206, 170),
		hair = Color3.fromRGB(196, 92, 52),
		legs = 0.85,
		width = 2.3,
		belly = 2.3,
		mustache = "bushy",
		pose = "behindBack",
	})
	return cast
end

return Cast
