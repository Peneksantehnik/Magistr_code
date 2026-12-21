-- Урок 46: один локальный заход на игрока. Счёт, действия и завершение на сервере.
local Players = game:GetService("Players")
local floor = workspace:WaitForChild("ArchiveNight")
local states = {}

local function prepare(player)
    if states[player] then return end
    local board = Instance.new("Folder")
    board.Name = "leaderstats"
    local score = Instance.new("IntValue")
    score.Name = "Score"
    score.Parent = board
    local done = Instance.new("IntValue")
    done.Name = "CompletedRuns"
    done.Parent = board
    states[player] = { score = score, done = done }
    board.Parent = player
end

Players.PlayerAdded:Connect(prepare)
Players.PlayerRemoving:Connect(function(player) states[player] = nil end)
for _, player in ipairs(Players:GetPlayers()) do prepare(player) end

local function bindDelta(name, amount)
    floor:WaitForChild(name):WaitForChild("Prompt").Triggered:Connect(function(player)
        local state = states[player]
        if state and state.done.Value == 0 then
            state.score.Value = math.max(0, state.score.Value + amount)
        end
    end)
end

bindDelta("Return", -3)
bindDelta("Archive", 2)
bindDelta("Exhibition", 5)
floor:WaitForChild("Finish"):WaitForChild("Prompt").Triggered:Connect(function(player)
    local state = states[player]
    if state and state.done.Value == 0 then state.done.Value = 1 end
end)
