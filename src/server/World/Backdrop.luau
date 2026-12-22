--!strict
-- The town around the museum. It is scenery only: nothing here is part of the heist.
--
--   rows of houses, flats and shops on every side of the museum grounds
--   the Gouda & Gouder cheese factory behind the back alley, with its chimney and cheese tank
--   the corners of the street: a laundromat and a mini mart by the dock, a diner and a
--   locksmith by the plaza
--   roadworks closing the street at both ends, with a cinema and the town hall's clock tower
--   where the street meets the cross streets
--   taller blocks further out, fading into the night
--
-- Invisible walls keep players on the museum grounds, the street and the far pavement. Small
-- details never collide, take touches or cast shadows, so the town stays cheap to draw.

local Build = require(script.Parent.Build)
local Layout = require(script.Parent.Layout)
local MeshKit = require(script.Parent.MeshKit)
local Props = require(script.Parent.Props)

local LaneLampMesh = require(script.Parent.Meshes.LaneLamp) :: MeshKit.ModelData
local Exhibits = require(script.Parent.ExhibitProps)
local Meshes = {
	ClosureBanner = require(script.Parent.Meshes.ClosureBanner) :: MeshKit.ModelData,
	ClosureNotice = require(script.Parent.Meshes.ClosureNotice) :: MeshKit.ModelData,
	FenceFoot = require(script.Parent.Meshes.FenceFoot) :: MeshKit.ModelData,
	FencePanel = require(script.Parent.Meshes.FencePanel) :: MeshKit.ModelData,
	FondueScene = require(script.Parent.Meshes.FondueScene) :: MeshKit.ModelData,
	GiantCheeseWheel = require(script.Parent.Meshes.GiantCheeseWheel) :: MeshKit.ModelData,
	RoadBarrier = require(script.Parent.Meshes.RoadBarrier) :: MeshKit.ModelData,
	RoadCracks = require(script.Parent.Meshes.RoadCracks) :: MeshKit.ModelData,
	WorkLight = require(script.Parent.Meshes.WorkLight) :: MeshKit.ModelData,
	-- the steelwork round a 26 x 10 rooftop billboard (tools/sculpt/props_street2.py)
	BillboardRig = require(script.Parent.Meshes.BillboardRig) :: MeshKit.ModelData,
	-- the Night Owl Diner's chrome front and its roof sign (tools/sculpt/props_diner.py)
	DinerFront = require(script.Parent.Meshes.DinerFront) :: MeshKit.ModelData,
	DinerSign = require(script.Parent.Meshes.DinerSign) :: MeshKit.ModelData,
	TurbineVent = require(script.Parent.Meshes.TurbineVent) :: MeshKit.ModelData,
	-- the town buildings' kit (tools/sculpt/props_buildings.py)
	TownWindow = require(script.Parent.Meshes.TownWindow) :: MeshKit.ModelData,
	TownWindowDrapes = require(script.Parent.Meshes.TownWindowDrapes) :: MeshKit.ModelData,
	TownCornice = require(script.Parent.Meshes.TownCornice) :: MeshKit.ModelData,
	DoorHood = require(script.Parent.Meshes.DoorHood) :: MeshKit.ModelData,
	RollerDoor = require(script.Parent.Meshes.RollerDoor) :: MeshKit.ModelData,
	ChimneyTop = require(script.Parent.Meshes.ChimneyTop) :: MeshKit.ModelData,
	WaterTank = require(script.Parent.Meshes.WaterTank) :: MeshKit.ModelData,
	AirConRoof = require(script.Parent.Meshes.AirConRoof) :: MeshKit.ModelData,
	-- the shop row's kit (tools/sculpt/props_facade.py), for the town's own shops
	ShopDoor = require(script.Parent.Meshes.ShopDoor) :: MeshKit.ModelData,
	WallSconce = require(script.Parent.Meshes.WallSconce) :: MeshKit.ModelData,
}
local SHOP_SIGNS: { [number]: MeshKit.ModelData } = {
	[18] = require(script.Parent.Meshes.ShopSign18) :: MeshKit.ModelData,
	[20] = require(script.Parent.Meshes.ShopSign20) :: MeshKit.ModelData,
	[22] = require(script.Parent.Meshes.ShopSign22) :: MeshKit.ModelData,
	[24] = require(script.Parent.Meshes.ShopSign24) :: MeshKit.ModelData,
}
local SHOP_CORNICES: { [number]: MeshKit.ModelData } = {
	[22] = require(script.Parent.Meshes.ShopCornice22) :: MeshKit.ModelData,
	[24] = require(script.Parent.Meshes.ShopCornice24) :: MeshKit.ModelData,
	[26] = require(script.Parent.Meshes.ShopCornice26) :: MeshKit.ModelData,
	[28] = require(script.Parent.Meshes.ShopCornice28) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, wedge, cyl, ball, post = Build.box, Build.wedge, Build.cylinder, Build.ball, Build.post
local F = Layout.FLOOR
local GRASS = Layout.GRASS
local ROAD = Layout.ROAD
local STREET = Layout.Street

local Backdrop = {}

local NORTH = Vector3.new(0, 0, -1)
local SOUTH = Vector3.new(0, 0, 1)
local EAST = Vector3.new(1, 0, 0)
local WEST = Vector3.new(-1, 0, 0)

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end

local function with(base: Build.Props, extra: Build.Props): Build.Props
	local merged = table.clone(base)
	for key, value in extra do
		merged[key] = value
	end
	return merged
end

local function shade(colour: Color3, k: number): Color3
	return Color3.new(math.min(colour.R * k, 1), math.min(colour.G * k, 1), math.min(colour.B * k, 1))
end

local function pick<T>(rng: Random, list: { T }): T
	return list[rng:NextInteger(1, #list)]
end

-- Walls are solid; everything small never collides, takes touches or casts shadows.
local SOLID: Build.Props = { CanTouch = false }
local BIG: Build.Props = { decor = true } -- large details still cast shadows
local ROOFING: Build.Props = { decor = true, Material = Enum.Material.RoofShingles }
local TRIM: Build.Props = { decor = true, CastShadow = false }
local GLOW: Build.Props = { decor = true, CastShadow = false, Material = Enum.Material.Neon }
local METAL: Build.Props = { decor = true, CastShadow = false, Material = Enum.Material.Metal }
local INVISIBLE: Build.Props = { Transparency = 1, CanTouch = false, CanQuery = false, CastShadow = false }
local LAMP: Build.Props = { decor = true, Transparency = 1, CastShadow = false } -- holds a light

local WALLS = {
	Color3.fromRGB(190, 104, 84), -- red brick
	Color3.fromRGB(214, 178, 128), -- sandstone
	Color3.fromRGB(146, 166, 196), -- powder blue
	Color3.fromRGB(172, 136, 180), -- lilac
	Color3.fromRGB(130, 168, 138), -- sage
	Color3.fromRGB(228, 204, 150), -- butter
	Color3.fromRGB(204, 138, 118), -- salmon
	Color3.fromRGB(150, 112, 92), -- brown brick
	Color3.fromRGB(116, 150, 164), -- teal grey
}
local ROOFS = {
	Color3.fromRGB(70, 76, 94), -- slate
	Color3.fromRGB(164, 82, 62), -- terracotta
	Color3.fromRGB(92, 68, 60), -- dark brown
	Color3.fromRGB(62, 92, 98), -- blue-green
}
local TRIMS = {
	Color3.fromRGB(242, 232, 212),
	Color3.fromRGB(226, 226, 232),
	Color3.fromRGB(204, 192, 170),
}
local DOORS = { C.RedDark, C.TealDark, C.Navy, Color3.fromRGB(60, 110, 70), C.WoodDark }
local LIT = {
	Color3.fromRGB(255, 204, 130),
	Color3.fromRGB(250, 184, 106),
	Color3.fromRGB(255, 222, 168),
	Color3.fromRGB(246, 170, 150),
	Color3.fromRGB(140, 180, 250), -- someone up late watching TV
}
local FAR_COLOURS = {
	Color3.fromRGB(82, 88, 112),
	Color3.fromRGB(96, 92, 110),
	Color3.fromRGB(104, 98, 92),
	Color3.fromRGB(74, 84, 100),
	Color3.fromRGB(110, 104, 120),
}
local DARK_GLASS = Color3.fromRGB(40, 48, 70)
local SHOP_GLOW = Color3.fromRGB(255, 228, 176)
local STONE = Color3.fromRGB(226, 214, 190)
local COPPER = Color3.fromRGB(96, 168, 146)

-- Text on the front of a part. Big signs far away use fewer pixels per stud to save memory.
local function lettering(
	part: BasePart,
	text: string,
	ink: Color3,
	glowing: boolean?,
	font: Enum.Font?,
	pixelsPerStud: number?
): SurfaceGui
	local gui = Build.text(
		part,
		Enum.NormalId.Front,
		text,
		{ color = ink, font = font, pixelsPerStud = pixelsPerStud }
	)
	if glowing then
		gui.LightInfluence = 0
	end
	return gui
end

---------------------------------------------------------------------------
-- A town building, made to be seen from the front
---------------------------------------------------------------------------
type Spec = {
	width: number,
	depth: number,
	floors: number,
	storey: number?, -- height of one floor (9)
	wall: Color3?,
	material: Enum.Material?,
	trim: Color3?,
	roof: string?, -- "flat", "gable" (ridge along the front), "front" (gable end to the street), "none"
	roofColour: Color3?,
	pitch: number?, -- roof pitch in degrees
	ground: string?, -- ground floor: "house", "shop", "plain" (windows), "roller" (loading doors)
	shop: string?, -- the shop's sign
	shopColour: Color3?,
	awning: boolean?, -- a striped awning over the shop window
	open: boolean?, -- a shop with its lights on
	lit: number?, -- chance that a window is lit
	litColour: Color3?,
	windowWidth: number?,
	tank: boolean?, -- a water tank on a flat roof (true, false, or nil for a random choice)
	seed: number,
}

-- A wooden water tank on a steel stand, the kind that sits on old city roofs. `base` is on the
-- roof.
local function waterTank(parent: Instance, base: CFrame)
	local m = Build.model(parent, "WaterTank")
	MeshKit.place(m, Meshes.WaterTank, base)
end

-- A sash window in an opening `width` by `height` (its middle at `base`, on the wall, facing -Z):
-- a pane of glass, dark or lit, and the sculpted surround, sashes, sill and keystone, some with
-- drapes, painted the building's trim colour.
local WINDOW_W, WINDOW_H = 2.6, 4.32 -- the sculpted window's own opening
local function townWindow(
	parent: Instance,
	base: CFrame,
	width: number,
	height: number,
	trim: Color3,
	lit: Color3?,
	drapes: boolean
)
	box(
		parent,
		"Glass",
		Vector3.new(width - 0.02, height - 0.02, 0.06),
		base * CFrame.new(0, 0, -0.01),
		lit or DARK_GLASS,
		if lit then GLOW else with(TRIM, { Reflectance = 0.15 })
	)
	local sx, sy = width / WINDOW_W, height / WINDOW_H
	MeshKit.place(parent, if drapes then Meshes.TownWindowDrapes else Meshes.TownWindow, base, {
		stretch = Vector3.new(sx, sy, math.min(1, (sx + sy) / 2)),
		colors = { Frame = trim },
		shadows = false,
	})
end

-- A shop on a town building's ground floor, from the shop row's kit: a panelled door painted the
-- shop's colour, a big shop window (lit when open), a sign board, maybe a striped awning, and a
-- moulded cornice with brackets over it all. `origin` is the front's bottom middle.
local SHOP_WINDOW_X = 2.2 -- the shop window's middle, between the door and the far end
local function townShop(parent: Instance, origin: CFrame, w: number, spec: Spec)
	local colour = spec.shopColour or C.Navy
	local open = spec.open == true
	MeshKit.place(parent, Meshes.ShopDoor, origin * CFrame.new(-w / 2 + 2.8, 0, 0), {
		colors = { Door = colour },
		shadows = false,
	})
	Props.window(parent, origin * CFrame.new(SHOP_WINDOW_X, 3.9, 0), 12, 4.6, open)
	if spec.awning then
		Props.awning(parent, origin * CFrame.new(SHOP_WINDOW_X, 7.0, 0), 14, colour, C.White)
	end
	local signWidth = 18
	for _, size in { 24, 22, 20 } do
		if size <= w - 4 then
			signWidth = size
			break
		end
	end
	local signModel = SHOP_SIGNS[signWidth]
	local sign = origin * CFrame.new(0, 8.0, 0)
	MeshKit.place(parent, signModel, sign, { colors = { Frame = colour }, shadows = false })
	if spec.shop then
		Exhibits.writeOn(parent, signModel, "Sign", sign, spec.shop, { color = C.Navy })
	end
	-- the cornice whose span (its width and 1.8 of returns) is nearest, stretched to fit
	local best, bestGap = 22, math.huge
	for size in SHOP_CORNICES do
		local gap = math.abs(size + 1.8 - (w - 0.2))
		if gap < bestGap then
			best, bestGap = size, gap
		end
	end
	MeshKit.place(parent, SHOP_CORNICES[best], origin * CFrame.new(0, 10.4, 0), {
		stretch = Vector3.new((w - 0.2) / (best + 1.8), 1, 1),
		shadows = false,
	})
end

-- `origin` is the bottom centre of the front wall at ground level; the front faces -Z and the
-- building runs back along +Z.
local function building(parent: Instance, origin: CFrame, spec: Spec): Model
	local rng = Random.new(spec.seed)
	local m = Build.model(parent, "Building")
	local w, d = spec.width, spec.depth
	local storey = spec.storey or 9
	local floors = spec.floors
	local h = floors * storey
	local wall = spec.wall or pick(rng, WALLS)
	local trim = spec.trim or pick(rng, TRIMS)
	local roofColour = spec.roofColour or pick(rng, ROOFS)
	local material = spec.material
		or (if rng:NextNumber() < 0.6 then Enum.Material.Brick else Enum.Material.Plaster)
	local ground = spec.ground or "plain"
	local lit = spec.lit or 0.3
	local function at(x: number, y: number, z: number): CFrame
		return origin * CFrame.new(x, y, z)
	end
	local mass = with(SOLID, { Material = material })

	box(m, "Body", Vector3.new(w, h + 1.5, d), at(0, (h - 1.5) / 2, d / 2), wall, mass)

	-- windows: a sculpted sash window in each opening, some lit, some with drapes
	local ww = spec.windowWidth or 2.6
	local wh = storey * 0.48
	local cols = math.max(1, math.floor((w - 1.5) / 5))
	local pitchX = w / cols
	local firstRow = if ground == "plain" or ground == "house" then 0 else 1
	local doorX: number? = nil
	if ground == "house" then
		doorX = -w / 2 + pitchX * (if rng:NextNumber() < 0.5 then 0.5 else cols - 0.5)
	end
	for floor = firstRow, floors - 1 do
		local yc = floor * storey + storey * 0.54
		for col = 1, cols do
			local x = -w / 2 + pitchX * (col - 0.5)
			local isDoor = floor == 0 and doorX ~= nil and math.abs(x - doorX) < 0.1
			if not isDoor then
				local glow = if rng:NextNumber() < lit then spec.litColour or pick(rng, LIT) else nil
				townWindow(m, at(x, yc, 0), ww, wh, trim, glow, rng:NextNumber() < 0.45)
			end
		end
	end

	-- a plinth along the foot of the front, broken at the doors
	local gaps: { number } = {} -- pairs of x: where each door's surround starts and ends
	if ground == "house" and doorX then
		gaps = { doorX - 1.95, doorX + 1.95 }
	elseif ground == "shop" then
		gaps = { -w / 2 + 0.85, -w / 2 + 4.75 }
	elseif ground == "roller" then
		local doors = math.max(1, math.floor(w / 16))
		for i = 1, doors do
			local x = -w / 2 + (w / doors) * (i - 0.5)
			table.insert(gaps, x - 5.45)
			table.insert(gaps, x + 5.45)
		end
	end
	local from = -w / 2 + 0.02
	for i = 1, #gaps + 1, 2 do
		local to = if gaps[i] then math.max(gaps[i], from) else w / 2 - 0.02
		if to - from > 0.1 then
			box(
				m,
				"Plinth",
				Vector3.new(to - from, 1.3, 0.35),
				at((from + to) / 2, 0.4, -0.12),
				shade(wall, 0.72),
				TRIM
			)
		end
		from = gaps[i + 1] or from
	end

	-- ground floor
	if ground == "house" and doorX then
		-- a panelled front door with a fanlight and a step, a hood on brackets over it and a
		-- brass lamp beside it
		MeshKit.place(m, Meshes.ShopDoor, at(doorX, 0, 0), {
			colors = { Door = pick(rng, DOORS), Frame = trim },
			shadows = false,
		})
		MeshKit.place(m, Meshes.DoorHood, at(doorX, 7.0, 0), { colors = { Frame = trim }, shadows = false })
		local side = if doorX > 0 then -1 else 1
		MeshKit.place(m, Meshes.WallSconce, at(doorX + side * 2.7, 4.9, 0), { shadows = false })
	elseif ground == "shop" then
		townShop(m, origin, w, spec)
	elseif ground == "roller" then
		local doors = math.max(1, math.floor(w / 16))
		for i = 1, doors do
			local x = -w / 2 + (w / doors) * (i - 0.5)
			MeshKit.place(m, Meshes.RollerDoor, at(x, 0, 0), { shadows = false })
		end
	end

	-- roof
	local roof = spec.roof or "flat"
	if roof == "flat" then
		MeshKit.place(m, Meshes.TownCornice, at(0, h - 1, 0), {
			stretch = Vector3.new(w + 0.8, 1, 1),
			colors = { Frame = trim },
			shadows = false,
		})
		box(m, "Parapet", Vector3.new(w + 0.2, 1.3, d + 0.2), at(0, h + 0.65, d / 2), shade(wall, 0.9), mass)
		box(
			m,
			"RoofTop",
			Vector3.new(w - 1.4, 0.2, d - 1.4),
			at(0, h + 1.35, d / 2),
			Color3.fromRGB(70, 72, 80),
			TRIM
		)
		local top = h + 1.45
		if spec.tank or (spec.tank == nil and rng:NextNumber() < 0.22) then
			waterTank(m, at(rng:NextNumber(-w / 5, w / 5), top, d * 0.62))
		end
		for _ = 1, rng:NextInteger(0, 2) do
			local spot = at(rng:NextNumber(-w / 2 + 3, w / 2 - 3), top, rng:NextNumber(3, d * 0.4))
			MeshKit.place(m, Meshes.AirConRoof, spot * yaw(90 * rng:NextInteger(0, 3)), { scale = 0.65 })
		end
		if rng:NextNumber() < 0.5 then
			box(
				m,
				"StairHut",
				Vector3.new(5, 4, 5),
				at(rng:NextNumber(-w / 2 + 4, w / 2 - 4), top + 2, d - 4),
				shade(wall, 0.85),
				TRIM
			)
		end
	elseif roof == "gable" then
		local pitch = math.rad(spec.pitch or 33)
		local rise = d / 2 * math.tan(pitch)
		wedge(m, "Gable", Vector3.new(w, rise, d / 2), at(0, h + rise / 2, d / 4), wall, mass)
		wedge(m, "Gable", Vector3.new(w, rise, d / 2), at(0, h + rise / 2, d * 3 / 4) * yaw(180), wall, mass)
		local ov = 0.9
		local length = (d / 2 + ov) / math.cos(pitch) + 0.3
		local eaveY = h - ov * math.tan(pitch)
		for _, side in { -1, 1 } do
			local eaveZ = if side < 0 then -ov else d + ov
			local tilt = CFrame.Angles(side * pitch, 0, 0)
			box(
				m,
				"Roof",
				Vector3.new(w + 1.4, 0.5, length),
				at(0, (eaveY + h + rise) / 2, (eaveZ + d / 2) / 2) * tilt * CFrame.new(0, 0.25, 0),
				roofColour,
				ROOFING
			)
		end
		box(
			m,
			"Ridge",
			Vector3.new(w + 1.6, 0.5, 0.8),
			at(0, h + rise + 0.25, d / 2),
			shade(roofColour, 0.7),
			TRIM
		)
		local cx = (if rng:NextNumber() < 0.5 then -1 else 1) * (w / 2 - 2.5)
		box(
			m,
			"Chimney",
			Vector3.new(1.8, rise + 2.5, 1.8),
			at(cx, h + (rise + 2.5) / 2, d / 2 + 1),
			shade(wall, 0.8),
			with(TRIM, { Material = Enum.Material.Brick })
		)
		MeshKit.place(m, Meshes.ChimneyTop, at(cx, h + rise + 2.5, d / 2 + 1), { shadows = false })
		if rng:NextNumber() < 0.55 and w > 16 then
			-- a dormer window in the front slope
			local dx = (if cx > 0 then -1 else 1) * rng:NextNumber(2, w / 2 - 5)
			local zf = 1.6
			local ys = h + zf * math.tan(pitch)
			box(m, "Dormer", Vector3.new(3.4, 3.4, 3.5), at(dx, ys + 1.2, zf + 1.75), wall, TRIM)
			local glow = if rng:NextNumber() < lit then pick(rng, LIT) else nil
			townWindow(m, at(dx, ys + 1.3, zf), 1.14, 1.9, trim, glow, false)
			box(m, "DormerRoof", Vector3.new(4, 0.35, 4.2), at(dx, ys + 3.05, zf + 1.6), roofColour, TRIM)
		end
	elseif roof == "front" then
		local pitch = math.rad(spec.pitch or 38)
		local rise = w / 2 * math.tan(pitch)
		wedge(m, "Gable", Vector3.new(d, rise, w / 2), at(-w / 4, h + rise / 2, d / 2) * yaw(90), wall, mass)
		wedge(m, "Gable", Vector3.new(d, rise, w / 2), at(w / 4, h + rise / 2, d / 2) * yaw(-90), wall, mass)
		local ov = 0.8
		local length = (w / 2 + ov) / math.cos(pitch) + 0.3
		local eaveY = h - ov * math.tan(pitch)
		for _, side in { -1, 1 } do
			-- turned so the shingles run along the ridge, the same as on the side-gable roofs
			local eaveX = side * (w / 2 + ov)
			box(
				m,
				"Roof",
				Vector3.new(d + 1.6, 0.5, length),
				at(eaveX / 2, (eaveY + h + rise) / 2, d / 2)
					* yaw(90)
					* CFrame.Angles(side * pitch, 0, 0)
					* CFrame.new(0, 0.25, 0),
				roofColour,
				ROOFING
			)
		end
		box(
			m,
			"Ridge",
			Vector3.new(0.8, 0.5, d + 1.8),
			at(0, h + rise + 0.25, d / 2),
			shade(roofColour, 0.7),
			TRIM
		)
		local gy = h + rise * 0.36
		local glow = if rng:NextNumber() < lit then pick(rng, LIT) else nil
		townWindow(m, at(0, gy, 0), 1.3, 2.2, trim, glow, rng:NextNumber() < 0.5)
		box(
			m,
			"Chimney",
			Vector3.new(1.8, rise + 1.5, 1.8),
			at(w / 4, h + (rise + 1.5) / 2, d - 3),
			shade(wall, 0.8),
			with(TRIM, { Material = Enum.Material.Brick })
		)
		MeshKit.place(m, Meshes.ChimneyTop, at(w / 4, h + rise + 1.5, d - 3), { shadows = false })
	else
		box(m, "Coping", Vector3.new(w + 0.4, 0.6, d + 0.4), at(0, h + 0.3, d / 2), shade(wall, 0.85), mass)
	end
	return m
end

-- Buildings side by side along a street front, from `from` to `to` (both at ground level), all
-- facing `facing`. Widths are stretched a little so the row fills the line exactly.
local function row(parent: Instance, from: Vector3, to: Vector3, facing: Vector3, specs: { Spec }): { CFrame }
	local along = (to - from).Unit
	local total = 0
	for _, spec in specs do
		total += spec.width
	end
	local stretch = (to - from).Magnitude / total
	local origins = {}
	local done = 0
	for _, spec in specs do
		local s = table.clone(spec)
		s.width = spec.width * stretch
		local centre = from + along * (done + s.width / 2)
		done += s.width
		local origin = CFrame.lookAt(centre, centre + facing)
		building(parent, origin, s)
		table.insert(origins, origin)
	end
	return origins
end

---------------------------------------------------------------------------
-- Small pieces of street furniture
---------------------------------------------------------------------------
local function laneLamp(parent: Instance, base: CFrame)
	local m = Build.model(parent, "LaneLamp")
	post(
		m,
		"Pole",
		10,
		0.45,
		base,
		C.Charcoal,
		{ Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
	)
	MeshKit.place(m, LaneLampMesh, base, { shadows = false })
end

-- A billboard on a roof. `base` is on the roof, facing out (-Z).
local function billboard(
	parent: Instance,
	base: CFrame,
	width: number,
	height: number,
	text: string,
	background: Color3,
	ink: Color3
)
	local m = Build.model(parent, "Billboard")
	assert(width == 26 and height == 10, "the sculpted billboard rig is 26 x 10")
	local board = box(
		m,
		"Board",
		Vector3.new(width, height, 0.4),
		base * CFrame.new(0, 5 + height / 2, 0),
		background,
		BIG
	)
	local gui = lettering(board, text, ink, false, Enum.Font.GothamBlack, 24)
	gui.LightInfluence = 0.25
	-- a lipped frame, posts and kickers, a grated catwalk with a railing, gooseneck lamps
	MeshKit.place(m, Meshes.BillboardRig, base)
end

-- A lit clock face. `frame` is at the face's centre on the wall, facing out (-Z). The hands show
-- 12:36, the time the night lighting is set to.
local function clockFace(parent: Instance, frame: CFrame, diameter: number)
	cyl(
		parent,
		"ClockRim",
		0.3,
		diameter + 1.2,
		frame * CFrame.new(0, 0, -0.15) * Build.ALONG_Z,
		C.Brass,
		METAL
	)
	cyl(
		parent,
		"ClockFace",
		0.2,
		diameter,
		frame * CFrame.new(0, 0, -0.35) * Build.ALONG_Z,
		Color3.fromRGB(255, 246, 222),
		GLOW
	)
	for i = 0, 3 do
		local a = math.rad(i * 90)
		local r = diameter * 0.38
		box(
			parent,
			"ClockMark",
			Vector3.new(0.4, 1, 0.1),
			frame * CFrame.new(-math.sin(a) * r, math.cos(a) * r, -0.5) * CFrame.Angles(0, 0, a),
			C.Black,
			TRIM
		)
	end
	for _, hand in
		{
			{ angle = 18, length = diameter * 0.28, width = 0.5 },
			{ angle = 216, length = diameter * 0.42, width = 0.32 },
		}
	do
		box(
			parent,
			"ClockHand",
			Vector3.new(hand.width, hand.length, 0.12),
			frame
				* CFrame.new(0, 0, -0.55)
				* CFrame.Angles(0, 0, math.rad(hand.angle))
				* CFrame.new(0, hand.length / 2 - 0.3, 0),
			C.Black,
			TRIM
		)
	end
	cyl(parent, "ClockPin", 0.2, 0.7, frame * CFrame.new(0, 0, -0.65) * Build.ALONG_Z, C.Brass, METAL)
end

local function smoke(source: BasePart)
	local e = Instance.new("ParticleEmitter")
	e.Name = "Smoke"
	e.Texture = "rbxasset://textures/particles/smoke_main.dds"
	e.Color = ColorSequence.new(Color3.fromRGB(150, 150, 170), Color3.fromRGB(90, 92, 110))
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.55),
		NumberSequenceKeypoint.new(0.5, 0.75),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 4), NumberSequenceKeypoint.new(1, 16) })
	e.Lifetime = NumberRange.new(10, 14)
	e.Rate = 2.5
	e.Speed = NumberRange.new(3, 5)
	e.SpreadAngle = Vector2.new(8, 8)
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-10, 10)
	e.Acceleration = Vector3.new(1.2, 0.2, 0.5)
	e.LightInfluence = 1
	e.EmissionDirection = Enum.NormalId.Top
	e.Parent = source
