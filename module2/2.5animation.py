from p5 import *
import random

win = {
  'width' : 640,
  'height' : 360,
  'iters': 0
}

rectangles = []

for i in range(10):
    rectangles.append({
        'x': random.randint(0,500),
        'y': random.randint(0,500),
        'w': random.randint(20,40),
        'h': random.randint(20,40),
        'dx': 3,
        'dy': 3,
        'color': 'green',
        'dchanged': False
    })


# Checks to see if r1 is overlapping r2
def is_colliding(r1, r2):
  is_above = r1['y'] + r1['h'] < r2['y']
  is_below = r1['y'] > r2['y'] + r2['h']
  is_left_of = r1['x'] + r1['w'] < r2['x']
  is_right_of = r1['x'] > r2['x'] + r2['w']

  if is_above or is_below or is_left_of or is_right_of:
    return False
  else:
    return True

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
    rect(mouse_x, mouse_y, 30,30)



    for rectangle in rectangles:
        rectangle['dchanged'] = False
        fill(rectangle['color'])
        rect(rectangle['x'], rectangle['y'], rectangle['w'], rectangle['h'])

        rectangle['x'] += rectangle['dx']
        rectangle['y'] += rectangle['dy']

        chance = random.randint(1,2)

        player_dict = {
            'x': mouse_x,
            'y': mouse_y,
            'w': 30,
            'h': 30
        }

        if is_colliding(player_dict, rectangle):
            if chance == 1:
                rectangle['dx'] = -rectangle['dx']
                rectangle['dchanged'] = True
                rectangle['x'] += 2*rectangle['dx']
            if chance == 2:
                rectangle['dy'] = -rectangle['dy']
                rectangle['dchanged'] = True
                rectangle['y'] += 2*rectangle['dy']

        if rectangle['x'] < 0:
           rectangle['dx'] = -rectangle['dx']
           rectangle['x'] = 0
        if rectangle['x'] > win['width']:
           rectangle['dx'] = -rectangle['dx']
           rectangle['x'] = win['width']
        if rectangle['y'] < 0:
           rectangle['dy'] = -rectangle['dy']
           rectangle['y'] = 0
        if rectangle['y'] > win['height']:
           rectangle['dy'] = -rectangle['dy']
           rectangle['y'] = win['height']

        for rectangle2 in rectangles:
            if rectangle != rectangle2:
                if is_colliding(rectangle, rectangle2) and not rectangle['dchanged'] and not rectangle['dchanged']:
                    if chance == 1:
                        rectangle['dx'] = -rectangle['dx']
                        rectangle2['dx'] = -rectangle2['dx'] # random for now, i don't really wanna detect which side they collide on
                        rectangle['dchanged'] = True
                        rectangle2['dchanged'] = True
                        rectangle['x'] += rectangle['dx']
                        rectangle2['x'] += rectangle2['dx']
                    else:
                        rectangle['dy'] = -rectangle['dy']
                        rectangle2['dy'] = -rectangle2['dy'] 
                        rectangle['dchanged'] = True
                        rectangle2['dchanged'] = True
                        rectangle['y'] += rectangle['dy']
                        rectangle2['y'] += rectangle2['dy']

          
                    

run()