-- Mesa World - A simple mesa world with a player and ground

local RunService = game:GetService("RunService")
local Players = game:GetService("Players")
local AgentInputService = game:GetService("AgentInputService")

-- Workspace.Gravity = 196.2
Workspace.Gravity = 10

local BLOCK_SIZE = 0.75
local ENABLE_LARGE_RING = true
local PICKUP_RANGE = 6
local PLACE_RANGE = 7
local HOLD_OFFSET = Vector3.new(0, 3.5, 0)
local THROW_SPAWN_OFFSET_Y = 2.5
local THROW_FORWARD_OFFSET = 1.75
local THROW_SPEED = 16
local THROW_UPWARD_SPEED = 6
local THROW_CARRY_VELOCITY_FACTOR = 0.35
local THROW_COLLISION_GRACE_PERIOD = 0.18
local MIN_THROW_SPEED = 0
local MAX_THROW_SPEED = 10
local PLAYER_SPAWN_POSITION = Vector3.new(0, 5, 0)
local spawnCount = 0
local function nextSpawn()
    spawnCount = spawnCount + 1
    local a = spawnCount * 2.399
    return Vector3.new(math.cos(a) * 18, 5, math.sin(a) * 18)
end
local OUT_OF_BOUNDS_Y = -200
local WORLD_BOUNDARY_HALF_EXTENT = 80
local WORLD_BOUNDARY_HEIGHT = 80
local WORLD_BOUNDARY_THICKNESS = 6
local GROUND_HEIGHT = 10
local GROUND_Y = -(GROUND_HEIGHT * 0.5)
local OCEAN_COLOR = Color3.fromRGB(52, 128, 168)
local OCEAN_SIZE = 600
local OCEAN_THICKNESS = 0.45
local OCEAN_TOP_Y = -0.5
local OCEAN_Y = OCEAN_TOP_Y - (OCEAN_THICKNESS * 0.5)
local ROCK_COLOR = Color3.fromRGB(52, 49, 44)
local ROCK_SPAWN_POSITION = Vector3.new(-31.4, 3.05, 26.9)
local ROCK_SIZE = Vector3.new(3.2, 2.1, 2.8)
local ROCK_IMPACT_ARM_DELAY = 1.0
local ROCK_IMPACT_COOLDOWN = 0.35
local ROCK_MIN_IMPACT_SPEED = 6
local ROCK_MIN_IMPACT_ENERGY = 3000
local ROCK_ENERGY_PER_CUBE = 3000
local ROCK_MAX_IMPACT_CUBES = 8

local heldBlocksByPlayer = {}
local placingBlocks = {} -- { block, startCFrame, targetCFrame, elapsed, duration }
local thrownBlocks = {} -- { block, elapsed, duration }
local trackedBlocks = {}
local impactBlockCounter = 0
local rockImpactStates = {}

local function findWorkspaceChild(name)
    return Workspace:FindFirstChild(name)
end

local blockColors = {
    Sand = Color3.fromRGB(214, 186, 128),
    Slate = Color3.fromRGB(148, 136, 124),
    Yellow = Color3.fromRGB(232, 192, 74),
    Gold = Color3.fromRGB(232, 192, 74),
}

local blockPhysics = PhysicalProperties.new(
    0.7, -- density
    0.9, -- friction
    0.03, -- elasticity
    1.0, -- friction weight
    1.0 -- elasticity weight
)

local terrainPhysics = PhysicalProperties.new(
    2.0, -- density
    1.4, -- friction
    0.0, -- elasticity
    1.0, -- friction weight
    1.0 -- elasticity weight
)

--------------------------------------------------------------------------------
-- GROUND
--------------------------------------------------------------------------------

-- Ocean: large flat plane surrounding the island
local ocean = findWorkspaceChild("Ocean") or Instance.new("Part")
ocean.Name = "Ocean"
ocean.Size = Vector3.new(OCEAN_SIZE, OCEAN_THICKNESS, OCEAN_SIZE)
ocean.Position = Vector3.new(0, OCEAN_Y, 0)
ocean.Anchored = true
ocean.CanCollide = false
ocean.Color = OCEAN_COLOR
ocean.Material = Enum.Material.Glass
ocean.Transparency = 0.18
ocean:SetAttribute("RenderRole", "Ocean")
ocean.Parent = Workspace

-- Island ground: roughly circular outline built from 5 overlapping parts.
-- Each lobe is offset from true cardinal so the silhouette reads as organic, not a plus-sign.
local groundParts = {
    { name = "GroundCenter", size = {96, GROUND_HEIGHT, 100}, pos = {-2, GROUND_Y, 0} },
    { name = "GroundN",      size = {42, GROUND_HEIGHT, 14},  pos = {10, GROUND_Y, 56} },
    { name = "GroundS",      size = {36, GROUND_HEIGHT, 14},  pos = {-12, GROUND_Y, -55} },
    { name = "GroundW",      size = {14, GROUND_HEIGHT, 40},  pos = {-56, GROUND_Y, -3} },
    { name = "GroundE",      size = {10, GROUND_HEIGHT, 58},  pos = {48, GROUND_Y, 5} },
}

for _, g in ipairs(groundParts) do
    local part = findWorkspaceChild(g.name) or Instance.new("Part")
    part.Name = g.name
    part.Size = Vector3.new(g.size[1], g.size[2], g.size[3])
    part.Position = Vector3.new(g.pos[1], g.pos[2], g.pos[3])
    part.Anchored = true
    part.Color = Color3.fromRGB(85, 239, 196)
    part.Material = Enum.Material.SmoothPlastic
    part.CustomPhysicalProperties = terrainPhysics
    part:SetAttribute("RenderRole", "Ground")
    part.Parent = Workspace
end

-- Remove ground parts from earlier layouts that aren't in the current groundParts list.
local currentGroundNames = {}
for _, g in ipairs(groundParts) do
    currentGroundNames[g.name] = true
end
for _, legacyName in ipairs({ "Ground", "GroundNE", "GroundNW", "GroundSW", "GroundSE", "GroundE" }) do
    if not currentGroundNames[legacyName] then
        local stale = findWorkspaceChild(legacyName)
        if stale then
            stale:Destroy()
        end
    end
end

