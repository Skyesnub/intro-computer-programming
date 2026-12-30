from p5 import *
import random

win = {
  'width' : 650,
  'height' : 650,
  'iters': 0
}

keys_pressed = {
    'w': False,
    'a': False,
    's': False,
    'd': False,
    'up': False,
    'down': False,
    'left': False,
    'right': False
}

def is_colliding(r1, r2):
    horizontal_overlap = (
        r1.x + r1.width > r2.x and
        r1.x < r2.x + r2.width 
    )
    vertical_overlap = (
        r1.y + r1.height > r2.y and
        r1.y < r2.y + r2.height  
    )

    if horizontal_overlap and vertical_overlap:
        return True

class Player:
    def __init__(self, name, color):
        self.name = name
        self.status = "alive"
        self.x = random.randint(50,200)
        self.y = random.randint(50,200)
        self.color = color
        self.width = 20
        self.height = 20

    def move_left(self):
        self.x -= 5
    def move_right(self):
        self.x += 5
    def move_up(self):
        self.y -= 5
    def move_down(self):
        self.y += 5


    def kill(self):
        self.color = "red"
        self.status = "dead"

player1 = Player("schmobert", "yellow")
player2 = Player("robert", "orange")

def key_pressed(e):
    actual_key = e.key.name.lower()
    print(actual_key)

    for i, key in enumerate(keys_pressed):
        if key == actual_key:
            keys_pressed[key] = True

def key_released(e):
    actual_key = e.key.name.lower()
    print(actual_key)

    for i, key in enumerate(keys_pressed):
        if key == actual_key:
            keys_pressed[key] = False

def setup():
    size(win['width'], win['height'])

def draw():
    background(0)

    if keys_pressed['w']:
        player1.move_up()
    if keys_pressed['d']:
        player1.move_right()
    if keys_pressed['a']:
        player1.move_left()
    if keys_pressed['s']:
        player1.move_down()

    if keys_pressed['up']: # probably a way to do DRY coded, but im not really sure
        player2.move_up()
    if keys_pressed['right']:
        player2.move_right()
    if keys_pressed['left']:
        player2.move_left()
    if keys_pressed['down']:
        player2.move_down()

    if player1.status != 'dead':
        fill(player1.color)
        rect(player1.x, player1.y, player1.width, player1.height)

    if player2.status != 'dead':
        fill(player2.color)
        rect(player2.x, player2.y, player2.width, player2.height)

    if player1.status != 'dead' and player2.status != 'dead':
        if is_colliding(player1, player2):
            if player1.x < player2.x:
                player1.kill()
            else:
                player2.kill()
    

run()