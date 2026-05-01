# -*- coding: utf-8 -*-
"""
Created on Mon Oct 20 08:44:31 2025

@author: jakob
"""
import pygame, HelperFuncts as hf, World, Segment, Decorations as Decor
from CreatureAIs import RandomWalker
               
class Creature:
    def __init__(self, screen, shape, color, self_colision= False, scale= 1, head= None):
        self.screen = screen
        self.z_index = World.LAYER_BODY
        self.pos = hf.vec(0,0)
        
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
        self.head.pos += hf.ihat
        
        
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
                segment = Segment.Segment(self, segment_dist)
                segment.size = value
                self.segments.append(segment)
        
        if 'eyes' in shape:
            for name, data in shape['eyes'].items():
                segment = self.segments[data['segment index']]
                eye = Decor.Eye(self.screen,
                          segment,
                          hf.vec(*data['offset']) * self.scale ** .5,
                          data['size'] * self.scale ** .5,
                          data['color'],)
                segment.decorations.append(eye)
        
        if 'legs' in shape:
            for name, data in shape['legs'].items():
                segment = self.segments[data['segment index']]
                leg = Decor.Leg(self.screen,
                          segment,
                          hf.vec(*data['offset']) * self.scale,
                          self.color,
                          hf.vec(*data['target']) * self.scale,
                          data['shape'], scale= self.scale)
                segment.decorations.append(leg)
                self.legs.append(leg)
                          
    def register_drawables(self):
        for segment in self.segments:
            for decor in segment.decorations:
                self.world.register_drawable(decor)
        
    def update(self):
        self.head.update()
        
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
        if World.debug_mode:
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
