import pygame, HelperFuncts as hf

width, height = 1200, 800

class Brain:
    def __init__(self, size= 1):
        self.body = None
        self.child = None
        self.parent = None
        
        self.direction = hf.vec(0,0)
        
        from World import center
        self.pos = center
        
        self.color = 'pink'
        self.size = size
        self.max_speed = 3
        self.velo = hf.vec(0,0)
    
    def update(self):
        self.direction = hf.norm(self.pos - self.child.pos)
        
        from World import debug_mode
        if debug_mode:
            self._debug_draw()
    
    def external_collision(self, others):
        for other_creature in others:
            if other_creature is self.body:
                continue
            if not self.body.bounding_box.colliderect(other_creature.bounding_box):
                continue  # skip if their hitboxes don't overlap
                
            for other_seg in other_creature.segments:
                spacing = self.size + other_seg.size + 2  # small padding
                delta = self.pos - other_seg.pos
                dist = delta.magnitude()
                if dist < spacing:
                    overlap = max(0, spacing - dist)
                    strength = overlap / spacing  # 0..1 scale
                    push = 0.5 * strength**2 * overlap * hf.norm(delta)
                    self.velo = hf.norm( self.velo + .1 * push)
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

pygame.init()

screen = pygame.display.set_mode((width, height))
clock = pygame.time.Clock()

# --- create boids ---
boids = []
for i in range(21):
    for j in range(13):
        boids.append(Boid(hf.vec( 30 * i + width / 2,  30 * j + height / 2),
             100,100,100,
             30,100,
             boids))

CELL_SIZE = 100  # size of each grid cell
NEIGHBOR_RADIUS_SQ = 2500  # same as before (50px radius)
number = 100
running = True
while running:
    clock.tick(60)
    screen.fill('black')
    
    for boid in boids:
       boid.update(screen)
       pygame.draw.circle(screen, boid.color, boid.pos, boid.size)
       pygame.draw.line(screen, 'green', boid.pos, boid.pos + hf.norm(boid.velo) * 10, 1)
    
    for other_boid, dist, norm in boids[number].neighbors:
        pygame.draw.line(screen, 'yellow', boids[number].pos, other_boid.pos, 1)

    # --- events ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                number = (number + 19) % len(boids)
            if event.key == pygame.K_SPACE:
                boids = []
                for i in range(21):
                    for j in range(13):
                        boids.append(Boid(hf.vec( (.5 - i % 2) * 10 * i + width / 2,  (.5 - j % 2) * 10 * j + height / 2),
                             5,10,400,
                             70,100,
                             boids))

    pygame.display.flip()

pygame.quit()