local invisibleWalls = {
    {
        name = "BoundaryNorth",
        size = Vector3.new(WORLD_BOUNDARY_HALF_EXTENT * 2, WORLD_BOUNDARY_HEIGHT, WORLD_BOUNDARY_THICKNESS),
        pos = Vector3.new(0, WORLD_BOUNDARY_HEIGHT / 2, WORLD_BOUNDARY_HALF_EXTENT + WORLD_BOUNDARY_THICKNESS / 2),
    },
    {
        name = "BoundarySouth",
        size = Vector3.new(WORLD_BOUNDARY_HALF_EXTENT * 2, WORLD_BOUNDARY_HEIGHT, WORLD_BOUNDARY_THICKNESS),
        pos = Vector3.new(0, WORLD_BOUNDARY_HEIGHT / 2, -WORLD_BOUNDARY_HALF_EXTENT - WORLD_BOUNDARY_THICKNESS / 2),
    },
    {
        name = "BoundaryEast",
        size = Vector3.new(WORLD_BOUNDARY_THICKNESS, WORLD_BOUNDARY_HEIGHT, WORLD_BOUNDARY_HALF_EXTENT * 2),
        pos = Vector3.new(WORLD_BOUNDARY_HALF_EXTENT + WORLD_BOUNDARY_THICKNESS / 2, WORLD_BOUNDARY_HEIGHT / 2, 0),
    },
    {
        name = "BoundaryWest",
        size = Vector3.new(WORLD_BOUNDARY_THICKNESS, WORLD_BOUNDARY_HEIGHT, WORLD_BOUNDARY_HALF_EXTENT * 2),
        pos = Vector3.new(-WORLD_BOUNDARY_HALF_EXTENT - WORLD_BOUNDARY_THICKNESS / 2, WORLD_BOUNDARY_HEIGHT / 2, 0),
    },
}

for _, wallDef in ipairs(invisibleWalls) do
    local wall = findWorkspaceChild(wallDef.name) or Instance.new("Part")
    wall.Name = wallDef.name
    wall.Size = wallDef.size
    wall.Position = wallDef.pos
    wall.Anchored = true
    wall.Transparency = 1
    wall.CanCollide = true
    wall.CanQuery = false
    wall.CanTouch = false
    wall.CustomPhysicalProperties = terrainPhysics
    wall.Parent = Workspace
end

local mesas = {
    -- Ground-level formations
    { name = "LowStep",       size = {8, 2, 10},     pos = {8, 1, 18} },
    { name = "LargeMesa",     size = {20, 4, 16},    pos = {20, 2, 20} },
    { name = "SmallPlateau",  size = {10, 2, 8},     pos = {-30, 1, 28} },
    { name = "SteppingStone", size = {8, 2.5, 8},    pos = {-18, 1.25, -12} },
    { name = "Ridge",         size = {6, 3, 25},     pos = {35, 1.5, -10} },
    { name = "TallMesa",      size = {12, 6, 10},    pos = {-25, 3, -20} },
    -- NE climbing path: large mesa (4) -> high shelf (7) -> peak (11)
    { name = "HighShelf",     size = {10, 7, 8},     pos = {25, 3.5, 28} },
    { name = "Peak",          size = {5, 11, 5},     pos = {28, 5.5, 32} },
    -- SW climbing path: tall mesa (6) -> tower base (7) -> summit (10) -> spire (20)
    { name = "TowerBase",     size = {8, 7, 8},      pos = {-28, 3.5, -26} },
    { name = "Summit",        size = {6, 10, 6},     pos = {-28, 5, -30} },
    { name = "Spire",         size = {4, 20, 4},     pos = {-30, 10, -33} },
}

for _, m in ipairs(mesas) do
    local mesa = findWorkspaceChild(m.name) or Instance.new("Part")
    mesa.Name = m.name
    mesa.Size = Vector3.new(m.size[1], m.size[2], m.size[3])
    mesa.Position = Vector3.new(m.pos[1], m.pos[2], m.pos[3])
    mesa.Anchored = true
    mesa.Color = Color3.fromRGB(200, 160, 100)
    mesa.CustomPhysicalProperties = terrainPhysics
    mesa:SetAttribute("RenderRole", "Mesa")
    mesa.Parent = Workspace
end

--------------------------------------------------------------------------------
-- BLOCKS
--------------------------------------------------------------------------------

local function setPickupMetadata(block, colorName, renderRole)
    block:SetAttribute("RenderRole", renderRole or "PickupObject")
    block:SetAttribute("ItemColorName", colorName)
    block:SetAttribute("IsPickupObject", true)
    block:SetAttribute("IsCarryable", true)
    block:SetAttribute("CarryKind", renderRole or "Carryable")
end

local function createBlock(name, position, colorName)
    local existing = findWorkspaceChild(name)
    if existing then
        setPickupMetadata(existing, colorName, "PickupObject")
        trackedBlocks[existing] = true
        return existing
    end
    local block = Instance.new("Part")
    block.Name = name
    block.Size = Vector3.new(BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE)
    block.Position = position
    block.Anchored = false
    block.Material = Enum.Material.Slate
    block.Color = blockColors[colorName]
    block.CustomPhysicalProperties = blockPhysics
    setPickupMetadata(block, colorName, "PickupObject")
    block.Parent = Workspace
    trackedBlocks[block] = true
    return block
end

local function createRock(name, position, size)
    local existing = findWorkspaceChild(name)
    if existing then
        setPickupMetadata(existing, "Slate", "Rock")
        existing.Color = ROCK_COLOR
        trackedBlocks[existing] = true
        return existing
    end

    local rock = Instance.new("Part")
    rock.Name = name
    rock.Size = size
    rock.Position = position
    rock.Anchored = false
    rock.Material = Enum.Material.Slate
    rock.Color = ROCK_COLOR
    rock.CustomPhysicalProperties = PhysicalProperties.new(
        8.0,
        0.9,
        0.0,
        1.0,
        1.0
    )
    setPickupMetadata(rock, "Slate", "Rock")
    rock.Parent = Workspace
    trackedBlocks[rock] = true
    return rock
end

local function createRing(name, position, colorName, rotationDegrees, size)
    local pitch = 0
    local yaw = 0
    local roll = 0
    if rotationDegrees then
        pitch = rotationDegrees[1] or pitch
        yaw = rotationDegrees[2] or yaw
        roll = rotationDegrees[3] or roll
    end
    local spawnCFrame = CFrame.new(position) * CFrame.Angles(math.rad(pitch), math.rad(yaw), math.rad(roll))

    local existing = findWorkspaceChild(name)
    if existing then
        setPickupMetadata(existing, colorName, "Ring")
        -- Snap ring to canonical spawn on script load so layout edits take effect without a db wipe.
        existing.Anchored = false
        existing.CFrame = spawnCFrame
        existing.AssemblyLinearVelocity = Vector3.new(0, 0, 0)
        existing.AssemblyAngularVelocity = Vector3.new(0, 0, 0)
        trackedBlocks[existing] = true
        return existing
    end
    local ring = Instance.new("Part")
    ring.Name = name
    ring.Size = size
    ring.Shape = Enum.PartType.Ring
    ring.CFrame = spawnCFrame
    ring.Anchored = false
    ring.Material = Enum.Material.Plastic
    ring.Color = blockColors[colorName]
    ring.CustomPhysicalProperties = PhysicalProperties.new(
        0.45,
        0.35,
        0.18,
        1.0,
        1.0
    )
    setPickupMetadata(ring, colorName, "Ring")
    ring.Parent = Workspace
    trackedBlocks[ring] = true
    return ring
