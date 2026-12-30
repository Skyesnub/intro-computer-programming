from p5 import *
import random
import math

player = {
   'x': 300,
   'y': 50,
   'w': 25,
   'h': 25,
   'velo': 0,
   'term_velo': 15,
   'acceleration': 0.4,
   'dash_base_velo': 3,
   'dash_velo': 0,
   'dash_deceleration': 0.25, 
   'frames_dashing': 0,
   'dashing_right': False,
   'dashing_left': False,
   'going_up': False,
   'alive': True,
   'init_health': 100,
   'health': 100,
   'dash_cooldown': 0,
   'dash_cooldown_const': 30,
}

SETTINGS = {
    'enemy_rect_velo_clamp': 10,
    'grav_change_border': 50,
    'dash_velo_low_clamp': 0.2,
    'dash_velo_dampening_rate': 0.8,
    'max_frames_dashing': 30,
    'rect_size_low_bound': 20,
    'rect_size_high_bound': 30,
    'init_rect_number': 5,
    'time_for_added_rectangle': 300,

}

s = SETTINGS


relevant_keys_pressed = {
   'right': False,
   'left': False,
}

win = {
  'width' : 650,
  'height' : 650,
  'iters': 0
}

enemy_rectangles = []

for i in range(s['init_rect_number']):
    enemy_rectangles.append({'x': random.choice((0,win['width'])),
                             'y': random.choice((0,win['height'])),
                             'w': random.randint(s['rect_size_low_bound'],s['rect_size_high_bound']), 
                             'h': random.randint(s['rect_size_low_bound'],s['rect_size_high_bound']), 
                             'dx': random.randint(-3,3), 
                             'dy': random.randint(-3,3)})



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
    actual_key = e.key.name.lower()
    print(actual_key)

    if actual_key == 'right':
        relevant_keys_pressed['right'] = True
    if actual_key == 'left':
        relevant_keys_pressed['left'] = True

def key_released(e):
    actual_key = e.key.name.lower()
    print(actual_key)

    if actual_key == 'right':
        relevant_keys_pressed['right'] = False
    if actual_key == 'left':
        relevant_keys_pressed['left'] = False
  

# setup function is run ONCE when the display window is initialized
def setup():
  size(win['width'], win['height']) # sets the size of the window

# the draw function is run continuously at 60Hz until the program stops


