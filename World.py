# -*- coding: utf-8 -*-
"""
Created on Mon Oct 20 08:44:29 2025

@author: jakob
"""
import HelperFuncts as hf
from CreatureBody import Creature

width, height = 1500,1000

center = (hf.ihat * width + hf.jhat * height) / 2
def find_center():
    global center
    center = (hf.ihat * width + hf.jhat * height) / 2
    
debug_mode = False

LAYER_BACKGROUND = -100
LAYER_LEG        = 0
LAYER_BODY       = 5
LAYER_DECOR      = 6
LAYER_EYE        = 10
LAYER_UI         = 100
        
class World:
    def __init__(self, screen):
        self.screen = screen
        self.creatures = []
        self.colisions = True
        self.drawables = []

    def add(self, creature):
        creature.world = self
        self.creatures.append(creature)
        self.register_drawable(creature)
        creature.register_drawables()

    def register_drawable(self, obj):
        """Add a drawable object with a z_index."""
        self.drawables.append(obj)

    def update(self):
        for creature in self.creatures:
            creature.update()
        drawings = self.drawables.copy()
        for obj in drawings:
            if isinstance(obj, Creature) and obj not in self.creatures:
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
   