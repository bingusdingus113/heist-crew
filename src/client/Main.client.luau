--!strict
-- Client entry point. Starts each controller in order.

local Controllers = script.Parent.Controllers

local SneakController = require(Controllers.SneakController)
local SneakHud = require(Controllers.SneakHud)
local SneakPresentation = require(Controllers.SneakPresentation)
local DevOverlay = require(Controllers.DevOverlay)

SneakController.start()
SneakHud.start(SneakController)
SneakPresentation.start(SneakController)
DevOverlay.start(SneakController)

print("[Heist Crew] Client ready")
