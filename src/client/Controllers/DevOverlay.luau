--!strict
-- Studio-only readout for tuning: target speed, actual speed and sneak state.
-- Never shows in the published game.

local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

type SneakSource = { isSneaking: () -> boolean }

local player = Players.LocalPlayer

local DevOverlay = {}

function DevOverlay.start(source: SneakSource)
	if not RunService:IsStudio() then
		return
	end

	local gui = Instance.new("ScreenGui")
	gui.Name = "DevOverlay"
	gui.ResetOnSpawn = false
	gui.DisplayOrder = 100

	local label = Instance.new("TextLabel")
	label.AnchorPoint = Vector2.new(0, 0)
	label.Position = UDim2.fromOffset(12, 12)
	label.Size = UDim2.fromOffset(260, 0)
	label.AutomaticSize = Enum.AutomaticSize.Y
	label.BackgroundColor3 = Color3.new(0, 0, 0)
	label.BackgroundTransparency = 0.5
	label.TextColor3 = Color3.fromRGB(180, 255, 180)
	label.FontFace = Font.fromEnum(Enum.Font.RobotoMono)
	label.TextSize = 14
	label.TextXAlignment = Enum.TextXAlignment.Left
	label.Text = ""
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0, 8)
	padding.PaddingTop = UDim.new(0, 6)
	padding.PaddingBottom = UDim.new(0, 6)
	padding.Parent = label
	label.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")

	local elapsed = 0
	RunService.Heartbeat:Connect(function(dt)
		elapsed += dt
		if elapsed < 0.1 then
			return
		end
		elapsed = 0
		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
		if not humanoid or not root then
			label.Text = "DEV  no character"
			return
		end
		local velocity = root.AssemblyLinearVelocity
		local flatSpeed = Vector3.new(velocity.X, 0, velocity.Z).Magnitude
		local serverSaysSneaking = character and character:GetAttribute("Sneaking") == true
		label.Text = string.format(
			"DEV (Studio only)\nsneaking   %s (server: %s)\nwalkspeed  %.1f\nmoving at  %.1f studs/s",
			if source.isSneaking() then "yes" else "no",
			if serverSaysSneaking then "yes" else "no",
			humanoid.WalkSpeed,
			flatSpeed
		)
	end)
end

return DevOverlay
