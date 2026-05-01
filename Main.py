# -*- coding: utf-8 -*-
"""
Created on Mon Oct 20 09:20:48 2025

@author: jakob
"""
import pygame, random, World, CreatureBody as Creature, Shapes, CreatureAIs as cai
pygame.init()

World.width, World.height = 800,600
World.find_center()
clock = pygame.time.Clock()
screen = pygame.display.set_mode((World.width, World.height))

world = World.World(screen)
num_npcs = 10
# boids = []
# cai.Boid(boids, separation= 1000, alignment= 100)
# boids.append(new_guy.head)
for _ in range(num_npcs):
    color = (100 + 100 * random.random(),
             100 + 100 * random.random(),
             100 + 100 * random.random())
    new_guy = Creature.Creature(screen, Shapes.lisard, color, head= cai.RandomWalker(), scale= .2)
    world.add(new_guy)

controled_creature = Creature.Creature(screen, Shapes.lisard, (50,200,30),True,
                                       head= cai.MouseTracker())

world.add(controled_creature)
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
                World.debug_mode = not World.debug_mode
            
            if event.key == pygame.K_c:
                world.colisions = not world.colisions
                
            if event.key == pygame.K_x:
                controled_creature.self_colision = not controled_creature.self_colision
            
            if event.key == pygame.K_f:
                for _ in range(1):
                    color = (100 + 100 * random.random(),
                             100 + 100 * random.random(),
                             100 + 100 * random.random())
                    shape = Shapes.shapes[random.randint(0,4)]
                    new_guy = Creature(screen, shape, color, True)
                    world.add(new_guy)
            
            if event.key == pygame.K_k:
                if world.Creatures[-1] is not controled_creature:
                    world.Creatures.pop()
                
pygame.quit()
