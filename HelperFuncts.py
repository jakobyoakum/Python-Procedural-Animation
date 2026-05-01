# -*- coding: utf-8 -*-
"""
Created on Mon Oct 20 08:44:27 2025

@author: jakob
"""
import pygame

ihat = pygame.math.Vector2(1,0)
jhat = pygame.math.Vector2(0,1)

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