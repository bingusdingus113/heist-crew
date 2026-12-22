--!strict
-- Everything outside the museum: the loading dock (spawn and getaway van), the front plaza with
-- the columned portico and a fountain, the side path, the back alley behind the staff wing, the
-- service yard, the street with a row of shops across it, the fence around it all, and the roofs
-- (rooftop units and the catwalk from the Stinky Room skylight to the Vault skylight).

local Build = require(script.Parent.Build)
local Arch = require(script.Parent.Arch)
local Exhibits = require(script.Parent.ExhibitProps)
local Layout = require(script.Parent.Layout)
local MeshKit = require(script.Parent.MeshKit)
local Props = require(script.Parent.Props)

-- the sculpted models (tools/sculpt), each a MeshKit.ModelData
local Meshes = {
	Hatchback = require(script.Parent.Meshes.Hatchback) :: MeshKit.ModelData,
	CatwalkStair = require(script.Parent.Meshes.CatwalkStair) :: MeshKit.ModelData,
	PorticoTop = require(script.Parent.Meshes.PorticoTop) :: MeshKit.ModelData,
	-- the locked plank gates across the alleys between the shops (tools/sculpt/props_street2.py)
	AlleyGate3 = require(script.Parent.Meshes.AlleyGate3) :: MeshKit.ModelData,
	AlleyGate4 = require(script.Parent.Meshes.AlleyGate4) :: MeshKit.ModelData,
	AlleyGate5 = require(script.Parent.Meshes.AlleyGate5) :: MeshKit.ModelData,
	AlleyGate6 = require(script.Parent.Meshes.AlleyGate6) :: MeshKit.ModelData,
	Uplight = require(script.Parent.Meshes.Uplight) :: MeshKit.ModelData,
	FenceBoards = require(script.Parent.Meshes.FenceBoards) :: MeshKit.ModelData,
	FencePost = require(script.Parent.Meshes.FencePost) :: MeshKit.ModelData,
	RailingPier = require(script.Parent.Meshes.RailingPier) :: MeshKit.ModelData,
	RailingWall = require(script.Parent.Meshes.RailingWall) :: MeshKit.ModelData,
	WarnSign = require(script.Parent.Meshes.WarnSign) :: MeshKit.ModelData,
	PlazaLamp = require(script.Parent.Meshes.PlazaLamp) :: MeshKit.ModelData,
	ParkBench = require(script.Parent.Meshes.ParkBench) :: MeshKit.ModelData,
	StreetBin = require(script.Parent.Meshes.StreetBin) :: MeshKit.ModelData,
	FireHydrant = require(script.Parent.Meshes.FireHydrant) :: MeshKit.ModelData,
	Mailbox = require(script.Parent.Meshes.Mailbox) :: MeshKit.ModelData,
	BusShelter = require(script.Parent.Meshes.BusShelter) :: MeshKit.ModelData,
	PoliceCar = require(script.Parent.Meshes.PoliceCar) :: MeshKit.ModelData,
	Fountain = require(script.Parent.Meshes.Fountain) :: MeshKit.ModelData,
	Pigeon = require(script.Parent.Meshes.Pigeon) :: MeshKit.ModelData,
	PigeonPeck = require(script.Parent.Meshes.PigeonPeck) :: MeshKit.ModelData,
	SleepingCat = require(script.Parent.Meshes.SleepingCat) :: MeshKit.ModelData,
	TicketBooth = require(script.Parent.Meshes.TicketBooth) :: MeshKit.ModelData,
	NoticeBoard = require(script.Parent.Meshes.NoticeBoard) :: MeshKit.ModelData,
	Planter14 = require(script.Parent.Meshes.Planter14) :: MeshKit.ModelData,
	Planter18 = require(script.Parent.Meshes.Planter18) :: MeshKit.ModelData,
	PedimentCheese = require(script.Parent.Meshes.PedimentCheese) :: MeshKit.ModelData,
	-- the stone mice either side of the front steps (tools/sculpt/props_statues.py)
	MouseStatueL = require(script.Parent.Meshes.MouseStatueL) :: MeshKit.ModelData,
	MouseStatueR = require(script.Parent.Meshes.MouseStatueR) :: MeshKit.ModelData,
	Dumpster = require(script.Parent.Meshes.Dumpster) :: MeshKit.ModelData,
	Forklift = require(script.Parent.Meshes.Forklift) :: MeshKit.ModelData,
	AirCon = require(script.Parent.Meshes.AirCon) :: MeshKit.ModelData,
	TurbineVent = require(script.Parent.Meshes.TurbineVent) :: MeshKit.ModelData,
	BarnLamp = require(script.Parent.Meshes.BarnLamp) :: MeshKit.ModelData,
	FloodBase = require(script.Parent.Meshes.FloodBase) :: MeshKit.ModelData,
	FloodHead = require(script.Parent.Meshes.FloodHead) :: MeshKit.ModelData,
	Generator = require(script.Parent.Meshes.Generator) :: MeshKit.ModelData,
	GasMeters = require(script.Parent.Meshes.GasMeters) :: MeshKit.ModelData,
	Keypad = require(script.Parent.Meshes.Keypad) :: MeshKit.ModelData,
	RoofLadder = require(script.Parent.Meshes.RoofLadder) :: MeshKit.ModelData,
	Drainpipe = require(script.Parent.Meshes.Drainpipe) :: MeshKit.ModelData,
	-- the shops across the street and the Hall's roof balustrade (props_facade.py)
	ShopDoor = require(script.Parent.Meshes.ShopDoor) :: MeshKit.ModelData,
	BalustradeBay = require(script.Parent.Meshes.BalustradeBay) :: MeshKit.ModelData,
	BalustradePier = require(script.Parent.Meshes.BalustradePier) :: MeshKit.ModelData,
	RoofUrn = require(script.Parent.Meshes.RoofUrn) :: MeshKit.ModelData,
	-- the vault's outside in the back alley (props_bunker.py)
	VaultPier = require(script.Parent.Meshes.VaultPier) :: MeshKit.ModelData,
	VaultCoping = require(script.Parent.Meshes.VaultCoping) :: MeshKit.ModelData,
	AlarmBell = require(script.Parent.Meshes.AlarmBell) :: MeshKit.ModelData,
	SecurityFlood = require(script.Parent.Meshes.SecurityFlood) :: MeshKit.ModelData,
	CornerGuard = require(script.Parent.Meshes.CornerGuard) :: MeshKit.ModelData,
	-- roof clutter (props_rooftop.py)
	SatelliteDish = require(script.Parent.Meshes.SatelliteDish) :: MeshKit.ModelData,
	AlarmMast = require(script.Parent.Meshes.AlarmMast) :: MeshKit.ModelData,
	VentStack = require(script.Parent.Meshes.VentStack) :: MeshKit.ModelData,
	RoofDrain = require(script.Parent.Meshes.RoofDrain) :: MeshKit.ModelData,
	AirTerminal = require(script.Parent.Meshes.AirTerminal) :: MeshKit.ModelData,
	RoofCable = require(script.Parent.Meshes.RoofCable) :: MeshKit.ModelData,
}
-- a shop's sign board and cornice, by the shop's width (sign: the shop's width less 4)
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
local box, wedge, cyl, post = Build.box, Build.wedge, Build.cylinder, Build.post
local DECOR = { decor = true }
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
local F = Layout.FLOOR
local GRASS = Layout.GRASS
local ROAD = Layout.ROAD

local Exterior = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local STONE = Color3.fromRGB(226, 214, 190)
local STONE_DARK = Color3.fromRGB(196, 184, 160)
local PAVING = Color3.fromRGB(214, 204, 184)
local LAMP_GREEN = Color3.fromRGB(40, 70, 56)
local FENCE = Color3.fromRGB(150, 110, 72)

-- A paved slab with its top at F, cut around holes.
local function paving(
	parent: Instance,
	name: string,
	rect: Arch.Rect,
	colour: Color3,
	material: Enum.Material,
	holes: { Arch.Rect }?
)
	Arch.slab(parent, name, rect, -0.5, F, colour, { Material = material }, holes)
end

---------------------------------------------------------------------------
-- Small outdoor props
---------------------------------------------------------------------------
local function plazaLamp(parent: Instance, base: CFrame)
	local m = Build.model(parent, "PlazaLamp")
	post(m, "Foot", 2.2, 1.3, base, LAMP_GREEN, HIDDEN)
	post(m, "Pole", 10.8, 0.5, base, LAMP_GREEN, HIDDEN)
	local data = Meshes.PlazaLamp
	MeshKit.place(m, data, base)
	local globe = box(
		m,
		"Globe",
		Vector3.new(1, 1, 1),
		MeshKit.at(data, "GlobeR", base),
		C.WarmLight,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.pointLight(globe, C.WarmLight, 24, 1.1, true)
	return m
end

-- A park bench, its back toward +Z.
local function bench(parent: Instance, base: CFrame)
	local m = Build.model(parent, "ParkBench")
	box(m, "Seat", Vector3.new(5.9, 1.82, 1.5), base * CFrame.new(0, 0.91, -0.03), C.Wood, HIDDEN)
	box(m, "Back", Vector3.new(5.9, 1.9, 0.3), base * CFrame.new(0, 2.75, 0.85), C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.ParkBench, base)
	return m
end

-- A round litter bin with a rain cap, its drum in `colour`.
local function bin(parent: Instance, base: CFrame, colour: Color3)
	local m = Build.model(parent, "Bin")
	post(m, "Body", 3.3, 1.9, base, colour, HIDDEN)
	MeshKit.place(m, Meshes.StreetBin, base, { colors = { Body = colour } })
	return m
end

-- A stone planter, 14 or 18 long, with a clipped hedge in flower. `turned` swaps it end for
-- end, so two planters of one length don't look alike.
local function planter(parent: Instance, base: CFrame, length: number, turned: boolean?)
	local m = Build.model(parent, "Planter")
	box(m, "Box", Vector3.new(length + 0.2, 1.8, 2.8), base * CFrame.new(0, 0.9, 0), STONE_DARK, HIDDEN)
	local data = if length >= 16 then Meshes.Planter18 else Meshes.Planter14
	MeshKit.place(m, data, if turned then base * yaw(180) else base)
	return m
end

local function fence(parent: Instance, a: Vector3, b: Vector3, height: number)
	local m = Build.model(parent, "Fence")
	local flatA, flatB = Vector3.new(a.X, 0, a.Z), Vector3.new(b.X, 0, b.Z)
	local length = (flatB - flatA).Magnitude
	local dir = (flatB - flatA).Unit
	local rot = CFrame.lookAt(Vector3.zero, dir) -- the rails and posts on local +X
	local count = math.max(1, math.floor(length / 8))
	local mid = (flatA + flatB) / 2
	-- one invisible wall to bump into; the boards, rails and posts are sculpted
	box(
		m,
		"Boards",
		Vector3.new(0.6, height + 0.2, length),
		CFrame.new(mid.X, GRASS + (height + 0.2) / 2, mid.Z) * rot,
		FENCE,
		HIDDEN
	)
	local tall = height / 7
	for i = 0, count do
		local p = flatA:Lerp(flatB, i / count)
		MeshKit.place(
			m,
			Meshes.FencePost,
			CFrame.new(p.X, GRASS, p.Z) * rot,
			{ stretch = Vector3.new(1, tall, 1) }
		)
		if i < count then
			local q = flatA:Lerp(flatB, (i + 0.5) / count)
			MeshKit.place(
				m,
				Meshes.FenceBoards,
				CFrame.new(q.X, GRASS, q.Z) * rot,
				{ stretch = Vector3.new(1, tall, length / count / 8) }
			)
		end
	end
	return m
end

-- A low stone wall with iron railings between stone piers, along Z at `x`.
local function railing(parent: Instance, x: number, z0: number, z1: number)
	local m = Build.model(parent, "Railing")
	local length = z1 - z0
	local mid = (z0 + z1) / 2
	-- invisible stand-ins: the wall with its railings (too tall to hop) and the piers
	box(m, "LowWall", Vector3.new(1.5, 4.9, length), CFrame.new(x, F + 2.45, mid), STONE, HIDDEN)
	local piers = math.max(1, math.floor(length / 9))
	local span = length / piers
	for i = 0, piers do
		local z = z0 + span * i
		box(m, "Pier", Vector3.new(1.8, 5.2, 1.8), CFrame.new(x, F + 2.6, z), STONE, HIDDEN)
		MeshKit.place(m, Meshes.RailingPier, CFrame.new(x, F, z))
		if i < piers then
			MeshKit.place(
				m,
				Meshes.RailingWall,
				CFrame.new(x, F, z + span / 2),
				{ stretch = Vector3.new(1, 1, (span - 1.8) / 10) }
			)
		end
	end
	return m
end

local function fountain(parent: Instance, centre: CFrame)
	local m = Build.model(parent, "Fountain")
	-- invisible stand-ins: the pool wall as a ring of blocks, the pool floor, the column and bowl
	local segments = 20
	for i = 0, segments - 1 do
		local around = centre * CFrame.Angles(0, i * 2 * math.pi / segments, 0)
		box(m, "Rim", Vector3.new(2.2, 1.7, 0.9), around * CFrame.new(0, 0.85, -6.25), STONE, HIDDEN)
	end
	post(m, "Basin", 0.34, 11.6, centre, STONE_DARK, HIDDEN)
	post(m, "Column", 4.5, 1.6, centre, STONE, HIDDEN)
	post(m, "Bowl", 1.5, 4.9, centre * CFrame.new(0, 3.5, 0), STONE, HIDDEN)
	MeshKit.place(m, Meshes.Fountain, centre)
	-- spray thrown up off the golden cheese
	local spout = box(m, "Spout", Vector3.new(0.4, 0.4, 0.4), centre * CFrame.new(0, 7.8, 0), C.Sky, {
		decor = true,
		Transparency = 1,
	})
	local water = Instance.new("ParticleEmitter")
	water.Name = "Spray"
	water.Color = ColorSequence.new(Color3.fromRGB(200, 230, 255))
	water.LightEmission = 0.3
	water.Size =
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0.15) })
	water.Transparency =
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.2), NumberSequenceKeypoint.new(1, 0.9) })
	water.Lifetime = NumberRange.new(0.9, 1.2)
	water.Rate = 70
	water.Speed = NumberRange.new(5, 6.5)
	water.SpreadAngle = Vector2.new(22, 22)
	water.Acceleration = Vector3.new(0, -16, 0)
	water.EmissionDirection = Enum.NormalId.Top
	water.Parent = spout
	local glow = box(
		m,
		"Glow",
		Vector3.new(0.2, 0.2, 0.2),
		centre * CFrame.new(0, 1.4, 0),
		C.Sky,
		{ decor = true, Transparency = 1 }
	)
	Build.pointLight(glow, Color3.fromRGB(120, 190, 255), 12, 0.8)
	return m
