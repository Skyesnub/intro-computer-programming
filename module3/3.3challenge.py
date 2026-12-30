from p5 import *
import random

win = {
    'width': 1000,
    'height': 500
}

relevant_keys_pressed = {
    'w': False,
    's': False,
    'p': False,
    'l': False,
}

def key_pressed(e):
    actual_key = e.key.name.lower()

    for i, key in enumerate(relevant_keys_pressed):
        if key == actual_key:
            relevant_keys_pressed[key] = True


def key_released(e):
    actual_key = e.key.name.lower()

    for i, key in enumerate(relevant_keys_pressed):
        if key == actual_key:
            relevant_keys_pressed[key] = False

    
class Paddle():
    def __init__(self, x, y, w, h, dy):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.dy = dy
        self.color = 'white'
    
    def move(self):
        self.y += self.dy

        if self.y + self.h > win['height']:
            self.y = win['height']-self.h
        if self.y < 0:
            self.y = 0

    def render(self):
        fill(self.color)
        rect(self.x, self.y, self.w, self.h)

    def is_colliding_with_ball(self, ball):
        ball_is_above = self.y > ball.y
        ball_is_below = self.y + self.h < ball.y
        ball_is_to_left = self.x > ball.x
        ball_is_to_right = self.x + self.w < ball.x

        if not (ball_is_above or ball_is_below or ball_is_to_left or ball_is_to_right):
            return True

paddle1 = Paddle(50, 50, 10, 100, 1)
paddle2 = Paddle(win['width']-50, 50, 10, 100, 1)

paddles = [paddle1, paddle2]

class Ball():
    def __init__(self, x, y, d, dx, dy):
        self.x = x
        self.y = y
        self.d = d
        self.dx = dx
        self.dy = dy
        self.color = 'white'
    def move(self):
        self.y += self.dy
        self.x += self.dx
        if self.y >= 500 or self.y <= 0:
            self.dy = -self.dy
    def render(self):
        fill(self.color)
        circle(self.x, self.y, self.d)

ball = Ball(250, 250, 20, 6, 8)

def setup():
    size(win['width'], win['height'])
    title("hi")

def draw():
    background(0)
     # draw dotted center line
    for i in range(12, win['height'], 50):
        stroke("white")
        line(win['width']/2, i, win['width']/2, i+25)

    # reset game function
    if ball.x > win['width'] or ball.x < 0:
        ball.x = win['width']/2
        ball.y = win['height']/2

    # paddle methods and collisions
    for paddle in paddles:
        paddle.move()
        paddle.render()

        if paddle.is_colliding_with_ball(ball):
            ball.dx = -ball.dx
            ball.x += ball.dx*5
            ball.dy += random.randint(-5,5)

    # keys to press to play
    if relevant_keys_pressed['s']:
        paddles[0].dy = 10
    if relevant_keys_pressed['w']:
        paddles[0].dy = -10
    if relevant_keys_pressed['l']:
        paddles[1].dy = 10
    if relevant_keys_pressed['p']:
        paddles[1].dy = -10
    
    #ball methods
    ball.move()
    ball.render()

run()