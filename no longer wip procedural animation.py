# -*- coding: utf-8 -*-
"""
Created on Thu Oct 16 13:51:51 2025

@author: jakob
"""
import pygame
import random

width, height = 1200,800

LAYER_BACKGROUND = -100
LAYER_LEG        = 0
LAYER_BODY       = 5
LAYER_DECOR      = 6
LAYER_EYE        = 10
LAYER_UI         = 100

ihat = pygame.math.Vector2(1,0)
jhat = pygame.math.Vector2(0,1)

center = (ihat * width + jhat * height) / 2

debug_mode = False

def sign(x):
    return (x > 0) - (x < 0)

def norm(a):
    if a.magnitude() == 0:
        return(0 * ihat + 0 * jhat)
    return a / a.magnitude()

def vec(a,b):
    return a * ihat + b * jhat

def angle(a, b):
    if a.magnitude() == 0 or b.magnitude() == 0:
        return 0
    phi = a.angle_to(ihat)
    a_prime = a.rotate(phi)
    b_prime = b.rotate(phi)
    return a_prime.angle_to(b_prime)

class Brain:
    def __init__(self, size= 10):
        self.body = None
        self.child = None
        self.parent = None
        
        self.direction = vec(0,0)
        self.pos = center
        
        self.color = 'pink'
        self.size = size
        self.max_speed = 3
        self.velo = vec(0,0)
    
    def update(self):
        if debug_mode:
            self._debug_draw()
    
    def external_collision(self, others):
        for other_monster in others:
            if other_monster is self.body:
                continue
            if not self.body.bounding_box.colliderect(other_monster.bounding_box):
                continue  # skip if their hitboxes don't overlap
                
            for other_seg in other_monster.segments:
                spacing = self.size + other_seg.size + 2  # small padding
                delta = self.pos - other_seg.pos
                dist = delta.magnitude()
                if dist < spacing:
                    overlap = max(0, spacing - dist)
                    strength = overlap / spacing  # 0..1 scale
                    push = 0.5 * strength**2 * overlap * norm(delta)
                    self.velo = norm( self.velo + .1 * push)
                    other_seg.pos -= 0.5 * push  # push away from the other segment
    
    def _debug_draw(self):
        pygame.draw.circle(self.parent.screen,
                           self.color,
                           self.pos,
                           self.size, 3)
        
        pygame.draw.line(self.parent.screen,
                         'green',
                         self.pos,
                         self.pos + 20 * self.direction, 3)
        
class RandomWalker(Brain):
    def __init__(self, size= 10, home= center):
        super().__init__()
        self.color = 'blue'
        
        self.home = home.copy()
        self.pos = vec(width * random.random(), height * random.random())
        self.velo = norm(2 * vec(random.random(), random.random()) - vec(1,1))
    
    def update(self):
        super().update()
        phi = 2 * random.random() - 1
        new_velo = self.velo.rotate(5 * phi)
        
        home_dist = (self.pos - self.home).magnitude()
        if home_dist > 300:
            new_velo = norm(norm(self.home - self.pos) + 40 * norm(self.velo))
            # self.pos += norm(self.home - self.pos)
        
        self.pos += new_velo
        self.velo = new_velo
        
        if self.body.world is not None and self.body.world.colisions:
            self.external_collision(self.body.world.monsters)
        
        self.direction = norm(self.pos - self.child.pos)

class MouseTracker(Brain):
    def __init__(self,speed= 7, smoothing=0.15):
        super().__init__()
        self.pos = pygame.math.Vector2(pygame.mouse.get_pos())
        self.smoothing = smoothing
        self.speed = speed
        self.max_speed = speed
        self.color = 'red'
    
    def update_direction(self, mouse_pos):
        self.direction = norm(mouse_pos - self.pos)
        
        if ((self.pos - mouse_pos).magnitude() < (self.size)) or self.child is not None:
            self.direction = norm(self.pos - self.child.pos)
        
    def update(self):
        super().update()
        mouse_pos = pygame.math.Vector2(pygame.mouse.get_pos())
        
        self.velo = self.smoothing * (mouse_pos - self.pos) # desired velo
        
        # this is to keep the movement smooth when it gets unstuck
        if self.velo.magnitude() > self.speed:
            self.max_speed += 1
        else:
            self.max_speed = self.speed
        
        # keep curent velocity under max speed
        self.velo = norm(self.velo) * pygame.math.clamp(self.velo.magnitude(), 0, self.max_speed)
        self.pos += self.velo
        self.update_direction(mouse_pos)
        
        if self.body.self_colision:
            for seg in self.body.segments:
                if seg.index > 3:
                    spacing = self.size + seg.size + 5
                    delta = self.pos - seg.pos
                    dist = delta.magnitude()
                    if dist < spacing:
                        push = (spacing - dist) * norm(delta)
                        self.pos += .4 * push
                        seg.pos -= .4 * push
                        self.max_speed = self.speed

