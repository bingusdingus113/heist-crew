--!strict
-- Pieces shared by the big rooms: glass roof lanterns, round-headed windows, arched doorways,
-- iron galleries, round decks to walk on, and lamps. Used by the Hall of Cheeses and the east wing.

local Arch = require(script.Parent.Arch)
local Build = require(script.Parent.Build)
local Exhibits = require(script.Parent.ExhibitProps)
local MeshKit = require(script.Parent.MeshKit)

-- the sculpted models (tools/sculpt/props_wing.py, props_rotunda.py, props_lantern.py)
local Meshes = {
	ArchSurround = require(script.Parent.Meshes.ArchSurround) :: MeshKit.ModelData,
	GalleryRail = require(script.Parent.Meshes.GalleryRail) :: MeshKit.ModelData,
	GlobePendant = require(script.Parent.Meshes.GlobePendant) :: MeshKit.ModelData,
	HallLantern = require(script.Parent.Meshes.HallLantern) :: MeshKit.ModelData,
	HallLanternGlass = require(script.Parent.Meshes.HallLanternGlass) :: MeshKit.ModelData,
	InfoLectern = require(script.Parent.Meshes.InfoLectern) :: MeshKit.ModelData,
}

local C = Build.Palette
local box, wedge = Build.box, Build.wedge
-- an invisible stand-in that players bump into, under a sculpted model
local HIDDEN = { Transparency = 1, CastShadow = false, CanQuery = false, CanTouch = false }
local FACE_SOUTH = CFrame.Angles(0, math.pi, 0)

local Wing = {}

---------------------------------------------------------------------------
-- Glass lantern over a roof opening: a pitched glass roof with white mullions.
-- The glass casts no shadow, so moonlight falls through onto the exhibits.
---------------------------------------------------------------------------
-- `sky` is the opening (64 by 32, the size the lantern is sculpted for) and `ceiling` its height.
function Wing.lantern(parent: Instance, sky: Arch.Rect, ceiling: number)
	local m = Build.model(parent, "Skylight")
	local curbTop = ceiling + 2.1
	local rise = 5.5
	local w = sky.x1 - sky.x0
	local midX, midZ = (sky.x0 + sky.x1) / 2, (sky.z0 + sky.z1) / 2
	local half = (sky.z1 - sky.z0) / 2

	-- invisible stand-ins: the curb round the opening, the two glass slopes, the ridge, the gables
	for _, z in { sky.z0, sky.z1 } do
		local out = if z == sky.z0 then -1 else 1
		box(
			m,
			"Curb",
			Vector3.new(w + 2, curbTop - ceiling - 0.15, 1),
			CFrame.new(midX, (ceiling + 0.15 + curbTop) / 2, z + out * 0.5),
			C.Charcoal,
			HIDDEN
		)
	end
	for _, x in { sky.x0, sky.x1 } do
		local out = if x == sky.x0 then -1 else 1
		box(
			m,
			"Curb",
			Vector3.new(1, curbTop - ceiling - 0.15, sky.z1 - sky.z0),
			CFrame.new(x + out * 0.5, (ceiling + 0.15 + curbTop) / 2, midZ),
			C.Charcoal,
			HIDDEN
		)
	end
	local slope = math.sqrt(half * half + rise * rise)
	local angle = math.atan2(rise, half)
	for _, side in { -1, 1 } do
		local tilt = CFrame.new(midX, curbTop + rise / 2, midZ + side * half / 2)
			* CFrame.Angles(side * angle, 0, 0)
		box(m, "Glass", Vector3.new(w, 0.2, slope), tilt, C.White, HIDDEN)
	end
	box(
		m,
		"Ridge",
		Vector3.new(w + 0.8, 0.6, 0.6),
		CFrame.new(midX, curbTop + rise + 0.1, midZ),
		C.White,
		HIDDEN
	)
	for _, x in { sky.x0, sky.x1 } do
		wedge(
			m,
			"Gable",
			Vector3.new(0.2, rise, half),
			CFrame.new(x, curbTop + rise / 2, midZ - half / 2),
			C.White,
			HIDDEN
		)
		wedge(
			m,
			"Gable",
			Vector3.new(0.2, rise, half),
			CFrame.new(x, curbTop + rise / 2, midZ + half / 2) * FACE_SOUTH,
			C.White,
			HIDDEN
		)
	end
	-- the sculpted lantern: iron frame and trusses, and its glass, which casts no shadow so the
	-- moonlight falls through onto the exhibits
	local origin = CFrame.new(midX, curbTop, midZ)
	MeshKit.place(m, Meshes.HallLantern, origin)
	MeshKit.place(m, Meshes.HallLanternGlass, origin, { shadows = false })
	return m
end

