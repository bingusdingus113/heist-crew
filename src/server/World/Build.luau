--!strict
-- Small helpers for building models out of parts in code.
-- Every prop in the test level is made with these, so the look stays consistent.

local Build = {}

export type Props = { [string]: any }

-- Rotations for cylinders (a Roblox cylinder's round axis runs along X).
Build.UPRIGHT = CFrame.Angles(0, 0, math.pi / 2) -- axis up (Y)
Build.ALONG_Z = CFrame.Angles(0, math.pi / 2, 0) -- axis forward/back (Z)

-- The shared colour palette: warm, saturated, cartoony.
Build.Palette = {
	Cream = Color3.fromRGB(246, 236, 214),
	Ivory = Color3.fromRGB(252, 248, 238),
	Cheese = Color3.fromRGB(255, 202, 58),
	CheeseLight = Color3.fromRGB(255, 222, 120),
	Rind = Color3.fromRGB(232, 150, 38),
	Wax = Color3.fromRGB(205, 45, 45),
	Brick = Color3.fromRGB(186, 92, 70),
	BrickDark = Color3.fromRGB(140, 64, 52),
	Wood = Color3.fromRGB(176, 118, 74),
	WoodDark = Color3.fromRGB(112, 70, 44),
	WoodLight = Color3.fromRGB(214, 168, 112),
	Teal = Color3.fromRGB(46, 128, 132),
	TealDark = Color3.fromRGB(30, 92, 98),
	Navy = Color3.fromRGB(38, 52, 92),
	Red = Color3.fromRGB(222, 60, 60),
	RedDark = Color3.fromRGB(160, 36, 40),
	White = Color3.fromRGB(250, 250, 250),
	Black = Color3.fromRGB(30, 30, 36),
	Charcoal = Color3.fromRGB(58, 60, 68),
	Steel = Color3.fromRGB(150, 156, 166),
	Chrome = Color3.fromRGB(210, 214, 222),
	Brass = Color3.fromRGB(214, 170, 70),
	Glass = Color3.fromRGB(150, 200, 225),
	Leaf = Color3.fromRGB(88, 164, 72),
	LeafDark = Color3.fromRGB(62, 128, 58),
	LeafLight = Color3.fromRGB(128, 190, 86),
	Grass = Color3.fromRGB(110, 170, 82),
	Bark = Color3.fromRGB(110, 76, 52),
	Concrete = Color3.fromRGB(168, 170, 176),
	ConcreteLight = Color3.fromRGB(196, 196, 202),
	Asphalt = Color3.fromRGB(64, 66, 74),
	Stripe = Color3.fromRGB(252, 214, 60),
	Orange = Color3.fromRGB(250, 128, 40),
	Pink = Color3.fromRGB(240, 120, 160),
	Purple = Color3.fromRGB(140, 96, 200),
	Sky = Color3.fromRGB(90, 170, 230),
	WarmLight = Color3.fromRGB(255, 214, 160),
}

local function finish<T>(p: T & BasePart, parent: Instance, name: string, color: Color3, props: Props?): T
	p.Name = name
	p.Anchored = true
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if props then
		for key, value in props do
			if key == "decor" then
				-- Small decoration: never blocks players, the camera or clicks.
				if value then
					p.CanCollide = false
					p.CanTouch = false
					p.CanQuery = false
				end
			else
				(p :: any)[key] = value
			end
		end
	end
	p.Parent = parent
	return p
end

function Build.model(parent: Instance, name: string): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

function Build.folder(parent: Instance, name: string): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f
end

function Build.box(
	parent: Instance,
	name: string,
	size: Vector3,
	cframe: CFrame,
	color: Color3,
	props: Props?
): Part
	local p = Instance.new("Part")
	p.Size = size
	p.CFrame = cframe
	return finish(p, parent, name, color, props)
end

-- The slope rises toward +Z (back). Rotate the CFrame to point it elsewhere.
function Build.wedge(
	parent: Instance,
	name: string,
	size: Vector3,
	cframe: CFrame,
	color: Color3,
	props: Props?
): WedgePart
	local p = Instance.new("WedgePart")
	p.Size = size
	p.CFrame = cframe
	return finish(p, parent, name, color, props)
end

-- Round axis runs along the CFrame's X axis (use Build.UPRIGHT / Build.ALONG_Z to turn it).
function Build.cylinder(
	parent: Instance,
	name: string,
	length: number,
	diameter: number,
	cframe: CFrame,
	color: Color3,
	props: Props?
): Part
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Cylinder
	p.Size = Vector3.new(length, diameter, diameter)
	p.CFrame = cframe
	return finish(p, parent, name, color, props)
end

function Build.ball(
	parent: Instance,
	name: string,
	diameter: number,
	cframe: CFrame,
	color: Color3,
	props: Props?
): Part
	local p = Instance.new("Part")
	p.Shape = Enum.PartType.Ball
	p.Size = Vector3.new(diameter, diameter, diameter)
	p.CFrame = cframe
	return finish(p, parent, name, color, props)
end

-- Upright cylinder standing on `base` (base is the bottom centre).
function Build.post(
	parent: Instance,
	name: string,
	height: number,
	diameter: number,
	base: CFrame,
	color: Color3,
	props: Props?
): Part
	return Build.cylinder(
		parent,
		name,
		height,
		diameter,
		base * CFrame.new(0, height / 2, 0) * Build.UPRIGHT,
		color,
		props
	)
end

export type TextOptions = {
	font: Enum.Font?,
	color: Color3?,
	background: Color3?,
	stroke: Color3?,
	pixelsPerStud: number?,
	padding: number?,
}

-- Writes text on one face of a part.
function Build.text(part: BasePart, face: Enum.NormalId, text: string, options: TextOptions?): SurfaceGui
	local opts: TextOptions = options or {}
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = opts.pixelsPerStud or 50
	gui.LightInfluence = 0.6
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = if opts.background then 0 else 1
	label.BackgroundColor3 = opts.background or Color3.new(0, 0, 0)
	label.BorderSizePixel = 0
	label.TextScaled = true
	label.TextWrapped = true
	label.FontFace = Font.fromEnum(opts.font or Enum.Font.FredokaOne)
	label.TextColor3 = opts.color or Color3.new(1, 1, 1)
	label.Text = text
	local padding = Instance.new("UIPadding")
	local pad = UDim.new(opts.padding or 0.08, 0)
	padding.PaddingLeft = pad
	padding.PaddingRight = pad
	padding.PaddingTop = pad
	padding.PaddingBottom = pad
	padding.Parent = label
	if opts.stroke then
		local stroke = Instance.new("UIStroke")
		stroke.Color = opts.stroke
		stroke.Thickness = 3
		stroke.Parent = label
	end
	label.Parent = gui
	gui.Parent = part
	return gui
end

function Build.pointLight(
	parent: Instance,
	color: Color3,
	range: number,
	brightness: number,
	shadows: boolean?
): PointLight
	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = range
	light.Brightness = brightness
	light.Shadows = shadows == true
	light.Parent = parent
	return light
end

function Build.spotLight(
	parent: Instance,
	face: Enum.NormalId,
	color: Color3,
	range: number,
	angle: number,
	brightness: number
): SpotLight
	local light = Instance.new("SpotLight")
	light.Face = face
	light.Color = color
	light.Range = range
	light.Angle = angle
	light.Brightness = brightness
	light.Shadows = true
	light.Parent = parent
	return light
end

return Build
