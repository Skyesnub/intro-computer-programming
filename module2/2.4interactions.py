from p5 import *
win = {
  'width' : 640,
  'height' : 360
}

my_circle = {
   "x": 90,
   "y": 90,
   "d": 100
}

second_circle = {
   "x": 400,
   "y": 90,
   "d": 50,
   "color": "blue"
}

def key_pressed(e):
    print(e.key)
    if e.key == "b":
        second_circle['color'] = "blue"
    elif e.key == "y":
        second_circle['color'] = "yellow"
    else:
        second_circle['color'] = "red"

def key_released(e):
    actual_key = e.key.name.lower()

    print(actual_key)
    if actual_key == "b" or actual_key == "y":
        second_circle['color'] = "red"
  

# setup function is run ONCE when the display window is initialized
def setup():
  size(win['width'], win['height']) # sets the size of the window

# the draw function is run continuously at 60Hz until the program stops
def draw():
    background(0)
    if mouse_is_pressed:
        fill("green")
        my_circle['d'] = 150
    else:
        fill("red")
        my_circle['d'] = 50

    circle(my_circle['x'], my_circle['y'], my_circle['d'])

    fill(second_circle['color'])

    circle(second_circle['x'], second_circle['y'], second_circle['d'])

run()