end

-- A plump town pigeon, pecking at the ground when `peck`. Faces -Z.
local function pigeon(parent: Instance, base: CFrame, peck: boolean?)
	local m = Build.model(parent, "Pigeon")
	MeshKit.place(m, if peck then Meshes.PigeonPeck else Meshes.Pigeon, base)
	return m
end

-- A ginger cat asleep in a loaf, dreaming. Faces -Z.
local function sleepingCat(parent: Instance, base: CFrame)
	local m = Build.model(parent, "SleepingCat")
	MeshKit.place(m, Meshes.SleepingCat, base)
	Exhibits.writeOn(m, Meshes.SleepingCat, "Zzz", base, "z Z z", { color = C.White })
	return m
end

-- The plaza's carnival ticket booth, shut for the night: marquee, shutter, CLOSED card, prices.
local function ticketBooth(parent: Instance, base: CFrame)
	local m = Build.model(parent, "TicketBooth")
	local data = Meshes.TicketBooth
	box(m, "Body", Vector3.new(6.6, 6.4, 5.6), base * CFrame.new(0, 3.2, 0), C.Teal, HIDDEN)
	box(m, "Roof", Vector3.new(7.5, 1.9, 6.5), base * CFrame.new(0, 7.4, 0), C.TealDark, HIDDEN)
	box(m, "Counter", Vector3.new(5, 0.3, 1), base * CFrame.new(0, 3.3, -2.9), C.WoodLight, HIDDEN)
	MeshKit.place(m, data, base)
	Exhibits.writeOn(m, data, "Sign", base, "TICKETS", { color = C.RedDark })
	Exhibits.writeOn(m, data, "Closed", base, "CLOSED", { color = C.Red, font = Enum.Font.GothamBlack })
	Exhibits.writeOn(
		m,
		data,
		"Prices",
		base,
		"ADULT $5\nKIDS $2\nMICE FREE",
		{ color = C.Cream, font = Enum.Font.PermanentMarker }
	)
	-- the marquee bulbs throw a little warm light on the plaza
	local glow =
		box(m, "MarqueeGlow", Vector3.new(0.2, 0.2, 0.2), base * CFrame.new(0, 7.6, -3.8), C.WarmLight, {
			decor = true,
			Transparency = 1,
		})
	Build.pointLight(glow, Color3.fromRGB(255, 214, 160), 12, 0.7)
	return m
end

-- A commercial dumpster, 7 by 4, its body in `colour`, one lid propped open by a stuffed bag.
-- Faces -Z; the closed lid's top (5.08 up, on the left) is where the alley cat sleeps.
local function dumpster(parent: Instance, base: CFrame, label: string, colour: Color3)
	local m = Build.model(parent, "Dumpster")
	box(m, "Body", Vector3.new(7.1, 4.5, 4.1), base * CFrame.new(0, 2.62, 0), colour, HIDDEN)
	MeshKit.place(m, Meshes.Dumpster, base, { colors = { Body = colour } })
	Exhibits.writeOn(
		m,
		Meshes.Dumpster,
		"Label",
		base,
		label,
		{ color = C.Black, font = Enum.Font.GothamBlack }
	)
	return m
end

-- Little round-nosed hatchback (sculpted), about 11 long, its body in `colour`. Front faces -Z.
local function car(parent: Instance, base: CFrame, colour: Color3, plate: string, police: boolean?)
	local m = Build.model(parent, if police then "PoliceCar" else "Car")
	local data = if police then Meshes.PoliceCar else Meshes.Hatchback
	local body = box(m, "Body", Vector3.new(5.4, 2.4, 11), base * CFrame.new(0, 2.1, 0), colour, HIDDEN)
	box(m, "Cabin", Vector3.new(4.6, 2.2, 6.2), base * CFrame.new(0, 4.2, 0.85), colour, HIDDEN)
	MeshKit.place(m, data, base, if police then nil else { colors = { Paint = colour } })
	for _, name in { "PlateFront", "PlateBack" } do
		Exhibits.writeOn(m, data, name, base, plate, { color = C.Navy, font = Enum.Font.GothamBlack })
	end
	m.PrimaryPart = body
	return m
end

-- The town's only police car, parked for the night with its lights off.
local function policeCar(parent: Instance, base: CFrame)
	local m = car(parent, base, C.White, "COP 1", true)
	local data = Meshes.PoliceCar
	for _, door in { "DoorR", "DoorL" } do
		Exhibits.writeOn(m, data, door, base, "POLICE", { color = C.White, font = Enum.Font.GothamBlack })
	end
	Exhibits.writeOn(
		m,
		data,
		"Note",
		base,
		"BACK AT 9\nzzz",
		{ color = C.Black, font = Enum.Font.PermanentMarker }
	)
	return m
