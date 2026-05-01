# -*- coding: utf-8 -*-
"""
Created on Mon Oct 20 09:05:54 2025

@author: jakob
"""
import pygame, World, HelperFuncts as hf

class Segment:
    def __init__(self, body, spacing):
        # default to not have children
        self.child = None
        self.decorations = []
        # inherit certan traits
        self.body = body
        self.screen = self.body.screen
        self.world = self.body.world
        self.direction = hf.vec(0,0)
        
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
                push = 0.5 * strength**2 * overlap * hf.norm(delta)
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
                    push = 0.5 * strength**2 * overlap * hf.norm(delta)
                    target_pos += 0.05 * push
                    other_seg.pos -= 0.5 * push  # push away from the other segment
        return target_pos
    
    def constrain_angle(self, target_pos):
        my_dir = target_pos - self.parent.pos
        
        phi = hf.angle(my_dir, -self.parent.direction)
        target_angle = hf.sign(phi) * max(0, abs(phi) - self.max_angle)
        
        return self.parent.pos + my_dir.rotate(.2 * target_angle)

    def update(self):
        target_pos = self.pos
        # --------- constrain distance ----------
        parent_dir = hf.norm(self.parent.pos - target_pos)
        target_pos = (self.parent.pos - (self.distance * parent_dir))
        
        if self.body.self_colision:
            target_pos = self.colision(target_pos)
            
        if self.body.world is not None and self.body.world.colisions:
            target_pos = self.external_collision(target_pos, self.body.world.creatures)
                
        target_pos = self.constrain_angle(target_pos)
                
        
        self.pos = target_pos
        self.direction = hf.norm(self.parent.pos - self.pos)
        
        for item in self.decorations:
            item.update()
        if World.debug_mode:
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
