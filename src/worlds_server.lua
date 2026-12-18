-- Миры, чекпоинты, открытие следующего мира, сохранение прогресса.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local DataStoreService = game:GetService("DataStoreService")

local START_WORLD = 0 -- для проверки: с какого мира начинать новому игроку
local LAST = 5
local NAMES = {
	[0] = "Разминка",
	"Лавовый город",
	"Ледяная планета",
	"Сладкая ловушка",
	"Космическая бездна",
	"Сломанная реальность",
}

local goWorld = Instance.new("RemoteEvent")
goWorld.Name = "GoWorld"
goWorld.Parent = ReplicatedStorage

-- в Studio без доступа к API хранилище недоступно: играем без сохранения
local ok, store = pcall(function()
	return DataStoreService:GetDataStore("ObbyProgressV1")
end)
if not ok then
	store = nil
end

local data = {} -- [player] = {unlocked, world, stage}
local loaded = {} -- сохраняем только тем, чьи данные удалось прочитать
local startedAt = {}
local checkpoints = {} -- [world][n]; [world][0] = старт

local function label(part, text, size)
	local gui = Instance.new("BillboardGui")
	gui.Size = size or UDim2.fromScale(8, 2)
	gui.StudsOffsetWorldSpace = Vector3.new(0, 7, 0)
	gui.MaxDistance = 200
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
	return t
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

local function humanoidFrom(hit)
	local character = hit.Parent
	local player = character and Players:GetPlayerFromCharacter(character)
	local humanoid = player and character:FindFirstChildOfClass("Humanoid")
	if humanoid and humanoid.Health > 0 then
		return player, humanoid
	end
end

local function publish(player)
	local d = data[player]
	player:SetAttribute("World", d.world)
	player:SetAttribute("Unlocked", d.unlocked)
	player.leaderstats["Мир"].Value = d.world
	player.leaderstats["Этап"].Value = d.stage
end

local function save(player)
	if store and loaded[player] then
		local success, err = pcall(store.SetAsync, store, "p" .. player.UserId, data[player])
		if not success then
			warn("Прогресс не сохранён: " .. tostring(err))
		end
	end
end

local function message(player, text)
	local gui = Instance.new("ScreenGui")
	gui.ResetOnSpawn = false
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(0.7, 0.14)
	t.Position = UDim2.fromScale(0.15, 0.12)
	t.BackgroundColor3 = Color3.fromRGB(30, 30, 40)
	t.TextColor3 = Color3.fromRGB(255, 215, 60)
	t.TextScaled = true
	t.Font = Enum.Font.FredokaOne
	t.Text = text
	t.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")
	task.delay(6, function()
		gui:Destroy()
	end)
end

local function moveTo(player, world)
	local d = data[player]
	d.world, d.stage = world, 1
	startedAt[player] = os.clock()
	publish(player)
	player:LoadCharacter()
end