class KeyControl(Brain):
    def __init__(self, pos=(400, 300), speed=5):
        super().__init__()
        self.color = (100, 200, 255)
        self.max_speed = 5

    def handle_input(self):
        keys = pygame.key.get_pressed()
        self.velo = vec(0, 0)  # reset every frame

        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.velo.y = -1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.velo.y = 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.velo.x = -1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.velo.x = 1

        # normalize diagonal movement
        if self.velo.length_squared() > 0:
            self.velo = self.velo.normalize() * self.max_speed

    def update(self):
        super().update()
        self.direction = self.child.direction
        self.handle_input()
        if self.body.self_colision:
            for seg in self.body.segments:
                if seg.index > 3:
                    spacing = self.size + seg.size + 5
                    delta = self.pos - seg.pos
                    dist = delta.magnitude()
                    if dist < spacing:
                        push = (spacing - dist) * norm(delta)
                        self.pos += .4 * push
                        seg.pos -= .4 * push
        self.pos += self.velo
        
class World:
    def __init__(self, screen):
        self.screen = screen
        self.monsters = []
        self.colisions = True
        self.drawables = []

    def add(self, monster):
        monster.world = self
        self.monsters.append(monster)
        self.register_drawable(monster)
        monster.register_drawables()

    def register_drawable(self, obj):
        """Add a drawable object with a z_index."""
        self.drawables.append(obj)

    def update(self):
        for monster in self.monsters:
            monster.update()
        drawings = self.drawables.copy()
        for obj in drawings:
            if isinstance(obj, Monster) and obj not in self.monsters:
                self.drawables.remove(obj)
                for seg in obj.segments:
                    for decor in seg.decorations:
                        self.drawables.remove(decor)
        if not debug_mode:
            self.draw()

    def draw(self):
        # Sort by z-index, then draw in order
        for obj in sorted(self.drawables, key=lambda o: o.z_index):
            if hasattr(obj, "draw"):
                obj.draw()
               
