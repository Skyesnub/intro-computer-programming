from p5 import *
import random

win = {
  'width' : 640,
  'height' : 360,
  'iters': 0
}

circles = [
]

for i in range(10):
    circles.append({"x": random.randint(0,640), "y": 0, "goingUp": random.randint(0,1), "d": random.randint(10,25), "s": random.randint(3,10)})

squares = [
]

bg_buffer = None

def key_pressed(e):
    print(e.key)

def key_released(e):
    actual_key = e.key.name.lower()
    print(actual_key)

def circle_collision(c1, c2):
    dist = ((c1["x"] - c2["x"])**2 + (c1["y"] - c2["y"])**2)**(1/2)

    if dist > (c1['d'] + c2['d'])/2:
        return False
    else:
        return True
  

# setup function is run ONCE when the display window is initialized
def setup():
  global bg_buffer
  size(win['width'], win['height']) # sets the size of the window

  #bg_buffer = create_graphics(win['width'], win['height'])

def mouse_clicked(event):
    for sqr in squares:
        if sqr["color"] == "green":
            sqr["color"] = "blue"
        else:
            sqr["color"] = "green"

# the draw function is run continuously at 60Hz until the program stops
def draw():
    global squares, bg_buffer
    image(bg_buffer,0,0)

    for circ in circles:
        stroke("white")
        fill("white")
        circle(circ["x"], circ["y"], circ["d"])

        if circ["goingUp"]:
            circ["y"] -= circ["s"]
            if circ["y"] < -20:
                circ["y"] = win['height']
                circ["x"] = random.randint(0,640)
                circ["s"] = random.randint(3,10)
        else:
            circ["y"] += circ["s"]
            if circ["y"] > win['height']+20:
                circ["y"] = 0
                circ["x"] = random.randint(0,640)
                circ["s"] = random.randint(3,10)

        for circ2 in circles:
            if circ2 != circ:
                if circle_collision(circ, circ2):
                    squares.append({"x": circ["x"], "y": circ["y"], "size": random.randint(10,20), "color": "green"})
                    if circ["goingUp"]:
                        circ["y"] = win['height'] + 20
                        circ["x"] = random.randint(0,640)
                        circ["s"] = random.randint(3,10)
                    else:
                        circ["y"] = -20
                        circ["x"] = random.randint(0,640)
                        circ["s"] = random.randint(3,10)
                    if circ2["goingUp"]:
                        circ2["y"] = win['height'] + 20
                        circ2["x"] = random.randint(0,640)
                        circ2["s"] = random.randint(3,10)
                    else:
                        circ2["y"] = -20
                        circ2["x"] = random.randint(0,640)
                        circ2["s"] = random.randint(3,10)
                        

    for sqr in squares:
        stroke(sqr["color"])
        fill(sqr["color"])
        rect(sqr["x"], sqr["y"], sqr["size"], sqr["size"])

    if len(squares) >= 10:
        bg_buffer.begin_draw()
        bg_buffer.background(0)
        for sqr in squares:
            bg_buffer.rect(sqr["x"], sqr["y"], sqr["size"], sqr["size"])

        bg_buffer.end_draw()

        squares = []

run()