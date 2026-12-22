--!strict
-- Architecture helpers: walls with doorways and trims, tiled floors, slabs with holes, roofs.

local Build = require(script.Parent.Build)

local box = Build.box
local DECOR = { decor = true }

local Arch = {}

-- How one side of a wall looks.
export type Finish = {
	color: Color3,
	material: Enum.Material?,
	exterior: boolean?, -- outside faces run past corners; inside faces stop at them
	wainscot: Color3?, -- lower panel colour
	wainscotHeight: number?,
	rail: Color3?, -- trim on top of the wainscot
	baseboard: Color3?,
	crown: Color3?, -- trim where the wall meets the ceiling
	crownAt: number?, -- height of that ceiling above the wall's bottom (defaults to the wall's top)
	plinth: Color3?, -- stone band along the bottom of outside walls
	courses: { number }?, -- heights of thin stone joints across outside walls (banded rustication)
	courseColor: Color3?,
	belt: number?, -- top of a projecting stone band at sill height
	upperBand: number?, -- top of a thinner stone band higher up
	bandColor: Color3?, -- colour of the belt and string bands (defaults to the plinth colour)
	trim: Color3?, -- door frame colour
}

-- An opening along a wall. `at` is the distance from the wall's start point to the opening's centre.
-- `frame = false` leaves out the jambs, head and reveal lining (a sculpted surround fills in)
export type Opening = { at: number, width: number, height: number, bottom: number?, frame: boolean? }

export type Rect = { x0: number, x1: number, z0: number, z1: number }

