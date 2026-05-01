-- HerdingCats.lua
-- Converted from Python/Pygame project to a single Lua LOVE2D script.

local LAYER_BACKGROUND = -100
local LAYER_LEG        = 0
local LAYER_BODY       = 5
local LAYER_DECOR      = 6
local LAYER_EYE        = 10
local LAYER_UI         = 100

local width, height = 800, 600
local center = { x = width / 2, y = height / 2 }
local debug_mode = false

local COLORS = {
    black  = {0, 0, 0},
    white  = {255, 255, 255},
    pink   = {255, 105, 180},
    green  = {0, 255, 0},
    red    = {255, 0, 0},
    yellow = {255, 255, 0},
}

local function colorValue(color)
    if type(color) == "table" then
        return color
    end
    return COLORS[color] or COLORS.black
end

local function setColor(color)
    local c = colorValue(color)
    love.graphics.setColor(c[1] / 255, c[2] / 255, c[3] / 255)
end

local function clamp(value, minValue, maxValue)
    if value < minValue then return minValue end
    if value > maxValue then return maxValue end
    return value
end

local Vec = {}
Vec.__index = Vec

function Vec.new(x, y)
    return setmetatable({x = x or 0, y = y or 0}, Vec)
end

function Vec:copy()
    return Vec.new(self.x, self.y)
end

function Vec.__add(a, b)
    return Vec.new(a.x + b.x, a.y + b.y)
end

function Vec.__sub(a, b)
    return Vec.new(a.x - b.x, a.y - b.y)
end

function Vec.__mul(a, b)
    if type(a) == "number" then
        return Vec.new(a * b.x, a * b.y)
    end
    if type(b) == "number" then
        return Vec.new(a.x * b, a.y * b)
    end
    return Vec.new(a.x * b.x, a.y * b.y)
end

function Vec.__div(a, b)
    return Vec.new(a.x / b, a.y / b)
end

function Vec:dot(other)
    return self.x * other.x + self.y * other.y
end

function Vec:magnitude()
    return math.sqrt(self.x * self.x + self.y * self.y)
end

function Vec:normalize()
    local m = self:magnitude()
    if m == 0 then
        return Vec.new(0, 0)
    end
    return self / m
end

function Vec:rotate(deg)
    local rad = math.rad(deg)
    local c = math.cos(rad)
    local s = math.sin(rad)
    return Vec.new(self.x * c - self.y * s, self.x * s + self.y * c)
end

function Vec:angleTo(other)
    local a1 = math.atan2(self.y, self.x)
    local a2 = math.atan2(other.y, other.x)
    local result = math.deg(a2 - a1)
    if result > 180 then
        result = result - 360
    elseif result < -180 then
        result = result + 360
    end
    return result
end

function Vec:lerp(target, t)
    return self + (target - self) * t
end

function Vec.__tostring(v)
    return string.format("(%.2f, %.2f)", v.x, v.y)
end

local ihat = Vec.new(1, 0)
local jhat = Vec.new(0, 1)

local function norm(v)
    return v:normalize()
end

local function angleBetween(a, b)
    if a:magnitude() == 0 or b:magnitude() == 0 then
        return 0
    end
    local phi = a:angleTo(ihat)
    local a_prime = a:rotate(phi)
    local b_prime = b:rotate(phi)
    return a_prime:angleTo(b_prime)
end

local Rect = {}
Rect.__index = Rect

function Rect.new(x, y, w, h)
    return setmetatable({x = x or 0, y = y or 0, w = w or 0, h = h or 0}, Rect)
end

function Rect:update(selfx, selfy, selfw, selfh)
    self.x, self.y, self.w, self.h = selfx, selfy, selfw, selfh
end

function Rect:inflate_ip(dx, dy)
    self.x = self.x - dx / 2
    self.y = self.y - dy / 2
    self.w = self.w + dx
    self.h = self.h + dy
end

function Rect:colliderect(other)
    return not (self.x + self.w < other.x or other.x + other.w < self.x or self.y + self.h < other.y or other.y + other.h < self.y)
end

local function tableRemoveValue(tbl, value)
    for i = #tbl, 1, -1 do
        if tbl[i] == value then
            table.remove(tbl, i)
            return true
        end
    end
    return false
end

local function tableContains(tbl, value)
    for _, v in ipairs(tbl) do
        if v == value then
            return true
        end
    end
    return false
end

