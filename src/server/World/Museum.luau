--!strict
-- Builds the whole Big Cheese Museum map when the server starts, and sets up the night lighting.
-- Nothing here is interactive yet: it is the stage the heist systems will be built on.
--
--   Shell.luau        walls, doorways, floors, ceilings and roofs of every room (layout in Layout.luau)
--   Rooms/*.luau      what is inside each room
--   Exterior.luau     dock, plaza, alley, street, rooftops
--   Backdrop.luau     the town around it all, and the invisible walls at the edges of the map
--   Cast.luau         the three guards, posed at their posts until the guard AI replaces them,
--                     and the crew's getaway driver by the van

local Lighting = game:GetService("Lighting")
local Workspace = game:GetService("Workspace")

local World = script.Parent
local Backdrop = require(World.Backdrop)
local Build = require(World.Build)
local Cast = require(World.Cast)
local Exterior = require(World.Exterior)
local Shell = require(World.Shell)
local Rooms = World.Rooms

local MAP_NAME = "BigCheeseMuseum"

local Museum = {}

-- The place's own spawn and baseplate get in the way: our spawn is on the dock, and the cellar
-- is dug below ground where the baseplate would be.
local function hidePlaceDefaults()
	for _, d in Workspace:GetDescendants() do
		if d:IsA("SpawnLocation") then
			d.Enabled = false
		end
		if d:IsA("SpawnLocation") or (d.Name == "Baseplate" and d:IsA("BasePart")) then
			local part = d :: BasePart
			part.Transparency = 1
			part.CanCollide = false
			part.CanQuery = false
			part.CanTouch = false
			for _, child in part:GetChildren() do
				if child:IsA("Decal") or child:IsA("Texture") then
					child.Transparency = 1
				end
			end
		end
	end
end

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

-- A clear night: cool moonlight outside, warm lamps inside, glowing signs.
local function applyNightLighting()
	Lighting.ClockTime = 0.6
	Lighting.GeographicLatitude = 35
	Lighting.Brightness = 3
	Lighting.Ambient = Color3.fromRGB(56, 56, 76)
	Lighting.OutdoorAmbient = Color3.fromRGB(96, 104, 146)
	Lighting.EnvironmentDiffuseScale = 0.45
	Lighting.EnvironmentSpecularScale = 0.6
	Lighting.ExposureCompensation = 0.25
	Lighting.ShadowSoftness = 0.3
	Lighting.GlobalShadows = true

	local sky = effect("Sky", "NightSky") :: Sky
	sky.MoonAngularSize = 16
	sky.StarCount = 4000

	local atmosphere = effect("Atmosphere", "NightAtmosphere") :: Atmosphere
	atmosphere.Density = 0.3
	atmosphere.Offset = 0.1
	atmosphere.Color = Color3.fromRGB(116, 126, 176)
	atmosphere.Decay = Color3.fromRGB(64, 64, 110)
	atmosphere.Glare = 0
	atmosphere.Haze = 1.2

	local grade = effect("ColorCorrectionEffect", "NightGrade") :: ColorCorrectionEffect
	grade.Saturation = 0.12
	grade.Contrast = 0.12
	grade.Brightness = 0.02
	grade.TintColor = Color3.fromRGB(234, 238, 255)

	local bloom = effect("BloomEffect", "NightBloom") :: BloomEffect
	bloom.Intensity = 0.9
	bloom.Size = 24
	bloom.Threshold = 1.1

	local rays = effect("SunRaysEffect", "NightRays") :: SunRaysEffect
	rays.Intensity = 0.02
	rays.Spread = 0.5
end

function Museum.build()
	for _, name in { MAP_NAME, "TestLevel" } do
		local old = Workspace:FindFirstChild(name)
		if old then
			old:Destroy()
		end
	end
	hidePlaceDefaults()

	local started = os.clock()
	local root = Build.model(Workspace, MAP_NAME)
	Shell.build(root)
	for _, name in
		{
			"GiftShop",
			"Hall",
			"Stinky",
			"Staff",
			"Vault",
			"Cellar",
			"Rotunda",
			"Giants",
			"Tomb",
			"Armoury",
			"Moon",
		}
	do
		local builder = require(Rooms:FindFirstChild(name) :: ModuleScript) :: any
		builder.build(root)
	end
	Exterior.build(root)
	Backdrop.build(root)
	Cast.build(root)
	applyNightLighting()

	local parts, lights = 0, 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			parts += 1
		elseif d:IsA("Light") then
			lights += 1
		end
	end
	print(
		`[Heist Crew] Big Cheese Museum built: {parts} parts, {lights} lights, {math.floor(
			(os.clock() - started) * 1000
		)} ms`
	)
	return root
end

return Museum