end

local baseBlockPile = {
    { pos = Vector3.new(14.5, 6.5, -1.9), color = "Slate" },
    { pos = Vector3.new(15.2, 6.9, -1.3), color = "Slate" },
    { pos = Vector3.new(15.8, 7.3, -1.8), color = "Slate" },
    { pos = Vector3.new(14.8, 7.8, -0.9), color = "Slate" },
    { pos = Vector3.new(15.5, 8.2, -1.2), color = "Slate" },
    { pos = Vector3.new(15.0, 8.7, -1.6), color = "Slate" },
    { pos = Vector3.new(14.7, 9.1, -1.1), color = "Slate" },
    { pos = Vector3.new(15.6, 9.6, -1.5), color = "Slate" },
    { pos = Vector3.new(15.1, 10.0, -0.8), color = "Slate" },
    { pos = Vector3.new(15.3, 10.5, -1.3), color = "Slate" },
    { pos = Vector3.new(14.9, 11.0, -1.7), color = "Slate" },
    { pos = Vector3.new(15.4, 11.4, -1.0), color = "Slate" },
}

for index, blockDef in ipairs(baseBlockPile) do
    createBlock("Block_" .. index, blockDef.pos, blockDef.color)
end
impactBlockCounter = #baseBlockPile

local rock = createRock("Rock_1", ROCK_SPAWN_POSITION, ROCK_SIZE)

if ENABLE_LARGE_RING then
    createRing("Ring_1", Vector3.new(40, 0.28, -42), "Yellow", { 0, 32, 0 }, Vector3.new(3.6, 0.56, 3.6))
end

--------------------------------------------------------------------------------
-- PLAYER
--------------------------------------------------------------------------------

local function getHumanoidRootPart(player)
    local character = player.Character
    if character then
        return character:FindFirstChild("HumanoidRootPart")
    end
    return nil
end

local function setPlayerBlockState(player, block)
    -- Intentionally keep pickup/held state implicit in observations.
    -- Agents can infer state from world changes and LastActionResult.
end

local function setupPlayer(player, shouldSpawnAtStart)
    local humanoid = nil
    local character = player.Character
    if character then
        humanoid = character:FindFirstChild("Humanoid")
    end

    if humanoid then
        humanoid.WalkSpeed = 16
        humanoid.JumpPower = 50
        -- humanoid.JumpPower = 5
    end

    if character then
        character:SetAttribute("ModelUrl", "asset://player.glb")

        local hrp = character:FindFirstChild("HumanoidRootPart")
        if hrp then
            hrp:SetAttribute("ModelYawOffsetDeg", 180)
            if shouldSpawnAtStart ~= false then
                hrp.Position = nextSpawn()
            end
        end
    end

    player:SetAttribute("LastActionResult", "Ready")
end

local function cleanupPlayer(player)
    local heldBlock = heldBlocksByPlayer[player]
    if heldBlock then
        heldBlocksByPlayer[player] = nil
        trackedBlocks[heldBlock] = nil
        rockImpactStates[heldBlock] = nil
        if heldBlock.Parent then
            heldBlock:Destroy()
        end
    end
end

local function resetPlayerToSpawn(player)
    local character = player.Character
    if not character then
        return
    end

    local hrp = character:FindFirstChild("HumanoidRootPart")
    local humanoid = character:FindFirstChild("Humanoid")
    if hrp then
        hrp.Position = nextSpawn()
        hrp.AssemblyLinearVelocity = Vector3.new(0, 0, 0)
        hrp.AssemblyAngularVelocity = Vector3.new(0, 0, 0)
    end
    if humanoid then
        humanoid:CancelMoveTo()
    end
end

local function releaseBlockReferences(block)
    for player, heldBlock in pairs(heldBlocksByPlayer) do
        if heldBlock == block then
            heldBlocksByPlayer[player] = nil
            setPlayerBlockState(player, nil)
            player:SetAttribute("LastActionResult", "ResetAfterFall")
        end
    end

    local i = 1
    while i <= #placingBlocks do
        if placingBlocks[i].block == block then
            table.remove(placingBlocks, i)
        else
            i = i + 1
        end
    end

    local thrownIndex = 1
    while thrownIndex <= #thrownBlocks do
        if thrownBlocks[thrownIndex].block == block then
            table.remove(thrownBlocks, thrownIndex)
        else
            thrownIndex = thrownIndex + 1
        end
    end
end

local function destroyBlock(block)
    if not block.Parent then
        return
    end
    releaseBlockReferences(block)
    rockImpactStates[block] = nil
    trackedBlocks[block] = nil
    block:Destroy()
end

local function spawnImpactCubes(origin, count)
    for i = 1, count do
        impactBlockCounter = impactBlockCounter + 1
        local angle = (i / count) * math.pi * 2
        local radius = 1.1 + 0.35 * ((i - 1) % 3)
        local spawnOffset = Vector3.new(math.cos(angle) * radius, 0.9 + 0.15 * ((i - 1) % 2), math.sin(angle) * radius)
        local cube = createBlock("ImpactBlock_" .. impactBlockCounter, origin + spawnOffset, "Slate")
        cube.AssemblyLinearVelocity = Vector3.new(
            math.cos(angle) * (2.5 + i * 0.2),
            4.5 + i * 0.25,
            math.sin(angle) * (2.5 + i * 0.2)
        )
        cube.AssemblyAngularVelocity = Vector3.new(0, 6 + i, 0)
    end
end