def draw():
    if not player['alive']:
        return # return will end the draw function for that loop, which should halt the game
    
    win['iters'] += 1 # iters checks the amount of frames the game goes on for, mainly just used for score and for adding rectangles
    # to the scene


    # adding new rectangles every x seconds (x*60 frames)
    if win['iters'] % s['time_for_added_rectangle'] == 0 and win['iters'] != 0:
        enemy_rectangles.append({'x': random.choice((0,win['width'])),
                                'y': random.choice((0,win['height'])),
                                'w': random.randint(s['rect_size_low_bound'],s['rect_size_high_bound']), 
                                'h': random.randint(s['rect_size_low_bound'],s['rect_size_high_bound']), 
                                'dx': random.randint(-3,3), 
                                'dy': random.randint(-3,3)})

    background(player['frames_dashing'],player['frames_dashing'],player['frames_dashing'])

    player['dash_cooldown'] = max(player['dash_cooldown']-1, 0)    

    health_size_ratio = win['width']/player['init_health']
    # customizable health size ratio so in the future if i need to change the health the health bar will be accurate

    # green health bar across entire bg, green represents where you have health, red represents where you dont have health
    stroke("black")
    fill(0,150,0,50) # starting with green fill
    rect((0,0), player['health']*health_size_ratio, win['height'])
    fill(255,0,0,50)
    rect((player['health']*health_size_ratio, 0), win['width']-player['health']*health_size_ratio, win['height'])

    # enemy rectangles loop...
    for rectangle in enemy_rectangles:
        # moving enemy rectangles based on player location
        dist_x = player['x'] - rectangle['x']
        dist_y = player['y'] - rectangle['y']

        # found out that **(1/3) can't handle negatives so found a math solution
        root_x = math.copysign(abs(dist_x)**(1/3), dist_x) # now will get the cbrt of the x and y
        root_y = math.copysign(abs(dist_y)**(1/3), dist_y) # and will accept negatives
        # cube rooting the absolute val and copying the sign

        rectangle['dx'] += root_x * 0.008
        rectangle['dy'] += root_y * 0.015 # rather than reassigning, i updated current dx and dy, and higher coefficient for y because player
        # moves faster on the y axis

        rectangle['x'] += rectangle['dx']
        rectangle['y'] += rectangle['dy']

        # check if enemy collision
        if is_colliding(player, rectangle): # if enemy and player collide:
            if abs(player['dash_velo']) > 0: # if the enemy and player collide while the player is dashing, then the enemy disappears (they go off screen)
                rectangle['x'] = random.choice((-rectangle['w'], rectangle['w'] + win['width'])) # to just go on screen after a bit
                rectangle['y'] = random.choice((-rectangle['h'], rectangle['h'] + win['height']))
            else: # if player is not dashing they lose health
                print(player['dash_velo'])
                print("player dies")
                player['health'] -= 5

                # make the squares and rectangles shake when player lose health by moving everything
                random_shake_x = random.randint(-10,10)
                random_shake_y = random.randint(-10,10)

                player['x'] += random_shake_x
                player['y'] += random_shake_y
                
                rectangle['x'] += random_shake_x # makes losing health mean a lot
                rectangle['y'] += random_shake_y # since everything is being moved, it should be dramatic



        # drawing enemy rectangles yay
        stroke("red")
        fill("red")

        # if they go past top/bottom border (which happens a lot without this), reset velos and y
        if rectangle['y'] < -rectangle['h']:
            rectangle['y'] = -rectangle['w']
            rectangle['dy'] = random.randint(3,10)
        elif rectangle['y'] > win['height'] - rectangle['h']:
            rectangle['y'] = win['height'] - rectangle['h']
            rectangle['dy'] = random.randint(-10,-3)
        # similar, but horizontally
        if rectangle['x'] < -rectangle['w']:
            rectangle['x'] = -rectangle['h']
            rectangle['dx'] = random.randint(3,10)
        elif rectangle['x'] > win['width'] - rectangle['w']:
            rectangle['x'] = win['width'] - rectangle['w']
            rectangle['dx'] = random.randint(-10,-3)

        # clamp rectangle velocities so they don't go too fast
        if rectangle['dx'] < -s['enemy_rect_velo_clamp']:
            rectangle['dx'] = -s['enemy_rect_velo_clamp']
        elif rectangle['dx'] > s['enemy_rect_velo_clamp']:
            rectangle['dx'] = s['enemy_rect_velo_clamp']
        if rectangle['dy'] < -s['enemy_rect_velo_clamp']:
            rectangle['dy'] = -s['enemy_rect_velo_clamp']
        elif rectangle['dy'] > s['enemy_rect_velo_clamp']:
            rectangle['dy'] = s['enemy_rect_velo_clamp']

        rect(rectangle['x'], rectangle['y'], rectangle['w'], rectangle['h'])

    # if ur ded u die
    if player['health'] <= 0:
        # bg dark red when u die
        fill(100,0,0)
        stroke(100,0,0)
        rect(0,0,win['width'], win['height'])
        player['alive'] = False

    # draw the score (just the num of iterations)
    fill("white")
    text(str(win['iters']),10,10)



    # player moving down / up according to velocity
    if player['going_up']:
        player['velo'] = max(player['velo'] - player['acceleration'], -player['term_velo'])
        if player['y'] < s['grav_change_border']: # when they hit the gravity border, flip direction and dampen velocity to stop
            player['going_up'] = False # them from going off screen
            player['velo'] *= 0.25
    else:
        player['velo'] = min(player['velo'] + player['acceleration'], player['term_velo'])
        if player['y'] > win['width'] - s['grav_change_border']: # similar thing happens in this segment in the gravity border
           player['going_up'] = True
           player['velo'] *= 0.25


    if player['dash_cooldown'] == 0: # if the dash is not on cooldown
        # when player released button, they will dash in the corresponding direction
        if player['dashing_left'] and not relevant_keys_pressed['left']:
            player['dash_velo'] = -player['dash_base_velo']*player['frames_dashing']/2
            player['dash_cooldown'] = player['dash_cooldown_const'] # essentially setting a timer for the dash
        elif player['dashing_right'] and not relevant_keys_pressed['right']:
            player['dash_velo'] = player['dash_base_velo']*player['frames_dashing']/2
            player['dash_cooldown'] = player['dash_cooldown_const']

        # dash mechanic slowing down player y
        if relevant_keys_pressed['left'] or relevant_keys_pressed['right']:
            player['frames_dashing'] += 1
            if player['going_up']:
                player['velo'] = min(0,player['velo']+player['acceleration']*5)
            else:
                player['velo'] = max(0,player['velo']-player['acceleration']*5)
        else:
            player['frames_dashing'] = 0

        player['dashing_right'] = relevant_keys_pressed['right']
        player['dashing_left'] = relevant_keys_pressed['left']

        # making a max for the amount of distance you can dash for by js changing frames dashing
        player['frames_dashing'] = min(player['frames_dashing'], s['max_frames_dashing']) 

    player['y'] += player['velo']
    # updates x and y are outside dash cooldown loop because they can still happen while on cooldown
    # dash mechanic moving player x
    player['x'] += player['dash_velo']
    player['dash_velo'] *= s['dash_velo_dampening_rate'] # dampening add this to settings
    if s['dash_velo_low_clamp']>player['dash_velo']>-s['dash_velo_low_clamp']:
        player['dash_velo'] = 0 # when dash velocity approaches 0 just make it 0

    if player['x'] < 0:
        player['x'] = 5
        player['dash_velo'] = -player['dash_velo']
    if player['x'] > win['width'] - player['w']:
        player['dash_velo'] = -player['dash_velo']
        player['x'] = win['width'] - player['w'] - 5

    # drawing opaque concentric circles around player to make dash more dramatic
    for i in range(player['frames_dashing']*3, 0, -10): # circle every 10 pixels, circles get bigger
        stroke(250,225,225,50)
        fill(250,225,225,50) # low opacity, slightly darker than white, should make it so circles don't overpower square
        circle(player['x']+player['w']/2, player['y']+player['h']/2, i)

    # draw player, gray if immune white if not immune
    if abs(player['dash_velo']) > 0:
        stroke("gray")
        fill("gray")
    else:
        stroke("white")
        fill("white")

    rect(player['x'], player['y'], player['w'], player['h'])

run()