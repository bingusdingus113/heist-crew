--!strict
-- Works out how fast a character should move from its current state.
-- Shared so the client (for instant feel) and the server (for checks later) use the same rule.

local Config = require(script.Parent.Config)

export type MoveState = {
	sneaking: boolean,
}

local Movement = {}

-- The attribute the server sets on a character model while it is sneaking.
Movement.SNEAK_ATTRIBUTE = "Sneaking"

function Movement.targetWalkSpeed(state: MoveState): number
	local speed = Config.Movement.WalkSpeed
	if state.sneaking then
		speed *= Config.Movement.SneakSpeedMultiplier
	end
	return speed
end

function Movement.isSneaking(character: Model?): boolean
	return character ~= nil and character:GetAttribute(Movement.SNEAK_ATTRIBUTE) == true
end

return Movement
