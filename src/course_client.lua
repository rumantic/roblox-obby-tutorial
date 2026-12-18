-- Движущиеся платформы и вертушки считаются на клиенте: так они плавные
-- и платформа везёт игрока с собой.
local Players = game:GetService("Players")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local course = workspace:WaitForChild("Obby")
local movers, spinners, hammers = {}, {}, {}

for _, part in course:GetChildren() do
	if part.Name == "Mover" then
		table.insert(movers, {
			part = part,
			base = part.CFrame,
			offset = part:WaitForChild("Offset").Value,
			period = part:WaitForChild("Period").Value,
		})
	elseif part.Name == "Hammer" then
		local pivot = part:WaitForChild("Pivot").Value
		table.insert(hammers, {
			part = part,
			pivot = CFrame.new(pivot),
			arm = CFrame.new(pivot):ToObjectSpace(part.CFrame),
			period = part:WaitForChild("Period").Value,
			phase = part:WaitForChild("Phase").Value,
		})
	elseif part.Name == "Spinner" then
		table.insert(spinners, { part = part, base = part.CFrame, speed = part:WaitForChild("Speed").Value })
	end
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

RunService.PreSimulation:Connect(function()
	local t = workspace:GetServerTimeNow()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")

	local standingOn
	if root then
		local params = RaycastParams.new()
		params.FilterDescendantsInstances = { character }
		local hit = workspace:Raycast(root.Position, Vector3.new(0, -4.5, 0), params)
		standingOn = hit and hit.Instance
	end

	for _, m in movers do
		local new = m.base + m.offset * math.sin(t * math.pi * 2 / m.period)
		if standingOn == m.part then
			root.CFrame += new.Position - m.part.Position
		end
		m.part.CFrame = new
	end

	for _, h in hammers do
		local angle = 1.1 * math.sin(t * math.pi * 2 / h.period + h.phase)
		h.part.CFrame = h.pivot * CFrame.Angles(0, 0, angle) * h.arm
		if humanoid and humanoid.Health > 0 then
			for _, hit in workspace:GetPartsInPart(h.part) do
				if hit:IsDescendantOf(character) then
					humanoid.Health = 0
					break
				end
			end
		end
	end

	for _, s in spinners do
		s.part.CFrame = s.base * CFrame.Angles(0, (t * s.speed) % (math.pi * 2), 0)
		if humanoid and humanoid.Health > 0 then
			for _, hit in workspace:GetPartsInPart(s.part) do
				if hit:IsDescendantOf(character) then
					humanoid.Health = 0
					break
				end
			end
		end
	end
end)