local function finishWorld(player, world)
	local d = data[player]
	local seconds = os.clock() - (startedAt[player] or os.clock())
	local time = string.format("%d:%02d", seconds // 60, math.floor(seconds % 60))
	if world == LAST then
		message(player, "ВСЕ МИРЫ ПРОЙДЕНЫ! Ты мастер паркура!")
		save(player)
		return
	end
	d.unlocked = math.max(d.unlocked, world + 1)
	publish(player)
	save(player)
	message(player, `Мир пройден за {time}! Открыт новый: {NAMES[world + 1]}`)
	task.delay(4, function()
		if data[player] == d and d.world == world then
			moveTo(player, world + 1)
		end
	end)
end

local function setupCheckpoint(world, part, n)
	checkpoints[world][n] = part
	part.Touched:Connect(function(hit)
		local player = humanoidFrom(hit)
		local d = player and data[player]
		-- только по порядку и только в своём мире
		if d and d.world == world and d.stage == n then
			d.stage = n + 1
			publish(player)
			if n == #checkpoints[world] then
				finishWorld(player, world)
			end
		end
	end)
end

local function collapse(part, arrow)
	local busy = false
	local color = part.Color
	part.Touched:Connect(function(hit)
		if busy or not humanoidFrom(hit) then
			return
		end
		busy = true
		part.Color = Color3.new(1, 1, 1)
		task.wait(part.Delay.Value)
		part.Transparency, part.CanCollide = 0.9, false
		if arrow then
			arrow.Visible = false
		end
		task.wait(3)
		part.Transparency, part.CanCollide, part.Color = 0, true, color
		if arrow then
			arrow.Visible = true
		end
		busy = false
	end)
end

for world = 0, LAST do
	local folder = workspace.Worlds["W" .. world]
	checkpoints[world] = {}
	local numbered = {}
	for _, part in folder:GetChildren() do
		local arrow = part:FindFirstChild("Arrow") and arrowOn(part)
		local n = tonumber(part.Name:match("^Checkpoint_(%d+)$"))
		if n then
			numbered[n] = part
		elseif part.Name == "Start" then
			checkpoints[world][0] = part
			label(part, NAMES[world], UDim2.fromScale(16, 3))
		elseif part.Name == "Title" then
			label(part, "Полоса препятствий", UDim2.fromScale(24, 4))
		elseif part.Name == "Star" then
			label(part, "★").TextColor3 = Color3.fromRGB(255, 220, 40)
		elseif part.Name == "Kill" then
			part.Touched:Connect(function(hit)
				local _, humanoid = humanoidFrom(hit)
				if humanoid then
					humanoid.Health = 0
				end
			end)
		elseif part.Name == "Fall" or part.Name == "Freeze" then
			collapse(part, arrow)
		elseif part.Name == "Vanish" then
			task.spawn(function()
				task.wait(part.Delay.Value)
				while true do
					part.Transparency, part.CanCollide = 0, true
					if arrow then
						arrow.Visible = true
					end
					task.wait(2.6)
					part.Transparency = 0.5
					task.wait(0.8)
					part.Transparency, part.CanCollide = 0.9, false
					if arrow then
						arrow.Visible = false
					end
					task.wait(1.4)
				end
			end)
		elseif part.Name == "Ghost" then
			part.Transparency = 0.97
			task.spawn(function()
				task.wait(part.Delay.Value)
				while true do
					part.Transparency = 0.4
					task.wait(0.6)
					part.Transparency = 0.97
					task.wait(2)
				end
			end)
		end
	end
	for n, part in numbered do
		label(part, n == #numbered and "ФИНИШ" or ("Этап " .. (n + 1)))
		setupCheckpoint(world, part, n)
	end
end

goWorld.OnServerEvent:Connect(function(player, world)
	local d = data[player]
	if d and type(world) == "number" and world % 1 == 0 and world >= 0 and world <= d.unlocked then
		moveTo(player, world)
	end
end)

local function onPlayer(player)
	local stats = Instance.new("Folder")
	stats.Name = "leaderstats"
	for _, name in { "Мир", "Этап" } do
		local value = Instance.new("IntValue")
		value.Name = name
		value.Parent = stats
	end
	stats.Parent = player

	local d = { unlocked = START_WORLD, world = START_WORLD, stage = 1 }
	if store then
		local success, saved = pcall(store.GetAsync, store, "p" .. player.UserId)
		if success then
			loaded[player] = true
			if type(saved) == "table" then
				d = saved
			end
		end
	end
	data[player] = d
	startedAt[player] = os.clock()
	publish(player)

	local function onCharacter(character)
		local root = character:WaitForChild("HumanoidRootPart")
		task.wait()
		local list = checkpoints[d.world]
		local point = list[math.min(d.stage - 1, #list)]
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
	save(player)
	data[player], loaded[player], startedAt[player] = nil, nil, nil
end)
game:BindToClose(function()
	for player in data do
		save(player)
	end
end)

-- падение вниз (лава, шоколад, пустота)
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
