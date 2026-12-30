from p5 import *
import random

win = {
  'width' : 640,
  'height' : 360,
  'iters': 0
}



enemies = [
    {"x": 0, "y": 0, "dx": random.randint(1,10), "dy": random.randint(5,15)},
    {"x": 0, "y": 0, "dx": random.randint(1,10), "dy": random.randint(5,15)},
    {"x": 0, "y": 0, "dx": random.randint(1,10), "dy": random.randint(5,15)},
    {"x": 0, "y": 0, "dx": random.randint(1,10), "dy": random.randint(5,15)},
    {"x": 0, "y": 0, "dx": random.randint(1,10), "dy": random.randint(5,15)},
    {"x": 0, "y": 0, "dx": random.randint(1,10), "dy": random.randint(5,15)},
    {"x": 0, "y": 0, "dx": random.randint(1,10), "dy": random.randint(5,15)},
]

def key_pressed(e):
    print(e.key)

def key_released(e):
    actual_key = e.key.name.lower()
    print(actual_key)
  

# setup function is run ONCE when the display window is initialized
def setup():
  size(win['width'], win['height']) # sets the size of the window

# the draw function is run continuously at 60Hz until the program stops


def draw():
    background(0)
    win['iters'] += 1

    fill("white")
    circle(mouse_x, mouse_y, 40)

    fill("red")
    for i in enemies:
        i['x'] += i['dx']
        i['y'] += i['dy']

        if win['iters'] % 15 == 1:
            i['dx'] += random.randint(0,2)
            i['dy'] += random.randint(-5,5)

        circle(i['x'], i['y'], 20)

        if abs(i['x'] - mouse_x) < 25 and abs(i['y'] - mouse_y) < 25:
            print("loss")
            background("red")

        if i['x'] > win['width'] or i['y'] > win['height'] or i['y'] < -50:
            i['x'] = 0
            i['y'] = 0
            i['dx'] = random.randint(0,10)
            i['dy'] = random.randint(0,10)
    

run()