end

-- A warehouse forklift with its forks out toward -Z.
local function forklift(parent: Instance, base: CFrame)
	local m = Build.model(parent, "Forklift")
	box(m, "Body", Vector3.new(4, 3.4, 7), base * CFrame.new(0, 2.25, 1.0), C.Orange, HIDDEN)
	box(m, "Mast", Vector3.new(2.4, 8, 0.6), base * CFrame.new(0, 4.4, -2.75), C.Charcoal, HIDDEN)
	MeshKit.place(m, Meshes.Forklift, base)
	return m
end

-- A condenser unit, 5 by 4, with a fan on top.
local function acUnit(parent: Instance, base: CFrame)
	local m = Build.model(parent, "AirCon")
	box(m, "Body", Vector3.new(5, 3.2, 4), base * CFrame.new(0, 1.6, 0), C.Steel, HIDDEN)
	MeshKit.place(m, Meshes.AirCon, base)
	return m
end

-- A whirlybird roof vent.
local function vent(parent: Instance, base: CFrame)
	local m = Build.model(parent, "Vent")
	post(m, "Stack", 3.1, 1.5, base, C.Steel, HIDDEN)
	MeshKit.place(m, Meshes.TurbineVent, base, { shadows = false })
	return m
end

-- A gooseneck barn lamp on a wall; `base` is on the wall's face, looking out of it.
local function wallLamp(parent: Instance, base: CFrame)
	local m = Build.model(parent, "WallLamp")
	MeshKit.place(m, Meshes.BarnLamp, base, { shadows = false })
	local bulb =
		box(m, "Bulb", Vector3.new(0.2, 0.2, 0.2), MeshKit.at(Meshes.BarnLamp, "Bulb", base), C.WarmLight, {
			decor = true,
			Transparency = 1,
		})
	Build.spotLight(bulb, Enum.NormalId.Front, C.WarmLight, 20, 90, 1.6)
	return m
end

-- A cast-iron drainpipe from the ground up to `top`; `base` is on the wall's face at the ground.
local function drainpipe(parent: Instance, base: CFrame, top: number)
	local m = Build.model(parent, "Drainpipe")
	MeshKit.place(m, Meshes.Drainpipe, base, { scale = (top - base.Position.Y) / 15.08, shadows = false })
	return m
end

-- A ground floodlight: its foot turns toward `target` and its head tilts to light it.
local function floodlight(parent: Instance, base: CFrame, target: Vector3)
	local m = Build.model(parent, "Floodlight")
	local pivot = (base * CFrame.new(0, 0.95, 0)).Position
	local foot = CFrame.lookAt(base.Position, Vector3.new(target.X, base.Position.Y, target.Z))
	box(m, "Foot", Vector3.new(1.6, 1.4, 1.2), foot * CFrame.new(0, 0.7, 0), C.Charcoal, HIDDEN)
	MeshKit.place(m, Meshes.FloodBase, foot)
	local head = CFrame.lookAt(pivot, target)
	MeshKit.place(m, Meshes.FloodHead, head)
	local lamp =
		box(m, "Head", Vector3.new(1.2, 1, 0.8), head, C.Charcoal, { decor = true, Transparency = 1 })
	local light = Build.spotLight(lamp, Enum.NormalId.Front, Color3.fromRGB(255, 226, 180), 40, 45, 2.2)
	light.Shadows = false
	return m
end

---------------------------------------------------------------------------
-- Loading dock: van, spawn, crates, forklift
---------------------------------------------------------------------------
local function dock(parent: Instance)
	local m = Build.model(parent, "LoadingDock")
	local d = Layout.Dock
	paving(m, "DockSlab", { x0 = d.x0, x1 = d.x1, z0 = 10.5, z1 = d.z1 }, C.Concrete, Enum.Material.Concrete)
	for x = -28, 56, 14 do
		box(
			m,
			"Joint",
			Vector3.new(0.15, 0.04, d.z1 - 10.5),
			CFrame.new(x, F + 0.01, (10.5 + d.z1) / 2),
			C.Charcoal,
			DECOR
		)
	end
	for _, x in { 3, 17 } do
		box(m, "BayLine", Vector3.new(0.5, 0.05, 14), CFrame.new(x, F + 0.02, 30), C.Stripe, DECOR)
	end
	box(m, "BayLineBack", Vector3.new(14.5, 0.05, 0.5), CFrame.new(10, F + 0.02, 23), C.Stripe, DECOR)
	local zone =
		box(m, "LoadingZone", Vector3.new(14, 0.05, 3), CFrame.new(10, F + 0.02, 39.5), C.Concrete, DECOR)
	Build.text(
		zone,
		Enum.NormalId.Top,
		"LOADING ZONE",
		{ color = C.Stripe, font = Enum.Font.GothamBlack, pixelsPerStud = 30 }
	)
	for i = 0, 9 do
		box(
			m,
			"Hazard",
			Vector3.new(1.4, 0.05, 1),
			CFrame.new(-27 + i * 6, F + 0.02, 11.2) * yaw(35),
			C.Stripe,
			DECOR
		)
	end
	-- keep the escape door clear
	local escape = Layout.Doors.HallEscape
	local red = Color3.fromRGB(176, 52, 46)
	local markW, markD = escape.width + 2, 8
	for _, side in { -1, 1 } do
		box(
			m,
			"KeepClearLine",
			Vector3.new(markW, 0.05, 0.5),
			CFrame.new(escape.x, F + 0.025, 15 + side * (markD / 2 - 0.25)),
			red,
			DECOR
		)
		box(
			m,
			"KeepClearLine",
			Vector3.new(0.5, 0.05, markD - 1),
			CFrame.new(escape.x + side * (markW / 2 - 0.25), F + 0.025, 15),
			red,
			DECOR
		)
	end
	local clear = box(
		m,
		"KeepClearText",
		Vector3.new(escape.width, 0.07, 3),
		CFrame.new(escape.x, F + 0.03, 16.5),
		C.Concrete,
		{ decor = true, Transparency = 1 }
	)
	Build.text(
		clear,
		Enum.NormalId.Top,
		"KEEP CLEAR",
		{ color = Color3.fromRGB(176, 52, 46), font = Enum.Font.GothamBlack, pixelsPerStud = 30 }
	)

	Props.van(m, CFrame.new(10, F, 31.5) * FACE_SOUTH)
	Props.cone(m, CFrame.new(3.5, F, 21.5))
	Props.cone(m, CFrame.new(17, F, 21.5))
	Props.bollard(m, CFrame.new(-7.5, F, 12.5))
	Props.bollard(m, CFrame.new(7.5, F, 12.5))
	Props.pallet(m, CFrame.new(-34, F, 20))
	Props.crate(m, CFrame.new(-35, F + 0.6, 19) * yaw(5), 4, "CHEESE")
	Props.crate(m, CFrame.new(-31, F + 0.6, 21) * yaw(-10), 3.4, nil)
	Props.crate(m, CFrame.new(-34.5, F + 4.6, 19.3) * yaw(20), 3, "THIS SIDE UP")
	Props.pallet(m, CFrame.new(-36, F, 30) * yaw(10))
	Props.crate(m, CFrame.new(-36, F + 0.6, 30) * yaw(14), 4, "AGED")
	Props.crate(m, CFrame.new(-26, F, 37) * yaw(-25), 3.2, nil)
	Props.cone(m, CFrame.new(-21, F, 31))
	forklift(m, CFrame.new(32, F, 30) * yaw(-150))
	Props.pallet(m, CFrame.new(38, F, 22) * yaw(4))
	Props.crate(m, CFrame.new(38, F + 0.6, 22) * yaw(6), 3.6, "GOUDA\nFRAGILE")
	Props.crate(m, CFrame.new(41.5, F, 25) * yaw(-12), 3, nil)
	bin(m, CFrame.new(-20, F, 12.6), Color3.fromRGB(60, 110, 160))
	bin(m, CFrame.new(-17.6, F, 12.6), Color3.fromRGB(60, 140, 80))
	Props.wallSign(
		m,
		CFrame.new(-24, F + 13.4, 10.5) * FACE_SOUTH,
		Vector2.new(8, 1.6),
		"LOADING DOCK",
		C.Charcoal,
		C.Stripe
	)

	-- the spawn pad, painted like the bay lines
	local spawn = Instance.new("SpawnLocation")
	spawn.Name = "Spawn"
	spawn.Anchored = true
	spawn.Neutral = true
	spawn.Duration = 0
	spawn.Size = Vector3.new(6, 0.1, 6)
	spawn.CFrame = CFrame.new(-10, F + 0.05, 28)
	spawn.Transparency = 1
	spawn.CanCollide = false
	spawn.Parent = m
	for _, offset in { Vector3.new(0, 0, -3), Vector3.new(0, 0, 3) } do
		box(
			m,
			"SpawnEdge",
			Vector3.new(6.4, 0.06, 0.4),
			CFrame.new(-10, F + 0.03, 28) + offset,
			C.Stripe,
			DECOR
		)
	end
	for _, offset in { Vector3.new(-3, 0, 0), Vector3.new(3, 0, 0) } do
		box(
			m,
			"SpawnEdge",
			Vector3.new(0.4, 0.06, 6.4),
			CFrame.new(-10, F + 0.03, 28) + offset,
			C.Stripe,
			DECOR
		)
	end

	-- divider between the dock and the front plaza: a low wall with hedges and a gap
	for _, span in { { 10.5, 26 }, { 34, Layout.Dock.z1 - 1 } } do
		local z0, z1 = span[1], span[2]
		box(
			m,
			"LowWall",
			Vector3.new(1.6, 2.6, z1 - z0),
			CFrame.new(Layout.Dock.x1, F + 1.3, (z0 + z1) / 2),
			C.Brick,
			{
				Material = Enum.Material.Brick,
			}
		)
		box(
			m,
			"WallCap",
			Vector3.new(2, 0.3, z1 - z0 + 0.2),
			CFrame.new(Layout.Dock.x1, F + 2.75, (z0 + z1) / 2),
			STONE,
			DECOR
		)
		local z = z0 + 1.5
		local seed = math.floor(z0)
		while z < z1 - 1 do
			seed += 1
			Props.bush(m, CFrame.new(Layout.Dock.x1 - 2.2, F, z) * yaw(90), seed)
			z += 4.5
		end
	end
	Props.wallSign(
		m,
		CFrame.new(Layout.Dock.x1 + 0.8, F + 1.4, 20) * FACE_EAST,
		Vector2.new(5, 1.2),
		"DELIVERIES ONLY",
		C.Charcoal,
		C.White
	)
	return m
