--!strict
-- Builds the sculpted models made by tools/sculpt (smooth meshes, not stacked parts).
--
-- Each part of a model arrives as packed text: a mesh squeezed with zstd and written as base64.
-- The server unpacks it into an EditableMesh, bakes that into content every player can see, and
-- shows it as an anchored MeshPart in the part's colour and material. Nothing is uploaded and no
-- asset ids are needed: the meshes are rebuilt each time a server starts.
--
-- Published games refuse EditableMesh until it is switched on: Game Settings > Security >
-- "Allow Mesh / Image APIs". Studio playtests work without it.

local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")

export type Anchor = {
	pos: { number },
	look: { number },
	up: { number },
	size: { number }?,
}

export type PartData = {
	name: string,
	color: { number }, -- 0 to 255
	material: string,
	reflectance: number?,
	transparency: number?, -- glass and the like
	data: string,
}

export type ModelData = {
	name: string,
	parts: { PartData },
	anchors: { [string]: Anchor },
}

type Unpacked = {
	centre: Vector3,
	size: Vector3,
	positions: { Vector3 },
	normals: { Vector3 },
	triangles: { number }, -- three 1-based vertex numbers per triangle
}

local MeshKit = {}

-- A named spot on the model, in the model's own space, looking the way the anchor points.
function MeshKit.anchor(model: ModelData, name: string): CFrame
	local a = model.anchors[name]
	assert(a, `{model.name} has no anchor called {name}`)
	local pos = Vector3.new(a.pos[1], a.pos[2], a.pos[3])
	local look = Vector3.new(a.look[1], a.look[2], a.look[3])
	local up = Vector3.new(a.up[1], a.up[2], a.up[3])
	return CFrame.lookAt(pos, pos + look, up)
end

function MeshKit.anchorSize(model: ModelData, name: string): { number }
	local size = model.anchors[name].size
	assert(size, `{model.name}'s anchor {name} has no size`)
	return size
end

-- Packed layout (little-endian), written by tools/sculpt/mesher.py:
--   "HCM1", vertex count (u32), triangle count (u32), centre (3 x f32), half size (3 x f32),
--   positions (3 x i16 per vertex, scaled to the half size), normals (3 x i8 per vertex),
--   triangles (3 x u16 vertex indices, counted from 0)
local function unpack(text: string): Unpacked
	local packed = EncodingService:Base64Decode(buffer.fromstring(text))
	local raw = EncodingService:DecompressBuffer(packed, Enum.CompressionAlgorithm.Zstd)
	assert(buffer.readstring(raw, 0, 4) == "HCM1", "not a sculpted mesh")
	local nv = buffer.readu32(raw, 4)
	local nt = buffer.readu32(raw, 8)
	local centre = Vector3.new(buffer.readf32(raw, 12), buffer.readf32(raw, 16), buffer.readf32(raw, 20))
	local hx, hy, hz = buffer.readf32(raw, 24), buffer.readf32(raw, 28), buffer.readf32(raw, 32)
	local positionsAt = 36
	local normalsAt = positionsAt + nv * 6
	local trianglesAt = normalsAt + nv * 3
	assert(buffer.len(raw) == trianglesAt + nt * 6, "sculpted mesh is the wrong length")

	local positions: { Vector3 } = {}
	local normals: { Vector3 } = {}
	for i = 0, nv - 1 do
		local p = positionsAt + i * 6
		positions[i + 1] = Vector3.new(
			buffer.readi16(raw, p) / 32767 * hx,
			buffer.readi16(raw, p + 2) / 32767 * hy,
			buffer.readi16(raw, p + 4) / 32767 * hz
		)
		local n = normalsAt + i * 3
		normals[i + 1] =
			Vector3.new(buffer.readi8(raw, n), buffer.readi8(raw, n + 1), buffer.readi8(raw, n + 2)).Unit
	end
	local triangles: { number } = {}
	for i = 0, nt * 3 - 1 do
		triangles[i + 1] = buffer.readu16(raw, trianglesAt + i * 2) + 1
	end
	return {
		centre = centre,
		size = Vector3.new(hx * 2, hy * 2, hz * 2),
		positions = positions,
		normals = normals,
		triangles = triangles,
	}
end

local function hasMember(object: any, name: string): boolean
	local ok, value = pcall(function()
		return object[name]
	end)
	return ok and value ~= nil
end

local function fill(mesh: EditableMesh, u: Unpacked)
	local tris = u.triangles
	local count = #tris // 3
	if hasMember(mesh, "BatchAdd") then
		local vIds = mesh:BatchAdd(Enum.MeshAttribute.Vertex, u.positions)
		local nIds = mesh:BatchAdd(Enum.MeshAttribute.Normal, u.normals)
		local faces = table.create(count)
		local corners = table.create(count)
		for t = 0, count - 1 do
			local a, b, c = tris[t * 3 + 1], tris[t * 3 + 2], tris[t * 3 + 3]
			faces[t + 1] = { vIds[a], vIds[b], vIds[c] }
			corners[t + 1] = { nIds[a], nIds[b], nIds[c] }
		end
		local fIds = mesh:BatchAdd(Enum.MeshAttribute.Face, faces)
		mesh:BatchSetFaceAttributes(fIds, corners)
		return
	end
	-- older engines: one element at a time
	local vIds: { number } = {}
	local nIds: { number } = {}
	for i, p in u.positions do
		vIds[i] = mesh:AddVertex(p)
		nIds[i] = mesh:AddNormal(u.normals[i])
	end
	for t = 0, count - 1 do
		local a, b, c = tris[t * 3 + 1], tris[t * 3 + 2], tris[t * 3 + 3]
		local face = mesh:AddTriangle(vIds[a], vIds[b], vIds[c])
		mesh:SetFaceNormals(face, { nIds[a], nIds[b], nIds[c] })
	end
