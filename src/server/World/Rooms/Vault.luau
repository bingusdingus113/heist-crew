--!strict
-- 5. The laser corridor and the Vault. A steel corridor criss-crossed by red lasers leads from
-- the Hall to the vault door, swung open for the night. Inside: the Grand Gouda on its pressure
-- plate right under the skylight, walls of safety deposit boxes, gold-wrapped cheese and Cash.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)

-- the sculpted vault (tools/sculpt/props_vault.py)
local Meshes = {
	GrandGouda = require(World.Meshes.GrandGouda) :: MeshKit.ModelData,
	GoudaPlinth = require(World.Meshes.GoudaPlinth) :: MeshKit.ModelData,
	GoudaPlacard = require(World.Meshes.GoudaPlacard) :: MeshKit.ModelData,
	LaserPost = require(World.Meshes.LaserPost) :: MeshKit.ModelData,
	VaultDoor = require(World.Meshes.VaultDoor) :: MeshKit.ModelData,
	GoldStack = require(World.Meshes.GoldStack) :: MeshKit.ModelData,
	CashTable = require(World.Meshes.CashTable) :: MeshKit.ModelData,
	AlarmBeacon = require(World.Meshes.AlarmBeacon) :: MeshKit.ModelData,
	-- the laser corridor's fittings (tools/sculpt/props_security.py)
	BeaconBracket = require(World.Meshes.BeaconBracket) :: MeshKit.ModelData,
	HazardStrip = require(World.Meshes.HazardStrip) :: MeshKit.ModelData,
	LaserEmitter = require(World.Meshes.LaserEmitter) :: MeshKit.ModelData,
	LaserMount = require(World.Meshes.LaserMount) :: MeshKit.ModelData,
	LaserPanel = require(World.Meshes.LaserPanel) :: MeshKit.ModelData,
	TubeFitting = require(World.Meshes.TubeFitting) :: MeshKit.ModelData,
}
-- a column of seven deposit boxes; DEPOSIT_COLUMNS[k + 1] has box k pulled open (0: all shut)
local DEPOSIT_COLUMNS: { MeshKit.ModelData } = {
	require(World.Meshes.DepositColumn0) :: MeshKit.ModelData,
	require(World.Meshes.DepositColumn1) :: MeshKit.ModelData,
	require(World.Meshes.DepositColumn2) :: MeshKit.ModelData,
	require(World.Meshes.DepositColumn3) :: MeshKit.ModelData,
	require(World.Meshes.DepositColumn4) :: MeshKit.ModelData,
	require(World.Meshes.DepositColumn5) :: MeshKit.ModelData,
	require(World.Meshes.DepositColumn6) :: MeshKit.ModelData,
	require(World.Meshes.DepositColumn7) :: MeshKit.ModelData,
}
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }

local C = Build.Palette
local box, cyl, ball, post = Build.box, Build.cylinder, Build.ball, Build.post
local ALONG_Z = Build.ALONG_Z
local DECOR = { decor = true }
local F = Layout.FLOOR
local CORRIDOR = Layout.Corridor
local VAULT = Layout.Vault
local GOLD = Exhibits.Colors.Gold
local VELVET = Exhibits.Colors.Velvet

local Vault = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local LASER = Color3.fromRGB(255, 40, 40)
local STEEL_DARK = Color3.fromRGB(86, 92, 104)
local STEEL = Color3.fromRGB(150, 156, 168)