end

---------------------------------------------------------------------------
-- The Gouda & Gouder cheese works, behind the back alley
---------------------------------------------------------------------------
local function cheeseFactory(parent: Instance)
	local m = Build.model(parent, "CheeseFactory")
	local w, d, storey = 90, 40, 11
	local h = 2 * storey
	local brick = Color3.fromRGB(162, 84, 64)
	local origin = CFrame.lookAt(Vector3.new(55, GRASS, -157), Vector3.new(55, GRASS, -156))
	local function at(x: number, y: number, z: number): CFrame
		return origin * CFrame.new(x, y, z)
	end
	building(m, origin, {
		width = w,
		depth = d,
		floors = 2,
		storey = storey,
		wall = brick,
		material = Enum.Material.Brick,
		trim = STONE,
		roof = "none",
		ground = "roller",
		lit = 0.34,
		litColour = Color3.fromRGB(196, 232, 214),
		windowWidth = 3.4,
		seed = 201,
	})
	local top = h + 0.6
	-- sawtooth roof: brick gables to the front, glazing in the steep sides
	for k = 1, 6 do
		local x = -w / 2 + 15 * (k - 0.5)
		wedge(
			m,
			"Sawtooth",
			Vector3.new(d, 7, 15),
			at(x, top + 3.5, d / 2) * yaw(90),
			Color3.fromRGB(84, 88, 100),
			{ decor = true, Material = Enum.Material.Slate }
		)
		wedge(
			m,
			"SawtoothGable",
			Vector3.new(0.4, 7, 15),
			at(x, top + 3.5, -0.2) * yaw(90),
			brick,
			with(TRIM, { Material = Enum.Material.Brick })
		)
		if k < 6 then -- the last steep side backs onto the next building
			box(
				m,
				"SawtoothGlass",
				Vector3.new(0.3, 6, d - 2),
				at(x + 7.65, top + 3.3, d / 2),
				Color3.fromRGB(170, 214, 198),
				GLOW
			)
		end
	end
	-- the name, lit up on the roof
	for _, x in { -18, 0, 18 } do
		box(m, "SignPost", Vector3.new(0.5, 10, 0.5), at(x, top + 5, 2.2), C.Charcoal, TRIM)
	end
	local sign = box(
		m,
		"FactorySign",
		Vector3.new(48, 5, 0.5),
		at(0, top + 9.5, 1.6),
		Color3.fromRGB(120, 30, 36),
		BIG
	)
	lettering(sign, "GOUDA & GOUDER · CHEESE WORKS", C.Cheese, true, Enum.Font.GothamBlack, 20)
	for _, y in { -2.7, 2.7 } do
		box(m, "SignTube", Vector3.new(48, 0.3, 0.3), at(0, top + 9.5 + y, 1.3), C.Cheese, GLOW)
	end
	-- chimney with a slow plume of smoke
	local chimney = at(-30, 0, 30)
	post(
		m,
		"Chimney",
		66,
		7,
		chimney,
		Color3.fromRGB(150, 70, 56),
		with(SOLID, { Material = Enum.Material.Brick })
	)
	post(m, "ChimneyBand", 2, 7.5, chimney * CFrame.new(0, 56, 0), C.Cheese, TRIM)
	post(m, "ChimneyLip", 1.4, 7.8, chimney * CFrame.new(0, 64.6, 0), C.Charcoal, TRIM)
	local source = box(
		m,
		"SmokeSource",
		Vector3.new(5, 0.5, 5),
		chimney * CFrame.new(0, 66.5, 0),
		C.Charcoal,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	smoke(source)
	-- a water tank painted like a cheese
	local tank = at(36, top, 24)
	for _, c in { { -3.6, -3.6 }, { 3.6, -3.6 }, { -3.6, 3.6 }, { 3.6, 3.6 } } do
		box(m, "TankLeg", Vector3.new(0.7, 13, 0.7), tank * CFrame.new(c[1], 6.5, c[2]), C.Charcoal, TRIM)
	end
	box(m, "TankDeck", Vector3.new(10, 0.5, 10), tank * CFrame.new(0, 13.25, 0), C.Charcoal, TRIM)
	post(m, "CheeseTank", 8, 10, tank * CFrame.new(0, 13.5, 0), C.Cheese, BIG)
	post(m, "TankRim", 0.6, 10.4, tank * CFrame.new(0, 21.2, 0), C.Rind, TRIM)
	post(m, "TankRoof", 1.2, 8, tank * CFrame.new(0, 21.8, 0), C.Rind, TRIM)
	post(m, "TankRoof", 1.2, 5, tank * CFrame.new(0, 23, 0), C.Rind, TRIM)
	post(m, "TankRoof", 1, 2, tank * CFrame.new(0, 24.2, 0), C.Rind, TRIM)
	for _, hole in { { -35, 2.6, 2.2 }, { 5, 5.6, 2.8 }, { 38, 2.4, 1.7 }, { -12, 6.6, 1.4 }, { 24, 4, 1.2 } } do
		local a = math.rad(hole[1])
		local dir = Vector3.new(math.sin(a), 0, -math.cos(a))
		local p = dir * 4.97 + Vector3.new(0, 13.5 + hole[2], 0)
		cyl(
			m,
			"TankHole",
			0.2,
			hole[3],
			tank * CFrame.lookAt(p, p + dir) * Build.ALONG_Z,
			Color3.fromRGB(226, 166, 40),
			TRIM
		)
	end
end

---------------------------------------------------------------------------
-- The corners of the street
---------------------------------------------------------------------------
local function diner(parent: Instance)
	local m = Build.model(parent, "Diner")
	local x0, x1 = 153.8, 184
	local w, d, h = x1 - x0, 22, 11
	assert(math.abs(w - 30.2) < 0.01, "the sculpted diner front is 30.2 studs wide")
	local cx = (x0 + x1) / 2
	local origin =
		CFrame.lookAt(Vector3.new(cx, F, STREET.frontNorth), Vector3.new(cx, F, STREET.frontNorth + 1))
	local function at(x: number, y: number, z: number): CFrame
		return origin * CFrame.new(x, y, z)
	end
	local holder: Build.Props = { decor = true, Transparency = 1, CastShadow = false }
	-- The body follows the front's rounded corner: a box, a side box and a round post
	-- (local +X is the west side, round the corner from the street).
	local cream = Color3.fromRGB(244, 236, 220)
	local rc, tall, mid = 2.2, h + 1.5, (h - 1.5) / 2
	box(m, "Body", Vector3.new(w - rc, tall, d), at(-rc / 2, mid, d / 2), cream, SOLID)
	box(m, "Body", Vector3.new(rc, tall, d - rc), at(w / 2 - rc / 2, mid, (d + rc) / 2), cream, SOLID)
	cyl(m, "Corner", tall, 2 * rc, at(w / 2 - rc, mid, rc) * Build.UPRIGHT, cream, INVISIBLE)
	-- the chrome skirt and the window sills stand up to 0.85 out from the body; the door
	-- (x -14.1 to -10.9 in tools/sculpt/props_diner.py) has none
	for _, span in { { -w / 2, -14.1 }, { -10.9, w / 2 - rc } } do
		local x = (span[1] + span[2]) / 2
		box(m, "Plinth", Vector3.new(span[2] - span[1], 3.4, 0.85), at(x, 1.7, -0.425), cream, INVISIBLE)
	end
	box(m, "Plinth", Vector3.new(0.85, 3.4, d - rc), at(w / 2 + 0.425, 1.7, (d + rc) / 2), cream, INVISIBLE)
	cyl(m, "Plinth", 3.4, 2 * (rc + 0.85), at(w / 2 - rc, 1.7, rc) * Build.UPRIGHT, cream, INVISIBLE)
	MeshKit.place(m, Meshes.DinerFront, origin)
	-- the lit windows throw warm light on the pavement and the plaza
	local glow = box(m, "WindowLight", Vector3.new(0.4, 0.4, 0.4), at(2.5, 5.7, -0.9), cream, holder)
	Build.pointLight(glow, Color3.fromRGB(255, 220, 170), 22, 1.2)
	local side = box(m, "WindowLight", Vector3.new(0.4, 0.4, 0.4), at(w / 2 + 0.9, 5.7, 10), cream, holder)
	Build.pointLight(side, Color3.fromRGB(255, 220, 170), 16, 0.9)
	-- little neon signs hung in the windows
	local signs = {
		{ anchor = "OpenSign", text = "OPEN 24H", ink = Color3.fromRGB(255, 96, 128) },
		{ anchor = "PieSign", text = "HOT PIE", ink = Color3.fromRGB(120, 220, 255) },
	}
	for _, sign in signs do
		local size = MeshKit.anchorSize(Meshes.DinerFront, sign.anchor)
		local place = MeshKit.at(Meshes.DinerFront, sign.anchor, origin)
		local face = box(m, sign.anchor, Vector3.new(size[1], size[2], 0.02), place, C.White, holder)
		lettering(face, sign.text, sign.ink, true, Enum.Font.GothamBlack)
	end
	-- the roof sign, with a sleepy owl and his coffee on top
	local roof = at(0, h, 4)
	MeshKit.place(m, Meshes.DinerSign, roof)
	local size = MeshKit.anchorSize(Meshes.DinerSign, "Text")
	local face = box(
		m,
		"RoofSign",
		Vector3.new(size[1], size[2], 0.02),
		MeshKit.at(Meshes.DinerSign, "Text", roof),
		C.White,
		holder
	)
	lettering(face, "NIGHT OWL DINER", Color3.fromRGB(255, 190, 210), true, Enum.Font.GothamBlack)
	local neon = box(m, "SignLight", Vector3.new(0.4, 0.4, 0.4), at(0, h + 5.4, 2.6), cream, holder)
	Build.pointLight(neon, Color3.fromRGB(255, 120, 170), 14, 0.8)
	MeshKit.place(m, Meshes.AirConRoof, at(-4, h, d - 5), { scale = 0.7 })
	MeshKit.place(m, Meshes.AirConRoof, at(5, h, d - 5) * yaw(180), { scale = 0.7 })
	MeshKit.place(m, Meshes.TurbineVent, at(-10, h, d - 7), { shadows = false })
end

local function laundromatExtras(parent: Instance, origin: CFrame)
	-- washing machines seen through the shop window, one in each of its panes (12 wide,
	-- mullions 4 apart)
	local m = Build.model(parent, "Washers")
	for i = -1, 1 do
		local c = origin * CFrame.new(SHOP_WINDOW_X + 4 * i, 3.4, -0.2)
		cyl(m, "WasherRing", 0.2, 2.6, c * Build.ALONG_Z, C.Chrome, METAL)
		cyl(
			m,
			"WasherGlass",
			0.24,
			1.9,
			c * CFrame.new(0, 0, -0.05) * Build.ALONG_Z,
			Color3.fromRGB(130, 200, 240),
			GLOW
		)
	end
	local light =
		box(m, "ShopLight", Vector3.new(0.5, 0.5, 0.5), origin * CFrame.new(0, 4, -2), C.White, LAMP)
	Build.pointLight(light, Color3.fromRGB(220, 236, 255), 18, 1)
end

local function miniMartExtras(parent: Instance, origin: CFrame, width: number)
	local m = Build.model(parent, "MiniMartExtras")
	-- an ice freezer on the pavement
	local freezer =
		box(m, "IceFreezer", Vector3.new(4.4, 3.4, 2.2), origin * CFrame.new(-6, 1.7, -1.5), C.White, SOLID)
	local plate = box(
		m,
		"IcePlate",
		Vector3.new(3.4, 1.4, 0.05),
		freezer.CFrame * CFrame.new(0, 0.6, -1.13),
		Color3.fromRGB(60, 140, 220),
		TRIM
	)
	lettering(plate, "ICE ❄", C.White, false, Enum.Font.GothamBlack)
	-- an old painted advert on the side wall, above the dock fence (local -X is the east side)
	local mural = box(
		m,
		"Mural",
		Vector3.new(0.2, 8, 16),
		origin * CFrame.new(-width / 2 - 0.1, 11.5, 11),
		Color3.fromRGB(64, 104, 150),
		TRIM
	)
	Build.text(
		mural,
		Enum.NormalId.Left,
		"FRESH MILK\nfrom very happy cows 🐄",
		{ color = C.Cream, font = Enum.Font.FredokaOne, pixelsPerStud = 30 }
	)
	local light =
		box(m, "ShopLight", Vector3.new(0.5, 0.5, 0.5), origin * CFrame.new(0, 4, -2), C.White, LAMP)
	Build.pointLight(light, Color3.fromRGB(236, 244, 255), 18, 1)
end

local function locksmithExtras(parent: Instance, origin: CFrame, width: number)
	-- a giant golden key hanging over the pavement
	local m = Build.model(parent, "KeySign")
	local x = -width / 2 + 2.2
	local gold = { decor = true, CastShadow = false, Material = Enum.Material.Metal }
	box(m, "Bracket", Vector3.new(0.3, 0.3, 4), origin * CFrame.new(x, 10.6, -2), C.Charcoal, TRIM)
	for _, z in { -1.4, -3.4 } do
		box(m, "Chain", Vector3.new(0.12, 1, 0.12), origin * CFrame.new(x, 10, z), C.Charcoal, TRIM)
	end
	local key = origin * CFrame.new(x, 8.6, -2.4)
	cyl(m, "KeyBow", 0.35, 2.4, key * CFrame.new(0, 0, 1.4), C.Brass, gold)
	cyl(m, "KeyHole", 0.45, 1, key * CFrame.new(0, 0, 1.4), C.Charcoal, TRIM)
	box(m, "KeyShaft", Vector3.new(0.3, 0.6, 3.4), key * CFrame.new(0, 0, -1.3), C.Brass, gold)
	for _, z in { -2.2, -2.9 } do
		box(m, "KeyTooth", Vector3.new(0.3, 0.8, 0.4), key * CFrame.new(0, -0.6, z), C.Brass, gold)
	end
end

---------------------------------------------------------------------------
-- Roadworks closing the street. `x` is the line; `toward` is +1 when the players are east of
-- it and -1 when they are west of it.
---------------------------------------------------------------------------
local function roadClosure(parent: Instance, x: number, toward: number, notice: string, scene: string)
	local m = Build.model(parent, "RoadClosure")
	local z0, z1 = STREET.frontNorth, STREET.frontSouth
	local zc = (z0 + z1) / 2
	local half = (z1 - z0) / 2
	-- local X runs along the line, local -Z faces the players
	local frame = CFrame.lookAt(Vector3.new(x, 0, zc), Vector3.new(x + toward, 0, zc))
	local function at(u: number, y: number, v: number): CFrame
		return frame * CFrame.new(u, y, v)
	end
	local function u(z: number): number
		return (z - zc) * toward
	end
	local function groundAt(along: number): number
		local z = zc + along * toward
		return if z > STREET.roadZ0 and z < STREET.roadZ1 then ROAD else F
	end
	local roadMid = u((STREET.roadZ0 + STREET.roadZ1) / 2)

	-- temporary mesh fence panels clamped together on concrete feet
	local bay = (2 * half - 1.2) / 4
	for i = 0, 4 do
		local p = -half + 0.6 + i * bay
		local g = groundAt(p)
		box(m, "FenceFoot", Vector3.new(2.4, 0.5, 1), at(p, g + 0.25, 0), C.Concrete, INVISIBLE)
		MeshKit.place(m, Meshes.FenceFoot, at(p, g, 0), { shadows = false })
		if i < 4 then
			MeshKit.place(
				m,
				Meshes.FencePanel,
				at(p + bay / 2, ROAD, 0),
				{ stretch = Vector3.new(bay / 9.6, 1, 1) }
			)
		end
	end
	local banner = at(roadMid, ROAD + 5.4, -0.15)
	MeshKit.place(m, Meshes.ClosureBanner, banner, { shadows = false })
	Exhibits.writeOn(
		m,
		Meshes.ClosureBanner,
		"Text",
		banner,
		"ROAD CLOSED",
		{ color = C.White, font = Enum.Font.GothamBlack }
	)
	local plate = at(u(z0 + 3), F + 4.6, -0.15)
	MeshKit.place(m, Meshes.ClosureNotice, plate, { shadows = false })
	Exhibits.writeOn(
		m,
		Meshes.ClosureNotice,
		"Text",
		plate,
		notice,
		{ color = C.Black, font = Enum.Font.GothamBlack }
	)

	-- striped barriers with flashing lamps, and cones, on the players' side
	for _, z in { 57.5, 64.5, 71.5 } do
		local base = at(u(z), ROAD, -2.6)
		for _, side in { -1, 1 } do
			box(
				m,
				"BarrierLeg",
				Vector3.new(0.25, 3, 1.6),
				base * CFrame.new(side * 3.0, 1.5, 0),
				C.White,
				INVISIBLE
			)
		end
		MeshKit.place(m, Meshes.RoadBarrier, base)
	end
	for i, z in { 54, 61, 68, 75 } do
		Props.cone(m, at(u(z), ROAD, if i % 2 == 0 then -5.4 else -4.6))
	end

	-- the reason for the roadworks, behind the fence
	local work = at(roadMid, ROAD, 11)
	if scene == "fondue" then
		-- a burst fondue main, still gushing, sandbagged off
		MeshKit.place(m, Meshes.FondueScene, work)
	else
		-- a giant runaway cheese wheel, stuck in the road where it landed
		local wheel = work * CFrame.new(0, 6.2, 0) * yaw(14) * CFrame.Angles(math.rad(10), 0, 0)
		cyl(m, "GiantCheese", 5.4, 15, wheel * Build.ALONG_Z, C.Cheese, INVISIBLE)
		MeshKit.place(m, Meshes.GiantCheeseWheel, wheel)
		Exhibits.writeOn(
			m,
			Meshes.GiantCheeseWheel,
			"Ticket",
			wheel,
			"PARKING\nFINE\n\nno rolling\nzone",
			{ color = C.Red, font = Enum.Font.GothamBold }
		)
		MeshKit.place(m, Meshes.RoadCracks, work * yaw(30), { shadows = false })
	end
	-- a floodlight tower lighting the works
	local lampBase = at(u(z1 - 6), F, 4)
	local aim = Vector3.new(work.Position.X, lampBase.Position.Y, work.Position.Z)
	local tower = CFrame.lookAt(lampBase.Position, aim)
	MeshKit.place(m, Meshes.WorkLight, tower)
	local lamp = box(
		m,
		"WorkLight",
		Vector3.new(0.4, 0.4, 0.4),
		MeshKit.at(Meshes.WorkLight, "Lamp", tower),
		C.White,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.pointLight(lamp, Color3.fromRGB(255, 236, 200), 26, 1.3)
end

---------------------------------------------------------------------------
-- The two ends of the street: a cinema to the west, the town hall's clock tower to the east
---------------------------------------------------------------------------
local function cinema(parent: Instance)
	local m = Build.model(parent, "Cinema")
	local zc = 64.5
	local w, d, h = 46, 30, 24
	local origin = CFrame.lookAt(Vector3.new(STREET.x0 - 27, F, zc), Vector3.new(STREET.x0 - 26, F, zc))
	local function at(x: number, y: number, z: number): CFrame
		return origin * CFrame.new(x, y, z)
	end
	local cream = Color3.fromRGB(236, 222, 196)
	local red = Color3.fromRGB(170, 36, 48)
	box(m, "Body", Vector3.new(w, h + 1.5, d), at(0, (h - 1.5) / 2, d / 2), cream, SOLID)
	box(m, "Coping", Vector3.new(w + 0.6, 0.8, d + 0.6), at(0, h + 0.4, d / 2), shade(cream, 0.85), SOLID)
	-- the tall red middle bay with the name
	box(m, "Tower", Vector3.new(14, h + 8 - 12.4, 3), at(0, (12.4 + h + 8) / 2, 0.5), red, SOLID)
	box(m, "TowerCap", Vector3.new(15, 1, 4), at(0, h + 8.5, 0.5), C.Brass, METAL)
	for _, x in { -6.6, 6.6 } do
		box(m, "TowerTube", Vector3.new(0.4, h - 5, 0.4), at(x, (12.4 + h + 7.6) / 2, -1.1), C.Cheese, GLOW)
	end
	local name =
		box(m, "NameSign", Vector3.new(12, 4.2, 0.4), at(0, h + 2.4, -1.2), Color3.fromRGB(40, 30, 40), TRIM)
	lettering(name, "ROQUEFORT", C.Cheese, true, Enum.Font.GothamBlack)
	-- a stepped top with a glowing star, and a gold line along the roof edge
	box(m, "TowerStep", Vector3.new(9, 3, 2.4), at(0, h + 10.5, 0.5), red, SOLID)
	box(m, "TowerStepCap", Vector3.new(9.8, 0.6, 3), at(0, h + 12.2, 0.5), C.Brass, METAL)
	ball(m, "Star", 2.4, at(0, h + 13.8, 0.5), C.Cheese, GLOW)
	box(m, "RoofLine", Vector3.new(w + 0.6, 0.35, 0.35), at(0, h + 0.15, -0.45), C.Cheese, GLOW)
	-- marquee
	box(m, "Marquee", Vector3.new(30, 3.4, 7), at(0, 10.7, -3.5), Color3.fromRGB(40, 40, 54), TRIM)
	local glow = box(m, "MarqueeGlow", Vector3.new(29, 0.2, 6.4), at(0, 8.95, -3.6), SHOP_GLOW, GLOW)
	Build.pointLight(glow, SHOP_GLOW, 24, 1.4)
	local board = box(m, "MarqueeBoard", Vector3.new(28, 2.4, 0.2), at(0, 10.7, -7.1), C.White, TRIM)
	lettering(board, "THE BIG MELT ★ SAY CHEESE 3", C.RedDark, true, Enum.Font.GothamBlack)
	for _, y in { 9.15, 12.25 } do
		box(m, "MarqueeTube", Vector3.new(30.2, 0.3, 0.3), at(0, y, -7.15), C.Cheese, GLOW)
	end
	for i = 0, 13 do -- a row of bulbs under the front edge
		ball(m, "Bulb", 0.45, at(-14.3 + i * 2.2, 8.75, -7.05), C.WarmLight, GLOW)
	end
	-- doors and poster cases
	box(m, "Doors", Vector3.new(16, 7, 0.2), at(0, 3.5, -0.05), SHOP_GLOW, GLOW)
	for i = -2, 2 do
		box(m, "DoorMullion", Vector3.new(0.3, 7.1, 0.3), at(i * 4, 3.55, -0.15), C.Brass, METAL)
	end
	for _, spec in
		{
			{ x = -15, text = "COMING SOON\nRISE OF THE\nMOZZARELLA" },
			{ x = 15, text = "LATE SHOW\nTHE CURDLING" },
		}
	do
		local case = box(
			m,
			"PosterCase",
			Vector3.new(4, 5.6, 0.3),
			at(spec.x, 4.6, -0.12),
			Color3.fromRGB(60, 40, 70),
			TRIM
		)
		lettering(case, spec.text, C.Cheese, true)
	end
	-- tall windows either side of the tower, a few with someone still working late
	local rng = Random.new(77)
	for _, side in { -1, 1 } do
		for i = 0, 2 do
			local x = side * (10.5 + i * 4.5)
			local lit = rng:NextNumber() < 0.35
			box(
				m,
				"TallWindow",
				Vector3.new(2.4, 7, 0.12),
				at(x, 18, -0.04),
				if lit then pick(rng, LIT) else DARK_GLASS,
				if lit then GLOW else TRIM
			)
			box(m, "WindowHead", Vector3.new(3, 0.5, 0.4), at(x, 21.75, -0.2), red, TRIM)
			box(m, "Sill", Vector3.new(3, 0.3, 0.5), at(x, 14.35, -0.25), red, TRIM)
		end
	end
end

local function townHall(parent: Instance)
	local m = Build.model(parent, "TownHall")
	local zc = 64.5
	local w, d, storey = 57, 30, 11
	local h = 2 * storey
	local origin = CFrame.lookAt(Vector3.new(STREET.x1 + 32, F, zc), Vector3.new(STREET.x1 + 31, F, zc))
	local function at(x: number, y: number, z: number): CFrame
		return origin * CFrame.new(x, y, z)
	end
	local trim = Color3.fromRGB(246, 238, 222)
	building(m, origin, {
		width = w,
		depth = d,
		floors = 2,
		storey = storey,
		wall = STONE,
		material = Enum.Material.SmoothPlastic,
		trim = trim,
		roof = "flat",
		ground = "plain",
		lit = 0.3,
		windowWidth = 3.2,
		tank = false,
		seed = 301,
	})
	-- portico: steps, columns, the name and a pediment
	box(m, "PorticoFloor", Vector3.new(24, 1.5, 5), at(0, 0.75, -2.5), STONE, SOLID)
	box(m, "Step", Vector3.new(24, 1, 1.2), at(0, 0.5, -5.6), shade(STONE, 0.95), SOLID)
	box(m, "Step", Vector3.new(24, 0.5, 1.2), at(0, 0.25, -6.8), shade(STONE, 0.9), SOLID)
	for _, x in { -9, -3, 3, 9 } do
		post(m, "Column", 15, 1.8, at(x, 1.5, -3.6), trim, SOLID)
		box(m, "Capital", Vector3.new(2.6, 0.6, 2.6), at(x, 16.8, -3.6), trim, TRIM)
	end
	box(m, "Entablature", Vector3.new(22, 2.2, 5.4), at(0, 18.2, -2.7), STONE, SOLID)
	local plaque = box(m, "NamePlate", Vector3.new(16, 1.4, 0.1), at(0, 18.2, -5.45), STONE, TRIM)
	lettering(plaque, "TOWN HALL", C.Navy, false, Enum.Font.GothamBlack)
	for _, side in { -1, 1 } do
		wedge(
			m,
			"Pediment",
			Vector3.new(5.4, 4, 11),
			at(side * 5.5, 21.3, -2.7) * yaw(-side * 90),
			STONE,
			SOLID
		)
	end
	box(m, "Door", Vector3.new(6, 9, 0.3), at(0, 6, -0.15), C.WoodDark, TRIM)
	cyl(m, "Fanlight", 0.2, 6, at(0, 10.5, -0.05) * Build.ALONG_Z, SHOP_GLOW, GLOW)
	-- clock tower
	local tz = d / 2 + 2
	local base = h + 1.3
	box(m, "TowerShaft", Vector3.new(12, 26, 12), at(0, base + 13, tz), STONE, SOLID)
	box(m, "TowerBand", Vector3.new(13, 1, 13), at(0, base + 26.5, tz), trim, TRIM)
	box(m, "Belfry", Vector3.new(10, 8, 10), at(0, base + 31, tz), STONE, SOLID)
	for _, face in
		{
			at(0, base + 31, tz - 5.05),
			at(5.05, base + 31, tz) * yaw(-90),
			at(-5.05, base + 31, tz) * yaw(90),
			at(0, base + 31, tz + 5.05) * yaw(180),
		}
	do
		box(m, "BelfryOpening", Vector3.new(4, 5.4, 0.2), face, Color3.fromRGB(30, 30, 40), TRIM)
	end
	box(m, "BelfryCap", Vector3.new(11, 0.8, 11), at(0, base + 35.4, tz), trim, TRIM)
	post(m, "Drum", 2, 8.4, at(0, base + 35.8, tz), STONE, TRIM)
	ball(m, "Dome", 8.4, at(0, base + 37.8, tz), COPPER, TRIM)
	post(m, "Lantern", 3, 1.8, at(0, base + 41.6, tz), COPPER, TRIM)
	post(m, "Spire", 4.5, 0.35, at(0, base + 44.6, tz), C.Brass, METAL)
	ball(m, "Finial", 1.1, at(0, base + 49.1, tz), C.Brass, METAL)
	-- clocks on the street side and the north side (local +X is north)
	clockFace(m, at(0, base + 18, tz - 6.02), 9)
	clockFace(m, at(6.02, base + 18, tz) * yaw(-90), 9)
end

---------------------------------------------------------------------------
-- Ground, lanes and lamps between the rows
---------------------------------------------------------------------------
local function townGround(parent: Instance)
	local m = Build.model(parent, "TownGround")
	local function slab(
		name: string,
		x0: number,
		z0: number,
		x1: number,
		z1: number,
		top: number,
		colour: Color3,
		material: Enum.Material
	)
		box(
			m,
			name,
			Vector3.new(x1 - x0, 1, z1 - z0),
			CFrame.new((x0 + x1) / 2, top - 0.5, (z0 + z1) / 2),
			colour,
			{ CanTouch = false, CastShadow = false, Material = material }
		)
	end
	local lane, walk = GRASS + 0.06, GRASS + 0.3
	local asphalt, concrete = Enum.Material.Asphalt, Enum.Material.Concrete
	-- back lanes behind the grounds
	slab("Lane", -110, -156, 210, -150, lane, C.Asphalt, asphalt)
	slab("Pavement", -110, -157, 210, -156, walk, C.Concrete, concrete)
	slab("Lane", -68, -150, -62, 18, lane, C.Asphalt, asphalt)
	slab("Pavement", -69, -150, -68, 18, walk, C.Concrete, concrete)
	slab("Lane", 170, -150, 176, 18, lane, C.Asphalt, asphalt)
	slab("Pavement", 176, -150, 177, 18, walk, C.Concrete, concrete)
	slab("Lane", -110, 128, 210, 134, lane, C.Asphalt, asphalt)
	slab("Pavement", -110, 134, 210, 135, walk, C.Concrete, concrete)
	-- the cross streets at both ends of the main street
	slab("CrossStreet", STREET.x0 - 24, -20, STREET.x0, 150, ROAD, C.Asphalt, asphalt)
	slab("CrossPavement", STREET.x0 - 27, -20, STREET.x0 - 24, 150, F, C.ConcreteLight, concrete)
	slab("CrossStreet", STREET.x1, -20, STREET.x1 + 24, 150, ROAD, C.Asphalt, asphalt)
	slab("CrossPavement", STREET.x1 + 24, -20, STREET.x1 + 32, 150, F, C.ConcreteLight, concrete)
	for z = -12, 140, 12 do
		for _, x in { STREET.x0 - 12, STREET.x1 + 12 } do
			if z < 50 or z > 80 then
				box(m, "LaneDash", Vector3.new(0.5, 0.04, 5), CFrame.new(x, ROAD + 0.02, z), C.White, TRIM)
			end
		end
	end
	-- lamps along the lanes (glowing heads only, no real lights)
	for _, x in { -80, -20, 40, 100, 160 } do
		laneLamp(m, CFrame.new(x, lane, -150.6) * yaw(180))
	end
	for _, z in { -120, -70, -20 } do
		laneLamp(m, CFrame.new(-62.6, lane, z) * yaw(90))
		laneLamp(m, CFrame.new(170.6, lane, z) * yaw(-90))
	end
	for _, x in { -80, -20, 40, 100, 160 } do
		laneLamp(m, CFrame.new(x, lane, 128.6))
	end
	for _, z in { 10, 40, 92, 122 } do
		laneLamp(m, CFrame.new(STREET.x0 - 25.4, F, z) * yaw(-90))
		laneLamp(m, CFrame.new(STREET.x1 + 25.4, F, z) * yaw(90))
	end
end

-- Invisible walls around everywhere players may go.
local function boundaries(parent: Instance)
	local m = Build.model(parent, "Boundaries")
	local function wall(x0: number, z0: number, x1: number, z1: number)
		box(
			m,
			"Boundary",
			Vector3.new(x1 - x0, 170, z1 - z0),
			CFrame.new((x0 + x1) / 2, 70, (z0 + z1) / 2),
			C.White,
			INVISIBLE
		)
	end
	local north, west, east = Layout.BackAlley.z0, -44.6, 152.6
	wall(west - 1, north - 1.1, west, STREET.frontNorth + 0.2) -- behind the west fence
	wall(east, north - 1.1, east + 1, STREET.frontNorth + 0.2) -- behind the east fence
	wall(west - 1, north - 1.1, east + 1, north - 0.1) -- behind the back alley fence
	wall(STREET.closedWest, STREET.frontNorth - 1, west - 1, STREET.frontNorth) -- shop fronts by the dock
	wall(east + 1, STREET.frontNorth - 1, STREET.closedEast, STREET.frontNorth) -- by the plaza
	wall(STREET.closedWest - 1, STREET.frontNorth - 1, STREET.closedWest, STREET.frontSouth + 1.1) -- roadworks
	wall(STREET.closedEast, STREET.frontNorth - 1, STREET.closedEast + 1, STREET.frontSouth + 1.1)
	wall(STREET.closedWest, STREET.frontSouth + 0.1, STREET.closedEast, STREET.frontSouth + 1.1) -- shops
end

---------------------------------------------------------------------------
-- Distant blocks, to give the night a skyline
---------------------------------------------------------------------------
local function farBlock(parent: Instance, base: CFrame, w: number, d: number, h: number, rng: Random)
	local m = Build.model(parent, "FarBlock")
	local colour = pick(rng, FAR_COLOURS)
	box(m, "Block", Vector3.new(w, h, d), base * CFrame.new(0, h / 2 - 1, d / 2), colour, TRIM)
	box(
		m,
		"Crown",
		Vector3.new(w + 1, 1.6, d + 1),
		base * CFrame.new(0, h - 0.2, d / 2),
		shade(colour, 0.75),
		TRIM
	)
	local cols = math.max(1, math.floor((w - 4) / 5))
	local rows = math.max(1, math.floor((h - 8) / 7))
	local used: { [number]: boolean } = {}
	for _ = 1, rng:NextInteger(6, 11) do
		local c, r = rng:NextInteger(1, cols), rng:NextInteger(1, rows)
		if not used[c * 1000 + r] then
			used[c * 1000 + r] = true
			box(
				m,
				"Lit",
				Vector3.new(2.6, 3.6, 0.2),
				base
					* CFrame.new(
						-w / 2 + 2 + (c - 0.5) * (w - 4) / cols,
						4 + (r - 0.5) * (h - 8) / rows,
						-0.08
					),
				pick(rng, LIT),
				GLOW
			)
		end
	end
	-- some step back near the top, some carry an antenna or a water tank
	local top = h + 0.6
	local roll = rng:NextNumber()
	if roll < 0.4 then
		local th = rng:NextNumber(8, 16)
		box(
			m,
			"Setback",
			Vector3.new(w * 0.6, th, d * 0.6),
			base * CFrame.new(0, top + th / 2, d / 2),
			colour,
			TRIM
		)
		top += th
	elseif roll < 0.6 then
		post(m, "TankSilhouette", 6, 6, base * CFrame.new(w / 4, top, d / 2), shade(colour, 0.7), TRIM)
	end
	if h > 80 or rng:NextNumber() < 0.25 then
		post(m, "Antenna", 8, 0.4, base * CFrame.new(-w / 5, top, d / 2), C.Charcoal, TRIM)
		ball(m, "AircraftLight", 1.2, base * CFrame.new(-w / 5, top + 8.4, d / 2), C.Red, GLOW)
	end
end

local function skyline(parent: Instance)
	local m = Build.model(parent, "Skyline")
	local rng = Random.new(404)
	local function line(from: Vector3, to: Vector3, facing: Vector3, slots: { number })
		local along = (to - from).Unit
		local done = 0
		for _, slot in slots do
			local w = slot - rng:NextNumber(4, 10)
			local centre = from + along * (done + slot / 2)
			done += slot
			farBlock(m, CFrame.lookAt(centre, centre + facing), w, 30, rng:NextNumber(30, 96), rng)
		end
	end
	local slots = { 44, 40, 52, 38, 48, 42, 56, 40, 50, 30 }
	line(Vector3.new(-170, GRASS, -245), Vector3.new(270, GRASS, -245), SOUTH, slots)
	line(Vector3.new(270, GRASS, 215), Vector3.new(-170, GRASS, 215), NORTH, slots)
	local sides = { 50, 44, 60, 40, 56, 48, 62, 50, 50 }
	line(Vector3.new(-245, GRASS, 215), Vector3.new(-245, GRASS, -245), EAST, sides)
	line(Vector3.new(345, GRASS, -245), Vector3.new(345, GRASS, 215), WEST, sides)
end

---------------------------------------------------------------------------
-- Putting the town together
---------------------------------------------------------------------------
function Backdrop.build(parent: Instance)
	local town = Build.model(parent, "Town")
	townGround(town)
	boundaries(town)

	-- behind the back alley: houses, the cheese factory, a warehouse and flats
	local northRow = Build.model(town, "NorthRow")
	row(northRow, Vector3.new(-100, GRASS, -157), Vector3.new(10, GRASS, -157), SOUTH, {
		{ width = 24, depth = 26, floors = 3, roof = "gable", ground = "house", seed = 101 },
		{ width = 22, depth = 24, floors = 3, roof = "front", ground = "house", seed = 102 },
		{ width = 24, depth = 28, floors = 4, roof = "flat", ground = "plain", seed = 103 },
		{ width = 22, depth = 24, floors = 3, roof = "gable", ground = "house", seed = 104 },
		{ width = 18, depth = 24, floors = 4, roof = "front", ground = "house", seed = 105 },
	})
	cheeseFactory(northRow)
	row(northRow, Vector3.new(100, GRASS, -157), Vector3.new(200, GRASS, -157), SOUTH, {
		{
			width = 26,
			depth = 30,
			floors = 2,
			storey = 10,
			roof = "flat",
			ground = "roller",
			wall = Color3.fromRGB(150, 112, 92),
			material = Enum.Material.Brick,
			seed = 111,
		},
		{ width = 24, depth = 26, floors = 4, roof = "flat", ground = "plain", tank = true, seed = 112 },
		{ width = 26, depth = 26, floors = 3, roof = "gable", ground = "house", seed = 113 },
		{ width = 24, depth = 28, floors = 5, roof = "flat", ground = "plain", seed = 114 },
	})

	-- west of the side path
	row(town, Vector3.new(-69, GRASS, -150), Vector3.new(-69, GRASS, 18), EAST, {
		{ width = 24, depth = 26, floors = 3, roof = "gable", ground = "house", seed = 121 },
		{ width = 22, depth = 24, floors = 3, roof = "front", ground = "house", seed = 122 },
		{ width = 24, depth = 28, floors = 4, roof = "flat", ground = "plain", tank = true, seed = 123 },
		{ width = 22, depth = 24, floors = 3, roof = "gable", ground = "house", seed = 124 },
		{ width = 22, depth = 22, floors = 2, roof = "front", ground = "house", seed = 125 },
		{ width = 24, depth = 26, floors = 4, roof = "flat", ground = "plain", seed = 126 },
		{ width = 30, depth = 26, floors = 3, roof = "gable", ground = "house", seed = 127 },
	})

	-- east of the service yard, with a radio mast on the tallest block
	local eastRow = row(town, Vector3.new(177, GRASS, -150), Vector3.new(177, GRASS, 18), WEST, {
		{ width = 26, depth = 28, floors = 5, roof = "flat", ground = "plain", tank = false, seed = 131 },
		{ width = 24, depth = 24, floors = 3, roof = "gable", ground = "house", seed = 132 },
		{ width = 24, depth = 24, floors = 3, roof = "front", ground = "house", seed = 133 },
		{
			width = 26,
			depth = 30,
			floors = 2,
			storey = 10,
			roof = "flat",
			ground = "roller",
			wall = Color3.fromRGB(120, 128, 140),
			material = Enum.Material.Concrete,
			seed = 134,
		},
		{ width = 22, depth = 24, floors = 3, roof = "gable", ground = "house", seed = 135 },
		{ width = 24, depth = 26, floors = 4, roof = "flat", ground = "plain", tank = true, seed = 136 },
		{ width = 22, depth = 24, floors = 3, roof = "front", ground = "house", seed = 137 },
	})
	local mast = Build.model(town, "RadioMast")
	local mastBase = eastRow[1] * CFrame.new(0, 5 * 9 + 1.45, 16)
	for i, spec in { { 12, 1.2 }, { 10, 0.8 }, { 8, 0.45 } } do
		local y = ({ 0, 12, 22 })[i]
		post(
			mast,
			"Mast",
			spec[1],
			spec[2],
			mastBase * CFrame.new(0, y, 0),
			if i == 2 then C.White else C.Red,
			TRIM
		)
	end
	ball(mast, "WarningLight", 1, mastBase * CFrame.new(0, 30.4, 0), C.Red, GLOW)
	ball(mast, "WarningLight", 0.9, mastBase * CFrame.new(0, 17, 0), C.Red, GLOW)
	cyl(mast, "Dish", 0.4, 2.6, mastBase * CFrame.new(0, 9, -0.9) * Build.ALONG_Z, C.White, TRIM)

	-- the street's own buildings: on the museum's side, past the dock and past the plaza
	local corners = Build.model(town, "StreetCorners")
	local westSide = row(
		corners,
		Vector3.new(STREET.x0, F, STREET.frontNorth),
		Vector3.new(-45.6, F, STREET.frontNorth),
		SOUTH,
		{
			{
				width = 26,
				depth = 24,
				floors = 4,
				roof = "flat",
				ground = "shop",
				shop = "CRUMB & CO. BAKERY",
				shopColour = C.RedDark,
				awning = true,
				seed = 141,
			},
			{
				width = 24,
				depth = 24,
				floors = 3,
				roof = "gable",
				ground = "shop",
				shop = "WHEELY GOOD BIKES",
				shopColour = C.TealDark,
				seed = 142,
			},
			{
				width = 26,
				depth = 24,
				floors = 3,
				roof = "flat",
				ground = "shop",
				shop = "WHEY-TO-GO LAUNDROMAT",
				shopColour = Color3.fromRGB(50, 110, 170),
				open = true,
				seed = 143,
			},
			{
				width = 28.4,
				depth = 24,
				floors = 2,
				roof = "flat",
				ground = "shop",
				shop = "24/7 MINI MART",
				shopColour = Color3.fromRGB(36, 120, 70),
				open = true,
				tank = false,
				seed = 144,
			},
		}
	)
	laundromatExtras(corners, westSide[3])
	miniMartExtras(corners, westSide[4], 28.4)
	diner(corners)
	local eastSide = row(
		corners,
		Vector3.new(184, F, STREET.frontNorth),
		Vector3.new(STREET.x1, F, STREET.frontNorth),
		SOUTH,
		{
			{
				width = 22,
				depth = 24,
				floors = 3,
				roof = "front",
				ground = "shop",
				shop = "LOCKSMITH · WE OPEN ANYTHING",
				shopColour = C.Navy,
				seed = 151,
			},
			{ width = 24, depth = 24, floors = 4, roof = "flat", ground = "plain", seed = 152 },
			{ width = 22, depth = 24, floors = 3, roof = "gable", ground = "house", seed = 153 },
		}
	)
	locksmithExtras(corners, eastSide[1], 22)

	-- across the road, past the ends of the shop row
	row(
		corners,
		Vector3.new(STREET.x0, F, STREET.frontSouth),
		Vector3.new(-83.4, F, STREET.frontSouth),
		NORTH,
		{
			{
				width = 22,
				depth = 18,
				floors = 3,
				roof = "gable",
				ground = "shop",
				shop = "MOZZA PIZZA",
				shopColour = C.Red,
				awning = true,
				open = true,
				seed = 161,
			},
			{
				width = 22,
				depth = 18,
				floors = 4,
				roof = "flat",
				ground = "shop",
				shop = "PAGE TURNERS BOOKS",
				shopColour = C.LeafDark,
				seed = 162,
			},
			{
				width = 22.6,
				depth = 18,
				floors = 3,
				roof = "front",
				ground = "shop",
				shop = "TAILOR",
				shopColour = C.Purple,
				seed = 163,
			},
		}
	)
	row(
		corners,
		Vector3.new(179.4, F, STREET.frontSouth),
		Vector3.new(STREET.x1, F, STREET.frontSouth),
		NORTH,
		{
			{
				width = 24,
				depth = 18,
				floors = 3,
				roof = "flat",
				ground = "shop",
				shop = "THE MELT HOUSE",
				shopColour = C.Orange,
				open = true,
				seed = 171,
			},
			{
				width = 24,
				depth = 18,
				floors = 4,
				roof = "gable",
				ground = "shop",
				shop = "NEWS & SWEETS",
				shopColour = C.Navy,
				awning = true,
				seed = 172,
			},
			{
				width = 24.6,
				depth = 18,
				floors = 3,
				roof = "front",
				ground = "shop",
				shop = "PETAL PUSHERS FLOWERS",
				shopColour = C.Pink,
				awning = true,
				seed = 173,
			},
		}
	)

	-- roadworks at both ends, and what closes off the view beyond them
	roadClosure(town, STREET.closedWest + 0.2, 1, "FONDUE MAIN\nBURST\nSORRY!", "fondue")
	roadClosure(town, STREET.closedEast - 0.2, -1, "RUNAWAY\nCHEESE\nSORRY!", "wheel")
	local ends = Build.model(town, "StreetEnds")
	cinema(ends)
	row(ends, Vector3.new(STREET.x0 - 27, F, -20), Vector3.new(STREET.x0 - 27, F, 41.5), EAST, {
		{ width = 30, depth = 26, floors = 4, roof = "flat", ground = "plain", seed = 191 },
		{ width = 31, depth = 26, floors = 3, roof = "gable", ground = "house", seed = 192 },
	})
	row(ends, Vector3.new(STREET.x0 - 27, F, 87.5), Vector3.new(STREET.x0 - 27, F, 150), EAST, {
		{ width = 30, depth = 26, floors = 3, roof = "front", ground = "house", seed = 193 },
		{ width = 32, depth = 26, floors = 5, roof = "flat", ground = "plain", seed = 194 },
	})
	townHall(ends)
	row(ends, Vector3.new(STREET.x1 + 32, F, 150), Vector3.new(STREET.x1 + 32, F, 93), WEST, {
		{ width = 28, depth = 26, floors = 4, roof = "flat", ground = "plain", seed = 195 },
		{ width = 29, depth = 26, floors = 3, roof = "gable", ground = "house", seed = 196 },
	})
	row(ends, Vector3.new(STREET.x1 + 32, F, 36), Vector3.new(STREET.x1 + 32, F, -20), WEST, {
		{ width = 28, depth = 26, floors = 3, roof = "front", ground = "house", seed = 197 },
		{ width = 28, depth = 26, floors = 4, roof = "flat", ground = "plain", seed = 198 },
	})

	-- tall flats behind the shops, with billboards facing the museum
	local southRow = row(town, Vector3.new(210, GRASS, 135), Vector3.new(-110, GRASS, 135), NORTH, {
		{ width = 36, depth = 30, floors = 6, roof = "flat", ground = "plain", seed = 181 },
		{ width = 32, depth = 28, floors = 5, roof = "flat", ground = "plain", tank = true, seed = 182 },
		{ width = 40, depth = 30, floors = 7, roof = "flat", ground = "plain", tank = false, seed = 183 },
		{ width = 30, depth = 26, floors = 5, roof = "gable", ground = "plain", seed = 184 },
		{ width = 36, depth = 30, floors = 6, roof = "flat", ground = "plain", seed = 185 },
		{ width = 34, depth = 28, floors = 5, roof = "flat", ground = "plain", tank = true, seed = 186 },
		{ width = 40, depth = 30, floors = 7, roof = "flat", ground = "plain", tank = false, seed = 187 },
		{ width = 36, depth = 28, floors = 6, roof = "flat", ground = "plain", seed = 188 },
		{ width = 36, depth = 30, floors = 5, roof = "gable", ground = "plain", seed = 189 },
	})
	billboard(
		town,
		southRow[3] * CFrame.new(0, 7 * 9 + 1.45, 8),
		26,
		10,
		"SEE SOMETHING? SAY SOMETHING!\n(after 9am please) — YOUR POLICE",
		C.Navy,
		C.White
	)
	billboard(
		town,
		southRow[7] * CFrame.new(0, 7 * 9 + 1.45, 8),
		26,
		10,
		"MOO-VELOUS MILK 🐄\nfrom very relaxed cows",
		C.Cream,
		C.RedDark
	)

	skyline(town)
	return town
end

return Backdrop
