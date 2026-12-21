--!strict
-- Everything on screen for sneaking:
--   * a big round Sneak button for touch screens (iPad, phone), placed next to the jump button
--   * a small status pill at the bottom ("C  Sneak" on keyboard, "Sneaking" while on)
--   * darker screen edges and a slightly tighter camera while sneaking

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")
local Workspace = game:GetService("Workspace")

local Config = require(ReplicatedStorage:WaitForChild("Shared").Config)

type SneakSource = {
	isSneaking: () -> boolean,
	toggle: () -> (),
	onChanged: ((boolean) -> ()) -> (),
}

local player = Players.LocalPlayer

local FONT = Font.fromEnum(Enum.Font.BuilderSansBold)
local FONT_REGULAR = Font.fromEnum(Enum.Font.BuilderSans)
local ACCENT = Color3.fromRGB(255, 200, 61) -- warm cheese yellow
local DARK = Color3.fromRGB(24, 26, 34)
local DEFAULT_FOV = 70

local FAST = TweenInfo.new(0.18, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
local SLOW = TweenInfo.new(0.35, Enum.EasingStyle.Sine, Enum.EasingDirection.Out)
local POP = TweenInfo.new(0.22, Enum.EasingStyle.Back, Enum.EasingDirection.Out)

local SneakHud = {}

local function make(className: string, props: { [string]: any }, children: { any }?): any
	local instance = Instance.new(className)
	for key, value in props do
		if key ~= "Parent" then
			(instance :: any)[key] = value
		end
	end
	for _, child in children or {} do
		child.Parent = instance
	end
	instance.Parent = props.Parent
	return instance
end

local function corner(radius: UDim): UICorner
	return make("UICorner", { CornerRadius = radius })
end

-- One soft dark gradient along a screen edge. Four of them make a vignette without any image assets.
local function edge(parent: Instance, anchor: Vector2, position: UDim2, size: UDim2, rotation: number): Frame
	return make("Frame", {
		Parent = parent,
		AnchorPoint = anchor,
		Position = position,
		Size = size,
		BackgroundColor3 = Color3.new(0, 0, 0),
		BackgroundTransparency = 1, -- hidden until sneaking; the gradient fades it toward the middle
		BorderSizePixel = 0,
	}, {
		make("UIGradient", {
			Rotation = rotation,
			Transparency = NumberSequence.new({
				NumberSequenceKeypoint.new(0, 0),
				NumberSequenceKeypoint.new(1, 1),
			}),
		}),
	})
end

local function isTouchPrimary(): boolean
	local last = UserInputService:GetLastInputType()
	if last == Enum.UserInputType.Touch then
		return true
	end
	-- Before any input arrives, guess from the device.
	return UserInputService.TouchEnabled and not UserInputService.KeyboardEnabled
end

local function isGamepad(): boolean
	local last = UserInputService:GetLastInputType()
	return last.Name:sub(1, 7) == "Gamepad"
end

function SneakHud.start(source: SneakSource)
	local playerGui = player:WaitForChild("PlayerGui") :: PlayerGui

	-- Vignette: drawn under everything, ignores the top bar inset so it reaches the screen edges.
	local vignetteGui = make("ScreenGui", {
		Name = "SneakVignette",
		Parent = playerGui,
		ResetOnSpawn = false,
		IgnoreGuiInset = true,
		DisplayOrder = -10,
	}) :: ScreenGui
	-- Each edge fades itself; no CanvasGroup, so it works on every device.
	local vignetteEdges = {
		edge(vignetteGui, Vector2.new(0, 0), UDim2.fromScale(0, 0), UDim2.fromScale(0.22, 1), 0), -- left
		edge(vignetteGui, Vector2.new(1, 0), UDim2.fromScale(1, 0), UDim2.fromScale(0.22, 1), 180), -- right
		edge(vignetteGui, Vector2.new(0, 0), UDim2.fromScale(0, 0), UDim2.fromScale(1, 0.25), 90), -- top
		edge(vignetteGui, Vector2.new(0, 1), UDim2.fromScale(0, 1), UDim2.fromScale(1, 0.25), 270), -- bottom
	}

	-- HUD: kept inside the device's safe area (notches, rounded corners).
	local hud = make("ScreenGui", {
		Name = "SneakHud",
		Parent = playerGui,
		ResetOnSpawn = false,
		ScreenInsets = Enum.ScreenInsets.DeviceSafeInsets,
	}) :: ScreenGui

	-- Status pill, bottom centre.
	local pill = make("Frame", {
		Name = "StatusPill",
		Parent = hud,
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -18),
		Size = UDim2.fromOffset(0, 34),
		AutomaticSize = Enum.AutomaticSize.X,
		BackgroundColor3 = DARK,
		BackgroundTransparency = 0.35,
	}, {
		corner(UDim.new(1, 0)),
		make("UIPadding", { PaddingLeft = UDim.new(0, 8), PaddingRight = UDim.new(0, 14) }),
		make("UIListLayout", {
			FillDirection = Enum.FillDirection.Horizontal,
			VerticalAlignment = Enum.VerticalAlignment.Center,
			Padding = UDim.new(0, 8),
			SortOrder = Enum.SortOrder.LayoutOrder,
		}),
	}) :: Frame
	local pillStroke = make("UIStroke", {
		Parent = pill,
		Color = ACCENT,
		Thickness = 1.5,
		Transparency = 1,
	}) :: UIStroke
	local keyCap = make("TextLabel", {
		Name = "KeyCap",
		Parent = pill,
		LayoutOrder = 1,
		Size = UDim2.fromOffset(24, 22),
		BackgroundColor3 = Color3.fromRGB(235, 235, 240),
		TextColor3 = DARK,
		FontFace = FONT,
		TextSize = 15,
		Text = "C",
	}, { corner(UDim.new(0, 5)) }) :: TextLabel
	local pillLabel = make("TextLabel", {
		Name = "Label",
		Parent = pill,
		LayoutOrder = 2,
		Size = UDim2.fromOffset(0, 22),
		AutomaticSize = Enum.AutomaticSize.X,
		BackgroundTransparency = 1,
		TextColor3 = Color3.fromRGB(235, 235, 240),
		FontFace = FONT_REGULAR,
		TextSize = 17,
		Text = "Sneak",
	}) :: TextLabel

	-- Touch button: a big round thumb target to the left of the Roblox jump button.
	local button = make("TextButton", {
		Name = "SneakButton",
		Parent = hud,
		AnchorPoint = Vector2.new(1, 0.5),
		BackgroundColor3 = DARK,
		BackgroundTransparency = 0.3,
		AutoButtonColor = false,
		Text = "",
		Visible = false,
	}, { corner(UDim.new(1, 0)) }) :: TextButton
	local buttonStroke = make("UIStroke", {
		Parent = button,
		Color = Color3.new(1, 1, 1),
		Thickness = 2.5,
		Transparency = 0.4,
		ApplyStrokeMode = Enum.ApplyStrokeMode.Border,
	}) :: UIStroke
	local buttonScale = make("UIScale", { Parent = button }) :: UIScale
	make("TextLabel", {
		Name = "Icon",
		Parent = button,
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.4),
		Size = UDim2.fromScale(0.6, 0.45),
		BackgroundTransparency = 1,
		Text = "👣",
		TextScaled = true,
		FontFace = FONT,
	})
	local buttonLabel = make("TextLabel", {
		Name = "Label",
		Parent = button,
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.fromScale(0.5, 0.66),
		Size = UDim2.fromScale(0.8, 0.18),
		BackgroundTransparency = 1,
		Text = "SNEAK",
		TextScaled = true,
		TextColor3 = Color3.new(1, 1, 1),
		FontFace = FONT,
	}) :: TextLabel

	-- Match Roblox's own jump button layout so the two never overlap.
	local function layoutButton()
		local camera = Workspace.CurrentCamera
		if not camera then
			return
		end
		local viewport = camera.ViewportSize
		local isSmallScreen = math.min(viewport.X, viewport.Y) <= 500
		local jumpSize = if isSmallScreen then 70 else 120
		local size = if isSmallScreen
			then Config.TouchButtons.SmallScreenSize
			else Config.TouchButtons.LargeScreenSize
		-- Roblox places its jump button's right edge at (jumpSize * 1.5 - 10) - jumpSize from the screen's right.
		local jumpLeftFromRight = jumpSize * 1.5 - 10
		local jumpCentreFromBottom = if isSmallScreen
			then jumpSize / 2 + 20
			else jumpSize * 1.75 - jumpSize / 2
		local gap = if isSmallScreen then 14 else 22
		button.Size = UDim2.fromOffset(size, size)
		button.Position = UDim2.new(1, -(jumpLeftFromRight + gap), 1, -jumpCentreFromBottom)
	end

	local function render(animate: boolean)
		local on = source.isSneaking()
		local touch = isTouchPrimary()
		local gamepad = isGamepad()
		local info = if animate then FAST else TweenInfo.new(0)

		-- Touch button
		button.Visible = touch
		TweenService:Create(button, info, {
			BackgroundColor3 = if on then ACCENT else DARK,
			BackgroundTransparency = if on then 0.05 else 0.3,
		}):Play()
		TweenService:Create(buttonStroke, info, { Transparency = if on then 0 else 0.4 }):Play()
		buttonLabel.TextColor3 = if on then DARK else Color3.new(1, 1, 1)

		-- Status pill: on touch it only appears while sneaking; on keyboard it doubles as the key hint.
		keyCap.Visible = not touch
		keyCap.Text = if gamepad then "B" else "C"
		pillLabel.Text = if on
			then (if touch then "Sneaking" else "Sneaking · press again to stand")
			else "Sneak"
		pill.Visible = on or not touch
		TweenService:Create(pill, info, { BackgroundTransparency = if on then 0.15 else 0.45 }):Play()
		TweenService:Create(pillStroke, info, { Transparency = if on then 0.1 else 1 }):Play()
		TweenService:Create(pillLabel, info, { TextTransparency = if on then 0 else 0.25 }):Play()

		-- Screen feel
		for _, edgeFrame in vignetteEdges do
			TweenService:Create(edgeFrame, SLOW, {
				BackgroundTransparency = if on then 1 - Config.Sneak.VignetteStrength else 1,
			}):Play()
		end
		local camera = Workspace.CurrentCamera
		if camera then
			TweenService:Create(camera, SLOW, {
				FieldOfView = if on then Config.Sneak.CameraFieldOfView else DEFAULT_FOV,
			}):Play()
		end
	end

	button.Activated:Connect(function()
		source.toggle()
		buttonScale.Scale = 0.88
		TweenService:Create(buttonScale, POP, { Scale = 1 }):Play()
	end)

	source.onChanged(function()
		render(true)
	end)
	UserInputService.LastInputTypeChanged:Connect(function()
		render(false)
	end)

	local function watchCamera()
		local camera = Workspace.CurrentCamera
		if camera then
			camera:GetPropertyChangedSignal("ViewportSize"):Connect(layoutButton)
		end
		layoutButton()
	end
	Workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(watchCamera)
	watchCamera()

	-- Hide the HUD while a Roblox menu is open.
	GuiService.MenuOpened:Connect(function()
		hud.Enabled = false
	end)
	GuiService.MenuClosed:Connect(function()
		hud.Enabled = true
	end)

	render(false)
end

return SneakHud
