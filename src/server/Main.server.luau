--!strict
-- Server entry point. Starts each system in order.

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Remotes = require(ReplicatedStorage:WaitForChild("Shared").Remotes)
Remotes.createAll()

local Systems = script.Parent.Systems
require(script.Parent.World.Museum).build()
require(Systems.Sneak).start()

print("[Heist Crew] Server ready")
