-- Урок 42. Только Command Bar Roblox Studio, вне Play и в новой локальной карте.
-- Положительные X: вход на западе; положительные Z: водный карман на южной стороне схемы.
-- Скрипт отказывается менять зону, если в ней уже есть воксели Terrain или детали.
local RunService = game:GetService("RunService")
assert(RunService:IsStudio() and not RunService:IsRunning(), "Открой локальную карту в режиме редактирования")
local terrain = workspace.Terrain

local zoneMin = Vector3.new(0, -4, 0)
local zoneMax = Vector3.new(96, 16, 64)
local region = Region3.new(zoneMin, zoneMax):ExpandToGrid(4)
local _material, occupancy = terrain:ReadVoxels(region, 4)
for _, plane in ipairs(occupancy) do
    for _, row in ipairs(plane) do
        for _, fill in ipairs(row) do
            assert(fill == 0, "В учебной зоне уже есть Terrain. Ничего не изменено.")
        end
    end
end
for _, obj in ipairs(workspace:GetDescendants()) do
    assert(not obj:IsA("BasePart") or obj == terrain, "Карта содержит детали (например Baseplate). Ничего не изменено. Создай пустую локальную карту.")
end

-- Пределы: [x0, x1), [y0, y1), [z0, z1), все выровнены по вокселю 4.
local function fill(x0, x1, y0, y1, z0, z1, material)
    local p0 = Vector3.new(x0, y0, z0)
    local p1 = Vector3.new(x1, y1, z1)
    terrain:FillBlock(CFrame.new((p0 + p1) / 2), p1 - p0, material)
end
local grass, slate, water = Enum.Material.Grass, Enum.Material.Slate, Enum.Material.Water

fill(0, 96, -4, 0, 0, 64, slate) -- дно, в том числе под водой
fill(0, 96, 0, 4, 0, 44, grass)
fill(0, 96, 0, 4, 56, 64, grass)
fill(0, 56, 0, 4, 44, 56, grass)
fill(72, 96, 0, 4, 44, 56, grass)
fill(56, 72, 0, 4, 44, 56, water) -- один отделённый неглубокий карман

-- Высота поверхности тропы: Y=4, коридор Z=28…36 во всю длину.
fill(0, 96, 0, 4, 28, 36, slate)
-- Две возвышенности, не пересекающие тропу и вход.
fill(12, 36, 4, 8, 8, 24, grass)
fill(16, 32, 8, 12, 12, 20, grass)
fill(84, 96, 4, 8, 44, 60, grass)
fill(88, 96, 8, 12, 48, 56, grass)

print("Ущелье: вход (0, 4, 32), тропа Z=28…36, вода X=56…72 / Z=44…56.")