end

---------------------------------------------------------------------------
-- Front plaza and the portico
---------------------------------------------------------------------------
local function portico(parent: Instance)
	local m = Build.model(parent, "Portico")
	local main = Layout.Doors.HallMain
	local cx = main.x
	local x0, x1 = cx - 18, cx + 18
	local face = Layout.Hall.z1 + 0.5 -- outside face of the Hall's front wall
	local front = 22
	local podium = F + 1.2
	-- stepped podium
	local nosing = { decor = true, CastShadow = false }
	for i, spec in { { grow = 2, top = F + 0.4 }, { grow = 1, top = F + 0.8 }, { grow = 0, top = podium } } do
		local g = spec.grow
		box(
			m,
			"Step",
			Vector3.new(x1 - x0 + g * 2, spec.top - F + 0.5, front - face + g),
			CFrame.new(cx, (F - 0.5 + spec.top) / 2, (face + front + g) / 2),
			if i == 3 then STONE else STONE_DARK,
			{ Material = Enum.Material.Limestone }
		)
		-- a rounded, polished nosing along the step's front and both its sides
		local y = spec.top - 0.08
		cyl(m, "Nosing", x1 - x0 + g * 2, 0.16, CFrame.new(cx, y, front + g - 0.02), STONE, nosing)
		for _, x in { x0 - g + 0.02, x1 + g - 0.02 } do
			local length = front + g - face
			cyl(m, "Nosing", length, 0.16, CFrame.new(x, y, face + length / 2) * Build.ALONG_Z, STONE, nosing)
		end
	end
	-- a stone mouse on a pedestal either side of the steps, clutching a gilded cheese, each
	-- turning its head toward the steps (Sir Cheddar on the west, Lady Brie on the east)
	for _, spec in
		{
			{ x = x0 - 3.9, model = Meshes.MouseStatueR, name = "SIR CHEDDAR" },
			{ x = x1 + 3.9, model = Meshes.MouseStatueL, name = "LADY BRIE" },
		}
	do
		local base = CFrame.new(spec.x, F, front - 0.5) * FACE_SOUTH
		box(m, "Pedestal", Vector3.new(3.4, 3.6, 3.4), base * CFrame.new(0, 1.8, 0), STONE, HIDDEN)
		box(m, "Statue", Vector3.new(2.4, 4.2, 2.6), base * CFrame.new(0, 5.7, 0.2), STONE, HIDDEN)
		MeshKit.place(m, spec.model, base)
		Exhibits.writeOn(m, spec.model, "Plaque", base, spec.name, {
			color = Color3.fromRGB(120, 90, 50),
			font = Enum.Font.Merriweather,
			pixelsPerStud = 40,
		})
	end
	-- six columns, entablature with the museum's name, and the pediment
	local colTop = F + 20
	for i = -2.5, 2.5 do
		Exhibits.column(m, CFrame.new(cx + i * 6.4, podium, front - 2), colTop - podium)
	end
	local entTop = colTop + 2.6
	-- invisible stand-ins: the entablature and the pediment
	box(
		m,
		"Entablature",
		Vector3.new(x1 - x0, entTop + 0.5 - colTop, front - face),
		CFrame.new(cx, (colTop + entTop + 0.5) / 2, (face + front) / 2),
		STONE,
		HIDDEN
	)
	local rise = 7
	local half = (x1 - x0) / 2
	local depth = front - face
	for _, side in { -1, 1 } do
		wedge(
			m,
			"Pediment",
			Vector3.new(depth, rise, half),
			CFrame.new(cx + side * half / 2, entTop + 0.5 + rise / 2, (face + front) / 2) * yaw(-90 * side),
			STONE,
			HIDDEN
		)
	end
	-- the sculpted entablature, coffered porch ceiling, pediment and lead roof
	local top = CFrame.new(cx, colTop, face) * FACE_SOUTH
	MeshKit.place(m, Meshes.PorticoTop, top)
	Exhibits.writeOn(m, Meshes.PorticoTop, "Frieze", top, "THE BIG CHEESE MUSEUM", {
		color = Color3.fromRGB(120, 90, 50),
		font = Enum.Font.Merriweather,
		pixelsPerStud = 30,
	})
	for _, anchor in { "Apex", "EaveL", "EaveR" } do
		MeshKit.place(m, Meshes.RoofUrn, MeshKit.at(Meshes.PorticoTop, anchor, top))
	end
	-- a big cheese wedge in the pediment
	MeshKit.place(m, Meshes.PedimentCheese, CFrame.new(cx, entTop + 1.2, front + 0.2) * yaw(-90))
	-- uplights at the column bases, washing the columns
	for i = -2.5, 2.5, 1 do
		local base = CFrame.new(cx + i * 6.4, podium, front + 0.6)
		MeshKit.place(m, Meshes.Uplight, base, { shadows = false })
		local lamp = box(
			m,
			"Uplight",
			Vector3.new(0.4, 0.4, 0.1),
			MeshKit.at(Meshes.Uplight, "Lens", base),
			C.WarmLight,
			{ decor = true, Transparency = 1, CastShadow = false }
		)
		local light = Build.spotLight(lamp, Enum.NormalId.Front, Color3.fromRGB(255, 220, 170), 24, 40, 1.6)
		light.Shadows = false
	end
	return m
end

local function plaza(parent: Instance)
	local m = Build.model(parent, "FrontPlaza")
	local p = Layout.Plaza
	paving(m, "PlazaSlab", { x0 = p.x0, x1 = p.x1, z0 = 10.5, z1 = p.z1 }, PAVING, Enum.Material.Pavement)
	-- paving pattern: a darker border and a path to the portico
	box(m, "Path", Vector3.new(16, 0.04, p.z1 - 24), CFrame.new(102, F + 0.02, (24 + p.z1) / 2), STONE_DARK, {
		decor = true,
		Material = Enum.Material.Pavement,
	})
	portico(m)
	fountain(m, CFrame.new(102, F, 34))
	-- pigeons after a cheese crumb, and one on the fountain's rim
	wedge(
		m,
		"Crumb",
		Vector3.new(0.3, 0.25, 0.4),
		CFrame.new(95.3, F + 0.12, 42.2) * yaw(40),
		C.Cheese,
		DECOR
	)
	pigeon(m, CFrame.new(94.4, F, 41.4) * yaw(-40), true)
	pigeon(m, CFrame.new(96.3, F, 43) * yaw(150), true)
	pigeon(m, CFrame.new(108.6, F, 26.8) * yaw(120))
	pigeon(m, CFrame.new(95.8, F + 1.7, 34) * yaw(90))
	for _, spec in { { x = 91, face = FACE_EAST }, { x = 113, face = FACE_WEST } } do
		bench(m, CFrame.new(spec.x, F, 34) * spec.face)
	end
	for _, x in { 80, 124 } do
		plazaLamp(m, CFrame.new(x, F, 30))
	end
	ticketBooth(m, CFrame.new(135, F, 32) * yaw(110)) -- facing the fountain and the street
	planter(m, CFrame.new(76, F, 13.5), 14)
	planter(m, CFrame.new(128, F, 13.5), 14, true)
	-- the plaza's east edge, past the Cheese Garden: railings looking over at the diner
	railing(m, p.x1 + 0.5, 10, Layout.Street.frontNorth - 0.2)
	bin(m, CFrame.new(118, F, 43), C.Navy)
	-- big banners on the facade either side of the portico
	for _, x in { 76, 127 } do
		Exhibits.banner(
			m,
			CFrame.new(x, F + 21, Layout.Hall.z1 + 0.9),
			4,
			12,
			"THE GRAND GOUDA\n·\nONE NIGHT ONLY",
			C.RedDark,
			C.Cheese
		)
	end
	-- a notice board for the Grand Gouda, read by anyone walking over from the street or the dock
	local board = CFrame.new(70, F, 40) * yaw(155)
	for _, x in { -3.42, 3.42 } do
		post(m, "BoardPost", 9, 0.5, board * CFrame.new(x, 0, 0), C.Charcoal, HIDDEN)
	end
	box(m, "Board", Vector3.new(6.6, 4.6, 0.4), board * CFrame.new(0, 6.4, 0), C.Navy, HIDDEN)
	MeshKit.place(m, Meshes.NoticeBoard, board)
	Exhibits.writeOn(
		m,
		Meshes.NoticeBoard,
		"Front",
		board,
		"🧀 THE GRAND GOUDA 🧀\nOne night only!\nDo NOT steal.",
		{ color = C.Cheese }
	)
	Exhibits.writeOn(
		m,
		Meshes.NoticeBoard,
		"Back",
		board,
		"THE BIG CHEESE MUSEUM\nOpen 9 till 5\n(closed at night, obviously)",
		{ color = C.Cream }
	)
	-- floodlights washing the facade
	for _, x in { 70, 140 } do
		floodlight(m, CFrame.new(x, F, 22), Vector3.new(if x < 100 then 84 else 120, F + 16, 10.5))
	end
	return m