-- Builds a straight wall between two points on its centre line (y ignored).
-- `front` is the unit direction the front finish faces. Openings become doorways with frames.
function Arch.wall(
	parent: Instance,
	a: Vector3,
	b: Vector3,
	front: Vector3,
	y0: number,
	height: number,
	thickness: number,
	frontFinish: Finish,
	backFinish: Finish,
	openings: { Opening }?,
	options: { ext0: number?, ext1: number? }?
)
	local flatA = Vector3.new(a.X, 0, a.Z)
	local flatB = Vector3.new(b.X, 0, b.Z)
	local length = (flatB - flatA).Magnitude
	local dir = (flatB - flatA).Unit
	local rot = CFrame.lookAt(Vector3.zero, dir)
	local half = thickness / 2
	local ops: { Opening } = table.clone(openings or {}) :: { Opening }
	table.sort(ops, function(p: Opening, q: Opening)
		return p.at < q.at
	end)

	-- one box running along the wall from s0 to s1 (distance along), at an offset to the front, between two heights
	local function run(
		name: string,
		s0: number,
		s1: number,
		offset: number,
		depth: number,
		ya: number,
		yb: number,
		color: Color3,
		props: Build.Props?
	)
		if s1 - s0 < 0.02 or yb - ya < 0.02 then
			return
		end
		local mid = flatA + dir * ((s0 + s1) / 2) + front * offset
		box(
			parent,
			name,
			Vector3.new(depth, yb - ya, s1 - s0),
			CFrame.new(mid.X, (ya + yb) / 2, mid.Z) * rot,
			color,
			props
		)
	end

	-- Solid spans between openings (the wall runs a half-thickness past each end to close corners).
	local ext0 = if options and options.ext0 then options.ext0 else half
	local ext1 = if options and options.ext1 then options.ext1 else half
	local spans: { { number } } = {}
	local cursor = -ext0
	for _, op in ops do
		table.insert(spans, { cursor, op.at - op.width / 2 })
		cursor = op.at + op.width / 2
	end
	table.insert(spans, { cursor, length + ext1 })

	local top = y0 + height
	for side, finish in { [1] = frontFinish, [-1] = backFinish } do
		local skinOffset = side * thickness / 4
		local props = if finish.material then { Material = finish.material } else nil
		-- Where a skin runs on into a corner, stop it just short of the far face so its end never
		-- sits flush with the other wall's face (two different finishes in one plane flicker).
		-- Inside skins stop a little earlier, so they end buried in the other wall's outside skin.
		local inset = if finish.exterior then 0.03 else 0.06
		for i, span in spans do
			local s0 = if i == 1 and ext0 > 0 then span[1] + inset else span[1]
			local s1 = if i == #spans and ext1 > 0 then span[2] - inset else span[2]
			run("Wall", s0, s1, skinOffset, half, y0, top, finish.color, props)
		end
		for _, op in ops do
			local o0, o1 = op.at - op.width / 2, op.at + op.width / 2
			local bottom = y0 + (op.bottom or 0)
			run("Lintel", o0, o1, skinOffset, half, bottom + op.height, top, finish.color, props)
			if op.bottom and op.bottom > 0 then
				run("Sill", o0, o1, skinOffset, half, y0, bottom, finish.color, props)
			end
		end

		-- Trims. Inside faces stop at the corners; outside faces wrap past them.
		local lo = if finish.exterior then -ext0 - (if ext0 > 0 then 0.3 else 0) else half
		local hi = if finish.exterior then length + ext1 + (if ext1 > 0 then 0.3 else 0) else length - half
		local face = side * half
		local function trimRuns(
			name: string,
			offset: number,
			depth: number,
			ya: number,
			yb: number,
			color: Color3,
			wholeLength: boolean
		)
			local pieces: { { number } } = {}
			if wholeLength then
				pieces = { { lo, hi } }
			else
				local c = lo
				-- with a door frame, stop inside the frame rather than flush with its edge
				local cut = if finish.trim then 0.3 else 0
				for _, op in ops do
					local o0 = op.at - op.width / 2
					local bottom = op.bottom or 0
					-- an opening cuts the trim only where the two overlap in height (frame head included)
					if bottom < yb - y0 and bottom + op.height + 0.8 > ya - y0 then
						table.insert(pieces, { c, o0 - cut })
						c = op.at + op.width / 2 + cut
					end
				end
				table.insert(pieces, { c, hi })
			end
			for _, piece in pieces do
				run(
					name,
					math.max(piece[1], lo),
					math.min(piece[2], hi),
					face + side * offset,
					depth,
					ya,
					yb,
					color,
					DECOR
				)
			end
		end
		if finish.plinth then
			trimRuns("Plinth", 0.15, 0.3, y0, y0 + 1.4, finish.plinth, false)
		end
		if finish.courses then
			-- joints sit half in the wall's skin, so only a sliver stands proud of the face
			for _, h in finish.courses do
				if h < height then
					trimRuns(
						"Course",
						0,
						0.1,
						y0 + h - 0.07,
						y0 + h + 0.07,
						finish.courseColor or finish.color,
						false
					)
				end
			end
		end
		local band = finish.bandColor or finish.plinth or finish.color
		-- (the belt stands a little less proud than a door frame, so its ends hide inside the jambs)
		if finish.belt and finish.belt < height then
			trimRuns("Belt", 0.09, 0.18, y0 + finish.belt - 0.55, y0 + finish.belt, band, false)
		end
		if finish.upperBand and finish.upperBand < height then
			trimRuns(
				"StringCourse",
				0.08,
				0.16,
				y0 + finish.upperBand - 0.4,
				y0 + finish.upperBand,
				band,
				false
			)
		end
		if finish.wainscot then
			local h = finish.wainscotHeight or 4.6
			trimRuns("Wainscot", 0.06, 0.12, y0, y0 + h, finish.wainscot, false)
			if finish.rail then
				trimRuns("Rail", 0.12, 0.24, y0 + h - 0.1, y0 + h + 0.25, finish.rail, false)
			end
		end
		if finish.baseboard then
			trimRuns("Baseboard", 0.12, 0.24, y0, y0 + 0.7, finish.baseboard, false)
		end
		if finish.crown then
			local at = y0 + (finish.crownAt or height)
			trimRuns("Crown", 0.15, 0.3, at - 0.6, at, finish.crown, true)
		end
		-- Door frames
		if finish.trim then
			for _, op in ops do
				if op.frame == false then
					continue
				end
				local o0, o1 = op.at - op.width / 2, op.at + op.width / 2
				local bottom = y0 + (op.bottom or 0)
				local headTop = bottom + op.height + 0.7
				run("Jamb", o0 - 0.6, o0, face + side * 0.1, 0.2, bottom, headTop, finish.trim, DECOR)
				run("Jamb", o1, o1 + 0.6, face + side * 0.1, 0.2, bottom, headTop, finish.trim, DECOR)
				run(
					"Head",
					o0 - 0.8,
					o1 + 0.8,
					face + side * 0.12,
					0.24,
					bottom + op.height,
					headTop,
					finish.trim,
					DECOR
				)
				if side == 1 then
					-- the reveal: line the cut faces of the doorway
					run("Reveal", o0, o0 + 0.06, 0, thickness, bottom, bottom + op.height, finish.trim, DECOR)
					run("Reveal", o1 - 0.06, o1, 0, thickness, bottom, bottom + op.height, finish.trim, DECOR)
					run(
						"RevealTop",
						o0,
						o1,
						0,
						thickness,
						bottom + op.height - 0.06,
						bottom + op.height,
						finish.trim,
						DECOR
					)
				end
			end
		end
	end
end

