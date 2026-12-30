from p5 import *
import random

win = {
    'width': 900,
    'height': 900,
}

class Target:
    def __init__(self):
        self.d = 20

        self.x = random.randint(self.d, win['width']-self.d)
        self.y = random.randint(self.d, win['height']-self.d)

    def check_collision(self, projectile):
        distance = ((self.x-projectile.x)**2 + (self.y-projectile.y)**2)**0.5
        if distance > self.d/2 + projectile.d/2:
            return False
        return True

    def render(self):
        circle(self.x, self.y, self.d)

    def reset(self):
        self.x = random.randint(self.d, win['width']-self.d)
        self.y = random.randint(self.d, win['height']-self.d)

projectiles = []


class Projectile:
    def __init__(self, x, y, vel):
        self.impulse_y = 3
        self.x = x
        self.y = y
        self.gravity = 1
        self.d = 10
        self.vel = vel
        self.color = "blue"

        self.vel['y'] -= self.impulse_y

        self.vel['x'] *= 2 # so that it moves twice as fast as the player
        self.vel['y'] *= 2

        if my_rect.sprinting:
            self.vel['x'] *= 1.5 # so that it moves faster than the player while sprinting too
            self.vel['y'] *= 1.5



        if self.vel['x'] == 0 and self.vel['y'] == 0:
            self.vel['x'] = 5

    def move(self):
        self.x += self.vel['x']
        self.y += self.vel['y']

    def update_y_grav(self):
        self.vel['y'] += self.gravity

    def render(self):
        if self.x > win['width'] or self.x < 0 or self.y > win['width'] or self.y < 0:
            return False

        circle(self.x, self.y, self.d)
        return True

class Moving_Rect:
    def __init__(self):
        self.x = 10
        self.y = 10
        self.w = 30
        self.h = 30
        self.vel = {
            "x": 0,
            "y": 0
        }
        self.color = "green"
        self.sprinting = False

    def handle_key_pressed(self, actual_key):
        if actual_key == 'left':
            self.vel['x'] = -5 
        if actual_key == 'right':
            self.vel['x'] = 5
        if actual_key == 'up':
            self.vel['y'] = -5
        if actual_key == 'down':
            self.vel['y'] = 5
        if actual_key == 's':
            self.sprinting = True
        if actual_key == 'q':
            projectiles.append(Projectile(self.x+15, self.y+15, self.vel.copy()))

    def handle_key_released(self, actual_key):
        if actual_key == 'left':
            self.vel['x'] = 0
        if actual_key == 'right':
            self.vel['x'] = 0
        if actual_key == 'up':
            self.vel['y'] = 0
        if actual_key == 'down':
            self.vel['y'] = 0
        if actual_key == 's':
            self.sprinting = False

    def handle_bounds(self):
        if self.x > win['width']:
            self.x = 0
        if self.x+self.w < 0:
            self.x = win['width']
        if self.y > win['height']:
            self.y = 0
        if self.y+self.h < 0:
            self.y = win['height']

    def move(self):
        self.x += self.vel["x"] + self.vel["x"] * self.sprinting # though sprinting is a boolean, it acts as 1/0 so you can multiply with it
        self.y += self.vel["y"] + self.vel["y"] * self.sprinting

    def render(self):
        fill(self.color)
        rect(self.x, self.y, self.w, self.h)

my_rect = Moving_Rect()
target = Target()

def key_pressed(e):
    actual_key = e.key.name.lower()

    my_rect.handle_key_pressed(actual_key)

def key_released(e):
    actual_key = e.key.name.lower()

    my_rect.handle_key_released(actual_key)

def setup():
    size(win['width'], win['height'])
    title("My Rectangle")
    stroke(255)

def draw():

    background(0)
    my_rect.move()
    my_rect.handle_bounds()
    my_rect.render()

    for projectile in projectiles:
        projectile.move()
        projectile.update_y_grav()
        projectile.render()
        if target.check_collision(projectile):
            target.reset()

    target.render()



run()