local function armRockImpact(rockPart)
    rockImpactStates[rockPart] = {
        ignoreUntil = os.clock() + ROCK_IMPACT_ARM_DELAY,
        lastImpactAt = -math.huge,
    }

    rockPart.Touched:Connect(function(otherPart)
        if not otherPart or not otherPart:IsA("BasePart") or otherPart == rockPart then
            return
        end

        local state = rockImpactStates[rockPart]
        if not state then
            return
        end

        local now = os.clock()
        if now < state.ignoreUntil or now - state.lastImpactAt < ROCK_IMPACT_COOLDOWN then
            return
        end

        local speed = rockPart.AssemblyLinearVelocity.Magnitude
        if speed < ROCK_MIN_IMPACT_SPEED then
            return
        end

        local impactEnergy = 0.5 * rockPart:GetMass() * speed * speed
        if impactEnergy < ROCK_MIN_IMPACT_ENERGY then
            return
        end

        state.lastImpactAt = now
        local cubeCount = math.clamp(
            math.floor(impactEnergy / ROCK_ENERGY_PER_CUBE),
            1,
            ROCK_MAX_IMPACT_CUBES
        )
        spawnImpactCubes(rockPart.Position, cubeCount)
    end)
end

armRockImpact(rock)

--------------------------------------------------------------------------------
-- INPUT HANDLING
--------------------------------------------------------------------------------

local function getHumanoid(player)
    local character = player.Character
    if character then
        return character:FindFirstChild("Humanoid")
    end
    return nil
end

local function findNearestBlock(targetPosition, maxDistance)
    local closestBlock = nil
    local closestDistance = maxDistance

    for _, inst in ipairs(Workspace:GetDescendants()) do
        if inst:IsA("Part") and inst:GetAttribute("IsPickupObject") then
            local distance = (inst.Position - targetPosition).Magnitude
            if distance <= closestDistance then
                closestBlock = inst
                closestDistance = distance
            end
        end
    end

    return closestBlock
end

local function normalizeOrNil(vector)
    local magnitude = vector.Magnitude
    if magnitude <= 0.001 then
        return nil
    end
    return vector / magnitude
end

local function canReach(player, worldPosition, maxDistance)
    local hrp = getHumanoidRootPart(player)
    if not hrp then
        return false
    end
    return (hrp.Position - worldPosition).Magnitude <= maxDistance
end

local function releaseHeldBlock(player)
    local block = heldBlocksByPlayer[player]
    if not block then
        return nil
    end

    heldBlocksByPlayer[player] = nil
    setPlayerBlockState(player, nil)
    return block
end

local function parsePosition(pos)
    if type(pos) ~= "table" then return nil end
    local x = tonumber(pos[1])
    local y = tonumber(pos[2])
    local z = tonumber(pos[3])
    if not x or not y or not z then return nil end
    if x ~= x or y ~= y or z ~= z then return nil end
    return Vector3.new(x, y, z)
end

local function pickupBlock(player, inputData)
    if heldBlocksByPlayer[player] then
        player:SetAttribute("LastActionResult", "PickupFailed:AlreadyHolding")
        return
    end

    if not inputData or not inputData.position then
        player:SetAttribute("LastActionResult", "PickupFailed:MissingPosition")
        return
    end

    local targetPosition = parsePosition(inputData.position)
    if not targetPosition then
        player:SetAttribute("LastActionResult", "PickupFailed:InvalidPosition")
        return
    end
    if not canReach(player, targetPosition, PICKUP_RANGE) then
        player:SetAttribute("LastActionResult", "PickupFailed:OutOfRange")
        return
    end

    local block = findNearestBlock(targetPosition, 1.5)
    if not block then
        player:SetAttribute("LastActionResult", "PickupFailed:NoBlock")
        return
    end

    heldBlocksByPlayer[player] = block
    block.Anchored = false
    block.AssemblyLinearVelocity = Vector3.new(0, 0, 0)
    block.AssemblyAngularVelocity = Vector3.new(0, 0, 0)
    block.CanCollide = false
    setPlayerBlockState(player, block)

    local impactState = rockImpactStates[block]
    if impactState then
        impactState.ignoreUntil = os.clock() + 0.25
    end

    player:SetAttribute("LastActionResult", "PickupSuccess")
end

local function parseRotationDegrees(rotation)
    if rotation == nil then
        return nil
    end
    if type(rotation) == "number" then
        if rotation ~= rotation then
            return nil
        end
        return 0, tonumber(rotation), 0
    end
    if type(rotation) ~= "table" then
        return nil
    end

    local pitch = tonumber(rotation.pitch or rotation.x or rotation[1] or 0)
    local yaw = tonumber(rotation.yaw or rotation.y or rotation[2] or 0)
    local roll = tonumber(rotation.roll or rotation.z or rotation[3] or 0)
    if not pitch or not yaw or not roll then
        return nil
    end
    if pitch ~= pitch or yaw ~= yaw or roll ~= roll then
        return nil
    end
    return pitch, yaw, roll
end

local function getCurrentRotationCFrame(object)
    local pitch, yaw, roll = object.CFrame:ToOrientation()
    return CFrame.fromOrientation(pitch, yaw, roll)
end

local function getTargetPlacementCFrame(object, targetPosition, rotation)
    local rotationCFrame = getCurrentRotationCFrame(object)
    if rotation ~= nil then
        local pitch, yaw, roll = parseRotationDegrees(rotation)
        if pitch == nil then
            return nil
        end
        rotationCFrame = CFrame.fromOrientation(math.rad(pitch), math.rad(yaw), math.rad(roll))
    end
    return CFrame.new(targetPosition) * rotationCFrame
end

local function positionOccupied(player, targetCFrame, object)
    local params = OverlapParams.new()
    params.FilterType = Enum.RaycastFilterType.Exclude
    params.FilterDescendantsInstances = { heldBlocksByPlayer[player] }

    local probe = Instance.new("Part")
    probe.Size = object.Size
    probe.CFrame = targetCFrame
    probe.Shape = object.Shape

    local hits = Workspace:GetPartsInPart(probe, params)
    probe:Destroy()

    for _, hit in ipairs(hits) do
        if hit:IsA("Part") then
            return true
        end
    end

    return false
end

local function placeBlock(player, inputData)
    local block = heldBlocksByPlayer[player]
    if not block then
        player:SetAttribute("LastActionResult", "PlaceFailed:EmptyHands")
        return
    end

    if not inputData or not inputData.position then
        player:SetAttribute("LastActionResult", "PlaceFailed:MissingPosition")
        return
    end

    local targetPosition = parsePosition(inputData.position)
    if not targetPosition then
        player:SetAttribute("LastActionResult", "PlaceFailed:InvalidPosition")
        return
    end
    if not canReach(player, targetPosition, PLACE_RANGE) then
        player:SetAttribute("LastActionResult", "PlaceFailed:OutOfRange")
        return
    end

    local lenientItem = block.Name == "SunderlandAFCFlag" or block.Name == "Remote"
    if block.Name == "SunderlandAFCFlag" then
        -- the flag always stands upright with its foot at or above the ground
        targetPosition = Vector3.new(targetPosition.X, math.max(targetPosition.Y, block.Size.Y * 0.5), targetPosition.Z)
        inputData = { position = inputData.position, rotation = { yaw = 0, pitch = 0, roll = 0 } }
    end

    local targetCFrame = getTargetPlacementCFrame(block, targetPosition, inputData.rotation)
    if not targetCFrame then
        player:SetAttribute("LastActionResult", "PlaceFailed:InvalidRotation")
        return
    end

    if not lenientItem and positionOccupied(player, targetCFrame, block) then
        player:SetAttribute("LastActionResult", "PlaceFailed:Occupied")
        return
    end

    local startCFrame = block.CFrame
    block.Anchored = true
    block.CanCollide = false
    releaseHeldBlock(player)

    table.insert(placingBlocks, {
        block = block,
        startCFrame = startCFrame,
        targetCFrame = targetCFrame,
        elapsed = 0,
        duration = 0.3,
        player = player,
    })

    player:SetAttribute("LastActionResult", "PlaceSuccess")