end

---------------------------------------------------------------------------
-- Side path, back alley, service yard, east path, fences
---------------------------------------------------------------------------
local function backAreas(parent: Instance)
	local m = Build.model(parent, "BackAreas")
	local side = Layout.SidePath
	local alley = Layout.BackAlley
	paving(
		m,
		"SidePath",
		{ x0 = side.x0, x1 = side.x1, z0 = alley.z1, z1 = 10.5 },
		Color3.fromRGB(150, 146, 138),
		Enum.Material.Pebble
	)
	paving(
		m,
		"Alley",
		{ x0 = alley.x0, x1 = alley.x1, z0 = alley.z0, z1 = alley.z1 },
		C.Asphalt,
		Enum.Material.Asphalt,
		{
			{ x0 = 92, x1 = 144, z0 = -110, z1 = alley.z1 },
			{ x0 = 151.5, x1 = 300.5, z0 = -106.5, z1 = alley.z1 },
		}
	)
	-- the passage between the vault and the east wing, from the alley to the service yard
	paving(
		m,
		"Passage",
		{ x0 = 144, x1 = 151.5, z0 = alley.z1, z1 = -46.5 },
		C.Asphalt,
		Enum.Material.Asphalt
	)
	paving(
		m,
		"EastPath",
		{ x0 = 300.5, x1 = alley.x1, z0 = alley.z1, z1 = 10.5 },
		Color3.fromRGB(150, 146, 138),
		Enum.Material.Pebble
	)
	paving(m, "ServiceYard", { x0 = 112, x1 = 144, z0 = -66, z1 = -46.5 }, C.Concrete, Enum.Material.Concrete)

	-- side path: wall lamps, drainpipes, bins, bushes
	for _, z in { -10, -50, -90 } do
		wallLamp(m, CFrame.new(-30.5, F + 10, z) * FACE_WEST)
	end
	for _, z in { 8, -28, -80 } do
		drainpipe(m, CFrame.new(-30.5, F, z) * FACE_WEST, F + 16)
	end
	for i, z in { -100, -104, -108 } do
		bin(m, CFrame.new(-41.5, F, z), ({ C.Navy, Color3.fromRGB(60, 140, 80), C.Charcoal })[i])
	end
	for z = -20, -70, -12 do
		Props.bush(m, CFrame.new(-42, F, z) * yaw(90), math.floor(-z))
	end

	-- back alley: dumpsters, staff parking, the back door's lamp and keypad, a broken ladder
	local back = Layout.Doors.StaffBack
	dumpster(m, CFrame.new(42, F, -86.5), "CHEESE WASTE ONLY", Color3.fromRGB(46, 110, 70))
	sleepingCat(m, CFrame.new(40.2, F + 5.08, -86.3) * yaw(75))
	dumpster(m, CFrame.new(32, F, -86.5) * yaw(8), "RECYCLING", Color3.fromRGB(44, 92, 160))
	for i = 0, 2 do
		bin(
			m,
			CFrame.new(70 + i * 2.4, F, -84.6),
			({ C.Navy, Color3.fromRGB(60, 140, 80), C.Charcoal })[i + 1]
		)
	end
	wallLamp(m, CFrame.new(back.x, F + back.height + 3, -82.5))
	local keypad = CFrame.new(back.x + back.width / 2 + 1.4, F + 4.6, -82.5)
	local pad = Build.model(m, "Keypad")
	box(pad, "Hitbox", Vector3.new(0.9, 1.3, 0.3), keypad * CFrame.new(0, 0, -0.15), C.Charcoal, {
		decor = true,
		Transparency = 1,
	})
	MeshKit.place(pad, Meshes.Keypad, keypad, { shadows = false })
	Props.wallSign(
		m,
		CFrame.new(back.x, F + back.height + 1.3, -82.5),
		Vector2.new(6, 1.2),
		"STAFF ENTRANCE",
		C.Navy,
		C.White
	)
	for i = 0, 2 do
		box(
			m,
			"ParkingLine",
			Vector3.new(0.4, 0.04, 10),
			CFrame.new(66 + i * 8, F + 0.02, -100),
			C.White,
			DECOR
		)
	end
	local parking =
		box(m, "ParkingText", Vector3.new(7, 0.05, 2.4), CFrame.new(70, F + 0.03, -94), C.Asphalt, DECOR)
	Build.text(
		parking,
		Enum.NormalId.Top,
		"STAFF ONLY",
		{ color = C.White, font = Enum.Font.GothamBlack, pixelsPerStud = 30 }
	)
	car(m, CFrame.new(70, F, -101) * FACE_SOUTH, Color3.fromRGB(120, 170, 220), "GARY 1")
	-- the roof ladder, with its bottom section taken away
	local ladderX = 40
	MeshKit.place(m, Meshes.RoofLadder, CFrame.new(ladderX, F + 7, -82.5), { shadows = false })
	Props.wallSign(
		m,
		CFrame.new(ladderX, F + 6, -82.5),
		Vector2.new(4, 1.4),
		"ROOF ACCESS\nREMOVED",
		C.Stripe,
		C.Black
	)
	-- the vault where it stands out into the alley: stepped concrete piers, a coping round its
	-- top, an alarm bell, floodlights, a camera on the corner, striped corner guards,
	-- drainpipes, warning signs, and graffiti between two piers
	local vault = Build.model(m, "VaultOutside")
	local vx0, vx1, vz0, vz1 = 92, 144, -110, -66 -- its outside faces
	MeshKit.place(vault, Meshes.VaultCoping, CFrame.new((vx0 + vx1) / 2, F, (vz0 + vz1) / 2))
	local function pier(base: CFrame)
		box(vault, "Pier", Vector3.new(3.2, 16, 1.75), base * CFrame.new(0, 8, -0.875), C.Concrete, HIDDEN)
		MeshKit.place(vault, Meshes.VaultPier, base)
	end
	for _, x in { 100, 112, 124, 136 } do
		pier(CFrame.new(x, F, vz0))
	end
	for _, z in { -102.25, -90.25 } do
		pier(CFrame.new(vx0, F, z) * FACE_WEST)
	end
	for _, z in { -102, -88, -74 } do
		pier(CFrame.new(vx1, F, z) * FACE_EAST)
	end
	MeshKit.place(vault, Meshes.CornerGuard, CFrame.new(vx0, F, vz0), { shadows = false })
	MeshKit.place(vault, Meshes.CornerGuard, CFrame.new(vx1, F, vz0) * FACE_EAST, { shadows = false })
	local bell = CFrame.new(106, F + 12.5, vz0)
	MeshKit.place(vault, Meshes.AlarmBell, bell)
	Exhibits.writeOn(
		vault,
		Meshes.AlarmBell,
		"Label",
		bell,
		"GOUDA SECURITY",
		{ color = C.Red, font = Enum.Font.GothamBlack, padding = 0.08 }
	)
	for _, spot in { CFrame.new(95.6, F + 15.6, vz0), CFrame.new(139.6, F + 15.6, vz0) } do
		MeshKit.place(vault, Meshes.SecurityFlood, spot, { shadows = false })
		local lens = box(
			vault,
			"FloodLens",
			Vector3.new(0.2, 0.2, 0.2),
			MeshKit.at(Meshes.SecurityFlood, "Lens", spot),
			C.WarmLight,
			{ decor = true, Transparency = 1, CastShadow = false }
		)
		local light = Build.spotLight(lens, Enum.NormalId.Front, Color3.fromRGB(255, 236, 200), 32, 70, 1.8)
		light.Shadows = false
	end
	Exhibits.securityCamera(vault, CFrame.new(vx0, F + 14.5, -107) * FACE_WEST, 35)
	drainpipe(vault, CFrame.new(vx0, F, -84) * FACE_WEST, F + 17.6)
	drainpipe(vault, CFrame.new(vx1, F, -107.6) * FACE_EAST, F + 17.6)
	Props.wallSign(
		vault,
		CFrame.new(vx0, F + 6.5, -96.25) * FACE_WEST,
		Vector2.new(5, 2.4),
		"DANGER\nVAULT WALL\nNO DRILLING",
		C.Stripe,
		C.Black
	)
	Props.wallSign(
		vault,
		CFrame.new(130, F + 6, vz0),
		Vector2.new(5.4, 2.4),
		"THIS WALL IS\n4 STUDS THICK\n(WE CHECKED)",
		C.White,
		C.Navy
	)
	Props.wallSign(
		vault,
		CFrame.new(vx1, F + 6, -95) * FACE_EAST,
		Vector2.new(5, 2.4),
		"NO LOITERING\n(THAT MEANS\nYOU, PIGEONS)",
		C.Navy,
		C.White
	)
	local tag = box(
		m,
		"Graffiti",
		Vector3.new(8.6, 3, 0.05),
		CFrame.new(118, F + 6, -110.1),
		C.White,
		{ decor = true, Transparency = 1 }
	)
	Build.text(
		tag,
		Enum.NormalId.Front,
		"BRIE FREE",
		{ color = Color3.fromRGB(240, 90, 160), font = Enum.Font.PermanentMarker, pixelsPerStud = 20 }
	)
	for _, x in { 10, 100 } do
		Props.lampPost(m, CFrame.new(x, F, -128) * FACE_SOUTH)
	end
	post(
		m,
		"Puddle",
		0.03,
		4,
		CFrame.new(20, F, -105),
		Color3.fromRGB(60, 80, 100),
		{ decor = true, Reflectance = 0.5 }
	)
	post(
		m,
		"Puddle",
		0.03,
		2.6,
		CFrame.new(84, F, -120),
		Color3.fromRGB(60, 80, 100),
		{ decor = true, Reflectance = 0.5 }
	)
	Props.pallet(m, CFrame.new(0, F, -86) * yaw(10))
	Props.crate(m, CFrame.new(0, F + 0.6, -86) * yaw(14), 3.4, "EMPTY\n(sadly)")

	-- service yard: rooftop-style units on the ground, a generator, a gate
	for i, z in { -62, -55 } do
		acUnit(m, CFrame.new(118 + i * 6, F, z) * FACE_SOUTH)
	end
	local gen = CFrame.new(136, F, -60) * FACE_WEST
	box(m, "Generator", Vector3.new(6.3, 4.5, 3.5), gen * CFrame.new(0, 2.25, 0), C.Stripe, HIDDEN)
	MeshKit.place(m, Meshes.Generator, gen)
	Exhibits.writeOn(
		m,
		Meshes.Generator,
		"Label",
		gen,
		"BACKUP POWER",
		{ color = C.Stripe, font = Enum.Font.GothamBlack }
	)
	MeshKit.place(m, Meshes.GasMeters, CFrame.new(115.4, F, -46.5), { shadows = false })

	-- fences around the grounds
	local fences = Build.model(m, "Fences")
	fence(fences, Vector3.new(-44.5, 0, Layout.Street.frontNorth - 0.2), Vector3.new(-44.5, 0, alley.z0), 7)
	fence(fences, Vector3.new(-44.5, 0, alley.z0), Vector3.new(alley.x1 + 0.5, 0, alley.z0), 7)
	fence(fences, Vector3.new(alley.x1 + 0.5, 0, alley.z0), Vector3.new(alley.x1 + 0.5, 0, 10), 7)
	return m