---------------------------------------------------------------------------
-- Laser corridor
---------------------------------------------------------------------------
-- A laser beam between two points on the walls, floor or ceiling, each given with the way its
-- surface faces: at each end a sculpted emitter swivels on its wall mount to aim at the other,
-- and the beam runs lens to lens.
local function laser(parent: Instance, a: Vector3, na: Vector3, b: Vector3, nb: Vector3)
	local pa, pb = a + na * 0.2, b + nb * 0.2 -- the emitters' ball pivots
	local dir = (pb - pa).Unit
	local la, lb = pa + dir * 0.44, pb - dir * 0.44 -- their lens faces
	-- vertical beams need another "up" for lookAt
	local up = if math.abs(dir.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
	box(
		parent,
		"Laser",
		Vector3.new(0.1, 0.1, (lb - la).Magnitude),
		CFrame.lookAt((la + lb) / 2, lb, up),
		LASER,
		{
			decor = true,
			Material = Enum.Material.Neon,
			CastShadow = false,
		}
	)
	for _, e in { { a, na, pa, dir }, { b, nb, pb, -dir } } do
		local wall: Vector3, normal: Vector3, pivot: Vector3, aim: Vector3 = e[1], e[2], e[3], e[4]
		local wallUp = if math.abs(normal.Y) > 0.99 then Vector3.xAxis else Vector3.yAxis
		MeshKit.place(
			parent,
			Meshes.LaserMount,
			CFrame.lookAt(wall, wall + normal, wallUp),
			{ shadows = false }
		)
		MeshKit.place(parent, Meshes.LaserEmitter, CFrame.lookAt(pivot, pivot + aim, up), { shadows = false })
	end
end

local function corridor(parent: Instance)
	local m = Build.model(parent, "LaserCorridor")
	local x0, x1 = CORRIDOR.x0, CORRIDOR.x1
	local cx = (x0 + x1) / 2
	local top = F + CORRIDOR.height

	-- four laser gates; emitters sit on the steel wainscot (0.12 proud) below 3 studs up
	local function west(y: number): Vector3
		return Vector3.new(x0 + (if y < F + 3 then 0.12 else 0), y, 0)
	end
	local function east(y: number): Vector3
		return Vector3.new(x1 - (if y < F + 3 then 0.12 else 0), y, 0)
	end
	local function beam(z: number, y0: number, y1: number)
		local zz = Vector3.new(0, 0, z)
		laser(m, west(y0) + zz, Vector3.xAxis, east(y1) + zz, -Vector3.xAxis)
	end
	beam(-50, F + 1.2, F + 1.2)
	beam(-50, F + 3.4, F + 3.4)
	beam(-50, F + 5.8, F + 5.8)
	beam(-54.5, F + 1.05, F + 7.5)
	beam(-54.5, F + 7.5, F + 1.05)
	beam(-54.5, F + 9.5, F + 9.5)
	for _, x in { cx - 3, cx, cx + 3 } do
		laser(m, Vector3.new(x, F + 0.016, -59), Vector3.yAxis, Vector3.new(x, top, -59), -Vector3.yAxis)
	end
	beam(-63.5, F + 2.2, F + 2.2)
	beam(-63.5, F + 4.8, F + 4.8)
	beam(-63.5, F + 9, F + 6.5)

	-- a red glow per gate, and hazard stripes painted across the floor under it
	for _, z in { -50, -54.5, -59, -63.5 } do
		local glow = box(m, "Glow", Vector3.new(0.2, 0.2, 0.2), CFrame.new(cx, F + 4, z), LASER, {
			decor = true,
			Transparency = 1,
		})
		Build.pointLight(glow, LASER, 11, 0.7)
		MeshKit.place(m, Meshes.HazardStrip, CFrame.new(cx, F, z), { shadows = false })
	end

	-- three tube light fittings down the ceiling (one long light between them), clear of the
	-- vertical gate's ceiling emitters
	for _, z in { -49.5, -55.5, -62.5 } do
		MeshKit.place(m, Meshes.TubeFitting, CFrame.new(cx, top, z) * yaw(90), { shadows = false })
	end
	local strip = box(m, "StripLight", Vector3.new(1, 0.2, 18), CFrame.new(cx, top - 0.6, -56), C.White, {
		decor = true,
		Transparency = 1,
		CastShadow = false,
	})
	local stripLight = Instance.new("SurfaceLight")
	stripLight.Face = Enum.NormalId.Bottom
	stripLight.Color = Color3.fromRGB(190, 210, 255)
	stripLight.Range = 14
	stripLight.Angle = 110
	stripLight.Brightness = 0.5
	stripLight.Parent = strip
	-- alarm beacons on wall brackets at both ends
	for _, z in { -48, -65 } do
		for _, x in { x0, x1 } do
			local bracket = CFrame.new(x, F + 10.6, z) * (if x < cx then FACE_EAST else FACE_WEST)
			MeshKit.place(m, Meshes.BeaconBracket, bracket)
			MeshKit.place(m, Meshes.AlarmBeacon, bracket * CFrame.new(0, 0, -0.55), { scale = 0.8 })
		end
	end

	-- signs and the laser control panel at the Hall end
	Props.wallSign(
		m,
		CFrame.new(x0, F + 8.5, -47.5) * FACE_EAST,
		Vector2.new(3.2, 2),
		"⚠ LASER\nSECURITY",
		C.Stripe,
		C.Black,
		Enum.Font.GothamBlack
	)
	Props.wallSign(
		m,
		CFrame.new(x1, F + 8.5, -47.5) * FACE_WEST,
		Vector2.new(3.2, 2),
		"DO NOT\nCROSS BEAMS",
		C.Red,
		C.White,
		Enum.Font.GothamBlack
	)
	local panel = CFrame.new(x1, F + 4.5, -47.6) * FACE_WEST
	box(m, "Panel", Vector3.new(2, 2.8, 0.42), panel * CFrame.new(0, 0, -0.21), STEEL_DARK, HIDDEN)
	MeshKit.place(m, Meshes.LaserPanel, panel)
	local screen = Exhibits.writeOn(m, Meshes.LaserPanel, "Screen", panel, "LASERS: ARMED", {
		color = LASER,
		font = Enum.Font.Code,
	})
	local gui = screen:FindFirstChildOfClass("SurfaceGui")
	if gui then
		gui.LightInfluence = 0
	end
	return m
end

---------------------------------------------------------------------------
-- The vault door: a huge round door, swung open into the vault on a hinge east of the doorway
---------------------------------------------------------------------------
local function vaultDoor(parent: Instance)
	local m = Build.model(parent, "VaultDoor")
	local door = Layout.Doors.CorridorToVault
	local radius = 6.6
	local hinge = CFrame.new(door.x + radius, F + door.height / 2, door.z)
	local cf = hinge * yaw(-100) * CFrame.new(-radius, 0, 0) -- door centre; local Z is its axis
	local thick = 2.6
	-- the door (its front, +Z, faced the corridor): stepped rings, locking bolts round the rim, the
	-- wheel, the dial and the maker's plate; the back shows the bolt bars and gears
	cyl(m, "Disc", thick, radius * 2, cf * ALONG_Z, STEEL, HIDDEN)
	MeshKit.place(m, Meshes.VaultDoor, cf)
	Exhibits.writeOn(m, Meshes.VaultDoor, "Nameplate", cf, "GOUDA-PROOF SAFE CO. 1903", {
		color = C.Black,
		font = Enum.Font.Merriweather,
	})
	-- heavy steel frame lining the doorway on the vault side
	local wallFace = door.z - Layout.THICK / 2 -- -70
	for _, side in { -1, 1 } do
		box(
			m,
			"Frame",
			Vector3.new(1.4, door.height, 0.8),
			CFrame.new(door.x + side * (door.width / 2 + 0.65), F + door.height / 2, wallFace - 0.4),
			STEEL_DARK
		)
	end
	box(
		m,
		"FrameTop",
		Vector3.new(door.width + 2.8, 1.4, 0.8),
		CFrame.new(door.x, F + door.height + 0.65, wallFace - 0.4),
		STEEL_DARK,
		DECOR
	)
	for i = 0, 7 do
		for _, side in { -1, 1 } do
			ball(
				m,
				"Rivet",
				0.3,
				CFrame.new(door.x + side * (door.width / 2 + 0.7), F + 0.8 + i * 1.5, wallFace - 0.85),
				C.Chrome,
				DECOR
			)
		end
	end
	box(
		m,
		"Threshold",
		Vector3.new(door.width, 0.12, Layout.THICK),
		CFrame.new(door.x, F + 0.04, door.z),
		C.Stripe,
		{ decor = true, Material = Enum.Material.DiamondPlate }
	)
	return m
end

---------------------------------------------------------------------------
-- Inside the vault
---------------------------------------------------------------------------
-- A wall of safety deposit boxes, seven high and `cols` wide. `base` is the wall surface at the
-- wall's bottom centre, facing out (-Z). About one column in three has a drawer pulled out.
local DEPOSIT_SWAPPED = { PanelsA = Color3.fromRGB(188, 154, 80), PanelsB = Color3.fromRGB(214, 182, 104) }
local function depositBoxes(parent: Instance, base: CFrame, cols: number, seed: number)
	local m = Build.model(parent, "DepositBoxes")
	local rng = Random.new(seed)
	local h = 1.5
	local width = cols * 2
	box(
		m,
		"Backing",
		Vector3.new(width + 0.6, 7 * h + 0.6, 0.3),
		base * CFrame.new(0, 7 * h / 2, -0.15),
		STEEL_DARK
	)
	box(
		m,
		"Doors",
		Vector3.new(width, 7 * h, 0.2),
		base * CFrame.new(0, 0.3 + 7 * h / 2, -0.4),
		STEEL,
		HIDDEN
	)
	for c = 0, cols - 1 do
		local open = if rng:NextNumber() < 0.3 then rng:NextInteger(1, 7) else 0
		MeshKit.place(m, DEPOSIT_COLUMNS[open + 1], base * CFrame.new(-width / 2 + 1 + c * 2, 0, 0), {
			-- neighbouring columns swap their panel shades, for a checkerboard
			colors = if c % 2 == 1 then DEPOSIT_SWAPPED else nil,
			shadows = false,
		})
	end
	return m
end

-- Gold-wrapped cheddar, stacked in a pyramid on a pallet, with a tag.
local function goldStack(parent: Instance, base: CFrame)
	local m = Build.model(parent, "GoldCheeseStack")
	Props.pallet(m, base)
	for layer = 0, 3 do
		local width = (4 - layer) * 1.9
		box(
			m,
			"Bars",
			Vector3.new(width, 0.7, 1.9),
			base * CFrame.new(0, 0.95 + layer * 0.7, 0),
			GOLD,
			HIDDEN
		)
	end
	MeshKit.place(m, Meshes.GoldStack, base)
	Exhibits.writeOn(m, Meshes.GoldStack, "Tag", base, "GOLD-WRAPPED CHEDDAR", {
		color = C.Black,
		font = Enum.Font.GothamBold,
	})
	return m
end

-- The counting table: bundles of Cash, a counting machine and a card at the back.
local function cashTable(parent: Instance, base: CFrame)
	local m = Build.model(parent, "CashTable")
	local data = Meshes.CashTable
	box(m, "Top", Vector3.new(7, 0.3, 3.4), base * CFrame.new(0, 3.25, 0), STEEL, HIDDEN)
	for _, x in { -3.2, 3.2 } do
		for _, z in { -1.4, 1.4 } do
			box(m, "Leg", Vector3.new(0.3, 3.1, 0.3), base * CFrame.new(x, 1.55, z), STEEL_DARK, HIDDEN)
		end
	end
	MeshKit.place(m, data, base)
	Exhibits.writeOn(m, data, "Sign", base, "GIFT SHOP TAKINGS\n(do not count)", {
		color = C.Black,
		font = Enum.Font.PermanentMarker,
	})
	return m
end

-- The Grand Gouda: a giant waxed wheel standing on its edge on a tufted velvet cushion, wearing
-- a little crown, on a marble plinth whose top is a pressure plate, behind a ring of laser posts.
local function grandGouda(parent: Instance, centre: Vector3)
	local m = Build.model(parent, "GrandGouda")
	local base = CFrame.new(centre.X, F, centre.Z)
	post(m, "Platform", 1.2, 11.6, base, Color3.fromRGB(60, 64, 76), HIDDEN)
	MeshKit.place(m, Meshes.GoudaPlinth, base)
	box(m, "PressurePlate", Vector3.new(6, 0.15, 4.4), base * CFrame.new(0, 1.275, 0), C.Charcoal, HIDDEN)
	local plateTop = base * CFrame.new(0, 1.35, 0)
	box(m, "Cushion", Vector3.new(5.4, 0.8, 3.8), plateTop * CFrame.new(0, 0.4, 0), VELVET, HIDDEN)
	-- the wheel faces the vault door (south)
	local gouda = plateTop * FACE_SOUTH
	cyl(m, "Gouda", 3.6, 9.2, gouda * CFrame.new(0, 5.35, 0) * ALONG_Z, Color3.fromRGB(236, 164, 36), HIDDEN)
	MeshKit.place(m, Meshes.GrandGouda, gouda)
	Exhibits.writeOn(m, Meshes.GrandGouda, "Label", gouda, "GRAND\nGOUDA", {
		color = Color3.fromRGB(150, 70, 20),
		font = Enum.Font.Merriweather,
	})
	-- sparkles
	local sparkle = Instance.new("ParticleEmitter")
	sparkle.Name = "Sparkles"
	sparkle.Color = ColorSequence.new(Color3.fromRGB(255, 230, 140))
	sparkle.LightEmission = 1
	sparkle.Size =
		NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.5), NumberSequenceKeypoint.new(1, 0) })
	sparkle.Lifetime = NumberRange.new(1, 2)
	sparkle.Rate = 6
	sparkle.Speed = NumberRange.new(0.5, 1.5)
	sparkle.SpreadAngle = Vector2.new(180, 180)
	sparkle.Parent = m:FindFirstChild("Gouda")
	-- laser posts around the platform
	for i = 0, 5 do
		local a = math.rad(i * 60 + 30)
		local p = base * CFrame.new(math.cos(a) * 7.4, 0, math.sin(a) * 7.4)
		post(m, "LaserPost", 3.6, 0.6, p, C.Charcoal, HIDDEN)
		MeshKit.place(m, Meshes.LaserPost, p)
		local a2 = math.rad((i + 1) * 60 + 30)
		local q = base * CFrame.new(math.cos(a2) * 7.4, 0, math.sin(a2) * 7.4)
		for _, y in { 1.2, 2.6 } do
			local from = (p * CFrame.new(0, y, 0)).Position
			local to = (q * CFrame.new(0, y, 0)).Position
			box(
				m,
				"LaserRope",
				Vector3.new(0.08, 0.08, (to - from).Magnitude),
				CFrame.lookAt((from + to) / 2, to),
				LASER,
				{
					decor = true,
					Material = Enum.Material.Neon,
					CastShadow = false,
				}
			)
		end
	end
	-- placard in front
	local stand = base * CFrame.new(0, 0, 8.6) * FACE_SOUTH
	post(m, "PlacardPost", 2.8, 0.4, stand, GOLD, HIDDEN)
	MeshKit.place(m, Meshes.GoudaPlacard, stand)
	Exhibits.writeOn(
		m,
		Meshes.GoudaPlacard,
		"Card",
		stand,
		"THE GRAND GOUDA\nPriceless. Please do not sit on it.",
		{
			color = C.Cheese,
			font = Enum.Font.Merriweather,
		}
	)
	return m
