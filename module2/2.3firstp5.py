from p5 import *
sizes = {
    'width' : 800,
    'height' : 360
}

my_line = {
    'y': 0,
    'x': 0,
    'length': sizes['width'],
    'speed': -2
}

my_better_line = {
    'y1': 0,
    'x1': 0,
    'x2': 0,
    'y2': 0,
    'speed': 5
}

# setup function is run ONCE when the display window is initialized
def setup():
    size(sizes['width'], sizes['height']) # sets the size of the window
    title("first p5") # sets the title of the window
    stroke(255) # sets the stroke color to white
    # no_stroke() # sets drawing default to no stroke
    background(135, 206, 235) # sets the background color

# the draw function is run continuously at 60Hz until the program stops
def draw():
    background(135, 206, 235) # sets the background color
    stroke(0,255,255)
    my_line['y'] = my_line['y'] - my_line['speed']
    if my_line['y'] > sizes['height']:
        my_line['y'] = 0

    my_better_line['y1'] += my_better_line['speed']
    my_better_line['x2'] += my_better_line['speed']

    if my_better_line['y1'] > sizes['height']+sizes['width'] and my_better_line['x2'] > sizes['width']+sizes['height']:
       my_better_line['y1'] = 0
       my_better_line['x2'] = 0

    line((my_line['x'], my_line['y']), (my_line['length'], my_line['y']))

    line((my_better_line['x1'], my_better_line['y1']), (my_better_line['x2'], my_better_line['y2']))

run()