-- A sculpted window filling a wall's opening. `base` is the opening's bottom middle on the wall's
-- centre line, the room toward -Z.
function Wing.window(parent: Instance, model: MeshKit.ModelData, base: CFrame, width: number, height: number)
	local m = Build.model(parent, "Window")
	box(m, "Pane", Vector3.new(width, height, 0.4), base * CFrame.new(0, height / 2, 0), C.Glass, HIDDEN)
	MeshKit.place(m, model, base)
end

-- An arched surround for a doorway 12 wide and 13.5 high. `base` is the middle of its threshold;
-- `front` and `back` are the wall colours of the rooms toward -Z and +Z.
function Wing.archway(parent: Instance, base: CFrame, front: Color3, back: Color3)
	MeshKit.place(parent, Meshes.ArchSurround, base, { colors = { FillFront = front, FillBack = back } })
end

-- Cast-iron gallery railing between two points at floor height, with something to lean on. Bays
-- are sculpted 8 long and stretched a little to fit.
function Wing.galleryRail(parent: Instance, from: Vector3, to: Vector3)
	local length = (to - from).Magnitude
	local bays = math.max(1, math.round(length / 8))
	local bay = length / bays
	local along = CFrame.lookAt(from, to) * CFrame.Angles(0, math.pi / 2, 0) -- local +X toward `to`
	box(
		parent,
		"Railing",
		Vector3.new(length, 3.4, 0.35),
		along * CFrame.new(length / 2, 1.7, 0),
		C.Charcoal,
		HIDDEN
	)
	for i = 1, bays do
		MeshKit.place(
			parent,
			Meshes.GalleryRail,
			along * CFrame.new(bay * (i - 0.5), 0, 0),
			{ stretch = Vector3.new(bay / 8, 1, 1), shadows = false }
		)
	end
end

-- Invisible floor for a deck with a round hole in it: strips either side of the hole.
function Wing.roundDeck(
	parent: Instance,
	rect: Arch.Rect,
	centre: { x: number, z: number, radius: number },
	yTop: number
)
	local m = Build.model(parent, "Deck")
	local function slab(x0: number, x1: number, z0: number, z1: number)
		if x1 - x0 > 0.05 and z1 - z0 > 0.05 then
			box(
				m,
				"Deck",
				Vector3.new(x1 - x0, 1, z1 - z0),
				CFrame.new((x0 + x1) / 2, yTop - 0.5, (z0 + z1) / 2),
				C.Cream,
				HIDDEN
			)
		end
	end
	local r = centre.radius
	slab(rect.x0, rect.x1, rect.z0, centre.z - r)
	slab(rect.x0, rect.x1, centre.z + r, rect.z1)
	local strips = 22
	local step = 2 * r / strips
	for i = 1, strips do
		local z0 = centre.z - r + (i - 1) * step
		local near = math.max(0, math.abs(z0 + step / 2 - centre.z) - step / 2)
		local reach = math.sqrt(r * r - near * near)
		slab(rect.x0, centre.x - reach, z0, z0 + step)
		slab(centre.x + reach, rect.x1, z0, z0 + step)
	end
end

-- Three glowing globes on a long rod, hung from the ceiling.
function Wing.globeLamp(parent: Instance, ceiling: Vector3, brightness: number?, range: number?)
	local m = Build.model(parent, "GlobeLamp")
	local base = CFrame.new(ceiling)
	MeshKit.place(m, Meshes.GlobePendant, base, { shadows = false })
	local bulb = box(
		m,
		"Bulb",
		Vector3.new(0.4, 0.4, 0.4),
		MeshKit.at(Meshes.GlobePendant, "Lamp", base),
		C.WarmLight,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.pointLight(bulb, C.WarmLight, range or 34, brightness or 1.1)
end

-- An information panel on a leg. You read it standing at `base`'s -Z side.
function Wing.lectern(parent: Instance, base: CFrame, text: string)
	local m = Build.model(parent, "Lectern")
	Build.post(m, "Stand", 3.4, 1.4, base, C.Charcoal, HIDDEN)
	MeshKit.place(m, Meshes.InfoLectern, base)
	Exhibits.writeOn(m, Meshes.InfoLectern, "Panel", base, text, {
		color = Color3.fromRGB(70, 44, 30),
		font = Enum.Font.Merriweather,
		padding = 0.06,
	})
end

-- An invisible lamp: a point light at a spot, for lifting the light in a big room.
function Wing.glow(parent: Instance, spot: Vector3, color: Color3, range: number, brightness: number)
	local holder = box(
		parent,
		"Glow",
		Vector3.new(0.2, 0.2, 0.2),
		CFrame.new(spot),
		color,
		{ decor = true, Transparency = 1, CastShadow = false }
	)
	Build.pointLight(holder, color, range, brightness)
end

return Wing
