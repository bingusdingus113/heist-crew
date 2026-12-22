--!strict
-- The heist's cast, standing where they are when the heist starts: Gary behind the gift shop
-- counter with his sandwich, and his cousins Barry and Larry in the Hall (from the design doc).
-- On the crew's side there is the getaway driver, whistling innocently by the van at the spawn.
--
-- The guards are sculpted meshes (tools/sculpt/guards.py), packed into the modules in Meshes/ and
-- built by MeshKit when the server starts. They are still statues for now: the guard AI, built
-- later, takes their places. Each model carries a GuardName attribute, and one invisible box
-- stands in for its body so players bump into it.

local Build = require(script.Parent.Build)
local Layout = require(script.Parent.Layout)
local MeshKit = require(script.Parent.MeshKit)
local Meshes = script.Parent.Meshes

local C = Build.Palette
local F = Layout.FLOOR

local Cast = {}

local function yaw(degrees: number): CFrame
	return CFrame.Angles(0, math.rad(degrees), 0)
end

local function invisible(): Build.Props
	return { decor = true, Transparency = 1, CastShadow = false }
end

-- Places one guard with their feet on `base`, facing the way base looks. The sculpted body is
-- built in the background (baking the meshes takes a moment); the model, its collision box,
-- name tag and torch light are there straight away.
function Cast.guard(parent: Instance, base: CFrame, data: MeshKit.ModelData): Model
	local m = Build.model(parent, "Guard_" .. data.name)
	m:SetAttribute("GuardName", data.name)

	local bodySize = MeshKit.anchorSize(data, "Body")
	local body = Build.box(
		m,
		"Body",
		Vector3.new(bodySize[1], bodySize[2], bodySize[3]),
		base * CFrame.new(MeshKit.anchor(data, "Body").Position),
		C.White,
		{ Transparency = 1, CanTouch = false, CanQuery = false, CastShadow = false }
	)
	m.PrimaryPart = body

	local tagSize = MeshKit.anchorSize(data, "NameTag")
	local tag = Build.box(
		m,
		"NameTag",
		Vector3.new(tagSize[1], tagSize[2], 0.02),
		base * MeshKit.anchor(data, "NameTag"),
		C.White,
		invisible()
	)
	Build.text(
		tag,
		Enum.NormalId.Front,
		string.upper(data.name),
		{ color = C.Black, font = Enum.Font.GothamBold, padding = 0.04, pixelsPerStud = 300 }
	)

	if data.anchors.TorchBeam then
		local beam = Build.box(
			m,
			"TorchBeam",
			Vector3.new(0.2, 0.2, 0.05),
			base * MeshKit.anchor(data, "TorchBeam"),
			C.White,
			invisible()
		)
		Build.spotLight(beam, Enum.NormalId.Front, C.WarmLight, 22, 32, 2)
	end

	MeshKit.place(m, data, base)
	return m
end

-- Places one of the crew with their feet on `base`, facing the way base looks. The model carries
-- a CrewRole attribute for the code that brings the crew to life later; invisible boxes stand in
-- for the body and for whatever the model brought along (a loot sack), so players bump into them.
function Cast.crew(parent: Instance, base: CFrame, data: MeshKit.ModelData, role: string): Model
	local m = Build.model(parent, "Crew_" .. role)
	m:SetAttribute("CrewRole", role)
	for _, name in { "Body", "Sack" } do
		if data.anchors[name] then
			local size = MeshKit.anchorSize(data, name)
			local stand = Build.box(
				m,
				name,
				Vector3.new(size[1], size[2], size[3]),
				base * CFrame.new(MeshKit.anchor(data, name).Position),
				C.White,
				{ Transparency = 1, CanTouch = false, CanQuery = false, CastShadow = false }
			)
			if name == "Body" then
				m.PrimaryPart = stand
			end
		end
	end
	MeshKit.place(m, data, base)
	return m
end

function Cast.build(parent: Instance)
	local cast = Build.model(parent, "Cast")
	-- Gary, behind the gift shop counter (his sandwich is ham and cheese; he feels guilty about it)
	Cast.guard(cast, CFrame.new(-1.8, F, -27.6) * yaw(180), require(Meshes.Gary) :: MeshKit.ModelData)
	-- Barry, tall and sleepy, between the pedestals with his flashlight
	Cast.guard(cast, CFrame.new(60, F, -21) * yaw(-90), require(Meshes.Barry) :: MeshKit.ModelData)
	-- Larry, short and round, admiring the Portrait of a Cheddar
	Cast.guard(
		cast,
		CFrame.lookAt(Vector3.new(128.5, F, -25.5), Vector3.new(140, F, -30)),
		require(Meshes.Larry) :: MeshKit.ModelData
	)
	-- the getaway driver, by the van, keeping an eye on the spawn and the museum front
	Cast.crew(
		cast,
		CFrame.new(4.6, F, 27.5) * yaw(70),
		require(Meshes.CrewDriver) :: MeshKit.ModelData,
		"Driver"
	)
	return cast
end

return Cast