local World = {}
World.__index = World

function World.new()
    return setmetatable({creatures = {}, drawables = {}, colisions = true}, World)
end

function World:find_center()
    center = Vec.new(width / 2, height / 2)
end

function World:add(creature)
    creature.world = self
    table.insert(self.creatures, creature)
    self:register_drawable(creature)
    creature:register_drawables()
end

function World:remove(creature)
    tableRemoveValue(self.creatures, creature)
    tableRemoveValue(self.drawables, creature)
    for _, seg in ipairs(creature.segments) do
        for _, decor in ipairs(seg.decorations) do
            tableRemoveValue(self.drawables, decor)
        end
    end
end

function World:register_drawable(obj)
    table.insert(self.drawables, obj)
end

function World:update()
    for _, creature in ipairs(self.creatures) do
        creature:update()
    end
end

function World:draw()
    table.sort(self.drawables, function(a, b)
        return a.z_index < b.z_index
    end)
    for _, obj in ipairs(self.drawables) do
        if obj.draw then
            obj:draw()
        end
    end
end

local Decor = {}
Decor.__index = Decor

function Decor.new(screen, parent, offset, color)
    local self = setmetatable({}, Decor)
    self.z_index = LAYER_DECOR
    self.screen = screen
    self.color = color or COLORS.black
    self.parent = parent
    self.body = parent.body
    self.offset = offset:copy()
    self.pos = parent.pos + self.offset
    self.angle = jhat:angleTo(parent.direction)
    return self
end

function Decor:update()
    self.ihat = norm(self.parent.direction)
    self.jhat = self.ihat:rotate(-90)
    self.angle = self.jhat:angleTo(self.parent.direction)
    self.pos = self.parent.pos + self.offset:rotate(self.angle)
    if debug_mode then
        self:_debug_draw()
    end
end

function Decor:to_local(vec2)
    local rel = vec2 - self.parent.pos
    return Vec.new(rel:dot(self.ihat), rel:dot(self.jhat))
end

function Decor:to_world(vec2)
    local rel = Vec.new(vec2:dot(self.ihat), vec2:dot(self.jhat))
    return self.parent.pos + rel
end

function Decor:draw()
    setColor('pink')
    love.graphics.circle('line', self.pos.x, self.pos.y, 20)
end

function Decor:_debug_draw()
    setColor('pink')
    love.graphics.circle('fill', self.pos.x, self.pos.y, 2)
end

local Eye = setmetatable({}, {__index = Decor})
Eye.__index = Eye

function Eye.new(screen, parent, offset, size, color)
    local self = Decor.new(screen, parent, offset, color)
    setmetatable(self, Eye)
    self.z_index = LAYER_EYE
    self.size = size
    return self
end

function Eye:draw()
    love.graphics.setColor(1, 1, 1)
    love.graphics.circle('fill', self.pos.x, self.pos.y, self.size)
    setColor(self.color)
    local pupil = self.pos + self.body.head.direction * (self.size / 2)
    love.graphics.circle('fill', pupil.x, pupil.y, self.size / 2)
end

local FABRIK = {}
FABRIK.__index = FABRIK

