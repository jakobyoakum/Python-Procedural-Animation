import pygame, HelperFuncts as hf, math

class QuadTree:
    MAXDEPTH = 4
    def __init__(self, min_pos, max_pos, particles, parent=None, max_capasity= 10):
        self.depth = 0 if parent == None else (parent.depth + 1)
        self.parent = parent
        self.particles = []
        self.children = []
        self.max_capasity = max_capasity
        
        x1, y1 = min_pos
        x2, y2 = max_pos
        self.box = pygame.Rect(x1, y1, x2 - x1, y2 - y1)
        
        for obj in particles:
            if self.box.collidepoint(obj.pos):
                self.particles.append(obj)
        
        self.has_child = False

        self.top_left = None
        self.top_right = None
        self.bottom_left = None
        self.bottom_right = None
        
        if len(self.particles) > self.max_capasity:
            self.split()

    def split(self):
        if self.depth >= QuadTree.MAXDEPTH:
            return
        x, y, w, h = self.box
        cx, cy = self.box.center
        
        self.top_left = QuadTree((x, y), (cx, cy),
                                 self.particles, self, self.max_capasity)
        self.top_right = QuadTree((cx, y), (x + w, cy),
                                  self.particles, self, self.max_capasity)
        self.bottom_left = QuadTree((x, cy), (cx, y + h),
                                    self.particles, self, self.max_capasity)
        self.bottom_right = QuadTree((cx, cy), (x + w, y + h),
                                     self.particles, self, self.max_capasity)
        
        self.children = [self.top_left, self.top_right,
                         self.bottom_left, self.bottom_right]
        
        self.has_child = True
        self.particles = []
    
    def _debug_draw(self, screen):
        if self.has_child:
            thickness = 1
            pygame.draw.rect(screen, 'red', self.top_right.box, thickness) 
            pygame.draw.rect(screen, 'yellow', self.top_left.box, thickness) 
            pygame.draw.rect(screen, 'green', self.bottom_left.box, thickness)
            pygame.draw.rect(screen, (90,130,255), self.bottom_right.box, thickness)
            self.top_left._debug_draw(screen)
            self.top_right._debug_draw(screen)
            self.bottom_left._debug_draw(screen)
            self.bottom_right._debug_draw(screen)
    
    def list_colisions(self, rect):
        colided_obj = []
        objs = []
        if rect.colliderect(self.box):
            if self.particles:
                objs = self.particles
            else:
               objs = (self.top_left.list_colisions(rect) +
                self.top_right.list_colisions(rect) +
                self.bottom_left.list_colisions(rect) + 
                self.bottom_right.list_colisions(rect))
        
        for obj in objs:
            if rect.collidepoint(obj.pos):
                colided_obj.append(obj)
        
        return colided_obj

class Boid:
    def __init__(self, pos):
        self.pos = pos
        self.velo = hf.vec(0,0)

pygame.init()
width, height = 1200, 800
screen = pygame.display.set_mode((width, height))
clock = pygame.time.Clock()


boids = [Boid(
    hf.vec(
        (width - 100) / 2 * (math.sin( 100000000 * i)) + width / 2,
        (height - 100) / 2 * (math.sin(19103000 * i)) + height / 2 
        )
    ) for i in range(300)]

running = True
while running:
    test_box = pygame.Rect(pygame.mouse.get_pos(), (100,100)).move(-50,-50)
    
    screen.fill('black')
    
    pygame.draw.rect(screen, 'white', test_box)
    
    for boid in boids:
        pygame.draw.circle(screen, (100,100,100), boid.pos, 7)
        test_box = pygame.Rect(boid.pos, (100,100)).move(-50,-50)
        for other_boid in boids:
            if boid is not other_boid:
                if test_box.collidepoint(other_boid.pos):
                    radius = ((other_boid.pos[0] - test_box.center[0]) * 
                        (other_boid.pos[0] - test_box.center[0]) + 
                        
                        (other_boid.pos[1] - test_box.center[1]) * 
                        (other_boid.pos[1] - test_box.center[1]))
                    if radius < 2500:
                        pygame.draw.circle(screen, (0,100,0), other_boid.pos, 3)
                        boid.velo += hf.vec((other_boid.pos[0] - test_box.center[0]),
                                            (other_boid.pos[1] - test_box.center[1])) / radius
        
        boid.pos += boid.velo * .0001
        
    

    for event in pygame.event.get():
        if event.type == pygame.QUIT or (
            event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        ):
            running = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                boids = []
    pygame.display.flip()

pygame.quit()