end

-- The vault skylight: a curb, glass panes and one pane lifted out (the way in from the roof).
local function skylight(parent: Instance)
	local m = Build.model(parent, "VaultSkylight")
	local sky = Layout.VaultSkylight
	local top = F + VAULT.height
	local roofTop = top + 0.9
	local curbTop = roofTop + 1
	local cx, cz = (sky.x0 + sky.x1) / 2, (sky.z0 + sky.z1) / 2
	local w, d = sky.x1 - sky.x0, sky.z1 - sky.z0
	-- curbs reach 0.05 into the opening so the roof's cut edge stays hidden behind them
	for _, z in { sky.z0 - 0.45, sky.z1 + 0.45 } do
		box(
			m,
			"Curb",
			Vector3.new(w + 2, curbTop - top - 0.15, 1),
			CFrame.new(cx, (top + 0.15 + curbTop) / 2, z),
			STEEL_DARK
		)
	end
	for _, x in { sky.x0 - 0.45, sky.x1 + 0.45 } do
		box(
			m,
			"Curb",
			Vector3.new(1, curbTop - top - 0.15, d + 0.1),
			CFrame.new(x, (top + 0.15 + curbTop) / 2, cz),
			STEEL_DARK
		)
	end
	-- three panes; the middle one has been lifted out and leans on the curb
	local paneW = w / 3
	for i = 0, 2 do
		local x = sky.x0 + paneW / 2 + i * paneW
		if i ~= 1 then
			box(
				m,
				"Pane",
				Vector3.new(paneW - 0.2, 0.15, d),
				CFrame.new(x, curbTop, cz),
				Color3.fromRGB(170, 210, 235),
				{
					Material = Enum.Material.Glass,
					Transparency = 0.55,
					CastShadow = false,
				}
			)
		end
		box(
			m,
			"Mullion",
			Vector3.new(0.3, 0.3, d),
			CFrame.new(sky.x0 + i * paneW, curbTop + 0.1, cz),
			C.White,
			DECOR
		)
	end
	box(m, "Mullion", Vector3.new(0.3, 0.3, d), CFrame.new(sky.x1, curbTop + 0.1, cz), C.White, DECOR)
	box(
		m,
		"LiftedPane",
		Vector3.new(paneW - 0.2, 0.15, d),
		CFrame.new(cx, curbTop + 1.2, sky.z1 + 2.6) * CFrame.Angles(math.rad(-70), 0, 0),
		Color3.fromRGB(170, 210, 235),
		{ decor = true, Material = Enum.Material.Glass, Transparency = 0.55, CastShadow = false }
	)
	-- a suction cup tool left on the lifted pane, and a rope tied to the frame
	post(m, "SuctionCup", 0.3, 1.2, CFrame.new(cx, curbTop + 1.4, sky.z1 + 2.2), C.Red, DECOR)
	box(
		m,
		"Rope",
		Vector3.new(0.2, 7, 0.2),
		CFrame.new(cx - 1.6, curbTop - 3.4, sky.z0 + 0.4),
		Color3.fromRGB(196, 170, 120),
		DECOR
	)
	box(
		m,
		"RopeKnot",
		Vector3.new(0.5, 0.5, 0.5),
		CFrame.new(cx - 1.6, curbTop + 0.2, sky.z0 + 0.4),
		Color3.fromRGB(196, 170, 120),
		DECOR
	)
	return m
