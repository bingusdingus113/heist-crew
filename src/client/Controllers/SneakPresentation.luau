--!strict
-- Makes sneaking visible and audible for every character this client can see:
-- the body leans forward, the head stays level, and footsteps get quiet.
-- Your own character uses your instant local state; others use the server's "Sneaking" attribute.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local Movement = require(Shared.Movement)

type SneakSource = { isSneaking: () -> boolean }

type Pose = {
	alpha: number, -- 0 = standing, 1 = full sneak lean
	body: Motor6D?,
	neck: Motor6D?,
	bodyBase: CFrame?,
	neckBase: CFrame?,
	isR6: boolean,
	footsteps: Sound?,
	footstepsBase: number?,
}

local localPlayer = Players.LocalPlayer

local poses: { [Model]: Pose } = setmetatable({}, { __mode = "k" }) :: any

local SneakPresentation = {}

local function findMotors(character: Model, pose: Pose)
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid then
		return
	end
	pose.isR6 = humanoid.RigType == Enum.HumanoidRigType.R6
	local body: Instance?, neck: Instance?
	if pose.isR6 then
		local root = character:FindFirstChild("HumanoidRootPart")
		local torso = character:FindFirstChild("Torso")
		body = root and root:FindFirstChild("RootJoint")
		neck = torso and torso:FindFirstChild("Neck")
	else
		local upperTorso = character:FindFirstChild("UpperTorso")
		local head = character:FindFirstChild("Head")
		body = upperTorso and upperTorso:FindFirstChild("Waist")
		neck = head and head:FindFirstChild("Neck")
	end
	-- Avatars can rebuild their joints (for example when scaled), so re-capture the base pose if they change.
	if body ~= pose.body then
		pose.body = if body and body:IsA("Motor6D") then body else nil
		pose.bodyBase = pose.body and pose.body.C0
	end
	if neck ~= pose.neck then
		pose.neck = if neck and neck:IsA("Motor6D") then neck else nil
		pose.neckBase = pose.neck and pose.neck.C0
	end
end

local function findFootsteps(character: Model, pose: Pose)
	if pose.footsteps and pose.footsteps.Parent then
		return
	end
	local root = character:FindFirstChild("HumanoidRootPart")
	-- Roblox's default character sounds script makes a Sound called "Running" in the root part.
	local sound = root and root:FindFirstChild("Running")
	if sound and sound:IsA("Sound") then
		pose.footsteps = sound
		pose.footstepsBase = sound.Volume
	end
end

local function applyPose(pose: Pose)
	local lean = math.rad(Config.Sneak.LeanDegrees) * pose.alpha
	local headLean = lean * Config.Sneak.HeadCounterLean
	-- R15 joints lean forward with a negative X rotation. R6 joints are built rotated, so the sign flips.
	local sign = if pose.isR6 then 1 else -1
	if pose.body and pose.bodyBase then
		pose.body.C0 = pose.bodyBase * CFrame.Angles(sign * lean, 0, 0)
	end
	if pose.neck and pose.neckBase then
		pose.neck.C0 = pose.neckBase * CFrame.Angles(-sign * headLean, 0, 0)
	end
	if pose.footsteps and pose.footstepsBase then
		local volumeScale = 1 + (Config.Sneak.FootstepVolume - 1) * pose.alpha
		pose.footsteps.Volume = pose.footstepsBase * volumeScale
	end
end

local function update(dt: number, source: SneakSource)
	local blendTime = math.max(Config.Sneak.PoseBlendTime, 1e-3)
	local step = 1 - math.exp(-dt * 4 / blendTime)

	for _, player in Players:GetPlayers() do
		local character = player.Character
		if not character then
			continue
		end
		local pose: Pose = poses[character] or { alpha = 0, isR6 = false } :: Pose
		poses[character] = pose

		local wantsSneak = if player == localPlayer
			then source.isSneaking()
			else Movement.isSneaking(character)
		local target = if wantsSneak then 1 else 0
		if pose.alpha == target and target == 0 then
			continue -- standing still at rest: leave the joints alone
		end

		findMotors(character, pose)
		findFootsteps(character, pose)

		pose.alpha += (target - pose.alpha) * step
		if math.abs(pose.alpha - target) < 0.002 then
			pose.alpha = target
		end
		applyPose(pose)
	end
end

function SneakPresentation.start(source: SneakSource)
	RunService.RenderStepped:Connect(function(dt)
		update(dt, source)
	end)
end

return SneakPresentation