end

local function clamp(value, minValue, maxValue)
    return math.max(minValue, math.min(maxValue, value))
end

local function getThrowDirection(inputData)
    if not inputData or not inputData.direction then
        return nil
    end

    local direction = parsePosition(inputData.direction)
    if not direction then
        return nil
    end
    return normalizeOrNil(direction)
end

local function getThrowSpeed(inputData)
    if not inputData or inputData.speed == nil then
        return clamp(THROW_SPEED, MIN_THROW_SPEED, MAX_THROW_SPEED)
    end

    return clamp(tonumber(inputData.speed) or THROW_SPEED, MIN_THROW_SPEED, MAX_THROW_SPEED)
end

local function throwBlock(player, inputData)
    local hrp = getHumanoidRootPart(player)
    local block = heldBlocksByPlayer[player]
    if not hrp or not block then
        player:SetAttribute("LastActionResult", "ThrowFailed:EmptyHands")
        return
    end

    if not inputData or not inputData.direction then
        player:SetAttribute("LastActionResult", "ThrowFailed:MissingDirection")
        return
    end

    local throwDirection = getThrowDirection(inputData)
    if not throwDirection then
        player:SetAttribute("LastActionResult", "ThrowFailed:InvalidDirection")
        return
    end

    local throwSpeed = getThrowSpeed(inputData)

    local blockToThrow = releaseHeldBlock(player)
    if not blockToThrow then
        player:SetAttribute("LastActionResult", "ThrowFailed:EmptyHands")
        return
    end

    blockToThrow.Anchored = false
    blockToThrow.CanCollide = false
    blockToThrow.Position = hrp.Position
        + Vector3.new(0, THROW_SPAWN_OFFSET_Y, 0)
        + throwDirection * THROW_FORWARD_OFFSET
    blockToThrow.AssemblyLinearVelocity = throwDirection * throwSpeed
        + Vector3.new(0, THROW_UPWARD_SPEED, 0)
        + hrp.AssemblyLinearVelocity * THROW_CARRY_VELOCITY_FACTOR
    blockToThrow.AssemblyAngularVelocity = Vector3.new(0, 8, 0)
    blockToThrow:SetNetworkOwner(nil)

    local impactState = rockImpactStates[blockToThrow]
    if impactState then
        impactState.ignoreUntil = os.clock() + THROW_COLLISION_GRACE_PERIOD
    end

    table.insert(thrownBlocks, {
        block = blockToThrow,
        elapsed = 0,
        duration = THROW_COLLISION_GRACE_PERIOD,
    })

    player:SetAttribute("LastActionResult", "ThrowSuccess")
end


--------------------------------------------------------------------------------
-- LAKE WORLD EXTENSIONS: lake with fish, fishing rod, book, and landscaping
--------------------------------------------------------------------------------

local LAKE_RADIUS = 12
local WATER_COLOR = Color3.fromRGB(40, 130, 210)
local CELL = 2
local MAX_HEIGHT = 14
local MAX_EARTH_PARTS = 1500
local MAX_TREES = 150
local LAND_RANGE = 10
local ISLAND_LIMIT = 76

local lake = Instance.new("Part")
lake.Name = "Lake"
lake.Shape = Enum.PartType.Cylinder
lake.Size = Vector3.new(LAKE_RADIUS * 2, 0.9, LAKE_RADIUS * 2)
lake.Position = Vector3.new(0, 0.45, 0)
lake.Anchored = true
lake.CanCollide = false
lake.Color = WATER_COLOR
lake.Material = Enum.Material.Glass
lake.Transparency = 0.35
lake:SetAttribute("RenderRole", "Water")
lake.Parent = Workspace

local fishList = {}
for i = 1, 10 do
    local f = Instance.new("Part")
    f.Name = "Fish_" .. i
    f.Size = Vector3.new(1.4, 0.5, 0.5)
    f.Anchored = true
    f.CanCollide = false
    f.Color = Color3.fromRGB(255, 140, 40)
    f:SetAttribute("RenderRole", "Fish")
    f.Position = Vector3.new(0, 1.0, 0)
    f.Parent = Workspace
    fishList[i] = {
        part = f,
        r = 2.5 + ((i * 37) % 80) / 10,
        speed = 0.18 + ((i * 13) % 10) / 45,
        phase = i * 0.9,
        dir = (i % 2 == 0) and 1 or -1,
        hiddenUntil = 0,
    }
end

local function makePickup(name, size, position, color, role)
    local part = Instance.new("Part")
    part.Name = name
    part.Size = size
    part.Position = position
    part.Anchored = false
    part.Color = color
    part.Material = Enum.Material.Plastic
    part.CustomPhysicalProperties = blockPhysics
    setPickupMetadata(part, "Slate", role)
    part.Parent = Workspace
    trackedBlocks[part] = true
    return part
end

makePickup("FishingRod", Vector3.new(0.25, 0.25, 3.6), Vector3.new(42, 0.5, 46), Color3.fromRGB(150, 100, 50), "FishingRod")
makePickup("Book", Vector3.new(1.1, 0.2, 0.85), Vector3.new(-44, 0.4, -46), Color3.fromRGB(50, 70, 150), "Book")
local football = makePickup("Football", Vector3.new(2, 2, 2), Vector3.new(-24, 1.5, 8), Color3.fromRGB(245, 245, 245), "Football")
football.Shape = Enum.PartType.Ball

--------------------------------------------------------------------------------
-- EXTRAS: a Sunderland-coloured flag you can carry and plant, and a TV with a remote control
--------------------------------------------------------------------------------