-- Splits a rectangle into smaller rectangles that cover it except for the holes.
function Arch.rectMinusHoles(rect: Rect, holes: { Rect }?): { Rect }
	if not holes or #holes == 0 then
		return { rect }
	end
	local xs = { rect.x0, rect.x1 }
	local zs = { rect.z0, rect.z1 }
	for _, h in holes do
		for _, x in { h.x0, h.x1 } do
			if x > rect.x0 and x < rect.x1 then
				table.insert(xs, x)
			end
		end
		for _, z in { h.z0, h.z1 } do
			if z > rect.z0 and z < rect.z1 then
				table.insert(zs, z)
			end
		end
	end
	table.sort(xs)
	table.sort(zs)
	local out: { Rect } = {}
	for zi = 1, #zs - 1 do
		local rowStart: number? = nil
		local function flush(xEnd: number)
			if rowStart and xEnd - rowStart > 0.01 then
				table.insert(out, { x0 = rowStart, x1 = xEnd, z0 = zs[zi], z1 = zs[zi + 1] })
			end
			rowStart = nil
		end
		for xi = 1, #xs - 1 do
			local cx = (xs[xi] + xs[xi + 1]) / 2
			local cz = (zs[zi] + zs[zi + 1]) / 2
			local inHole = false
			for _, h in holes do
				if cx > h.x0 and cx < h.x1 and cz > h.z0 and cz < h.z1 then
					inHole = true
					break
				end
			end
			if inHole then
				flush(xs[xi])
			elseif not rowStart then
				rowStart = xs[xi]
			end
		end
		flush(xs[#xs])
	end
	return out
end

-- A flat slab between two heights, with optional holes.
function Arch.slab(
	parent: Instance,
	name: string,
	rect: Rect,
	yBottom: number,
	yTop: number,
	color: Color3,
	props: Build.Props?,
	holes: { Rect }?
)
	for _, r in Arch.rectMinusHoles(rect, holes) do
		box(
			parent,
			name,
			Vector3.new(r.x1 - r.x0, yTop - yBottom, r.z1 - r.z0),
			CFrame.new((r.x0 + r.x1) / 2, (yBottom + yTop) / 2, (r.z0 + r.z1) / 2),
			color,
			props
		)
	end
end

-- Checkerboard floor of square tiles, 1 stud thick, top at `yTop`. Tiles inside a hole are skipped.
function Arch.tiles(
	parent: Instance,
	rect: Rect,
	yTop: number,
	size: number,
	colorA: Color3,
	colorB: Color3,
	material: Enum.Material?,
	holes: { Rect }?
)
	local folder = Build.folder(parent, "Floor")
	local props = if material then { Material = material } else nil
	local ix = 0
	local x = rect.x0
	while x < rect.x1 - 0.01 do
		local x1 = math.min(x + size, rect.x1)
		local iz = 0
		local z = rect.z0
		while z < rect.z1 - 0.01 do
			local z1 = math.min(z + size, rect.z1)
			local cx, cz = (x + x1) / 2, (z + z1) / 2
			local skip = false
			for _, h in holes or {} do
				if cx > h.x0 and cx < h.x1 and cz > h.z0 and cz < h.z1 then
					skip = true
				end
			end
			if not skip then
				local colour = if (ix + iz) % 2 == 0 then colorA else colorB
				box(
					folder,
					"Tile",
					Vector3.new(x1 - x, 1, z1 - z),
					CFrame.new(cx, yTop - 0.5, cz),
					colour,
					props
				)
			end
			z = z1
			iz += 1
		end
		x = x1
		ix += 1
	end
	return folder
end

-- Roof over a room: a ceiling face inside, a gravelled roof slab on top, optional holes for skylights.
function Arch.roof(
	parent: Instance,
	rect: Rect,
	ceilingY: number,
	ceilingColor: Color3,
	roofColor: Color3,
	holes: { Rect }?
)
	local folder = Build.folder(parent, "Roof")
	-- (a gravel-ballasted flat roof)
	Arch.slab(
		folder,
		"Roof",
		rect,
		ceilingY + 0.1,
		ceilingY + 0.9,
		roofColor,
		{ Material = Enum.Material.Pebble },
		holes
	)
	Arch.slab(folder, "Ceiling", rect, ceilingY, ceilingY + 0.1, ceilingColor, DECOR, holes)
	return folder
end

-- A band along the top of an outside wall.
function Arch.cornice(
	parent: Instance,
	a: Vector3,
	b: Vector3,
	y: number,
	color: Color3,
	trimColor: Color3,
	depth: number?
)
	local d = depth or 1.8
	local flatA = Vector3.new(a.X, 0, a.Z)
	local flatB = Vector3.new(b.X, 0, b.Z)
	local length = (flatB - flatA).Magnitude + d - 0.2
	local mid = (flatA + flatB) / 2
	local rot = CFrame.lookAt(Vector3.zero, (flatB - flatA).Unit)
	-- lifted 0.05 so its top and bottom never sit flush with a roof or ceiling (that flickers)
	box(parent, "Cornice", Vector3.new(d, 0.9, length), CFrame.new(mid.X, y + 0.5, mid.Z) * rot, color)
	box(
		parent,
		"CorniceTrim",
		Vector3.new(d + 0.2, 0.3, length + 0.2),
		CFrame.new(mid.X, y - 0.1, mid.Z) * rot,
		trimColor,
		DECOR
	)
end

return Arch
