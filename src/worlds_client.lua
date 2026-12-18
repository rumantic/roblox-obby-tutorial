-- Подвижные препятствия, особые зоны, небо мира и меню миров.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")
local Lighting = game:GetService("Lighting")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local player = Players.LocalPlayer
local goWorld = ReplicatedStorage:WaitForChild("GoWorld")
local worlds = workspace:WaitForChild("Worlds")

local NAMES = {
	[0] = "Разминка",
	"1. Лавовый город",
	"2. Ледяная планета",
	"3. Сладкая ловушка",
	"4. Космическая бездна",
	"5. Сломанная реальность",
}
local CLOCK = { [0] = 14, 17.6, 11, 14, 0, 18.3 }
local GRAVITY = 196.2

local kinds = {}
for i = 0, 5 do
	for _, part in worlds:WaitForChild("W" .. i):GetChildren() do
		local list = kinds[part.Name]
		if not list then
			list = {}
			kinds[part.Name] = list
		end
		table.insert(list, { part = part, base = part.CFrame, world = i })
	end
end
local function each(name)
	return kinds[name] or {}
end
local function value(part, name)
	return part:WaitForChild(name).Value
end

-- ---------- меню миров ----------
local gui = Instance.new("ScreenGui")
gui.Name = "Worlds"
gui.ResetOnSpawn = false

local function button(parent, text, size, position)
	local b = Instance.new("TextButton")
	b.Size, b.Position, b.Text = size, position, text
	b.Font = Enum.Font.FredokaOne
	b.TextScaled = true
	b.TextColor3 = Color3.new(1, 1, 1)
	b.BackgroundColor3 = Color3.fromRGB(45, 110, 220)
	Instance.new("UICorner", b)
	b.Parent = parent
	return b
end

local open = button(gui, "Миры", UDim2.fromOffset(130, 46), UDim2.new(0, 16, 0.5, -23))
local panel = Instance.new("Frame")
panel.Size = UDim2.fromOffset(330, 6 * 52 + 8)
panel.Position = UDim2.new(0, 160, 0.5, -160)
panel.BackgroundColor3 = Color3.fromRGB(25, 25, 40)
panel.Visible = false
Instance.new("UICorner", panel)
panel.Parent = gui
local rows = {}
for i = 0, 5 do
	rows[i] = button(panel, NAMES[i], UDim2.new(1, -16, 0, 44), UDim2.fromOffset(8, 8 + i * 52))
	rows[i].Activated:Connect(function()
		if i <= (player:GetAttribute("Unlocked") or 0) then
			panel.Visible = false
			goWorld:FireServer(i)
		end
	end)
end
local function refresh()
	local unlocked = player:GetAttribute("Unlocked") or 0
	for i, b in rows do
		b.Text = i <= unlocked and NAMES[i] or ("🔒 " .. NAMES[i])
		b.BackgroundColor3 = i <= unlocked and Color3.fromRGB(45, 110, 220) or Color3.fromRGB(80, 80, 95)
	end
end
open.Activated:Connect(function()
	panel.Visible = not panel.Visible
end)
player:GetAttributeChangedSignal("Unlocked"):Connect(refresh)
refresh()
gui.Parent = player:WaitForChild("PlayerGui")

-- снег в буре
for _, z in each("Wind") do
	local snow = Instance.new("ParticleEmitter")
	snow.Rate = 60
	snow.Lifetime = NumberRange.new(1, 2)
	snow.Speed = NumberRange.new(4, 8)
	snow.Size = NumberSequence.new(0.3)
	snow.Acceleration = z.part:WaitForChild("Push").Value * 3
	snow.SpreadAngle = Vector2.new(180, 180)
	snow.Parent = z.part
end

-- после возрождения камера смотрит вперёд по трассе
local function faceForward(character)
	local root = character:WaitForChild("HumanoidRootPart")
	task.wait(0.3)
	workspace.CurrentCamera.CFrame = CFrame.lookAt(root.Position + Vector3.new(0, 6, -14), root.Position)
end
player.CharacterAdded:Connect(faceForward)
if player.Character then
	task.spawn(faceForward, player.Character)
end

local function inside(part, position)
	local p = part.CFrame:PointToObjectSpace(position)
	local s = part.Size / 2
	return math.abs(p.X) <= s.X and math.abs(p.Y) <= s.Y and math.abs(p.Z) <= s.Z
end

RunService.PreSimulation:Connect(function(dt)
	local t = workspace:GetServerTimeNow()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local alive = root and humanoid and humanoid.Health > 0

	local world = player:GetAttribute("World") or 0
	Lighting.ClockTime = CLOCK[world]

	local function touching(part)
		for _, hit in workspace:GetPartsInPart(part) do
			if hit:IsDescendantOf(character) then
				return true
			end
		end
		return false
	end
	-- проверять касание имеет смысл только рядом
	local function near(part)
		return alive and (part.Position - root.Position).Magnitude < 25
	end

	local standingOn
	if alive then
		local params = RaycastParams.new()
		params.FilterDescendantsInstances = { character }
		params.RespectCanCollide = true
		local hit = workspace:Raycast(root.Position, Vector3.new(0, -4.5, 0), params)
		standingOn = hit and hit.Instance
	end

	for _, m in each("Mover") do
		local new = m.base + value(m.part, "Offset") * math.sin(t * math.pi * 2 / value(m.part, "Period"))
		if standingOn == m.part then
			root.CFrame += new.Position - m.part.Position
		end
		m.part.CFrame = new
	end

	for _, m in each("Pusher") do
		local new = m.base + value(m.part, "Offset") * math.sin(t * math.pi * 2 / value(m.part, "Period"))
		local delta = new.Position - m.part.Position
		m.part.CFrame = new
		if near(m.part) and touching(m.part) then
			root.CFrame += delta * 1.5
		end
	end

	for _, h in each("Hammer") do
		local pivot = CFrame.new(value(h.part, "Pivot"))
		local angle = 1.1 * math.sin(t * math.pi * 2 / value(h.part, "Period") + value(h.part, "Phase"))
		h.part.CFrame = pivot * CFrame.Angles(0, 0, angle) * pivot:ToObjectSpace(h.base)
		if near(h.part) and touching(h.part) then
			humanoid.Health = 0
		end
	end

	for _, s in each("Spinner") do
		s.part.CFrame = s.base * CFrame.Angles(0, (t * value(s.part, "Speed")) % (math.pi * 2), 0)
		if near(s.part) and touching(s.part) then
			humanoid.Health = 0
		end
	end

	local gravity = world == 4 and 65 or GRAVITY
	if alive then
		for _, z in each("Gravity") do
			if inside(z.part, root.Position) then
				gravity = value(z.part, "Value")
			end
		end
		for _, z in each("Wind") do
			if inside(z.part, root.Position) then
				local gust = math.max(0, math.sin(t * 2 + value(z.part, "Phase")))
				root.CFrame += value(z.part, "Push") * gust * dt
			end
		end
		for _, h in each("Hole") do
			local toHole = h.part.Position - root.Position
			local distance = toHole.Magnitude
			if distance < 4 then
				humanoid.Health = 0
			elseif distance < 16 then
				root.CFrame += toHole.Unit * (16 - distance) * 0.9 * dt
			end
		end
		if standingOn and standingOn.Name == "Bounce" then
			local v = root.AssemblyLinearVelocity
			humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
			root.AssemblyLinearVelocity = Vector3.new(v.X, 80, v.Z)
		end
	end
	workspace.Gravity = gravity
end)