local function makeFixed(name, size, pos, color, role)
    local part = Instance.new("Part")
    part.Name = name
    part.Size = size
    part.Position = pos
    part.Anchored = true
    part.CanCollide = true
    part.Color = color
    part.Material = Enum.Material.SmoothPlastic
    if role then
        part:SetAttribute("RenderRole", role)
    end
    part.Parent = Workspace
    return part
end

-- The flag stands planted in the north-west corner. It can be picked up, carried, and planted somewhere else.
local flag = makePickup("SunderlandAFCFlag", Vector3.new(0.4, 4.4, 2.4), Vector3.new(-44, 2.2, 44), Color3.fromRGB(215, 30, 40), "Flag")
flag.Anchored = true
flag.CanCollide = false

-- The TV stands in the south-east corner. Its screen only lights up when the remote control is put down next to it.
local TV_X, TV_Z = 40, -44
makeFixed("TVStand_top_surface_at_height_1.4_free_shelf_in_front_of_TV_place_items_at_y_1.55_z_-43", Vector3.new(1.4, 1.4, 2.0), Vector3.new(TV_X, 0.7, TV_Z + 0.5), Color3.fromRGB(60, 60, 66))
local tvBody = makeFixed("TV", Vector3.new(4.2, 2.6, 0.7), Vector3.new(TV_X, 2.7, TV_Z), Color3.fromRGB(25, 25, 30))
local PANEL_HOME = Vector3.new(TV_X, -40, TV_Z)
local PANEL_ON = Vector3.new(TV_X, 2.7, TV_Z + 0.42)
local tvPanel = makeFixed("TVPanel", Vector3.new(3.7, 2.1, 0.08), PANEL_HOME, Color3.fromRGB(20, 30, 50), "TVScreen")
tvPanel.CanCollide = false
local tvOnUntil = 0
local TV_MESSAGE = "Now playing: Paradise City by Guns N' Roses"
local TV_ON_SECONDS = 180

makePickup("Remote", Vector3.new(0.7, 0.25, 1.5), Vector3.new(-58, 0.5, 6), Color3.fromRGB(30, 30, 34), "Remote")

local function tvTurnOn(player)
    tvOnUntil = os.clock() + TV_ON_SECONDS
    tvPanel.Position = PANEL_ON
    tvPanel.Name = "TVScreen_showing_Now_playing_Paradise_City_by_Guns_N_Roses"
    if player then
        player:SetAttribute("LastActionResult", "PlaceSuccess:The TV screen flickers on and shows: " .. TV_MESSAGE)
    end
end

local bookPages = {
    "Page 1: A small book with a blue cover. The first lines are about a lake and a quiet morning.",
    "Page 2: The next pages describe the water, the light and the long walk between the corners of the island.",
    "Page 3: Someone has drawn a rough map of the island in the margin. The map stops at the edges.",
    "Page 4: The last page is blank.",
}
local pageByPlayer = {}
local fishCaught = {}

local earthHeight = {}   -- key -> number of earth blocks stacked
local earthStack = {}    -- key -> list of parts
local pondTiles = {}     -- key -> part
local trees = {}         -- list of {pos, parts}
local earthPartCount = 0

local function cellOf(pos)
    local gx = math.floor(pos.X / CELL) * CELL + CELL / 2
    local gz = math.floor(pos.Z / CELL) * CELL + CELL / 2
    return gx, gz, gx .. "_" .. gz
end

local function inLake(x, z, margin)
    return math.sqrt(x * x + z * z) <= LAKE_RADIUS + (margin or 0)
end

local function inWater(x, z)
    if inLake(x, z, 0) then return true end
    local _, _, key = cellOf(Vector3.new(x, 0, z))
    return pondTiles[key] ~= nil
end

local function heldName(player)
    local b = heldBlocksByPlayer[player]
    return b and b.Name or nil
end

