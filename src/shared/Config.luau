--!strict
-- All tuning numbers in one place. Change a number here, sync, press Play.

local Config = {
	Movement = {
		-- Studs per second. 16 is the Roblox default walk speed.
		WalkSpeed = 16,
		-- Sneaking moves at this fraction of walk speed (0.5 = half speed).
		SneakSpeedMultiplier = 0.5,
		-- Seconds to blend between walking and sneaking speed, so the change feels smooth, not snappy.
		SpeedBlendTime = 0.12,
	},

	Sneak = {
		-- Keys that toggle sneaking.
		Keys = { Enum.KeyCode.LeftControl, Enum.KeyCode.C, Enum.KeyCode.ButtonB },
		-- How far the character leans forward while sneaking, in degrees.
		LeanDegrees = 16,
		-- How much the head tilts back up, as a fraction of the lean, so the character still looks ahead.
		HeadCounterLean = 0.6,
		-- Seconds for the lean to blend in and out.
		PoseBlendTime = 0.18,
		-- Footstep volume while sneaking, as a fraction of normal.
		FootstepVolume = 0.25,
		-- Camera field of view while sneaking (Roblox default is 70). Slightly tighter feels focused.
		CameraFieldOfView = 64,
		-- How dark the screen edges get while sneaking (0 = off, 1 = black).
		VignetteStrength = 0.45,
		-- The server ignores toggles from one player that arrive faster than this, in seconds.
		MinToggleInterval = 0.05,
	},

	TouchButtons = {
		-- Size in pixels on phones and on tablets / large screens.
		SmallScreenSize = 72,
		LargeScreenSize = 104,
	},
}

return Config
