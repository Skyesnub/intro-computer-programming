from p5 import *
import random

Xsize = 720
Ysize = 600
step_size = 20

def setup():
    size(Xsize, Ysize) # Sets the screen to be 720 pixels wide and 400 pixels high
    no_stroke()

def draw():
    background(r=random.randint(1,255), b=random.randint(1,255), g=random.randint(1,255))

    for i in range(0, Xsize, step_size):
        for j in range(0,Ysize, step_size):
            fill(r=random.randint(1,255), b=random.randint(1,255), g=random.randint(1,255))
            quad((i,j),(i+step_size,j),(i+step_size,j+step_size),(i,j+step_size))

    """
    fill(204) # gray
    triangle((18, 18), (18, 360), (81, 360))

    fill(102)
    rect((81, 81), 63, 63)

    fill(204)
    quad((300, 18), (216, 18), (216, 360), (144, 360))

    fill(r=255, g=10, b=100)
    ellipse((252, 144), 72, 72)

    fill(204)
    triangle((288, 18), (400, 360), (288, 360))

    fill(r=150, g=150, b=0)
    arc((479, 300), 200, 280, PI, TWO_PI)"""

    fill(r=255, g=253, b=208)
    quad((200,200), (500, 200), (500, 500), (200, 500))

    fill(r=100, g=100, b=250)
    triangle((160,200), (540, 200), (350, 100))

    fill(r=150, b=50, g=100)
    triangle((180, 200), (520, 200) ,(350,120))

    fill(r=255, b=255, g=255)
    quad((320, 400), (380, 400), (380, 500), (320, 500))

    text("i am cool", 100, 200)

run()