end

local warnedUnshared = false

-- Turns an unpacked mesh into a MeshPart. Baked content reaches every player; if baking fails the
-- part is still made, but only the server sees it.
local function meshPart(u: Unpacked): MeshPart
	local mesh = AssetService:CreateEditableMesh()
	assert(mesh, "out of EditableMesh memory")
	fill(mesh, u)
	local source = Content.fromObject(mesh)
	local result, baked = AssetService:CreateDataModelContentAsync(source)
	local shared = result == Enum.CreateContentResult.Success
	if not shared and not warnedUnshared then
		warnedUnshared = true
		warn(`Sculpted models could not be baked for players ({tostring(result)}): only the server sees them`)
	end
	local part = AssetService:CreateMeshPartAsync(if shared then baked else source, {
		CollisionFidelity = Enum.CollisionFidelity.Box,
		RenderFidelity = Enum.RenderFidelity.Precise,
	})
	if shared then
		mesh:Destroy()
	end
	part.Size = u.size
	return part
end

local warnedBroken = false

type Template = {
	part: MeshPart,
	centre: Vector3,
}

-- Each model is baked once; every copy after that is a clone of the first, sharing its mesh.
local templates: { [ModelData]: { Template } } = {}
local baking: { [ModelData]: boolean } = {}

local function templatesFor(model: ModelData): { Template }
	local ready = templates[model]
	if ready then
		return ready
	end
	if baking[model] then
		while not templates[model] do
			task.wait()
		end
		return templates[model]
	end
	baking[model] = true
	local list: { Template } = {}
	for _, data in model.parts do
		local ok, err = pcall(function()
			local u = unpack(data.data)
			local part = meshPart(u)
			part.Name = data.name
			part.Anchored = true
			part.CanCollide = false
			part.CanTouch = false
			part.CanQuery = false
			part.Color = Color3.fromRGB(data.color[1], data.color[2], data.color[3])
			part.Material = (Enum.Material :: any)[data.material]
			part.Reflectance = data.reflectance or 0
			part.Transparency = data.transparency or 0
			-- see-through parts would cast solid-looking shadows
			part.CastShadow = part.Transparency < 0.3
			table.insert(list, { part = part, centre = u.centre })
		end)
		if not ok and not warnedBroken then
			warnedBroken = true
			warn(
				`Couldn't build sculpted {model.name} ({data.name}): {err}. In a published game, turn on Game Settings > Security > Allow Mesh / Image APIs.`
			)
		end
	end
	templates[model] = list
	return list
end

export type Options = {
	-- grows or shrinks the whole model evenly
	scale: number?,
	-- stretches the model along its own axes (for runs of moulding cut to length); fine for
	-- small changes, since the meshes keep their shading
	stretch: Vector3?,
	-- new colours for some parts, by part name
	colors: { [string]: Color3 }?,
	-- false: cast no shadows (for small things that come in dozens)
	shadows: boolean?,
}

-- Builds every part of `model` into `parent`, placed so the model's origin sits at `base`.
-- Yields while the meshes are baked (only the first copy of a model waits for that). Parts that
-- fail are left out, with one warning.
function MeshKit.build(parent: Instance, model: ModelData, base: CFrame, options: Options?): { MeshPart }
	local scale = if options and options.scale then options.scale else 1
	local stretch = (if options and options.stretch then options.stretch else Vector3.one) * scale
	local colors = if options then options.colors else nil
	local made = {}
	for _, t in templatesFor(model) do
		local part = t.part:Clone()
		if stretch ~= Vector3.one then
			part.Size = t.part.Size * stretch
		end
		local tint = colors and colors[part.Name]
		if tint then
			part.Color = tint
		end
		if options and options.shadows == false then
			part.CastShadow = false
		end
		part.CFrame = base * CFrame.new(t.centre * stretch)
		part.Parent = parent
		table.insert(made, part)
	end
	return made
end

-- The same as build, without waiting: the model appears as soon as its meshes are ready.
function MeshKit.place(parent: Instance, model: ModelData, base: CFrame, options: Options?)
	task.spawn(function()
		MeshKit.build(parent, model, base, options)
	end)
end

-- Where a named anchor of `model` sits in the world, for a model placed at `base`.
function MeshKit.at(model: ModelData, name: string, base: CFrame, scale: number?): CFrame
	local spot = MeshKit.anchor(model, name)
	local s = scale or 1
	return base * (CFrame.new(spot.Position * s) * spot.Rotation)
end

return MeshKit
