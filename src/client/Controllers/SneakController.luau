--!strict
-- Owns the local player's sneak state.
-- Toggling feels instant because the client changes speed right away (prediction),
-- then tells the server, which marks the character so guards can use it.

local ContextActionService = game:GetService("ContextActionService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local Movement = require(Shared.Movement)
local Remotes = require(Shared.Remotes)

local ACTION_NAME = "HeistCrewSneak"

local player = Players.LocalPlayer

local SneakController = {}

local sneaking = false
local changedCallbacks: { (boolean) -> () } = {}
local setSneakRemote: RemoteEvent

local function currentHumanoid(): Humanoid?
	local character = player.Character
	if not character then
		return nil
	end
	return character:FindFirstChildOfClass("Humanoid")
end

local function fireChanged()
	for _, callback in changedCallbacks do
		task.spawn(callback, sneaking)
	end
end

function SneakController.isSneaking(): boolean
	return sneaking
end

-- Call with a function that runs every time sneaking turns on or off.
function SneakController.onChanged(callback: (boolean) -> ())
	table.insert(changedCallbacks, callback)
end

function SneakController.setSneaking(value: boolean)
	if value == sneaking then
		return
	end
	local humanoid = currentHumanoid()
	if value and (not humanoid or humanoid.Health <= 0) then
		return
	end
	sneaking = value
	setSneakRemote:FireServer(value)
	fireChanged()
end

function SneakController.toggle()
	SneakController.setSneaking(not sneaking)
end

local function onAction(_: string, inputState: Enum.UserInputState, _: InputObject): Enum.ContextActionResult
	if inputState == Enum.UserInputState.Begin then
		SneakController.toggle()
	end
	return Enum.ContextActionResult.Sink
end

-- Blends WalkSpeed toward the target every frame, so the change is smooth instead of a jolt.
local function updateSpeed(dt: number)
	local humanoid = currentHumanoid()
	if not humanoid then
		return
	end
	local target = Movement.targetWalkSpeed({ sneaking = sneaking })
	local current = humanoid.WalkSpeed
	if math.abs(current - target) < 0.01 then
		if current ~= target then
			humanoid.WalkSpeed = target
		end
		return
	end
	local blendTime = math.max(Config.Movement.SpeedBlendTime, 1e-3)
	local alpha = 1 - math.exp(-dt * 4 / blendTime)
	humanoid.WalkSpeed = current + (target - current) * alpha
end

local function onCharacterAdded(character: Model)
	-- A fresh character always starts standing up.
	if sneaking then
		sneaking = false
		fireChanged()
	end
	local humanoid = character:WaitForChild("Humanoid", 10) :: Humanoid?
	if humanoid then
		humanoid.WalkSpeed = Movement.targetWalkSpeed({ sneaking = false })
		humanoid.Died:Connect(function()
			if sneaking then
				sneaking = false
				fireChanged()
			end
		end)
	end
end

function SneakController.start()
	setSneakRemote = Remotes.event("SetSneak")

	-- No built-in touch button: the HUD draws a bigger, nicer one.
	ContextActionService:BindAction(ACTION_NAME, onAction, false, table.unpack(Config.Sneak.Keys))

	player.CharacterAdded:Connect(onCharacterAdded)
	if player.Character then
		task.spawn(onCharacterAdded, player.Character)
	end

	RunService.Heartbeat:Connect(updateSpeed)
end

return SneakController
