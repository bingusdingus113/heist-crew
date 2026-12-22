--!strict
-- 10. The Moon Cheese Planetarium. The moon itself hangs under a dome of stars, cross about the
-- rocket in its eye. Below it: the star projector, the Edam (which has landed) on a patch of real
-- moon with an astronaut and a rover, Gouda 11 at its launch tower, mission control, planets, and
-- a balcony opening upstairs that looks straight into the moon's face.

local World = script.Parent.Parent
local Build = require(World.Build)
local Exhibits = require(World.ExhibitProps)
local Layout = require(World.Layout)
local MeshKit = require(World.MeshKit)
local Props = require(World.Props)
local Wing = require(World.WingProps)

-- the sculpted models (tools/sculpt/props_moon.py)
local Meshes = {
	AstroMouse = require(World.Meshes.AstroMouse) :: MeshKit.ModelData,
	CheeseComet = require(World.Meshes.CheeseComet) :: MeshKit.ModelData,
	CrumbBuggy = require(World.Meshes.CrumbBuggy) :: MeshKit.ModelData,
	EdamLander = require(World.Meshes.EdamLander) :: MeshKit.ModelData,
	FlightChair = require(World.Meshes.FlightChair) :: MeshKit.ModelData,
	LaunchTower = require(World.Meshes.LaunchTower) :: MeshKit.ModelData,
	MissionDesk = require(World.Meshes.MissionDesk) :: MeshKit.ModelData,
	MissionScreen = require(World.Meshes.MissionScreen) :: MeshKit.ModelData,
	Moon = require(World.Meshes.Moon) :: MeshKit.ModelData,
	MoonDomeInside = require(World.Meshes.MoonDomeInside) :: MeshKit.ModelData,
	MoonDomeRoof = require(World.Meshes.MoonDomeRoof) :: MeshKit.ModelData,
	MoonPatch = require(World.Meshes.MoonPatch) :: MeshKit.ModelData,
	MoonPhases = require(World.Meshes.MoonPhases) :: MeshKit.ModelData,
	MoonRock = require(World.Meshes.MoonRock) :: MeshKit.ModelData,
	PlanetCrackerturn = require(World.Meshes.PlanetCrackerturn) :: MeshKit.ModelData,
	PlanetHome = require(World.Meshes.PlanetHome) :: MeshKit.ModelData,
	PlanetJupicheddar = require(World.Meshes.PlanetJupicheddar) :: MeshKit.ModelData,
	PlanetMarsdam = require(World.Meshes.PlanetMarsdam) :: MeshKit.ModelData,
	PlanetStilton = require(World.Meshes.PlanetStilton) :: MeshKit.ModelData,
	RocketGouda = require(World.Meshes.RocketGouda) :: MeshKit.ModelData,
	Sputnibble = require(World.Meshes.Sputnibble) :: MeshKit.ModelData,
	StarProjector = require(World.Meshes.StarProjector) :: MeshKit.ModelData,
	StarsCat = require(World.Meshes.StarsCat) :: MeshKit.ModelData,
	StarsMouse = require(World.Meshes.StarsMouse) :: MeshKit.ModelData,
	StarsWedge = require(World.Meshes.StarsWedge) :: MeshKit.ModelData,
	Telescope = require(World.Meshes.Telescope) :: MeshKit.ModelData,
	WallStars = require(World.Meshes.WallStars) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, post = Build.box, Build.post
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
local F, U = Layout.FLOOR, Layout.UPPER
local ROOM = Layout.Moon
local TOP = F + ROOM.height
local DOME = Layout.MoonDome
local D = Layout.Doors

local Moon = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end
local FACE_EAST, FACE_WEST, FACE_SOUTH = yaw(-90), yaw(90), yaw(180)

local WEST, EAST = ROOM.x0 + 0.5, ROOM.x1 - 0.5
local NORTH, SOUTH = ROOM.z0 + 0.5, ROOM.z1 - 0.5

local STARLIGHT = Color3.fromRGB(150, 176, 255)
local MOONLIGHT = Color3.fromRGB(255, 236, 176)
local CYAN = Color3.fromRGB(110, 226, 244)

-- How high the ceiling is over a spot: flat round the edge, the dome in the middle.
local function ceilingOver(x: number, z: number): number
	local out = math.sqrt((x - DOME.x) ^ 2 + (z - DOME.z) ^ 2) / DOME.radius
	if out >= 0.98 then
		return TOP
	end
	return TOP + 2.2 + 15.5 * math.sqrt(1 - out * out)
end

---------------------------------------------------------------------------
-- Dome, moon, balcony railing
---------------------------------------------------------------------------
local function structure(parent: Instance)
	local m = Build.model(parent, "Structure")
	local ceiling = CFrame.new(DOME.x, TOP, DOME.z)
	MeshKit.place(m, Meshes.MoonDomeInside, ceiling, { shadows = false })
	-- (the slit and its telescope look out over the street)
	MeshKit.place(m, Meshes.MoonDomeRoof, ceiling * yaw(162))
	Wing.glow(m, Vector3.new(DOME.x, TOP + 10, DOME.z), STARLIGHT, 40, 0.8)

	-- the moon, looking at the balcony
	local face = CFrame.new(DOME.x, F + 23, DOME.z) * FACE_SOUTH
	MeshKit.place(m, Meshes.Moon, face)
	Wing.glow(m, face * Vector3.new(-3, -1, -15), MOONLIGHT, 26, 1.8)
	Wing.glow(m, face * Vector3.new(0, -11, 0), MOONLIGHT, 30, 1)

	local gap = D.MoonOverlook
	Wing.galleryRail(
		m,
		Vector3.new(gap.x - gap.width / 2, U, gap.z - 0.1),
		Vector3.new(gap.x + gap.width / 2, U, gap.z - 0.1)
	)
end

---------------------------------------------------------------------------
-- Hung from the ceiling: planets, a comet, a satellite
---------------------------------------------------------------------------
local function heavens(parent: Instance)
	local m = Build.model(parent, "Heavens")
	local hung: { { model: MeshKit.ModelData, cf: CFrame } } = {
		{ model = Meshes.PlanetHome, cf = CFrame.new(257.5, 21.5, -58) * yaw(200) },
		{ model = Meshes.PlanetCrackerturn, cf = CFrame.new(292.5, 23.5, -76) * yaw(120) },
		{ model = Meshes.PlanetJupicheddar, cf = CFrame.new(256.5, 22.5, -81) * yaw(215) },
		{ model = Meshes.PlanetMarsdam, cf = CFrame.new(283.4, 19, -91) * yaw(170) },
		{ model = Meshes.PlanetStilton, cf = CFrame.new(290.5, 23.5, -56) * yaw(150) },
		{
			model = Meshes.CheeseComet,
			cf = CFrame.new(264, 27.5, -56.5) * yaw(-20) * CFrame.Angles(0.3, 0, 0),
		},
		{ model = Meshes.Sputnibble, cf = CFrame.new(287, 17.5, -63) * yaw(160) },
	}
	for _, thing in hung do
		MeshKit.place(m, thing.model, thing.cf, { shadows = false })
		local top = MeshKit.at(thing.model, "Top", thing.cf).Position
		local height = ceilingOver(top.X, top.Z) - top.Y + 0.3
		post(m, "Wire", height, 0.07, CFrame.new(top), Color3.fromRGB(150, 158, 176), {
			Material = Enum.Material.Metal,
			CastShadow = false,
			decor = true,
		})
	end
end

---------------------------------------------------------------------------
-- The star projector, in the middle
---------------------------------------------------------------------------
local function projector(parent: Instance)
	local m = Build.model(parent, "StarProjector")
	local base = CFrame.new(DOME.x, F, DOME.z) * yaw(205)
	post(m, "Stage", 0.4, 11, base, C.Navy, HIDDEN)
	post(m, "Stage", 0.8, 10, base, C.Navy, HIDDEN)
	post(m, "Cradle", 7, 5.2, base, C.Charcoal, HIDDEN)
	MeshKit.place(m, Meshes.StarProjector, base)
	Wing.glow(m, base * Vector3.new(0, 5, -5), CYAN, 16, 0.7)
	Wing.lectern(
		m,
		CFrame.new(DOME.x - 6.6, F, DOME.z + 5.4) * yaw(135),
		"THE STAR PROJECTOR\nShows 9,000 stars and one\nsquashed fly (top left)."
	)
	for _, degrees in { 118, 242 } do
		Exhibits.bench(m, CFrame.new(DOME.x, F, DOME.z) * yaw(degrees) * CFrame.new(0, 0, 10.4))
	end
end

---------------------------------------------------------------------------
-- The Edam has landed
---------------------------------------------------------------------------
local function landing(parent: Instance)
	local m = Build.model(parent, "MoonLanding")
	local base = CFrame.new(266.2, F, NORTH - 0.2 + 9) * FACE_SOUTH
	box(m, "Ground", Vector3.new(28.6, 0.62, 16.6), base * CFrame.new(0, 0.31, 0), C.Cheese, HIDDEN)
	MeshKit.place(m, Meshes.MoonPatch, base)
	for _, rock in { { -12.4, -6.2, 1.9 }, { 12.3, -6, 2.1 } } do
		box(
			m,
			"Boulder",
			Vector3.new(rock[3], 1.6, rock[3]),
			base * CFrame.new(rock[1], 1, rock[2]),
			C.Cheese,
			HIDDEN
		)
	end

	local lander = base * CFrame.new(MeshKit.anchor(Meshes.MoonPatch, "Lander").Position)
	post(m, "Lander", 9.2, 6, lander * CFrame.new(0, 1.6, 0), C.Cheese, HIDDEN)
	for k = 0, 3 do
		local leg = lander * yaw(90 * k)
		box(
			m,
			"Leg",
			Vector3.new(1, 5, 1),
			leg * CFrame.new(0, 2.4, -4.1) * CFrame.Angles(math.rad(32), 0, 0),
			C.Steel,
			HIDDEN
		)
	end
	MeshKit.place(m, Meshes.EdamLander, lander)
	Wing.glow(m, MeshKit.at(Meshes.EdamLander, "Hatch", lander).Position, C.WarmLight, 9, 1)

	local flag = base * CFrame.new(MeshKit.anchor(Meshes.MoonPatch, "Flag").Position) * yaw(8)
	box(m, "Astronaut", Vector3.new(3.4, 7.4, 2.8), flag * CFrame.new(0, 3.7, 0.2), C.White, HIDDEN)
	MeshKit.place(m, Meshes.AstroMouse, flag)

	local rover = base * CFrame.new(MeshKit.anchor(Meshes.MoonPatch, "Rover").Position) * yaw(80)
	box(m, "Rover", Vector3.new(6, 2.6, 8), rover * CFrame.new(0, 1.3, 0), C.Steel, HIDDEN)
	MeshKit.place(m, Meshes.CrumbBuggy, rover)
	Exhibits.writeOn(m, Meshes.CrumbBuggy, "Plate", rover, "M1 CE", { color = C.Black })

	Exhibits.spot(m, lander.Position + Vector3.new(0, 6, 0), Vector3.new(262, TOP - 0.1, -103), nil, 5)
	Wing.glow(m, base * Vector3.new(6, 9, -5), STARLIGHT, 24, 0.9)
	Wing.lectern(
		m,
		CFrame.new(273.4, F, -86.2) * FACE_SOUTH,
		"THE EDAM HAS LANDED\nMission: bring back moon.\nResult: ate most of it."
	)
	Wing.lectern(
		m,
		CFrame.new(259.2, F, -86.2) * FACE_SOUTH,
		"NEIL ARMSTRONGCHEESE\n“One small bite for a mouse,\none giant snack for mousekind.”"
	)
end

---------------------------------------------------------------------------
-- Gouda 11 on the pad
---------------------------------------------------------------------------
local function launch(parent: Instance)
	local m = Build.model(parent, "LaunchPad")
	local pad = CFrame.new(292, F, -92.6) * yaw(196)
	post(m, "Pad", 0.8, 9.2, pad, C.Steel, HIDDEN)
	post(m, "Rocket", 21, 5.4, pad, C.White, HIDDEN)
	MeshKit.place(m, Meshes.RocketGouda, pad)
	local tower = pad * CFrame.new(0, 0, 6.2)
	box(m, "Tower", Vector3.new(5.2, 25, 5.2), tower * CFrame.new(0, 12.5, 0), C.Red, HIDDEN)
	MeshKit.place(m, Meshes.LaunchTower, tower)
	Wing.glow(m, pad.Position + Vector3.new(0, 1.6, 0), Color3.fromRGB(255, 130, 70), 12, 1.6)
	Exhibits.spot(m, pad.Position + Vector3.new(0, 13, 0), Vector3.new(283, TOP - 0.1, -98), nil, 5)
	Wing.lectern(
		m,
		CFrame.new(286, F, -86.2) * yaw(190),
		"GOUDA 11\nRuns on hot fondue.\nDo not dip bread in the engine."
	)
end

---------------------------------------------------------------------------
-- Mission control, along the east wall
---------------------------------------------------------------------------
local function missionControl(parent: Instance)
	local m = Build.model(parent, "MissionControl")
	local middle = -61.4
	local screen = CFrame.new(EAST, F + 11.6, middle) * FACE_WEST
	MeshKit.place(m, Meshes.MissionScreen, screen, { shadows = false })
	Exhibits.writeOn(m, Meshes.MissionScreen, "Title", screen, "MISSION: MUNCH", {
		color = Color3.fromRGB(150, 250, 220),
		font = Enum.Font.Code,
	})
	Exhibits.writeOn(
		m,
		Meshes.MissionScreen,
		"Status",
		screen,
		"ALTITUDE 238,855 MILES   CRACKERS LEFT 2",
		{ color = Color3.fromRGB(255, 210, 100), font = Enum.Font.Code }
	)
	Wing.glow(m, MeshKit.at(Meshes.MissionScreen, "Glow", screen).Position, CYAN, 20, 1)

	local labels = { "SNACKS", "FLIGHT", "MORE SNACKS" }
	for i = -1, 1 do
		-- three desks in a shallow curve, each with its chair
		local desk = CFrame.new(EAST - 8 - math.abs(i) * -0.9, F, middle + i * 7.7) * yaw(90 + i * 9)
		box(m, "Desk", Vector3.new(7, 2.6, 2.9), desk * CFrame.new(0, 1.3, -0.1), C.White, HIDDEN)
		box(m, "Desk", Vector3.new(7, 5.1, 1.1), desk * CFrame.new(0, 2.55, 0.75), C.White, HIDDEN)
		MeshKit.place(m, Meshes.MissionDesk, desk)
		Exhibits.writeOn(m, Meshes.MissionDesk, "Label", desk, labels[i + 2], {
			color = C.Navy,
			font = Enum.Font.GothamBlack,
		})
		local chair = desk * CFrame.new(0.3 * i, 0, -3.7) * yaw(180 + i * 24)
		box(m, "Chair", Vector3.new(2, 4.2, 2.1), chair * CFrame.new(0, 2.1, 0.1), C.White, HIDDEN)
		MeshKit.place(m, Meshes.FlightChair, chair)
	end
end

---------------------------------------------------------------------------
-- The south-west corner, and what hangs on the walls
---------------------------------------------------------------------------
local function gallery(parent: Instance)
	local m = Build.model(parent, "Gallery")
	local phases = CFrame.new(WEST, F + 8.4, -59.4) * FACE_EAST
	MeshKit.place(m, Meshes.MoonPhases, phases, { shadows = false })
	Exhibits.writeOn(m, Meshes.MoonPhases, "Label", phases, "THE PHASES OF THE MOON (WE GOT HUNGRY)", {
		color = MOONLIGHT,
		font = Enum.Font.GothamBold,
	})
	Wing.glow(m, phases * Vector3.new(0, 1, -5), MOONLIGHT, 16, 0.8)

	local _, top = Exhibits.pedestal(m, CFrame.new(256.4, F, -65.4) * FACE_EAST, "MOON ROCK (NIBBLED)")
	MeshKit.place(m, Meshes.MoonRock, top)
	Wing.glow(m, MeshKit.at(Meshes.MoonRock, "Rock", top).Position + Vector3.new(0, 3, 0), MOONLIGHT, 8, 1.2)

	local scope = CFrame.new(258.6, F, -53.4) * yaw(-36)
	post(m, "Telescope", 6, 3.4, scope, C.Wood, HIDDEN)
	MeshKit.place(m, Meshes.Telescope, scope)
	Wing.lectern(
		m,
		CFrame.new(263.6, F, -50) * yaw(200),
		"LOOK AT THE MOON\nIt is right there.\nYou don't need the telescope."
	)

	local pictures: { { model: MeshKit.ModelData, cf: CFrame, name: string } } = {
		{
			model = Meshes.StarsCat,
			cf = CFrame.new(259, F + 21, NORTH) * FACE_SOUTH,
			name = "FELINE MAJOR (RUN)",
		},
		{
			model = Meshes.StarsMouse,
			cf = CFrame.new(273.5, F + 21, NORTH) * FACE_SOUTH,
			name = "URSA MOUSER",
		},
		{ model = Meshes.StarsWedge, cf = CFrame.new(WEST, F + 22, -94) * FACE_EAST, name = "THE BIG WEDGE" },
		{
			model = Meshes.StarsMouse,
			cf = CFrame.new(EAST, F + 21, -79) * FACE_WEST,
			name = "URSA MOUSER'S MUM",
		},
	}
	for _, picture in pictures do
		MeshKit.place(m, picture.model, picture.cf, { shadows = false })
		Exhibits.writeOn(m, picture.model, "Label", picture.cf, picture.name, {
			color = CYAN,
			font = Enum.Font.GothamBold,
		})
	end

	-- stars all over the walls, above head height
	for _, cf in
		{
			CFrame.new(262.5, F + 21.5, NORTH) * FACE_SOUTH,
			CFrame.new(287.5, F + 21.5, NORTH) * FACE_SOUTH * CFrame.Angles(0, 0, math.pi),
			CFrame.new(WEST, F + 21.5, -92) * FACE_EAST,
			CFrame.new(WEST, F + 21.5, -61) * FACE_EAST * CFrame.Angles(0, 0, math.pi),
			CFrame.new(EAST, F + 21.5, -92) * FACE_WEST * CFrame.Angles(0, 0, math.pi),
			CFrame.new(EAST, F + 23, -61) * FACE_WEST,
		}
	do
		MeshKit.place(m, Meshes.WallStars, cf, { shadows = false })
	end

	local function sign(cf: CFrame, width: number, text: string, colour: Color3)
		Props.wallSign(m, cf, Vector2.new(width, 1.3), text, colour, C.Cheese)
	end
	sign(CFrame.new(WEST, F + 12.6, D.ArmouryToMoon.z) * FACE_EAST, 8, "◀  THE ARMOURY", C.RedDark)
	sign(CFrame.new(D.GiantsToMoon.x, F + 14.4, SOUTH), 11, "HALL OF GIANTS", C.TealDark)
	Exhibits.securityCamera(m, CFrame.new(WEST, F + 14, -49) * FACE_EAST, 40)
	Exhibits.securityCamera(m, CFrame.new(EAST, F + 18, -86) * FACE_WEST, 30)
end

function Moon.build(parent: Instance)
	local moon = Build.model(parent, "MoonPlanetarium")
	structure(moon)
	heavens(moon)
	projector(moon)
	landing(moon)
	launch(moon)
	missionControl(moon)
	gallery(moon)
	return moon
end

return Moon