local function fishAction(player)
    if heldName(player) ~= "FishingRod" then
        player:SetAttribute("LastActionResult", "FishFailed:NeedFishingRod")
        return
    end
    local hrp = getHumanoidRootPart(player)
    local p = hrp.Position
    local nearWater = inLake(p.X, p.Z, 5)
    if not nearWater then
        for _, tile in pairs(pondTiles) do
            if (tile.Position - p).Magnitude < 7 then nearWater = true break end
        end
    end
    if not nearWater then
        player:SetAttribute("LastActionResult", "FishFailed:NotNearWater")
        return
    end
    local now = os.clock()
    local available = {}
    for _, f in ipairs(fishList) do
        if now >= f.hiddenUntil then table.insert(available, f) end
    end
    if #available == 0 or math.random() > 0.45 then
        player:SetAttribute("LastActionResult", "FishingNothing:Nothing bit this time")
        return
    end
    local f = available[math.random(1, #available)]
    f.hiddenUntil = now + 45
    f.part.Transparency = 1
    fishCaught[player] = (fishCaught[player] or 0) + 1
    player:SetAttribute("FishCaught", fishCaught[player])
    player:SetAttribute("LastActionResult", "FishCaught:You caught a fish. Total caught: " .. fishCaught[player])
end

local function readAction(player)
    if heldName(player) ~= "Book" then
        player:SetAttribute("LastActionResult", "ReadFailed:NeedBook")
        return
    end
    local n = (pageByPlayer[player] or 0) % #bookPages + 1
    pageByPlayer[player] = n
    player:SetAttribute("LastActionResult", "ReadBook:" .. bookPages[n])
end

local function landTarget(player, inputData, tag)
    if not inputData or not inputData.position then
        player:SetAttribute("LastActionResult", tag .. "Failed:MissingPosition")
        return nil
    end
    local pos = parsePosition(inputData.position)
    if not pos then
        player:SetAttribute("LastActionResult", tag .. "Failed:InvalidPosition")
        return nil
    end
    if not canReach(player, pos, LAND_RANGE) then
        player:SetAttribute("LastActionResult", tag .. "Failed:OutOfRange")
        return nil
    end
    if math.abs(pos.X) > ISLAND_LIMIT or math.abs(pos.Z) > ISLAND_LIMIT then
        player:SetAttribute("LastActionResult", tag .. "Failed:OffIsland")
        return nil
    end
    return pos
end

local function raiseAction(player, inputData)
    local pos = landTarget(player, inputData, "Raise")
    if not pos then return end
    local gx, gz, key = cellOf(pos)
    if inLake(gx, gz, 1) then
        player:SetAttribute("LastActionResult", "RaiseFailed:InLake")
        return
    end
    if pondTiles[key] then
        pondTiles[key]:Destroy()
        pondTiles[key] = nil
        player:SetAttribute("LastActionResult", "FilledPond")
        return
    end
    local h = earthHeight[key] or 0
    if h >= MAX_HEIGHT then
        player:SetAttribute("LastActionResult", "RaiseFailed:MaxHeight")
        return
    end
    if earthPartCount >= MAX_EARTH_PARTS then
        player:SetAttribute("LastActionResult", "RaiseFailed:WorldLimit")
        return
    end
    local part = Instance.new("Part")
    part.Name = "Earth_" .. key .. "_" .. (h + 1)
    part.Size = Vector3.new(CELL, 1, CELL)
    part.Position = Vector3.new(gx, h + 0.5, gz)
    part.Anchored = true
    part.Color = Color3.fromRGB(139, 110, 70)
    part.Material = Enum.Material.Plastic
    part:SetAttribute("RenderRole", "Mesa")
    part.Parent = Workspace
    earthHeight[key] = h + 1
    earthStack[key] = earthStack[key] or {}
    table.insert(earthStack[key], part)
    earthPartCount = earthPartCount + 1
    player:SetAttribute("LastActionResult", "RaiseSuccess:Ground there is now " .. (h + 1) .. " high")
end

local function digAction(player, inputData)
    local pos = landTarget(player, inputData, "Dig")
    if not pos then return end
    local gx, gz, key = cellOf(pos)
    local h = earthHeight[key] or 0
    if h > 0 then
        local stack = earthStack[key]
        local top = table.remove(stack)
        if top then top:Destroy() end
        earthHeight[key] = h - 1
        earthPartCount = earthPartCount - 1
        player:SetAttribute("LastActionResult", "DigSuccess:Removed earth, ground there is now " .. (h - 1) .. " high")
        return
    end
    if inLake(gx, gz, 1) or pondTiles[key] then
        player:SetAttribute("LastActionResult", "DigFailed:AlreadyWater")
        return
    end
    local tile = Instance.new("Part")
    tile.Name = "Pond_" .. key
    tile.Shape = Enum.PartType.Cylinder
    tile.Size = Vector3.new(CELL, 0.9, CELL)
    tile.Position = Vector3.new(gx, 0.45, gz)
    tile.Anchored = true
    tile.CanCollide = false
    tile.Color = WATER_COLOR
    tile.Material = Enum.Material.Glass
    tile.Transparency = 0.35
    tile:SetAttribute("RenderRole", "Water")
    tile.Parent = Workspace
    pondTiles[key] = tile
    player:SetAttribute("LastActionResult", "DigSuccess:Dug a pond tile. Water now stands there")
end

local function plantAction(player, inputData)
    local pos = landTarget(player, inputData, "Plant")
    if not pos then return end
    local gx, gz, key = cellOf(pos)
    if inWater(pos.X, pos.Z) then
        player:SetAttribute("LastActionResult", "PlantFailed:InWater")
        return
    end
    if #trees >= MAX_TREES then
        player:SetAttribute("LastActionResult", "PlantFailed:WorldLimit")
        return
    end
    for _, t in ipairs(trees) do
        if (t.pos - Vector3.new(pos.X, 0, pos.Z)).Magnitude < 1.8 then
            player:SetAttribute("LastActionResult", "PlantFailed:TooCloseToAnotherTree")
            return
        end
    end
    local base = earthHeight[key] or 0
    local n = #trees + 1
    local trunk = Instance.new("Part")
    trunk.Name = "TreeTrunk_" .. n
    trunk.Shape = Enum.PartType.Cylinder
    trunk.Size = Vector3.new(0.6, 2, 0.6)
    trunk.Position = Vector3.new(pos.X, base + 1, pos.Z)
    trunk.Anchored = true
    trunk.Color = Color3.fromRGB(110, 75, 40)
    trunk.Material = Enum.Material.Plastic
    trunk:SetAttribute("RenderRole", "Tree")
    trunk.Parent = Workspace
    local leaves = Instance.new("Part")
    leaves.Name = "TreeLeaves_" .. n
    leaves.Shape = Enum.PartType.Ball
    leaves.Size = Vector3.new(2.4, 2.4, 2.4)
    leaves.Position = Vector3.new(pos.X, base + 2.9, pos.Z)
    leaves.Anchored = true
    leaves.CanCollide = false
    leaves.Color = Color3.fromRGB(50, 150, 60)
    leaves.Material = Enum.Material.Plastic
    leaves:SetAttribute("RenderRole", "Tree")
    leaves.Parent = Workspace
    table.insert(trees, { pos = Vector3.new(pos.X, 0, pos.Z), parts = { trunk, leaves } })
    player:SetAttribute("LastActionResult", "PlantSuccess:Planted a tree. Trees in the world: " .. #trees)
end

local lakeClock = 0
RunService.Heartbeat:Connect(function(dt)
    lakeClock = lakeClock + dt
    local now = os.clock()
    for _, f in ipairs(fishList) do
        if now >= f.hiddenUntil then
            if f.part.Transparency > 0 then f.part.Transparency = 0 end
            local a = f.phase + f.dir * lakeClock * f.speed
            local pos = Vector3.new(math.cos(a) * f.r, 1.0, math.sin(a) * f.r)
            f.part.CFrame = CFrame.new(pos) * CFrame.Angles(0, -a - f.dir * math.pi / 2, 0)
        end
    end
    for _, player in ipairs(Players:GetPlayers()) do
        local hrp = getHumanoidRootPart(player)
        local humanoid = getHumanoid(player)
        if hrp and humanoid then
            local wet = inWater(hrp.Position.X, hrp.Position.Z)
            if wet then humanoid.WalkSpeed = 8 else humanoid.WalkSpeed = 16 end
            player:SetAttribute("InWater", wet)
        end
    end
end)

if AgentInputService then
    AgentInputService.InputReceived:Connect(function(player, inputType, inputData)
        local humanoid = getHumanoid(player)
        if not humanoid then return end

        if inputType == "MoveTo" and inputData and inputData.position then
            local targetPosition = parsePosition(inputData.position)
            if not targetPosition then
                player:SetAttribute("LastActionResult", "MoveToFailed:InvalidPosition")
                return
            end
            humanoid:MoveTo(targetPosition)
        elseif inputType == "Stop" then
            humanoid:CancelMoveTo()
        elseif inputType == "Jump" then
            humanoid.Jump = true
        elseif inputType == "Pickup" then
            pickupBlock(player, inputData)
        elseif inputType == "Place" then
            placeBlock(player, inputData)
        elseif inputType == "Throw" then
            throwBlock(player, inputData)
        elseif inputType == "Fish" then
            fishAction(player)
        elseif inputType == "Read" then
            readAction(player)
        elseif inputType == "Raise" then
            raiseAction(player, inputData)
        elseif inputType == "Dig" then
            digAction(player, inputData)
        elseif inputType == "Plant" then
            plantAction(player, inputData)
        else
            player:SetAttribute("LastActionResult", "InvalidAction")
        end
    end)
end


-- Falling rules: items that fall off the island come back somewhere else on it;
-- residents who fall are put back at the spot where they went over the edge.
local FALL_Y = -25
local clockT = 0
local posHist = {}

local function respawnItem(block)
    local fx, fz = block.Position.X, block.Position.Z
    local x, z = 30, -30
    for _ = 1, 40 do
        local tx = math.random(-44, 40)
        local tz = math.random(-44, 44)
        local dl = math.sqrt(tx * tx + tz * tz)
        local df = math.sqrt((tx - fx) * (tx - fx) + (tz - fz) * (tz - fz))
        if dl > LAKE_RADIUS + 4 and df > 20 then
            x, z = tx, tz
            break
        end
    end
    block.Position = Vector3.new(x, 4, z)
    block.AssemblyLinearVelocity = Vector3.new(0, 0, 0)
    block.AssemblyAngularVelocity = Vector3.new(0, 0, 0)
end

--------------------------------------------------------------------------------
-- MAIN LOOP
--------------------------------------------------------------------------------

RunService.Heartbeat:Connect(function(dt)
    clockT = clockT + dt
    if tvOnUntil > 0 and os.clock() > tvOnUntil then
        tvOnUntil = 0
        tvPanel.Position = PANEL_HOME
        tvPanel.Name = "TVPanel"
    end
    for _, player in ipairs(Players:GetPlayers()) do
        local hrp = getHumanoidRootPart(player)
        if hrp then
            local hist = posHist[player]
            if not hist then
                hist = {}
                posHist[player] = hist
            end
            if hrp.Position.Y > FALL_Y then
                local last = hist[#hist]
                -- safety: a resident cannot legitimately move more than a few studs in 0.1 s on the ground.
                -- If the physics engine flings one (two bodies pushed into each other), put them back where they were.
                if last and clockT - last.t < 0.6 then
                    local dx = hrp.Position.X - last.p.X
                    local dz = hrp.Position.Z - last.p.Z
                    if math.sqrt(dx * dx + dz * dz) > 6 and hrp.Position.Y < 8 then
                        hrp.Position = last.p
                        hrp.AssemblyLinearVelocity = Vector3.new(0, 0, 0)
                        hrp.AssemblyAngularVelocity = Vector3.new(0, 0, 0)
                        last = hist[#hist]
                    end
                end
                if not last or clockT - last.t >= 0.1 then
                    table.insert(hist, { t = clockT, p = hrp.Position })
                    while #hist > 0 and clockT - hist[1].t > 4 do
                        table.remove(hist, 1)
                    end
                end
            else
                -- fell off the island: put them back where they went over the edge
                local back = nil
                for i = #hist, 1, -1 do
                    if hist[i].p.Y >= 1.5 then
                        back = hist[i].p
                        break
                    end
                end
                if back then
                    local inward = Vector3.new(-back.X, 0, -back.Z)
                    if inward.Magnitude > 0.01 then
                        inward = inward.Unit * 3
                    end
                    hrp.Position = Vector3.new(back.X + inward.X, back.Y + 1.5, back.Z + inward.Z)
                    hrp.AssemblyLinearVelocity = Vector3.new(0, 0, 0)
                    hrp.AssemblyAngularVelocity = Vector3.new(0, 0, 0)
                    local humanoid = getHumanoid and getHumanoid(player) or nil
                    if humanoid then humanoid:CancelMoveTo() end
                else
                    resetPlayerToSpawn(player)
                end
                posHist[player] = {}
                player:SetAttribute("LastActionResult", "ResetAfterFall")
            end
        end
    end

    -- Update held blocks
    for player, heldBlock in pairs(heldBlocksByPlayer) do
        local hrp = getHumanoidRootPart(player)
        if hrp and heldBlock then
            heldBlock.Position = hrp.Position + HOLD_OFFSET
            heldBlock.AssemblyLinearVelocity = Vector3.new(0, 0, 0)
            heldBlock.AssemblyAngularVelocity = Vector3.new(0, 0, 0)
        end
    end

    -- Animate placing blocks
    local i = 1
    while i <= #placingBlocks do
        local p = placingBlocks[i]
        p.elapsed = p.elapsed + dt
        local alpha = math.min(p.elapsed / p.duration, 1)
        -- Smooth ease-out
        local t = 1 - (1 - alpha) * (1 - alpha)
        p.block.CFrame = p.startCFrame:Lerp(p.targetCFrame, t)

        if alpha >= 1 then
            p.block.Anchored = false
            p.block.CanCollide = true
            setPickupMetadata(
                p.block,
                p.block:GetAttribute("ItemColorName"),
                p.block:GetAttribute("RenderRole")
            )
            local impactState = rockImpactStates[p.block]
            if impactState then
                impactState.ignoreUntil = os.clock() + 0.15
            end
            if p.block.Name == "SunderlandAFCFlag" then
                p.block.Anchored = true
                p.block.CanCollide = false
            elseif p.block.Name == "Remote" and (p.block.Position - tvBody.Position).Magnitude < 9 then
                tvTurnOn(p.player)
            end
            table.remove(placingBlocks, i)
        else
            i = i + 1
        end
    end

    local thrownIndex = 1
    while thrownIndex <= #thrownBlocks do
        local thrown = thrownBlocks[thrownIndex]
        if not thrown.block.Parent then
            table.remove(thrownBlocks, thrownIndex)
        else
            thrown.elapsed = thrown.elapsed + dt
            if thrown.elapsed >= thrown.duration then
                thrown.block.CanCollide = true
                table.remove(thrownBlocks, thrownIndex)
            else
                thrownIndex = thrownIndex + 1
            end
        end
    end

    for block, _ in pairs(trackedBlocks) do
        if not block.Parent then
            trackedBlocks[block] = nil
            rockImpactStates[block] = nil
        elseif block.Position.Y < FALL_Y then
            local held = false
            for _, hb in pairs(heldBlocksByPlayer) do
                if hb == block then held = true end
            end
            if not held then
                respawnItem(block)
            end
        end
    end
end)

--------------------------------------------------------------------------------
-- INITIALIZATION
--------------------------------------------------------------------------------

Players.PlayerAdded:Connect(function(player)
    setupPlayer(player, true)
end)
Players.PlayerRemoving:Connect(cleanupPlayer)

for _, player in ipairs(Players:GetPlayers()) do
    setupPlayer(player, false)
end

print("=== Lake World ===")
