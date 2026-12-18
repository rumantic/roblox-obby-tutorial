-- Чекпоинты, смерть от препятствий, исчезающие платформы, финиш.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local course = workspace:WaitForChild("Obby")
local FINAL = 9
local checkpoints = {}
local startedAt = {}

local function label(part, text)
	local gui = Instance.new("BillboardGui")
	gui.Size = UDim2.fromScale(8, 2)
	gui.StudsOffsetWorldSpace = Vector3.new(0, 7, 0)
	gui.MaxDistance = 150
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.TextScaled = true
	t.Font = Enum.Font.FredokaOne
	t.TextColor3 = Color3.new(1, 1, 1)
	t.TextStrokeTransparency = 0
	t.Text = text
	t.Parent = gui
	gui.Parent = part
end

local function humanoidFrom(hit)
	local character = hit.Parent
	local player = character and Players:GetPlayerFromCharacter(character)
	local humanoid = player and character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 then
		return player, humanoid
	end
end

local function finish(player)
	local seconds = os.clock() - (startedAt[player] or os.clock())
	local gui = Instance.new("ScreenGui")
	gui.Name = "Win"
	gui.ResetOnSpawn = false
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(0.6, 0.15)
	t.Position = UDim2.fromScale(0.2, 0.15)
	t.BackgroundColor3 = Color3.fromRGB(30, 30, 40)
	t.TextColor3 = Color3.fromRGB(255, 215, 60)
	t.TextScaled = true
	t.Font = Enum.Font.FredokaOne
	t.Text = string.format("ПОБЕДА! Время: %d:%02d", seconds // 60, math.floor(seconds % 60))
	t.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")
	task.delay(8, function()
		gui:Destroy()
	end)
end

local function arrowOn(part)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Top
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 20
	gui.LightInfluence = 0
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = 1
	t.TextScaled = true
	t.TextColor3 = Color3.new(1, 1, 1)
	t.Text = "▲"
	t.Rotation = 270
	t.Parent = gui
	gui.Parent = part
	return t
end

for _, part in course:GetChildren() do
	local arrow = part:FindFirstChild("Arrow") and arrowOn(part)
	if part.Name == "Star" then
		label(part, "★")
		part:FindFirstChildOfClass("BillboardGui").TextLabel.TextColor3 = Color3.fromRGB(255, 220, 40)
		part:FindFirstChildOfClass("BillboardGui").MaxDistance = 600
	elseif part.Name == "Title" then
		label(part, "Полоса препятствий")
		part:FindFirstChildOfClass("BillboardGui").Size = UDim2.fromScale(24, 4)
	end
	local stage = tonumber(part.Name:match("^Checkpoint_(%d+)$"))
	if stage then
		checkpoints[stage] = part
		label(part, stage == FINAL and "ФИНИШ" or ("Этап " .. (stage + 1)))
		part.Touched:Connect(function(hit)
			local player = humanoidFrom(hit)
			if not player then
				return
			end
			local value = player.leaderstats["Этап"]
			-- только по порядку, чтобы нельзя было перепрыгнуть этап
			if stage == value.Value then
				value.Value = stage + 1
				if stage == FINAL then
					finish(player)
				end
			end
		end)
	elseif part.Name == "Start" then
		checkpoints[0] = part
		label(part, "Этап 1")
	elseif part.Name == "Kill" then
		part.Touched:Connect(function(hit)
			local _, humanoid = humanoidFrom(hit)
			if humanoid then
				humanoid.Health = 0
			end
		end)
	elseif part.Name == "Vanish" then
		task.spawn(function()
			task.wait(part.Delay.Value)
			while true do
				part.Transparency, part.CanCollide = 0, true
				if arrow then
					arrow.Visible = true
				end
				task.wait(2.6)
				part.Transparency = 0.5 -- предупреждение
				task.wait(0.8)
				part.Transparency, part.CanCollide = 0.9, false
				if arrow then
					arrow.Visible = false
				end
				task.wait(1.4)
			end
		end)
	end
end

local function onPlayer(player)
	local stats = Instance.new("Folder")
	stats.Name = "leaderstats"
	local value = Instance.new("IntValue")
	value.Name = "Этап"
	value.Value = 1 -- этап, который игрок проходит сейчас
	value.Parent = stats
	stats.Parent = player
	startedAt[player] = os.clock()

	local function onCharacter(character)
		local root = character:WaitForChild("HumanoidRootPart")
		task.wait()
		local point = checkpoints[math.min(value.Value - 1, FINAL)]
		character:PivotTo(CFrame.lookAlong(point.Position + Vector3.new(0, 4, 0), Vector3.zAxis))
		root.AssemblyLinearVelocity = Vector3.zero
	end
	player.CharacterAdded:Connect(onCharacter)
	if player.Character then
		task.spawn(onCharacter, player.Character)
	end
end

Players.PlayerAdded:Connect(onPlayer)
for _, player in Players:GetPlayers() do
	task.spawn(onPlayer, player)
end
Players.PlayerRemoving:Connect(function(player)
	startedAt[player] = nil
end)

-- падение вниз
RunService.Heartbeat:Connect(function()
	for _, player in Players:GetPlayers() do
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if root and humanoid and humanoid.Health > 0 and root.Position.Y < 25 then
			humanoid.Health = 0
		end
	end
end)
