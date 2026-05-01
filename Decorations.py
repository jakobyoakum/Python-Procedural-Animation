# -*- coding: utf-8 -*-
"""
Created on Mon Oct 20 09:10:31 2025

@author: jakob
"""
import pygame, World, HelperFuncts as hf

class Decor:
    def __init__(self, screen, parent, offset, color= 'black'):
        self.z_index = World.LAYER_DECOR
        self.screen = screen
        self.color = color
        self.parent = parent
        self.body = parent.body
        self.offset = offset 
        self.pos = self.parent.pos + self.offset
        self.angle = hf.jhat.angle_to(self.parent.direction)
        
    def update(self):
        self.ihat = hf.norm(self.parent.direction)
        self.jhat = self.ihat.rotate(-90)

        self.angle = hf.jhat.angle_to(self.parent.direction)
        self.pos = self.parent.pos + self.offset.rotate(self.angle)
        if World.debug_mode:
            self._debug_draw()

    def to_local(self, vec2):
        rel_vec = vec2 - self.parent.pos
        return hf.vec(rel_vec.dot(self.ihat),rel_vec.dot(self.jhat))
    
    def to_world(self, vec2):
        rel_vec = hf.vec(vec2.dot(self.ihat),vec2.dot(self.jhat))
        return self.parent.pos + rel_vec
        
    def draw(self):
        pygame.draw.circle(self.screen, 'pink', self.pos, 20)
        print(f'decorator type {type(self)} has no draw function')
    
    def _debug_draw(self):
        pygame.draw.circle(self.screen, 'pink', self.pos, 2)

class Eye(Decor):
    def __init__(self, screen, parent, offset, size, color):
        super().__init__(screen, parent, offset, color= color)
        self.z_index = World.LAYER_EYE
        self.size = size
    
    def draw(self):
        pygame.draw.circle(self.screen, 'white', self.pos, self.size)
        pygame.draw.circle(self.screen, self.color,
                           self.pos + self.body.head.direction * self.size / 2,
                           self.size / 2)

class Leg(Decor):
    def __init__(self, screen, parent, offset, color, target, shape, scale):
        super().__init__(screen, parent, offset, color=color)
        self.z_index = World.LAYER_LEG
        self.target_offset = target
        self.step_target = target
        self.target_distance = 0
        self.bones = FABRIK(self.offset, parent.pos + target, shape, scale= scale)
        self.widths = [value * scale ** .5 for value in 
                       shape.get('widths', [5] * len(self.bones.lengths))]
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
        self.max_airtime = self.body.scale * self.body.scale * ( self.body.scale * 2 * self.body.stride_length /
                            self.body.head.max_speed)
        self.bones.anchor = self.pos
        self.step_target = self.parent.pos + self.target_offset.rotate(self.angle)
        if not self.on_ground:
            # progress through step
            self.airtime += 1
            try:
                t = self.airtime / max(self.max_airtime,0)
            except:
                t = 2
            
            smooth_t = pygame.math.clamp(3 * t * t - 2 * t * t * t, 0, 1)
            self.bones.target = self.step_start.lerp(self.step_target, smooth_t)
            if t >= 1.0:
                self.on_ground = True
                self.bones.target = self.step_target

        
        self.target_distance = (self.step_target - self.bones.target).magnitude()
        self.bones.segments[1] += self.offset.x * self.jhat
        self.bones.update()

    
    def draw(self):
        pygame.draw.line(self.screen, self.color, self.pos, self.bones.segments[0])
        for i in range(self.bones.num_segments - 1):
            pygame.draw.line(self.screen,
                             self.color,
                             self.bones.segments[i],
                             self.bones.segments[i + 1], int(self.widths[i] + 1))
        pygame.draw.circle(self.screen,
                           self.color,
                           self.bones.segments[-1],
                            self.widths[-1] * self.body.scale)
        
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
        self.lengths = [value * scale ** .5 for value in shape.get('lengths', [10, 10, 10])]

        # always produce len(lengths)+1 points
        self.segments = [anchor.copy()]
        for L in self.lengths:
            self.segments.append(self.segments[-1] + hf.ihat * L)

        self.num_segments = len(self.segments)
   
    def update(self, num_iterations=3):
        
        for _ in range(num_iterations):
            # --- Backward pass ---
            self.segments[-1] = self.target
            for i in reversed(range(len(self.lengths))):
                dir_vec = hf.norm(self.segments[i] - self.segments[i + 1])
                self.segments[i] = self.segments[i + 1] + dir_vec * self.lengths[i]
    
            # --- Forward pass ---
            self.segments[0] = self.anchor
            for i in range(len(self.lengths)):
                dir_vec = hf.norm(self.segments[i + 1] - self.segments[i])
                self.segments[i + 1] = self.segments[i] + dir_vec * self.lengths[i]    