class Monster:
    def __init__(self, screen, shape, color, self_colision= False, scale= 1, head= None):
        self.screen = screen
        self.z_index = LAYER_BODY
        self.pos = vec(0,0)
        
        # -------physical properties ----
        self.color = color
        self.length = len(shape)
        self.segments = []
        self.self_colision = self_colision
        self.scale = scale
        self.stride_length = 50
        
        # ----- define hierarchy ------
        self.world = None
        if head is not None:
            self.head = head
        else:
            self.head = RandomWalker()
        
        self.head.body = self
        self.head.parent = self
        self.head.size *= self.scale
        self.legs = []
        self.read(shape)
        self.length = len(self.segments)
        self.head.pos += ihat
        
        
        self.tail = self.segments[-1]
        
        
        # ------ bounding box ----------
        self.bounding_box = pygame.Rect(0, 0, 0, 0)

    def read(self, shape):
        if 'stride length' in shape:
            self.stride_length = shape['stride length']
        
        if 'segment widths' in shape:
            self.widths = [i * self.scale for i in shape['segment widths']]
            self.width = max(self.widths)
            segment_dist = shape['segment distance'] * self.scale if 'segment distance' in shape else self.width

            for value in self.widths:
                segment = Segment(self, segment_dist)
                segment.size = value
                self.segments.append(segment)
        
        if 'eyes' in shape:
            for name, data in shape['eyes'].items():
                segment = self.segments[data['segment index']]
                eye = Eye(self.screen,
                          segment,
                          data['offset'] * self.scale ** .5,
                          data['size'] * self.scale ** .5,
                          data['color'],)
                segment.decorations.append(eye)
        
        if 'legs' in shape:
            for name, data in shape['legs'].items():
                segment = self.segments[data['segment index']]
                leg = Leg(self.screen,
                          segment,
                          data['offset'] * self.scale ** .5,
                          self.color,
                          data['target'] * self.scale ** .5,
                          data['shape'], scale= self.scale)
                segment.decorations.append(leg)
                self.legs.append(leg)
                          
    def register_drawables(self):
        for segment in self.segments:
            for decor in segment.decorations:
                self.world.register_drawable(decor)
        
    def update(self):
        self.head.update()
        for leg in self.legs:
            leg.max_airtime =  self.scale * 2 * self.stride_length / self.head.max_speed
        
        # Initialize using first segment
        first_seg = self.segments[0]
        min_x, max_x = first_seg.pos.x, first_seg.pos.x
        min_y, max_y = first_seg.pos.y, first_seg.pos.y
    
        # Update segments + track bounds
        for segment in self.segments:
            segment.update()
            if segment.pos.x < min_x: min_x = segment.pos.x
            if segment.pos.x > max_x: max_x = segment.pos.x
            if segment.pos.y < min_y: min_y = segment.pos.y
            if segment.pos.y > max_y: max_y = segment.pos.y
    
        # Build Rect (inflate slightly for larger creatures)
        width = max_x - min_x
        height = max_y - min_y
        self.bounding_box.update(min_x, min_y, width, height)
        self.bounding_box.inflate_ip(2 * self.width,2 * self.width)
        self.pos = self.segments[self.length // 2].pos
        self.take_steps()
        if debug_mode:
            self._debug_draw()

    def take_steps(self):
        if (self.legs[0].on_ground and self.legs[3].on_ground):
            if self.legs[1].target_distance > self.stride_length:
                self.legs[1].step()
            if self.legs[2].target_distance > self.stride_length:
                self.legs[2].step()
        
        if (self.legs[1].on_ground and self.legs[2].on_ground):
            if self.legs[0].target_distance > self.stride_length:
                self.legs[0].step()
            if self.legs[3].target_distance > self.stride_length:
                self.legs[3].step()

    def draw(self):
        right_side_points = [segment.pos + segment.size * segment.direction.rotate(90) for
                      segment in self.segments]
        
        left_side_points = [segment.pos + segment.size * segment.direction.rotate(-90) for
                      segment in self.segments]
        
        tail_res = 1
        tail_points = [self.tail.pos - 
                       self.tail.size * 
                       self.tail.direction.rotate((i) * 180 / (tail_res + 1) - 90 ) 
                       for i in range(tail_res + 1)]
        
        head_res = 3
        head_points = [self.head.pos - 
                       self.head.size * 
                       self.head.direction.rotate(i * 180 / head_res + 90 ) 
                       for i in range(head_res)]
        
        body_points = (head_points +
                       right_side_points +
                       tail_points +
                       left_side_points[::-1])
        pygame.draw.polygon(self.screen, self.color, body_points)
    
    def _debug_draw(self):
        if self.world.colisions:
            pygame.draw.rect(self.screen, 'pink', self.bounding_box, 2)
        pygame.draw.circle(self.screen, 'pink', self.pos, 10, 1)

class Segment:
    def __init__(self, body, spacing):
        # default to not have children
        self.child = None
        self.decorations = []
        # inherit certan traits
        self.body = body
        self.screen = self.body.screen
        self.world = self.body.world
        self.direction = vec(0,0)
        
        # define the hierarchy
        if self.body.segments == []:
            self.parent = self.body.head
            self.index = 0
            try:
                self.parent.child = self
            except:
                print(f'type:{type(body.head)} has no atrabute "child"')
        else:
            self.parent = self.body.segments[-1]
            self.index = self.parent.index + 1
            self.parent.child = self
        
        
        # initialize values
        self.pos = self.parent.pos.copy()
        self.direction = self.parent.pos - self.pos
        
        # set draw color
        self.color = body.color
        
        # set physical properties
        self.distance = spacing
        self.size = spacing
        self.max_angle = 15
            
    # unstable WIP colision logic
    def colision(self, target_pos):
        for other_seg in self.body.segments:
            if other_seg is self:
                continue
    
            # expected distance between centers (adjacent segments)
            expected = abs(other_seg.index - self.index) * self.body.segments[0].distance
            spacing = self.size + other_seg.size
            delta = target_pos - other_seg.pos
            dist = delta.magnitude()
    
            # Only repel if they are closer than their radii allow
            if dist < spacing * 0.9 and dist < expected - 2:
                # proportional push
                overlap = max(0, spacing - dist)
                strength = overlap / spacing  # 0..1 scale
                push = 0.5 * strength**2 * overlap * norm(delta)
                target_pos += push
    
        return target_pos
    
    def external_collision(self, target_pos, others):
        for other_monster in others:
            if other_monster is self.body:
                continue
            if not self.body.bounding_box.colliderect(other_monster.bounding_box):
                continue  # skip if their hitboxes don't overlap
                
            for other_seg in other_monster.segments:
                spacing = self.size + other_seg.size + 2  # small padding
                delta = target_pos - other_seg.pos
                dist = delta.magnitude()
                if dist < spacing:
                    overlap = max(0, spacing - dist)
                    strength = .5 +  .5 * overlap / spacing  # 0..1 scale
                    push = 0.5 * strength**2 * overlap * norm(delta)
                    target_pos += 0.05 * push
                    other_seg.pos -= 0.5 * push  # push away from the other segment
        return target_pos
    
    def constrain_angle(self, target_pos):
        my_dir = target_pos - self.parent.pos
        
        phi = angle(my_dir, -self.parent.direction)
        target_angle = sign(phi) * max(0, abs(phi) - self.max_angle)
        
        return self.parent.pos + my_dir.rotate(.2 * target_angle)

    def update(self):
        target_pos = self.pos
        # --------- constrain distance ----------
        parent_dir = norm(self.parent.pos - target_pos)
        target_pos = (self.parent.pos - (self.distance * parent_dir))
        
        if self.body.self_colision:
            target_pos = self.colision(target_pos)
            
        if self.body.world is not None and self.body.world.colisions:
            target_pos = self.external_collision(target_pos, self.body.world.monsters)
                
        target_pos = self.constrain_angle(target_pos)
                
        
        self.pos = target_pos
        self.direction = norm(self.parent.pos - self.pos)
        
        for item in self.decorations:
            item.update()
        if debug_mode:
            self._debug_draw()
    
    def _debug_draw(self):
        pygame.draw.circle(self.screen,
                           self.color,
                           self.pos,
                           self.size, 1)
        pygame.draw.circle(self.screen, 'white', self.pos, 1)
        
        pygame.draw.line(self.screen,
                         'yellow',
                         self.pos,
                         self.pos + (20 + self.distance) * self.direction)
        pygame.draw.circle(self.screen,
                           'green',
                           self.pos + self.size * self.direction.rotate(90), 1)
        pygame.draw.circle(self.screen,
                           'red',
                           self.pos + self.size * self.direction.rotate(-90), 1)

class Decor:
    def __init__(self, screen, parent, offset, color= 'black'):
        self.z_index = LAYER_DECOR
        self.screen = screen
        self.color = color
        self.parent = parent
        self.offset = offset 
        self.pos = self.parent.pos + self.offset
        self.angle = jhat.angle_to(self.parent.direction)
        
    def update(self):
        self.ihat = norm(self.parent.direction)
        self.jhat = self.ihat.rotate(-90)

        self.angle = jhat.angle_to(self.parent.direction)
        self.pos = self.parent.pos + self.offset.rotate(self.angle)
        if debug_mode:
            self._debug_draw()

    def to_local(self, vec2):
        rel_vec = vec2 - self.parent.pos
        return vec(rel_vec.dot(self.ihat),rel_vec.dot(self.jhat))
    
    def to_world(self, vec2):
        rel_vec = vec(vec2.dot(self.ihat),vec2.dot(self.jhat))
        return self.parent.pos + rel_vec
        
    def draw(self):
        pygame.draw.circle(self.screen, 'pink', self.pos, 20)
        print(f'decorator type {type(self)} has no draw function')
    
    def _debug_draw(self):
        pygame.draw.circle(self.screen, 'pink', self.pos, 2)

class Eye(Decor):
    def __init__(self, screen, parent, offset, size, color):
        super().__init__(screen, parent, offset, color= color)
        self.z_index = LAYER_EYE
        self.size = size
    
    def draw(self):
        pygame.draw.circle(self.screen, 'white', self.pos, self.size)
        pygame.draw.circle(self.screen, self.color,
                           self.pos + self.parent.body.head.direction * self.size / 2,
                           self.size / 2)

class Leg(Decor):
    def __init__(self, screen, parent, offset, color, target, shape, scale= 1):
        super().__init__(screen, parent, offset, color=color)
        self.z_index = LAYER_LEG
        self.target_offset = target
        self.step_target = target
        self.target_distance = 0
        self.bones = FABRIK(self.offset, parent.pos + target, shape, scale= scale)
        self.widths = shape.get('widths', [5] * len(self.bones.lengths))
        self.length = sum(self.bones.lengths)

        # step / motion control
        self.on_ground = True
        self.airtime = 0
        self.max_airtime = 40  # how long a step lasts
        self.step_start = self.bones.segments[-1].copy()

    def step(self):
        """Call when you want this leg to take a step."""
        if not self.on_ground:
            return
        self.on_ground = False
        self.airtime = 0
        self.step_start = self.bones.segments[-1].copy()

    def update(self):
        super().update()
        self.bones.anchor = self.pos
        self.step_target = self.parent.pos + self.target_offset.rotate(self.angle)
        if not self.on_ground:
            # progress through step
            self.airtime += 1
            t = self.airtime / self.max_airtime
            if t >= 1.0:
                self.on_ground = True
            t = pygame.math.clamp(3 * t * t - 2 * t * t * t, 0, 1)
            self.bones.target = self.step_start.lerp(self.step_target, t)

        
        self.target_distance = (self.step_target - self.bones.target).magnitude()
        self.bones.segments[1] += self.offset.x * self.jhat
        self.bones.update()

    
    def draw(self):
        pygame.draw.line(self.screen, self.color, self.pos, self.bones.segments[0])
        for i in range(self.bones.num_segments - 1):
            pygame.draw.line(self.screen,
                             self.color,
                             self.bones.segments[i],
                             self.bones.segments[i + 1], self.widths[i])
        pygame.draw.circle(self.screen,
                           self.color,
                           self.bones.segments[-1],
                            self.widths[-1])
        
    def _debug_draw(self):
        pygame.draw.circle(self.screen, 'white', self.pos, 2)
        pygame.draw.circle(self.screen, 'red', self.bones.target, 5)
        pygame.draw.circle(self.screen, 'blue', self.step_target, 4)
        pygame.draw.line(self.screen, 'green', self.pos, self.bones.segments[0])
        for i in range(self.bones.num_segments - 1):
            pygame.draw.line(self.screen,
                             'green' if self.on_ground else 'red',
                             self.bones.segments[i],
                             self.bones.segments[i + 1])

class FABRIK:
    def __init__(self, anchor, target, shape, scale= 1):
        self.anchor = anchor
        self.target = target
        self.lengths = [value * scale for value in shape.get('lengths', [10, 10, 10])]

        # always produce len(lengths)+1 points
        self.segments = [anchor.copy()]
        for L in self.lengths:
            self.segments.append(self.segments[-1] + ihat * L)

        self.num_segments = len(self.segments)
   
    def update(self, num_iterations=3):
        
        for _ in range(num_iterations):
            # --- Backward pass ---
            self.segments[-1] = self.target
            for i in reversed(range(len(self.lengths))):
                dir_vec = norm(self.segments[i] - self.segments[i + 1])
                self.segments[i] = self.segments[i + 1] + dir_vec * self.lengths[i]
    
            # --- Forward pass ---
            self.segments[0] = self.anchor
            for i in range(len(self.lengths)):
                dir_vec = norm(self.segments[i + 1] - self.segments[i])
                self.segments[i + 1] = self.segments[i] + dir_vec * self.lengths[i]    

lisard_shape = {
    'segment distance':15,
    'stride length': 50,
    'segment widths': [20, 22, 20, 15, 15, 20, 23, 24, 25, 24, 20, 15, 10,  7,  6,  5,  5,  3],
  # index number 0,  1,  2,  3,  4,  5,  6,  7,  8,  9, 10, 11, 12, 13, 14, 15, 16, 17
               # head-------neck-----shoulders--mid----hips------tail-----------------
    'eyes': {
        "right eye": {
            'segment index': 1,
            'size': 10,
            'color': (100,100, 255),
            'offset': vec(10,0)
            },
        "left eye": {
            'segment index': 1,
            'size': 10,
            'color':(100,100, 255),
            'offset': vec(-10,0)}
        },
    'legs': {
        "front right": {
            'segment index': 6,
            'shape': {
                'lengths': [25,20,6],
                'widths': [13,9,7]
                },
            'target': vec(40, 40),
            'offset': vec(20,0)
            },
        "front left": {
            'segment index': 6,
            'shape': {
                'lengths': [25,20,6],
                'widths': [13,9,7]
                },
            'target': vec(-40, 40),
            'offset': vec(-20,0)
            },
        "back right": {
            'segment index': 10,
            'shape': {
                'lengths': [25,20,6],
                'widths': [13,9,7]
                },
            'target': vec(40, 0),
            'offset': vec(20,0)
            },
        "back left": {
            'segment index': 10,
            'shape': {
                'lengths': [25, 20, 6],
                'widths': [13,9,7]
                },
            'target': vec(-40, 0),
            'offset': vec(-20,0)
            }
        }
    }

frog_shape = {
    'segment distance': 14,
    'stride length': 40,
    'segment widths': [18, 22, 25, 22, 18, 14, 10],
    'eyes': {
        "right eye": {
            'segment index': 1,
            'size': 9,
            'color': (50, 200, 50),
            'offset': vec(8, -6)
        },
        "left eye": {
            'segment index': 1,
            'size': 9,
            'color': (50, 200, 50),
            'offset': vec(-8, -6)
        }
    },
    'legs': {
        "front right": {
            'segment index': 3,
            'shape': {'lengths': [15, 12, 8], 'widths': [10, 8, 5]},
            'target': vec(25, 25),
            'offset': vec(10, 0)
        },
        "front left": {
            'segment index': 3,
            'shape': {'lengths': [15, 12, 8], 'widths': [10, 8, 5]},
            'target': vec(-25, 25),
            'offset': vec(-10, 0)
        },
        "back right": {
            'segment index': 5,
            'shape': {'lengths': [30, 20, 10], 'widths': [14, 10, 6]},
            'target': vec(30, -10),
            'offset': vec(12, 0)
        },
        "back left": {
            'segment index': 5,
            'shape': {'lengths': [30, 20, 10], 'widths': [14, 10, 6]},
            'target': vec(-30, -10),
            'offset': vec(-12, 0)
        }
    }
}

fish_shape = {
    'segment distance': 10,
    'stride length': 20,
    'segment widths': [10, 15, 20, 18, 15, 12, 9, 6, 4, 2],
    'eyes': {
        "right eye": {
            'segment index': 1,
            'size': 6,
            'color': (0, 0, 0),
            'offset': vec(6, 2)
        },
        "left eye": {
            'segment index': 1,
            'size': 6,
            'color': (0, 0, 0),
            'offset': vec(-6, 2)
        }
    },
    'legs': {
        "top fin": {
            'segment index': 4,
            'shape': {'lengths': [12, 8], 'widths': [4, 2]},
            'target': vec(0, -20),
            'offset': vec(0, 0)
        },
        "bottom fin": {
            'segment index': 5,
            'shape': {'lengths': [12, 8], 'widths': [4, 2]},
            'target': vec(0, 20),
            'offset': vec(0, 0)
        },
        "blank1": {
            'segment index': 5,
            'shape': {'lengths': [0, 0], 'widths': [0, 0]},
            'target': vec(0, 20),
            'offset': vec(0, 0)
        },
        "blank2": {
            'segment index': 5,
            'shape': {'lengths': [0, 0], 'widths': [0, 0]},
            'target': vec(0, 20),
            'offset': vec(0, 0)
        }
    }
}

snake_shape = {
    'segment distance': 10,
    'stride length': 30,
    'segment widths': [15, 25, 30, 30, 16, 15, 14, 12, 10, 10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10,10],
    'eyes': {
        "right eye": {
            'segment index': 0,
            'size': 5,
            'color': (255, 50, 50),
            'offset': vec(5, 3)
        },
        "left eye": {
            'segment index': 0,
            'size': 5,
            'color': (255, 50, 50),
            'offset': vec(-5, 3)
        }
    },
    'legs': {"blank1": {
        'segment index': 5,
        'shape': {'lengths': [0, 0], 'widths': [0, 0]},
        'target': vec(0, 20),
        'offset': vec(0, 0)},
        "blank2": {
            'segment index': 5,
            'shape': {'lengths': [0, 0], 'widths': [0, 0]},
            'target': vec(0, 20),
            'offset': vec(0, 0)# snakes don’t have legs
},'blank3': {
        'segment index': 5,
        'shape': {'lengths': [0, 0], 'widths': [0, 0]},
        'target': vec(0, 20),
        'offset': vec(0, 0)},
        "blank4": {
            'segment index': 5,
            'shape': {'lengths': [0, 0], 'widths': [0, 0]},
            'target': vec(0, 20),
            'offset': vec(0, 0)# snakes don’t have legs
}}}

gecko_shape = {
    'segment distance': 13,
    'stride length': 45,
    'segment widths': [20, 22, 21, 19, 17, 17, 18, 20, 18, 15, 12, 9, 7, 5],
    'eyes': {
        "right eye": {
            'segment index': 1,
            'size': 8,
            'color': (200, 255, 200),
            'offset': vec(8, 2)
        },
        "left eye": {
            'segment index': 1,
            'size': 8,
            'color': (200, 255, 200),
            'offset': vec(-8, 2)
        }
    },
    'legs': {
        "front right": {
            'segment index': 5,
            'shape': {'lengths': [18, 14, 6], 'widths': [10, 8, 6]},
            'target': vec(35, 25),
            'offset': vec(18, 0)
        },
        "front left": {
            'segment index': 5,
            'shape': {'lengths': [18, 14, 6], 'widths': [10, 8, 6]},
            'target': vec(-35, 25),
            'offset': vec(-18, 0)
        },
        "back right": {
            'segment index': 8,
            'shape': {'lengths': [22, 18, 8], 'widths': [12, 10, 6]},
            'target': vec(35, 5),
            'offset': vec(18, 0)
        },
        "back left": {
            'segment index': 8,
            'shape': {'lengths': [22, 18, 8], 'widths': [12, 10, 6]},
            'target': vec(-35, 5),
            'offset': vec(-18, 0)
        }
    }
}

shapes = [lisard_shape, frog_shape, snake_shape, fish_shape, gecko_shape]

pygame.init()

clock = pygame.time.Clock()
screen = pygame.display.set_mode((width, height))

world = World(screen)
num_npcs = 0
for _ in range(num_npcs):
    color = (100 + 100 * random.random(),
             100 + 100 * random.random(),
             100 + 100 * random.random())
    new_guy = Monster(screen, lisard_shape, color, head= RandomWalker())
    world.add(new_guy)
controled_monster = Monster(screen, lisard_shape, (50,200,30),True, head= MouseTracker())
world.add(controled_monster)
runing = True
while runing:
    clock.tick(120)
    screen.fill('black')
    world.update()
    pygame.display.flip()
      
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            runing = False
            
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                runing = False    
            if event.key == pygame.K_SPACE:
                debug_mode = not debug_mode
            
            if event.key == pygame.K_c:
                world.colisions = not world.colisions
                
            if event.key == pygame.K_x:
                controled_monster.self_colision = not controled_monster.self_colision
            
            if event.key == pygame.K_f:
                for _ in range(1):
                    color = (100 + 100 * random.random(),
                             100 + 100 * random.random(),
                             100 + 100 * random.random())
                    shape = shapes[random.randint(0,4)]
                    new_guy = Monster(screen, shape, color, True)
                    world.add(new_guy)
            
            if event.key == pygame.K_k:
                if world.monsters[-1] is not controled_monster:
                    world.monsters.pop()
                
pygame.quit()
