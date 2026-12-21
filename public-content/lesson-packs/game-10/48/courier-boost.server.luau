-- Урок 48: локальная учебная карта. Каждому игроку свой таймер.
local Players = game:GetService("Players")
local corridor = workspace:WaitForChild("CourierRun")
local NORMAL, BOOSTED, SECONDS = 16, 24, 3
local states = {}

local function humanoidFor(player)
    local character = player.Character
    return character and character:FindFirstChildOfClass("Humanoid")
end

local function normal(player, state)
    state.generation += 1
    local human = humanoidFor(player)
    if human then human.WalkSpeed = NORMAL end
end

local function prepare(player)
    if states[player] then return end
    local state = { generation = 0 }
    states[player] = state
    player.CharacterAdded:Connect(function(character)
        -- Инвалидируй старый таймер до ожидания аватара.
        state.generation += 1
        local generation = state.generation
        local human = character:WaitForChild("Humanoid", 5)
        if human and states[player] == state and state.generation == generation
                and player.Character == character then
            human.WalkSpeed = NORMAL
        end
    end)
    normal(player, state)
end

Players.PlayerAdded:Connect(prepare)
Players.PlayerRemoving:Connect(function(player) states[player] = nil end)
for _, player in ipairs(Players:GetPlayers()) do prepare(player) end

corridor:WaitForChild("Boost"):WaitForChild("Prompt").Triggered:Connect(function(player)
    local state, human = states[player], humanoidFor(player)
    if not state or not human then return end
    state.generation += 1
    local generation = state.generation
    human.WalkSpeed = BOOSTED
    task.delay(SECONDS, function()
        if states[player] == state and state.generation == generation and humanoidFor(player) == human then
            human.WalkSpeed = NORMAL
        end
    end)
end)

corridor:WaitForChild("Finish"):WaitForChild("Prompt").Triggered:Connect(function(player)
    local state = states[player]
    if state then normal(player, state) end
end)