function FABRIK.new(anchor, target, shape, scale)
    local self = setmetatable({}, FABRIK)
    self.anchor = anchor:copy()
    self.target = target:copy()
    self.lengths = {}
    for _, value in ipairs(shape.lengths or {10, 10, 10}) do
        table.insert(self.lengths, value * (scale ^ 0.5))
    end
    self.segments = {self.anchor:copy()}
    for _, L in ipairs(self.lengths) do
        table.insert(self.segments, self.segments[#self.segments] + ihat * L)
    end
    self.num_segments = #self.segments
    return self
end

function FABRIK:update(num_iterations)
    num_iterations = num_iterations or 3
    for _ = 1, num_iterations do
        self.segments[#self.segments] = self.target:copy()
        for i = #self.lengths, 1, -1 do
            local dir_vec = norm(self.segments[i] - self.segments[i + 1])
            self.segments[i] = self.segments[i + 1] + dir_vec * self.lengths[i]
        end
        self.segments[1] = self.anchor:copy()
        for i = 1, #self.lengths do
            local dir_vec = norm(self.segments[i + 1] - self.segments[i])
            self.segments[i + 1] = self.segments[i] + dir_vec * self.lengths[i]
        end
    end
end

local Leg = setmetatable({}, {__index = Decor})
Leg.__index = Leg

function Leg.new(screen, parent, offset, color, target, shape, scale)
    local self = Decor.new(screen, parent, offset, color)
    setmetatable(self, Leg)
    self.z_index = LAYER_LEG
    self.target_offset = Vec.new(target[1], target[2]) * scale
    self.step_target = self.target_offset:copy()
    self.target_distance = 0
    self.bones = FABRIK.new(self.offset, parent.pos + self.target_offset, shape, scale)
    self.widths = {}
    local length_sum = 0
    for _, value in ipairs(self.bones.lengths) do
        table.insert(self.widths, value * (scale ^ 0.5))
        length_sum = length_sum + value
    end
    self.length = length_sum
    self.on_ground = true
    self.airtime = 0
    self.max_airtime = 40
    self.step_start = self.bones.segments[#self.bones.segments]:copy()
    return self
end

function Leg:step()
    if not self.on_ground then
        return
    end
    self.on_ground = false
    self.airtime = 0
    self.step_start = self.bones.segments[#self.bones.segments]:copy()
end

function Leg:update()
    Decor.update(self)
    self.max_airtime = self.body.scale * self.body.scale * (self.body.scale * 2 * self.body.stride_length / math.max(self.body.head.max_speed, 0.0001))
    self.bones.anchor = self.pos:copy()
    self.step_target = self.parent.pos + self.target_offset:rotate(self.angle)

    if not self.on_ground then
        self.airtime = self.airtime + 1
        local t = self.airtime / math.max(self.max_airtime, 1)
        local smooth_t = clamp(3 * t * t - 2 * t * t * t, 0, 1)
        self.bones.target = self.step_start:lerp(self.step_target, smooth_t)
        if t >= 1.0 then
            self.on_ground = true
            self.bones.target = self.step_target:copy()
        end
    end

    self.target_distance = (self.step_target - self.bones.target):magnitude()
    if #self.bones.segments >= 2 then
        self.bones.segments[2] = self.bones.segments[2] + Vec.new(self.offset.x, 0) * self.jhat
    end
    self.bones:update()
end

function Leg:draw()
    setColor(self.color)
    love.graphics.line(self.pos.x, self.pos.y, self.bones.segments[1].x, self.bones.segments[1].y)
    for i = 1, self.bones.num_segments - 1 do
        local s1 = self.bones.segments[i]
        local s2 = self.bones.segments[i + 1]
        love.graphics.setLineWidth(self.widths[i] + 1)
        love.graphics.line(s1.x, s1.y, s2.x, s2.y)
    end
    love.graphics.setLineWidth(1)
    local last = self.bones.segments[#self.bones.segments]
    love.graphics.circle('fill', last.x, last.y, self.widths[#self.widths] * self.body.scale)
end

function Leg:_debug_draw()
    setColor('white')
    love.graphics.circle('fill', self.pos.x, self.pos.y, 2)
    setColor('red')
    love.graphics.circle('fill', self.bones.target.x, self.bones.target.y, 4)
    setColor('blue')
    love.graphics.circle('fill', self.step_target.x, self.step_target.y, 4)
    setColor('green')
    love.graphics.line(self.pos.x, self.pos.y, self.bones.segments[1].x, self.bones.segments[1].y)
    for i = 1, self.bones.num_segments - 1 do
        local s1 = self.bones.segments[i]
        local s2 = self.bones.segments[i + 1]
        love.graphics.setLineWidth(2)
        love.graphics.setColor(self.on_ground and 0 or 1, self.on_ground and 1 or 0, 0)
        love.graphics.line(s1.x, s1.y, s2.x, s2.y)
    end
    love.graphics.setLineWidth(1)
end

local EyeClass = Eye
local LegClass = Leg

local Segment = {}
Segment.__index = Segment

function Segment.new(body, spacing)
    local self = setmetatable({}, Segment)
    self.child = nil
    self.decorations = {}
    self.body = body
    self.screen = body.screen
    self.world = body.world
    self.direction = Vec.new(0, 0)

    if #body.segments == 0 then
        self.parent = body.head
        self.index = 0
        if self.parent then
            self.parent.child = self
        end
    else
        self.parent = body.segments[#body.segments]
        self.index = self.parent.index + 1
        self.parent.child = self
    end

    self.pos = self.parent.pos:copy()
    self.direction = self.parent.pos - self.pos
    self.color = body.color
    self.distance = spacing
    self.size = spacing
    self.max_angle = 15
    return self
end

function Segment:colision(target_pos)
    local result = target_pos:copy()
    for _, other_seg in ipairs(self.body.segments) do
        if other_seg ~= self then
            local expected = math.abs(other_seg.index - self.index) * self.body.segments[1].distance
            local spacing = self.size + other_seg.size
            local delta = result - other_seg.pos
            local dist = delta:magnitude()
            if dist < spacing * 0.9 and dist < expected - 2 then
                local overlap = math.max(0, spacing - dist)
                local strength = overlap / spacing
                local push = norm(delta) * (0.5 * strength * strength * overlap)
                result = result + push
            end
        end
    end
    return result
end

function Segment:external_collision(target_pos, others)
    local result = target_pos:copy()
    for _, other_monster in ipairs(others) do
        if other_monster ~= self.body then
            if not self.body.bounding_box:colliderect(other_monster.bounding_box) then
                goto continue
            end
            for _, other_seg in ipairs(other_monster.segments) do
                local spacing = self.size + other_seg.size + 2
                local delta = result - other_seg.pos
                local dist = delta:magnitude()
                if dist < spacing then
                    local overlap = math.max(0, spacing - dist)
                    local strength = 0.5 + 0.5 * overlap / spacing
                    local push = norm(delta) * (0.5 * strength * strength * overlap)
                    result = result + push * 0.05
                    other_seg.pos = other_seg.pos - push * 0.5
                end
            end
        end
        ::continue::
    end
    return result
end

function Segment:constrain_angle(target_pos)
    local my_dir = target_pos - self.parent.pos
    local phi = angleBetween(my_dir, self.parent.direction * -1)
    local target_angle = (phi > 0 and 1 or -1) * math.max(0, math.abs(phi) - self.max_angle)
    return self.parent.pos + my_dir:rotate(0.2 * target_angle)
end

function Segment:update()
    local target_pos = self.pos:copy()
    local parent_dir = norm(self.parent.pos - target_pos)
    target_pos = self.parent.pos - parent_dir * self.distance

    if self.body.self_colision then
        target_pos = self:colision(target_pos)
    end
    if self.body.world and self.body.world.colisions then
        target_pos = self:external_collision(target_pos, self.body.world.creatures)
    end
    target_pos = self:constrain_angle(target_pos)
    self.pos = target_pos
    self.direction = norm(self.parent.pos - self.pos)

    for _, item in ipairs(self.decorations) do
        item:update()
    end
    if debug_mode then
        self:_debug_draw()
    end
end

function Segment:_debug_draw()
    setColor(self.color)
    love.graphics.circle('line', self.pos.x, self.pos.y, self.size)
    setColor('white')
    love.graphics.circle('fill', self.pos.x, self.pos.y, 1)
    setColor('yellow')
    love.graphics.line(self.pos.x, self.pos.y, self.pos.x + (20 + self.distance) * self.direction.x, self.pos.y + (20 + self.distance) * self.direction.y)
    setColor('green')
    local perp = self.direction:rotate(90)
    love.graphics.circle('fill', self.pos.x + self.size * perp.x, self.pos.y + self.size * perp.y, 1)
    love.graphics.circle('fill', self.pos.x + self.size * self.direction:rotate(-90).x, self.pos.y + self.size * self.direction:rotate(-90).y, 1)
end

local Creature = {}
Creature.__index = Creature

function Creature.new(screen, shape, color, self_colision, scale, head)
    local self = setmetatable({}, Creature)
    self.screen = screen
    self.z_index = LAYER_BODY
    self.pos = Vec.new(0, 0)
    self.color = color
    self.length = #shape
    self.segments = {}
    self.self_colision = self_colision or false
    self.scale = scale or 1
    self.stride_length = 50
    self.world = nil
    if head then
        self.head = head
    else
        self.head = RandomWalker.new()
    end
    self.head.body = self
    self.head.parent = self
    self.head.size = self.head.size * self.scale
    self.legs = {}
    self:read(shape)
    self.length = #self.segments
    self.head.pos = self.head.pos + ihat
    self.tail = self.segments[#self.segments]
    self.bounding_box = Rect.new(0, 0, 0, 0)
    return self
end

function Creature:read(shape)
    if shape['stride length'] then
        self.stride_length = shape['stride length']
    end
    if shape['segment widths'] then
        self.widths = {}
        for _, v in ipairs(shape['segment widths']) do
            table.insert(self.widths, v * self.scale)
        end
        self.width = 0
        for _, v in ipairs(self.widths) do
            if v > self.width then
                self.width = v
            end
        end
        local segment_dist = shape['segment distance'] and shape['segment distance'] * self.scale or self.width
        for _, value in ipairs(self.widths) do
            local segment = Segment.new(self, segment_dist)
            segment.size = value
            table.insert(self.segments, segment)
        end
    end

    if shape.eyes then
        for _, data in pairs(shape.eyes) do
            local segment = self.segments[data['segment index'] + 1]
            local eye = Eye.new(self.screen, segment, Vec.new(data.offset[1], data.offset[2]) * (self.scale ^ 0.5), data.size * (self.scale ^ 0.5), {data.color[1], data.color[2], data.color[3]})
            table.insert(segment.decorations, eye)
        end
    end

    if shape.legs then
        for _, data in pairs(shape.legs) do
            local segment = self.segments[data['segment index'] + 1]
            local leg = Leg.new(self.screen, segment, Vec.new(data.offset[1], data.offset[2]) * self.scale, self.color, data.target, data.shape, self.scale)
            table.insert(segment.decorations, leg)
            table.insert(self.legs, leg)
        end
    end
end

function Creature:register_drawables()
    for _, segment in ipairs(self.segments) do
        for _, decor in ipairs(segment.decorations) do
            self.world:register_drawable(decor)
        end
    end
end

function Creature:take_steps()
    if #self.legs >= 4 and self.legs[1].on_ground and self.legs[4].on_ground then
        if self.legs[2].target_distance > self.stride_length then
            self.legs[2]:step()
        end
        if self.legs[3].target_distance > self.stride_length then
            self.legs[3]:step()
        end
    end
    if #self.legs >= 4 and self.legs[2].on_ground and self.legs[3].on_ground then
        if self.legs[1].target_distance > self.stride_length then
            self.legs[1]:step()
        end
        if self.legs[4].target_distance > self.stride_length then
            self.legs[4]:step()
        end
    end
end

function Creature:update()
    self.head:update()
    local first_seg = self.segments[1]
    local min_x, max_x = first_seg.pos.x, first_seg.pos.x
    local min_y, max_y = first_seg.pos.y, first_seg.pos.y
    for _, segment in ipairs(self.segments) do
        segment:update()
        if segment.pos.x < min_x then min_x = segment.pos.x end
        if segment.pos.x > max_x then max_x = segment.pos.x end
        if segment.pos.y < min_y then min_y = segment.pos.y end
        if segment.pos.y > max_y then max_y = segment.pos.y end
    end
    local width_bb = max_x - min_x
    local height_bb = max_y - min_y
    self.bounding_box:update(min_x, min_y, width_bb, height_bb)
    self.bounding_box:inflate_ip(2 * self.width, 2 * self.width)
    self.pos = self.segments[math.floor(self.length / 2) + 1].pos:copy()
    self:take_steps()
    if debug_mode then
        self:_debug_draw()
    end
end

function Creature:draw()
    local right_side_points = {}
    for _, segment in ipairs(self.segments) do
        local point = segment.pos + segment.size * segment.direction:rotate(90)
        table.insert(right_side_points, point)
    end
    local left_side_points = {}
    for _, segment in ipairs(self.segments) do
        local point = segment.pos + segment.size * segment.direction:rotate(-90)
        table.insert(left_side_points, point)
    end
    local tail_points = {}
    local tail_res = 1
    for i = 0, tail_res do
        local point = self.tail.pos - self.tail.size * self.tail.direction:rotate(i * 180 / (tail_res + 1) - 90)
        table.insert(tail_points, point)
    end
    local head_points = {}
    local head_res = 3
    for i = 0, head_res - 1 do
        local point = self.head.pos - self.head.size * self.head.direction:rotate(i * 180 / head_res + 90)
        table.insert(head_points, point)
    end
    local body_points = {}
    for _, p in ipairs(head_points) do table.insert(body_points, p) end
    for _, p in ipairs(right_side_points) do table.insert(body_points, p) end
    for _, p in ipairs(tail_points) do table.insert(body_points, p) end
    for i = #left_side_points, 1, -1 do table.insert(body_points, left_side_points[i]) end

    local flat = {}
    for _, p in ipairs(body_points) do
        table.insert(flat, p.x)
        table.insert(flat, p.y)
    end
    setColor(self.color)
    love.graphics.polygon('fill', flat)
end

function Creature:_debug_draw()
    if self.world.colisions then
        setColor('pink')
        love.graphics.rectangle('line', self.bounding_box.x, self.bounding_box.y, self.bounding_box.w, self.bounding_box.h)
    end
    setColor('pink')
    love.graphics.circle('line', self.pos.x, self.pos.y, 10)
end

local Brain = {}
Brain.__index = Brain

function Brain.new(size)
    local self = setmetatable({}, Brain)
    self.body = nil
    self.child = nil
    self.parent = nil
    self.direction = Vec.new(0, 0)
    self.pos = Vec.new(center.x, center.y)
    self.color = {255, 192, 203}
    self.size = size or 10
    self.max_speed = 3
    self.velo = Vec.new(0, 0)
    return self
end

function Brain:update()
    if debug_mode then
        self:_debug_draw()
    end
end

function Brain:external_collision(others)
    for _, other_monster in ipairs(others) do
        if other_monster ~= self.body then
            if not self.body.bounding_box:colliderect(other_monster.bounding_box) then
                goto continue
            end
            for _, other_seg in ipairs(other_monster.segments) do
                local spacing = self.size + other_seg.size + 2
                local delta = self.pos - other_seg.pos
                local dist = delta:magnitude()
                if dist < spacing then
                    local overlap = math.max(0, spacing - dist)
                    local strength = overlap / spacing
                    local push = norm(delta) * (0.5 * strength * strength * overlap)
                    self.velo = norm(self.velo + push * 0.1)
                    other_seg.pos = other_seg.pos - push * 0.5
                end
            end
        end
        ::continue::
    end
end

function Brain:_debug_draw()
    setColor(self.color)
    love.graphics.circle('line', self.parent.screen and self.pos.x or self.pos.x, self.pos.y, self.size)
    love.graphics.setColor(0, 1, 0)
    love.graphics.line(self.pos.x, self.pos.y, self.pos.x + 20 * self.direction.x, self.pos.y + 20 * self.direction.y)
end

local RandomWalker = setmetatable({}, {__index = Brain})
RandomWalker.__index = RandomWalker

function RandomWalker.new(size, home)
    local self = Brain.new(size)
    setmetatable(self, RandomWalker)
    self.color = {0, 0, 255}
    self.home = home and home:copy() or Vec.new(center.x, center.y)
    self.pos = Vec.new(width * math.random(), height * math.random())
    self.velo = norm(Vec.new(2 * math.random() - 1, 2 * math.random() - 1))
    return self
end

function RandomWalker:update()
    Brain.update(self)
    local phi = 2 * math.random() - 1
    local new_velo = self.velo:rotate(5 * phi)
    local home_dist = (self.pos - self.home):magnitude()
    if home_dist > 300 then
        new_velo = norm(norm(self.home - self.pos) + norm(self.velo) * 40)
    end
    self.pos = self.pos + new_velo
    self.velo = new_velo
    if self.body.world and self.body.world.colisions then
        self:external_collision(self.body.world.creatures)
    end
    if self.child then
        self.direction = norm(self.pos - self.child.pos)
    end
end

local MouseTracker = setmetatable({}, {__index = Brain})
MouseTracker.__index = MouseTracker

function MouseTracker.new(speed, smoothing)
    local self = Brain.new()
    setmetatable(self, MouseTracker)
    local mx, my = love.mouse.getPosition()
    self.pos = Vec.new(mx, my)
    self.smoothing = smoothing or 0.15
    self.speed = speed or 7
    self.max_speed = self.speed
    self.color = {255, 0, 0}
    return self
end

function MouseTracker:update_direction(mouse_pos)
    self.direction = norm(mouse_pos - self.pos)
    if (self.pos - mouse_pos):magnitude() < self.size or self.child ~= nil then
        self.direction = norm(self.pos - self.child.pos)
    end
end

function MouseTracker:update()
    Brain.update(self)
    local mx, my = love.mouse.getPosition()
    local mouse_pos = Vec.new(mx, my)
    self.velo = (mouse_pos - self.pos) * self.smoothing
    if self.velo:magnitude() > self.speed then
        self.max_speed = self.max_speed + 1
    else
        self.max_speed = self.speed
    end
    local m = clamp(self.velo:magnitude(), 0, self.max_speed)
    self.velo = norm(self.velo) * m
    self.pos = self.pos + self.velo
    self:update_direction(mouse_pos)
    if self.body.self_colision then
        for _, seg in ipairs(self.body.segments) do
            if seg.index > 3 then
                local spacing = self.size + seg.size + 5
                local delta = self.pos - seg.pos
                local dist = delta:magnitude()
                if dist < spacing then
                    local push = norm(delta) * (spacing - dist)
                    self.pos = self.pos + push * 0.4
                    seg.pos = seg.pos - push * 0.4
                    self.max_speed = self.speed
                end
            end
        end
    end
end

local shapes = {}
shapes.lisard = {
    ['segment distance'] = 15,
    ['stride length'] = 50,
    ['segment widths'] = {20, 22, 20, 15, 15, 20, 23, 24, 25, 24, 20, 15, 10, 7, 6, 5, 5, 3},
    eyes = {
        ['right eye'] = {['segment index'] = 1, size = 10, color = {100, 100, 255}, offset = {10, 0}},
        ['left eye'] = {['segment index'] = 1, size = 10, color = {100, 100, 255}, offset = {-10, 0}},
    },
    legs = {
        ['front right'] = {['segment index'] = 6, shape = {lengths = {25, 20, 6}, widths = {13, 9, 7}}, target = {40, 40}, offset = {20, 0}},
        ['front left'] = {['segment index'] = 6, shape = {lengths = {25, 20, 6}, widths = {13, 9, 7}}, target = {-40, 40}, offset = {-20, 0}},
        ['back right'] = {['segment index'] = 10, shape = {lengths = {25, 20, 6}, widths = {13, 9, 7}}, target = {40, 0}, offset = {20, 0}},
        ['back left'] = {['segment index'] = 10, shape = {lengths = {25, 20, 6}, widths = {13, 9, 7}}, target = {-40, 0}, offset = {-20, 0}},
    }
}

shapes.frog = {
    ['segment distance'] = 14,
    ['stride length'] = 40,
    ['segment widths'] = {18, 22, 25, 22, 18, 14, 10},
    eyes = {
        ['right eye'] = {['segment index'] = 1, size = 9, color = {50, 200, 50}, offset = {8, -6}},
        ['left eye'] = {['segment index'] = 1, size = 9, color = {50, 200, 50}, offset = {-8, -6}},
    },
    legs = {
        ['front right'] = {['segment index'] = 3, shape = {lengths = {15, 12, 8}, widths = {10, 8, 5}}, target = {25, 25}, offset = {10, 0}},
        ['front left'] = {['segment index'] = 3, shape = {lengths = {15, 12, 8}, widths = {10, 8, 5}}, target = {-25, 25}, offset = {-10, 0}},
        ['back right'] = {['segment index'] = 5, shape = {lengths = {30, 20, 10}, widths = {14, 10, 6}}, target = {30, -10}, offset = {12, 0}},
        ['back left'] = {['segment index'] = 5, shape = {lengths = {30, 20, 10}, widths = {14, 10, 6}}, target = {-30, -10}, offset = {-12, 0}},
    }
}

shapes.fish = {
    ['segment distance'] = 10,
    ['stride length'] = 20,
    ['segment widths'] = {10, 15, 20, 18, 15, 12, 9, 6, 4, 2},
    eyes = {
        ['right eye'] = {['segment index'] = 1, size = 6, color = {0, 0, 0}, offset = {6, 2}},
        ['left eye'] = {['segment index'] = 1, size = 6, color = {0, 0, 0}, offset = {-6, 2}},
    },
    legs = {
        ['top fin'] = {['segment index'] = 4, shape = {lengths = {12, 8}, widths = {4, 2}}, target = {0, -20}, offset = {0, 0}},
        ['bottom fin'] = {['segment index'] = 5, shape = {lengths = {12, 8}, widths = {4, 2}}, target = {0, 20}, offset = {0, 0}},
        ['blank1'] = {['segment index'] = 5, shape = {lengths = {0, 0}, widths = {0, 0}}, target = {0, 20}, offset = {0, 0}},
        ['blank2'] = {['segment index'] = 5, shape = {lengths = {0, 0}, widths = {0, 0}}, target = {0, 20}, offset = {0, 0}},
    }
}

shapes.snake = {
    ['segment distance'] = 10,
    ['stride length'] = 30,
    ['segment widths'] = {15, 25, 30, 30, 16, 15, 14, 12, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10},
    eyes = {
        ['right eye'] = {['segment index'] = 0, size = 5, color = {255, 50, 50}, offset = {5, 3}},
        ['left eye'] = {['segment index'] = 0, size = 5, color = {255, 50, 50}, offset = {-5, 3}},
    },
    legs = {
        ['blank1'] = {['segment index'] = 5, shape = {lengths = {0, 0}, widths = {0, 0}}, target = {0, 20}, offset = {0, 0}},
        ['blank2'] = {['segment index'] = 5, shape = {lengths = {0, 0}, widths = {0, 0}}, target = {0, 20}, offset = {0, 0}},
        ['blank3'] = {['segment index'] = 5, shape = {lengths = {0, 0}, widths = {0, 0}}, target = {0, 20}, offset = {0, 0}},
        ['blank4'] = {['segment index'] = 5, shape = {lengths = {0, 0}, widths = {0, 0}}, target = {0, 20}, offset = {0, 0}},
    }
}

shapes.gecko = {
    ['segment distance'] = 13,
    ['stride length'] = 45,
    ['segment widths'] = {20, 22, 21, 19, 17, 17, 18, 20, 18, 15, 12, 9, 7, 5},
    eyes = {
        ['right eye'] = {['segment index'] = 1, size = 8, color = {200, 255, 200}, offset = {8, 2}},
        ['left eye'] = {['segment index'] = 1, size = 8, color = {200, 255, 200}, offset = {-8, 2}},
    },
    legs = {
        ['front right'] = {['segment index'] = 5, shape = {lengths = {18, 14, 6}, widths = {10, 8, 6}}, target = {35, 25}, offset = {18, 0}},
        ['front left'] = {['segment index'] = 5, shape = {lengths = {18, 14, 6}, widths = {10, 8, 6}}, target = {-35, 25}, offset = {-18, 0}},
        ['back right'] = {['segment index'] = 8, shape = {lengths = {22, 18, 8}, widths = {12, 10, 6}}, target = {35, 5}, offset = {18, 0}},
        ['back left'] = {['segment index'] = 8, shape = {lengths = {22, 18, 8}, widths = {12, 10, 6}}, target = {-35, 5}, offset = {-18, 0}},
    }
}

shapes.list = {shapes.lisard, shapes.frog, shapes.fish, shapes.snake, shapes.gecko}

local world
local controlled_creature

local function makeMonster(shape, color, controlled)
    return Creature.new(nil, shape, color, controlled or false, controlled and 1 or 0.2, controlled and MouseTracker.new() or RandomWalker.new())
end

function love.load()
    love.window.setMode(width, height)
    world = World.new()
    world:find_center()
    local num_npcs = 10
    for _ = 1, num_npcs do
        local color = {100 + 100 * math.random(), 100 + 100 * math.random(), 100 + 100 * math.random()}
        local new_guy = Creature.new(nil, shapes.lisard, color, false, 0.2, RandomWalker.new())
        world:add(new_guy)
    end
    controlled_creature = Creature.new(nil, shapes.lisard, {50, 200, 30}, true, 1, MouseTracker.new())
    world:add(controlled_creature)
end

function love.update(dt)
    world:update()
end

function love.draw()
    love.graphics.clear(0, 0, 0)
    world:draw()
    if debug_mode then
        love.graphics.setColor(1, 1, 1)
        love.graphics.print('DEBUG MODE', 10, 10)
    end
end

function love.keypressed(key)
    if key == 'escape' then
        love.event.quit()
    elseif key == 'space' then
        debug_mode = not debug_mode
    elseif key == 'c' then
        world.colisions = not world.colisions
    elseif key == 'x' then
        controlled_creature.self_colision = not controlled_creature.self_colision
    elseif key == 'f' then
        local color = {100 + 100 * math.random(), 100 + 100 * math.random(), 100 + 100 * math.random()}
        local shape = shapes.list[math.random(1, #shapes.list)]
        local new_guy = Creature.new(nil, shape, color, true, 1, RandomWalker.new())
        world:add(new_guy)
    elseif key == 'k' then
        if world.creatures[#world.creatures] ~= controlled_creature then
            world:remove(world.creatures[#world.creatures])
        end
    end
end