end

local function vaultRoom(parent: Instance)
	local m = Build.model(parent, "VaultRoom")
	local west, east = VAULT.x0, VAULT.x1
	local north, south = VAULT.z0, VAULT.z1
	local top = F + VAULT.height
	local sky = Layout.VaultSkylight
	local goudaAt = Vector3.new((sky.x0 + sky.x1) / 2, F, (sky.z0 + sky.z1) / 2)
	grandGouda(m, goudaAt)

	-- deposit boxes on three walls
	depositBoxes(m, CFrame.new(118, F, north) * FACE_SOUTH, 18, 1)
	depositBoxes(m, CFrame.new(east, F, -89) * FACE_WEST, 12, 2)
	depositBoxes(m, CFrame.new(west, F, -95) * FACE_EAST, 8, 3)

	-- treasure
	goldStack(m, CFrame.new(134, F, -76) * yaw(-20))
	goldStack(m, CFrame.new(103, F, -100) * yaw(15))
	goldStack(m, CFrame.new(134, F, -101) * yaw(30))
	cashTable(m, CFrame.new(125, F, -76) * FACE_SOUTH)

	-- banner and signs
	Props.wallSign(
		m,
		CFrame.new(118, F + 14, north) * FACE_SOUTH,
		Vector2.new(20, 2.6),
		"THE GRAND GOUDA · ONE NIGHT ONLY",
		C.Navy,
		C.Cheese
	)
	Props.wallSign(
		m,
		CFrame.new(east, F + 14, -89) * FACE_WEST,
		Vector2.new(9, 1.6),
		"SAFETY DEPOSIT BOXES",
		STEEL_DARK,
		C.White
	)
	Props.fireShutter(
		m,
		CFrame.new(Layout.Doors.CorridorToVault.x, F + Layout.Doors.CorridorToVault.height + 0.7 + 0.8, south),
		Layout.Doors.CorridorToVault.width + 1.6
	)

	-- spotlights on the Gouda from the four corners of the skylight, and ceiling lights
	for _, offset in
		{ Vector3.new(-9, 0, -7), Vector3.new(9, 0, -7), Vector3.new(-9, 0, 7), Vector3.new(9, 0, 7) }
	do
		Exhibits.spot(
			m,
			goudaAt + Vector3.new(0, 7, 0),
			goudaAt + offset + Vector3.new(0, top - F - 0.15, 0),
			nil,
			2.2
		)
	end
	for _, spot in
		{ Vector2.new(104, -84), Vector2.new(104, -100), Vector2.new(134, -84), Vector2.new(134, -98) }
	do
		local can = box(
			m,
			"CeilingLight",
			Vector3.new(2.4, 0.3, 2.4),
			CFrame.new(spot.X, top - 0.15, spot.Y),
			Color3.fromRGB(220, 230, 255),
			{
				decor = true,
				Material = Enum.Material.Neon,
			}
		)
		local light = Instance.new("SurfaceLight")
		light.Face = Enum.NormalId.Bottom
		light.Color = Color3.fromRGB(200, 215, 255)
		light.Range = 22
		light.Angle = 100
		light.Brightness = 0.6
		light.Parent = can
	end
	-- red alarm beacons by the door (silent for now), on little wall brackets
	for _, x in { 96.9, 107.2 } do
		box(
			m,
			"BeaconBase",
			Vector3.new(1, 0.4, 0.8),
			CFrame.new(x, F + 16.1, south - 0.4),
			C.Charcoal,
			DECOR
		)
		MeshKit.place(m, Meshes.AlarmBeacon, CFrame.new(x, F + 16.3, south - 0.6))
	end
	-- floor inlay: a gold ring around the platform
	post(m, "FloorRing", 0.03, 17, CFrame.new(goudaAt), GOLD, { decor = true, Reflectance = 0.2 })
	post(m, "FloorRingInner", 0.035, 16.4, CFrame.new(goudaAt), Color3.fromRGB(64, 68, 80), DECOR)
	-- a little camera too
	Exhibits.securityCamera(m, CFrame.new(east, F + 15, south - 1) * FACE_WEST, 35)
	return m
end

function Vault.build(parent: Instance)
	local root = Build.model(parent, "Vault")
	corridor(root)
	vaultDoor(root)
	vaultRoom(root)
	skylight(root)
	return root
end

return Vault
