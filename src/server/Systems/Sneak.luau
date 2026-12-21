--!strict
-- Server side of sneaking. The client asks to sneak; the server decides and marks the character.
-- Guards (built later) read the "Sneaking" attribute, so this is the state that counts.

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared.Config)
local Movement = require(Shared.Movement)
local Remotes = require(Shared.Remotes)

local Sneak = {}

local lastToggleAt: { [Player]: number } = {}

local function setSneaking(player: Player, sneaking: boolean)
	local character = player.Character
	if not character then
		return
	end
	local humanoid = character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.Health <= 0 then
		return
	end
	character:SetAttribute(Movement.SNEAK_ATTRIBUTE, sneaking)
end

local function onSetSneak(player: Player, wantsToSneak: unknown)
	-- Never trust what a client sends: check the type, then the rate.
	if typeof(wantsToSneak) ~= "boolean" then
		return
	end
	local now = os.clock()
	local last = lastToggleAt[player]
	if last and now - last < Config.Sneak.MinToggleInterval then
		return
	end
	lastToggleAt[player] = now
	setSneaking(player, wantsToSneak)
end

local function onCharacterAdded(character: Model)
	-- Everyone spawns standing up.
	character:SetAttribute(Movement.SNEAK_ATTRIBUTE, false)
end

function Sneak.start()
	Remotes.event("SetSneak").OnServerEvent:Connect(onSetSneak)

	local function onPlayerAdded(player: Player)
		player.CharacterAdded:Connect(onCharacterAdded)
		if player.Character then
			onCharacterAdded(player.Character)
		end
	end
	Players.PlayerAdded:Connect(onPlayerAdded)
	for _, player in Players:GetPlayers() do
		onPlayerAdded(player)
	end
	Players.PlayerRemoving:Connect(function(player)
		lastToggleAt[player] = nil
	end)
end

return Sneak
