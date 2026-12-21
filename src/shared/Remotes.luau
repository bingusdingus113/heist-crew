--!strict
-- One place that names every network message. The server creates them; clients wait for them.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FOLDER_NAME = "Remotes"

-- Every RemoteEvent the game uses. Add new names here.
local EVENT_NAMES = {
	"SetSneak", -- client -> server: (wantsToSneak: boolean)
}

local Remotes = {}

local function getFolder(): Folder
	if RunService:IsServer() then
		local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME)
		if not folder then
			folder = Instance.new("Folder")
			folder.Name = FOLDER_NAME
			folder.Parent = ReplicatedStorage
		end
		return folder :: Folder
	end
	return ReplicatedStorage:WaitForChild(FOLDER_NAME) :: Folder
end

-- Called once by the server before any client asks for an event.
function Remotes.createAll()
	assert(RunService:IsServer(), "Remotes.createAll is server only")
	local folder = getFolder()
	for _, name in EVENT_NAMES do
		if not folder:FindFirstChild(name) then
			local event = Instance.new("RemoteEvent")
			event.Name = name
			event.Parent = folder
		end
	end
end

function Remotes.event(name: string): RemoteEvent
	assert(table.find(EVENT_NAMES, name), `Unknown remote "{name}". Add it to EVENT_NAMES in Remotes.`)
	return getFolder():WaitForChild(name) :: RemoteEvent
end

return Remotes