end

---------------------------------------------------------------------------
-- Street and the shops across it
---------------------------------------------------------------------------
type Shop = { x: number, width: number, height: number, colour: Color3, name: string, awning: Color3 }

local function shopFront(parent: Instance, spec: Shop, z: number)
	local m = Build.model(parent, "Shop")
	local depth = 16
	box(
		m,
		"Body",
		Vector3.new(spec.width, spec.height, depth),
		CFrame.new(spec.x, F + spec.height / 2, z + depth / 2),
		spec.colour,
		{
			Material = Enum.Material.Brick,
		}
	)
	box(
		m,
		"Roof",
		Vector3.new(spec.width, 0.3, depth),
		CFrame.new(spec.x, F + spec.height + 0.15, z + depth / 2),
		STONE_DARK
	)
	local frontFace = CFrame.new(spec.x, F, z) * FACE_SOUTH * yaw(180) -- facing the street (-Z)
	-- a moulded cornice with brackets, standing a little proud of the roof
	local cornice = SHOP_CORNICES[spec.width]
	assert(cornice, `no sculpted cornice for a shop {spec.width} wide`)
	MeshKit.place(m, cornice, frontFace * CFrame.new(0, spec.height + 0.18, 0))
	-- door (painted the shop's colour), shop window and sign
	MeshKit.place(m, Meshes.ShopDoor, frontFace * CFrame.new(-spec.width / 2 + 3.5, 0, 0), {
		colors = { Door = spec.awning },
		shadows = false,
	})
	Props.window(m, frontFace * CFrame.new(2, 4.2, 0), math.min(spec.width - 10, 12), 4.6, true)
	local signModel = SHOP_SIGNS[spec.width - 4]
	assert(signModel, `no sculpted sign for a shop {spec.width} wide`)
	local sign = frontFace * CFrame.new(0, 8.6, 0)
	MeshKit.place(m, signModel, sign, { colors = { Frame = spec.awning }, shadows = false })
	Exhibits.writeOn(m, signModel, "Sign", sign, spec.name, { color = C.Navy })
	Props.awning(m, frontFace * CFrame.new(2, 7.4, 0), math.min(spec.width - 6, 14), spec.awning, C.White)
	-- upper floor windows, some lit
	local rng = Random.new(math.floor(spec.x))
	for i = 0, math.floor((spec.width - 4) / 6) - 1 do
		local x = -spec.width / 2 + 5 + i * 6
		if spec.height > 14 then
			Props.window(m, frontFace * CFrame.new(x, 12.4, 0), 3, 3.6, rng:NextNumber() < 0.4)
		end
	end
	return m
end

local function street(parent: Instance)
	local m = Build.model(parent, "Street")
	-- the street runs on past the roadworks to a cross street at each end (Backdrop.luau)
	local length = Layout.Street.x1 - Layout.Street.x0
	local mid = (Layout.Street.x0 + Layout.Street.x1) / 2
	box(m, "Sidewalk", Vector3.new(length, 1.5, 5.8), CFrame.new(mid, F - 0.75, 48.9), C.ConcreteLight)
	box(m, "Curb", Vector3.new(length, 1.5, 0.8), CFrame.new(mid, F - 0.75, 52.2), C.Concrete)
	box(
		m,
		"Road",
		Vector3.new(length, 1, 24),
		CFrame.new(mid, ROAD - 0.5, 64.5),
		C.Asphalt,
		{ Material = Enum.Material.Asphalt }
	)
	for x = Layout.Street.x0 + 8, Layout.Street.x1 - 4, 12 do
		box(m, "LaneDash", Vector3.new(5, 0.04, 0.5), CFrame.new(x, ROAD + 0.02, 64.5), C.White, DECOR)
	end
	for _, z in { 53.6, 75.4 } do
		box(m, "EdgeLine", Vector3.new(length, 0.04, 0.35), CFrame.new(mid, ROAD + 0.02, z), C.White, DECOR)
	end
	-- crossings in front of the museum's two entrances
	for _, x in { Layout.Doors.HallMain.x, Layout.Doors.RotundaFront.x } do
		for i = -3.5, 3.5 do
			box(
				m,
				"Zebra",
				Vector3.new(1.4, 0.04, 20),
				CFrame.new(x + i * 2, ROAD + 0.02, 64.5),
				C.White,
				DECOR
			)
		end
	end
	box(m, "FarCurb", Vector3.new(length, 1.5, 0.8), CFrame.new(mid, F - 0.75, 76.8), C.Concrete)
	box(m, "FarSidewalk", Vector3.new(length, 1.5, 8), CFrame.new(mid, F - 0.75, 81.2), C.ConcreteLight)
	for _, x in { -40, 40, 150, 210, 270, 330 } do
		Props.lampPost(m, CFrame.new(x, F, 48))
	end
	for x = -60, 340, 60 do
		Props.lampPost(m, CFrame.new(x, F, 83) * FACE_SOUTH)
	end
	-- fire hydrant, mailbox, bus stop
	local hydrant = CFrame.new(-30, F, 50.5) * FACE_SOUTH
	post(m, "Hydrant", 2.3, 1.1, hydrant, C.Red, HIDDEN)
	MeshKit.place(m, Meshes.FireHydrant, hydrant)
	local mailbox = CFrame.new(146, F, 50) * FACE_SOUTH
	box(m, "Mailbox", Vector3.new(2.2, 4, 2.1), mailbox * CFrame.new(0, 2, 0), C.Navy, HIDDEN)
	MeshKit.place(m, Meshes.Mailbox, mailbox)
	Exhibits.writeOn(
		m,
		Meshes.Mailbox,
		"Label",
		mailbox,
		"MAIL",
		{ color = C.Navy, font = Enum.Font.GothamBlack }
	)
	local stop = CFrame.new(34, F, 80) -- open toward the street, clear of the shops' awnings
	local shelter = Meshes.BusShelter
	box(m, "ShelterRoof", Vector3.new(10.4, 0.6, 4), stop * CFrame.new(0, 8.2, 0.35), C.Charcoal, HIDDEN)
	box(m, "ShelterBack", Vector3.new(10, 7.6, 0.3), stop * CFrame.new(0, 3.8, 2), C.Charcoal, HIDDEN)
	box(m, "ShelterEnd", Vector3.new(0.3, 7.6, 3), stop * CFrame.new(-4.85, 3.8, 0.55), C.Charcoal, HIDDEN)
	box(m, "ShelterPost", Vector3.new(0.3, 8, 0.3), stop * CFrame.new(4.85, 4, -0.9), C.Charcoal, HIDDEN)
	box(m, "ShelterBench", Vector3.new(5.8, 1.9, 1.1), stop * CFrame.new(-1.8, 0.95, 1.4), C.Steel, HIDDEN)
	box(m, "BusPole", Vector3.new(0.3, 9, 0.3), stop * CFrame.new(-5.8, 4.5, -0.3), C.Steel, HIDDEN)
	MeshKit.place(m, shelter, stop)
	Exhibits.writeOn(m, shelter, "Ad", stop, "SEE THE\nGRAND GOUDA\n🧀\nTONIGHT ONLY", { color = C.Cheese })
	for _, side in { "BusSign", "BusSignBack" } do
		Exhibits.writeOn(
			m,
			shelter,
			side,
			stop,
			"🚌\nBUS",
			{ color = C.Navy, font = Enum.Font.GothamBlack }
		)
	end
	Exhibits.writeOn(
		m,
		shelter,
		"Timetable",
		stop,
		"BUS 7\nevery 20 min\n(not at night)",
		{ color = C.Black, font = Enum.Font.GothamBold }
	)
	-- parked cars along both kerbs (the dock's entrance and the crossing are kept clear)
	for _, spot in
		{
			{ x = -78, colour = Color3.fromRGB(214, 90, 70), plate = "BRIE 4U" },
			{ x = 132, colour = Color3.fromRGB(90, 150, 110), plate = "CURD 22" },
			{ x = 200, colour = Color3.fromRGB(236, 196, 80), plate = "MOO 101" },
			{ x = 258, colour = Color3.fromRGB(240, 236, 226), plate = "RICOTTA 1" },
			{ x = 318, colour = Color3.fromRGB(84, 130, 180), plate = "BLEU 7" },
		}
	do
		car(m, CFrame.new(spot.x, ROAD, 55.6) * FACE_WEST, spot.colour, spot.plate)
	end
	for _, spot in
		{
			{ x = -30, colour = Color3.fromRGB(110, 130, 200), plate = "FETA 9" },
			{ x = 150, colour = Color3.fromRGB(170, 110, 180), plate = "EDAM 5" },
			{ x = 234, colour = Color3.fromRGB(206, 96, 80), plate = "GR8 GR8R" },
			{ x = 286, colour = Color3.fromRGB(110, 160, 130), plate = "SWISS 0" },
		}
	do
		car(m, CFrame.new(spot.x, ROAD, 73.4) * FACE_EAST, spot.colour, spot.plate)
	end
	policeCar(m, CFrame.new(115.5, ROAD, 73.4) * FACE_EAST)

	-- shops across the street
	local shops: { Shop } = {
		{
			x = -70,
			width = 26,
			height = 16,
			colour = Color3.fromRGB(180, 120, 100),
			name = "FONDUE IT YOURSELF",
			awning = C.Teal,
		},
		{
			x = -40,
			width = 22,
			height = 20,
			colour = Color3.fromRGB(200, 170, 120),
			name = "BRIE-LIEVE CAFÉ",
			awning = C.Red,
		},
		{
			x = -12,
			width = 24,
			height = 14,
			colour = Color3.fromRGB(150, 160, 190),
			name = "SWISS ARMY SURPLUS",
			awning = C.Navy,
		},
		{
			x = 16,
			width = 24,
			height = 22,
			colour = Color3.fromRGB(176, 96, 84),
			name = "HOTEL GOUDA NIGHT",
			awning = C.Purple,
		},
		{
			x = 46,
			width = 28,
			height = 16,
			colour = Color3.fromRGB(190, 180, 150),
			name = "THE MOLDY MUG",
			awning = C.LeafDark,
		},
		{
			x = 78,
			width = 26,
			height = 18,
			colour = Color3.fromRGB(160, 120, 160),
			name = "CURDS & WHEY BAKERY",
			awning = C.Pink,
		},
		{
			x = 108,
			width = 24,
			height = 14,
			colour = Color3.fromRGB(120, 150, 130),
			name = "POLICE (closed till 9)",
			awning = C.Navy,
		},
		{
			x = 136,
			width = 26,
			height = 20,
			colour = Color3.fromRGB(200, 150, 100),
			name = "CHEDDAR & SONS",
			awning = C.Orange,
		},
		{
			x = 166,
			width = 26,
			height = 16,
			colour = Color3.fromRGB(170, 170, 180),
			name = "GRATE EXPECTATIONS",
			awning = C.Teal,
		},
		{
			x = 194,
			width = 22,
			height = 20,
			colour = Color3.fromRGB(186, 110, 92),
			name = "THE CURD NERD",
			awning = C.Purple,
		},
		{
			x = 220,
			width = 24,
			height = 16,
			colour = Color3.fromRGB(214, 196, 156),
			name = "BRIE & BREAKFAST",
			awning = C.Red,
		},
		{
			x = 247,
			width = 22,
			height = 22,
			colour = Color3.fromRGB(136, 156, 176),
			name = "PARMESAN PAWN",
			awning = C.LeafDark,
		},
		{
			x = 273,
			width = 24,
			height = 18,
			colour = Color3.fromRGB(196, 146, 128),
			name = "FETA LATE WATCHES",
			awning = C.Navy,
		},
		{
			x = 300,
			width = 22,
			height = 14,
			colour = Color3.fromRGB(150, 170, 140),
			name = "WHEY 2 GO TRAVEL",
			awning = C.Orange,
		},
		{
			x = 327,
			width = 24,
			height = 20,
			colour = Color3.fromRGB(172, 130, 166),
			name = "HALLOUMI RECORDS",
			awning = C.Pink,
		},
	}
	for _, spec in shops do
		shopFront(m, spec, Layout.Street.frontSouth)
	end
	-- locked gates across the narrow alleys between the shops, each with a notice
	local gates: { [number]: MeshKit.ModelData } = {
		[3] = Meshes.AlleyGate3,
		[4] = Meshes.AlleyGate4,
		[5] = Meshes.AlleyGate5,
		[6] = Meshes.AlleyGate6,
	}
	local notices = {
		"BEWARE OF\nTHE CAT",
		"PRIVATE\nNO ENTRY",
		"NO BALL\nGAMES",
		"KEEP OUT\n(yes, you)",
		"DELIVERIES\nAT FRONT",
		"NO\nLOITERING",
		"BEWARE OF\nTHE OTHER CAT",
	}
	for i = 1, #shops - 1 do
		local x0 = shops[i].x + shops[i].width / 2
		local x1 = shops[i + 1].x - shops[i + 1].width / 2
		if x1 - x0 > 0.5 then
			local gate = gates[x1 - x0]
			assert(gate, `no sculpted alley gate {x1 - x0} wide`)
			local base = CFrame.new((x0 + x1) / 2, F, Layout.Street.frontSouth + 0.6)
			box(
				m,
				"AlleyGate",
				Vector3.new(x1 - x0, 6.6, 0.3),
				base * CFrame.new(0, 3.3, 0),
				C.WoodDark,
				HIDDEN
			)
			MeshKit.place(m, gate, base)
			Exhibits.writeOn(m, gate, "Sign", base, notices[(i - 1) % #notices + 1], {
				color = C.RedDark,
				font = Enum.Font.GothamBlack,
			})
		end
	end
	return m
end

---------------------------------------------------------------------------
-- Roofs: rooftop units and the catwalk from the Stinky skylight to the Vault skylight
---------------------------------------------------------------------------
local function catwalkDeck(
	parent: Instance,
	x0: number,
	x1: number,
	z0: number,
	z1: number,
	top: number,
	rails: { string }
)
	local deck = box(
		parent,
		"Catwalk",
		Vector3.new(x1 - x0, 0.3, z1 - z0),
		CFrame.new((x0 + x1) / 2, top - 0.15, (z0 + z1) / 2),
		C.Steel,
		{
			Material = Enum.Material.DiamondPlate,
		}
	)
	local _ = deck
	for _, side in rails do
		if side == "north" then
			Exhibits.railing(
				parent,
				Vector3.new(x0, 0, z0 + 0.2),
				Vector3.new(x1, 0, z0 + 0.2),
				top,
				C.Stripe
			)
		elseif side == "south" then
			Exhibits.railing(
				parent,
				Vector3.new(x0, 0, z1 - 0.2),
				Vector3.new(x1, 0, z1 - 0.2),
				top,
				C.Stripe
			)
		elseif side == "west" then
			Exhibits.railing(
				parent,
				Vector3.new(x0 + 0.2, 0, z0),
				Vector3.new(x0 + 0.2, 0, z1),
				top,
				C.Stripe
			)
		elseif side == "east" then
			Exhibits.railing(
				parent,
				Vector3.new(x1 - 0.2, 0, z0),
				Vector3.new(x1 - 0.2, 0, z1),
				top,
				C.Stripe
			)
		end
	end
end

-- A stone balustrade along the Hall's roof edge: sculpted bays of turned balusters between
-- piers, from pier `a` to pier `b` (both centres). `y` is the top of the cornice it stands on.
-- Each bay is stretched a little along its length to fit the run.
local function balustrade(parent: Instance, a: Vector3, b: Vector3, y: number, skipFirst: boolean?)
	local flatA = Vector3.new(a.X, 0, a.Z)
	local flatB = Vector3.new(b.X, 0, b.Z)
	local length = (flatB - flatA).Magnitude
	local dir = (flatB - flatA).Unit
	local rot = CFrame.lookAt(Vector3.zero, dir)
	local function at(s: number): CFrame
		local p = flatA + dir * s
		return CFrame.new(p.X, y, p.Z) * rot
	end
	local bays = math.max(1, math.round(length / 9.5))
	local bay = length / bays
	for i = 0, bays do
		if not (i == 0 and skipFirst) then
			MeshKit.place(parent, Meshes.BalustradePier, at(i * bay))
		end
		if i < bays then
			MeshKit.place(parent, Meshes.BalustradeBay, at((i + 0.5) * bay), {
				stretch = Vector3.new(1, 1, (bay - 1.3) / 8),
			})
		end
	end
end

-- A stone urn on top of a balustrade pier (`top` is the top of the pier's cap).
local function urn(parent: Instance, x: number, z: number, top: number)
	MeshKit.place(parent, Meshes.RoofUrn, CFrame.new(x, top, z))
end

local function roofs(parent: Instance)
	local m = Build.model(parent, "Rooftops")
	local giftRoof = F + Layout.GiftShop.height + 0.9
	local hallRoof = F + Layout.Hall.height + 0.9
	local staffRoof = F + Layout.Staff.height + 0.9
	local vaultRoof = F + Layout.Vault.height + 0.9

	-- rooftop units
	acUnit(m, CFrame.new(-14, giftRoof, -18))
	acUnit(m, CFrame.new(-2, giftRoof, -18))
	vent(m, CFrame.new(16, giftRoof, -6))
	vent(m, CFrame.new(-22, giftRoof, -50))
	vent(m, CFrame.new(-6, giftRoof, -64))
	acUnit(m, CFrame.new(130, hallRoof, -38) * FACE_WEST)
	acUnit(m, CFrame.new(130, hallRoof, -26) * FACE_WEST)
	acUnit(m, CFrame.new(40, hallRoof, 2))
	vent(m, CFrame.new(130, hallRoof, 2))
	vent(m, CFrame.new(46, staffRoof, -56))
	vent(m, CFrame.new(76, staffRoof, -60))
	-- a balustrade all round the Hall's roof, broken only by the portico's pediment
	local rail = Build.model(m, "Balustrade")
	local corniceTop = F + Layout.Hall.height + 0.95
	local west, east, south, north = 29.7, 138.6, 10.3, -46.3 -- the wing's wall rises at x = 139.5
	local pedimentWest, pedimentEast = 82.9, 121.1
	-- (each run skips its first pier where the run before it already stands one there)
	balustrade(rail, Vector3.new(west, 0, south), Vector3.new(pedimentWest, 0, south), corniceTop, true)
	balustrade(rail, Vector3.new(pedimentEast, 0, south), Vector3.new(east, 0, south), corniceTop)
	balustrade(rail, Vector3.new(east, 0, north), Vector3.new(west, 0, north), corniceTop)
	balustrade(rail, Vector3.new(west, 0, north), Vector3.new(west, 0, south), corniceTop, true)
	local capTop = corniceTop + 2.6
	for _, spot in
		{
			{ west, south },
			{ west, north },
			{ pedimentWest, south },
			{ pedimentEast, south },
		}
	do
		urn(rail, spot[1], spot[2], capTop)
	end
	-- and round the east wing's
	local wing = Build.model(m, "WingBalustrade")
	local wingRail = F + Layout.Rotunda.height + 0.95
	local line = {
		Vector3.new(139.7, 0, 10.3),
		Vector3.new(204, 0, 10.3),
		Vector3.new(300.3, 0, 10.3),
		Vector3.new(300.3, 0, -46),
		Vector3.new(300.3, 0, -106.3),
		Vector3.new(204, 0, -106.3),
		Vector3.new(151.7, 0, -106.3),
		Vector3.new(151.7, 0, -46.3),
		Vector3.new(139.7, 0, -46.3),
	}
	for i, from in line do
		local to = line[i % #line + 1]
		balustrade(wing, from, to, wingRail, true)
		urn(wing, from.X, from.Z, wingRail + 2.6)
	end

	-- vent stacks (each with something to bump into) and roof drains
	for _, spot in
		{
			{ -24, giftRoof, 2 },
			{ 8, giftRoof, -26 },
			{ -8, giftRoof, 4 },
			{ -16, giftRoof, -40 },
			{ 6, giftRoof, -56 },
			{ 40, staffRoof, -66 },
			{ 64, staffRoof, -52 },
			{ 36, hallRoof, -40 },
			{ 124, hallRoof, 4 },
		}
	do
		local base = CFrame.new(spot[1], spot[2], spot[3])
		post(m, "VentStack", 1.8, 0.4, base, C.White, HIDDEN)
		MeshKit.place(m, Meshes.VentStack, base, { shadows = false })
	end
	for _, spot in
		{
			{ -26, giftRoof, -26 },
			{ 24, giftRoof, 6 },
			{ -26, giftRoof, -78 },
			{ 88, staffRoof, -50 },
			{ 34, hallRoof, 6 },
			{ 136, hallRoof, -42 },
			{ 98, vaultRoof, -104 },
		}
	do
		MeshKit.place(m, Meshes.RoofDrain, CFrame.new(spot[1], spot[2], spot[3]), { shadows = false })
	end

	-- a satellite dish on a ballasted frame on the gift shop, looking south over the street
	local dish = CFrame.new(20, giftRoof, -24) * yaw(165)
	box(m, "DishFrame", Vector3.new(3.2, 0.6, 3.2), dish * CFrame.new(0, 0.3, 0.3), C.Steel, HIDDEN)
	box(m, "DishMast", Vector3.new(0.4, 2.6, 0.4), dish * CFrame.new(0, 1.6, 0.5), C.Steel, HIDDEN)
	MeshKit.place(m, Meshes.SatelliteDish, dish)
	-- the alarm company's radio mast on the vault, its transmitter box turned toward the skylight
	local mast = CFrame.new(138, vaultRoof, -104) * yaw(135)
	post(m, "Mast", 7.4, 0.3, mast, C.Steel, HIDDEN)
	box(m, "Transmitter", Vector3.new(1.5, 1.7, 0.7), mast * CFrame.new(1.2, 0.85, 0.2), C.Steel, HIDDEN)
	MeshKit.place(m, Meshes.AlarmMast, mast)
	Exhibits.writeOn(
		m,
		Meshes.AlarmMast,
		"Label",
		mast,
		"ALARM LINK",
		{ color = C.Red, font = Enum.Font.GothamBlack, padding = 0.05 }
	)
	-- lightning rods round the vault's coping, joined by a copper cable (which leaves a gap where
	-- the catwalk's stair comes up)
	local rodY = F + Layout.Vault.height + 1.07
	local function rods(a: Vector3, b: Vector3, count: number, first: boolean, last: boolean)
		local from, to = Vector3.new(a.X, rodY, a.Z), Vector3.new(b.X, rodY, b.Z)
		for i = if first then 0 else 1, if last then count else count - 1 do
			local p = from:Lerp(to, i / count)
			MeshKit.place(m, Meshes.AirTerminal, CFrame.new(p), { shadows = false })
		end
		MeshKit.place(
			m,
			Meshes.RoofCable,
			CFrame.lookAt(from, to) * yaw(90),
			{ stretch = Vector3.new((to - from).Magnitude, 1, 1), shadows = false }
		)
	end
	rods(Vector3.new(92, 0, -110), Vector3.new(144, 0, -110), 6, true, true)
	rods(Vector3.new(144, 0, -110), Vector3.new(144, 0, -66), 5, false, true)
	rods(Vector3.new(144, 0, -66), Vector3.new(92, 0, -66), 6, false, true)
	rods(Vector3.new(92, 0, -66), Vector3.new(92, 0, -75.6), 1, false, true)
	rods(Vector3.new(92, 0, -80.4), Vector3.new(92, 0, -110), 4, true, false)

	-- the catwalk: out of the Stinky skylight, east over the staff roof, up the stairs, over to the Vault skylight
	local walk = Build.model(m, "Catwalk")
	local z0, z1 = -79.2, -76.8
	local deckTop = staffRoof + 0.5
	catwalkDeck(walk, 30.8, 85.6, z0, z1, deckTop, { "north", "south" })
	for x = 33, 84, 6 do
		box(
			walk,
			"Support",
			Vector3.new(0.4, deckTop - staffRoof, 2.2),
			CFrame.new(x, (staffRoof + deckTop) / 2 - 0.15, (z0 + z1) / 2),
			C.Charcoal,
			DECOR
		)
	end
	-- stairs up to the vault roof: invisible steps to walk on, a sculpted steel stair to see
	local steps = 8
	local rise = (vaultRoof - deckTop) / steps
	for i = 1, steps do
		local x = 85.6 + (i - 0.5) * 0.8
		box(
			walk,
			"Step",
			Vector3.new(0.8, 0.25, z1 - z0),
			CFrame.new(x, deckTop + i * rise - 0.12, (z0 + z1) / 2),
			C.Steel,
			HIDDEN
		)
	end
	MeshKit.place(walk, Meshes.CatwalkStair, CFrame.new(85.6, deckTop, (z0 + z1) / 2))
	-- along the vault roof, then north to the skylight
	local sky = Layout.VaultSkylight
	local vx = (sky.x0 + sky.x1) / 2
	local top = vaultRoof + 0.3
	catwalkDeck(walk, 92.2, vx + 1.2, z0, z1, top, { "south" })
	catwalkDeck(walk, vx - 1.2, vx + 1.2, sky.z1 + 1, z0, top, { "west" })
	Exhibits.railing(walk, Vector3.new(92.2, 0, z0 + 0.2), Vector3.new(vx - 1.2, 0, z0 + 0.2), top, C.Stripe)
	Exhibits.railing(walk, Vector3.new(vx + 1, 0, sky.z1 + 1), Vector3.new(vx + 1, 0, z1), top, C.Stripe)
	local warn = CFrame.new(vx + 2.2, vaultRoof, sky.z1 + 2)
	post(walk, "WarnPost", 4.5, 0.3, warn, C.Charcoal, HIDDEN)
	MeshKit.place(walk, Meshes.WarnSign, warn)
	Exhibits.writeOn(
		walk,
		Meshes.WarnSign,
		"Sign",
		warn,
		"SKYLIGHT\nDO NOT STEP",
		{ color = C.Black, font = Enum.Font.GothamBlack }
	)
	return m
end

---------------------------------------------------------------------------
-- Greenery around the grounds
---------------------------------------------------------------------------
local function greenery(parent: Instance)
	local m = Build.model(parent, "Greenery")
	local seed = 10
	for _, spot in
		{
			Vector2.new(-52, -110),
			Vector2.new(-54, -70),
			Vector2.new(-52, -30),
			Vector2.new(-55, 8),
			Vector2.new(320, -120),
			Vector2.new(322, -80),
			Vector2.new(320, -40),
			Vector2.new(323, -4),
			Vector2.new(-20, -142),
			Vector2.new(30, -146),
			Vector2.new(80, -142),
			Vector2.new(130, -146),
			Vector2.new(178, -142),
			Vector2.new(226, -146),
			Vector2.new(276, -142),
		}
	do
		seed += 1
		Props.tree(m, CFrame.new(spot.X, GRASS, spot.Y), seed)
	end
	for x = -80, 360, 24 do
		seed += 1
		Props.tree(m, CFrame.new(x + (seed % 5), GRASS, 118 + (seed % 3) * 3), seed)
	end
	for _, z in { -44, -20, 6 } do
		seed += 1
		Props.bush(m, CFrame.new(308, F, z) * yaw(90), seed)
	end
	return m
end

function Exterior.build(parent: Instance)
	local outside = Build.model(parent, "Outside")
	dock(outside)
	plaza(outside)
	backAreas(outside)
	street(outside)
	roofs(outside)
	greenery(outside)
	return outside
end

return Exterior
