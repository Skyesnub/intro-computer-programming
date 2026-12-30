from p5 import *
import random
import math


SETTINGS = {
   'num_dumb_bots': 1,
   'num_smart_bots': 1,
   'bot_frames_per_shot': 20,
   'player_stamina_loss_rate': 1,
   'player_stamina_moving_gain_rate': 0.1,
   'player_stamina_idle_gain_rate': 0.5,
   'player_velo': 7,
   'bot_velo': 4,
   'starting_x': 100,
   'starting_y': 100,
   'player_d': 50,
   'bot_d': 50,
   'player_sprinting_velo_ratio': 2,
   'player_nonmoving_projectile_velo': 20,
   'bot_reached_target_clamp': 10,
   'projectile_d': 20,
   'enemy_projectile_speed_factor': 4,
   'player_projectile_speed_factor': 4,
   'player_projectile_low_bot_damage_velo': 25,
   'player_projectile_med_bot_damage_velo': 40,
   'node_block_padding': 8,
   'bot_hits_to_kill': 10,
   'player_hits_to_kill': 5,
   'player_ram_hits_val_subtracted': 2,
   'player_health_package_hits_healed': 2,
   'map_size_coefficient': 100,
   'corner_stuck_check_frames_into_past': 5,
   'corner_stuck_check_low_dist_clamp': 2,
   'corner_stuck_reset_target_timer': 20,
   'player_color': "white",
   'smart_bot_color': "#36E638",
   'dumb_bot_color': "#2FEAC2",
   'wall_color': "#454545",
   'has_health_health_bar': "green",
   'no_health_health_bar': "red",
   'has_stamina_stamina_bar': "#6A4024",
   'no_stamina_stamina_bar': "#C38D5B",
   'bg_color': "#8A3737",
   'outline_color': "black",
   'player_projectile_color': "red",
   'bot_projectile_color': "#EEEE88"


}


s = SETTINGS


win = {
   'width': 800,
   'height': 800,
   'iters': 0,
}


def distance_squared(point_1, point_2):
   x_dist = point_1.x - point_2.x
   y_dist = point_1.y - point_2.y
   return x_dist**2 + y_dist**2 # this returns dist squared because sqrt is kinda expensive apparently


def circle_collision(c1, c2):
   dist_squared = distance_squared(c1, c2)
   return dist_squared < ((c1.d + c2.d)/2)**2 # i've calculated in terms of distance squared because square rooting is expensive


def line_to_line_collision(node1, node2, node3, node4):
   # node 1 and node 2 are for the first line (start and end in that order)
   # node 3 and node 4 are for the second line
   x1, y1 = node1
   x2, y2 = node2
   x3, y3 = node3
   x4, y4 = node4
   denom = (y4 - y3) * (x2 - x1) - (x4 - x3) * (y2 - y1) # calculates the slopes of each of the lines, subtracts them from each other


   if denom == 0:
       return False # if the slopes of the lines are the exact same then they won't collide (or are the exact same line)


   ua = ((x4 - x3) * (y1 - y3) - (y4 - y3) * (x1 - x3)) / denom # for both lines: tracks how far along the line the intersection pt is
   ub = ((x2 - x1) * (y1 - y3) - (y2 - y1) * (x1 - x3)) / denom # on a scale of 0 to 1


   if 0 <= ua <= 1 and 0 <= ub <= 1:
       return True
   return False # if nothing was returned there is no collision


def line_to_rect_collision(rect, node1, node2):
   rect_pts = [
       (rect.x, rect.y), (rect.x + rect.w, rect.y), (rect.x, rect.y + rect.h), (rect.x + rect.w, rect.y + rect.h)
   ]


   rect_edges = [
       (rect_pts[0], rect_pts[1]), # top
       (rect_pts[0], rect_pts[2]), # left
       (rect_pts[1], rect_pts[3]), # right
       (rect_pts[2], rect_pts[3])  # bottom
   ]


   tuple_formatted_node_1 = (node1.x, node1.y)
   tuple_formatted_node_2 = (node2.x, node2.y)


   for pt1, pt2 in rect_edges: # basically making it check all 4 lines of the rectangle for line-to-line. collision
       if (line_to_line_collision(pt1, pt2, tuple_formatted_node_1, tuple_formatted_node_2)): # if line to line collision:
           return True # the line and rectangle collide


   # if the entire loop passes without returning: then there was no collision
   return False


def clamp(val, min_val, max_val):
   if val < min_val:
       return min_val
   if val > max_val:
       return max_val
   return val
# clamp() is just a helper function for the circle to rect collision


def circle_to_rect_collision(circle, rect):
   # this algorithm works by finding the closest point of the rectangle compared to the closest point on the circle
   # then it sees if the distance is larger or smaller to find if / if not it collides
   closest_x = clamp(circle.x, rect.x, rect.x + rect.w)
   closest_y = clamp(circle.y, rect.y, rect.y + rect.h)


   dx = circle.x - closest_x
   dy = circle.y - closest_y


   distance_squared = (dx**2) + (dy**2)
   return distance_squared <= (circle.d/2)**2


def convert_map_to_walls():
   horizontal_list = [1,2,3,4]
   vertical_list = [5,6,7,8]
   for row in range(len(WALL_MAP)):
       for column in range(len(WALL_MAP[row])):
           if WALL_MAP[row][column] in horizontal_list:
               walls.append(Wall(column*s['map_size_coefficient'], row*s['map_size_coefficient'], s['map_size_coefficient'], s['map_size_coefficient'], WALL_MAP[row][column], 1)) # there are coefficients for the wall length
           if WALL_MAP[row][column] in vertical_list: # that depend on the wall map. 1,2,3,4 are horizontal with respective coefficients
               walls.append(Wall(column*s['map_size_coefficient'], row*s['map_size_coefficient'], s['map_size_coefficient'], s['map_size_coefficient'], 1, WALL_MAP[row][column]-4)) # 5,6,7,8 are vertical with respective coefficients but -4


def create_all_nodes():
   id_iteration = 0
   for wall in walls:
       # top left
       nodes.append(Node(wall.x, wall.y, False, False, id_iteration))
       id_iteration += 1
       # top right
       nodes.append(Node(wall.x + wall.w, wall.y, False, True, id_iteration))
       id_iteration += 1
       # bottom left
       nodes.append(Node(wall.x, wall.y + wall.h, True, False, id_iteration))
       id_iteration += 1
       # bottom right
       nodes.append(Node(wall.x + wall.w, wall.y + wall.h, True, True, id_iteration))
       id_iteration += 1 # the id iteration corresponds with the point in the list that the node will be in
       # each node gets a spot at the corner of every block, with a binary encoding for whatever part of the block they are on
       # first boolean is is_on_bottom
       # second boolean is is_on_right


def create_visibility_graph():
   for node in nodes:
       for node2 in nodes:
           if node != node2: # as long as the nodes are not equal
               collides_with_any_wall = False
               for wall in walls:
                   if line_to_rect_collision(wall, node, node2):
                       collides_with_any_wall = True
                       break
               if not collides_with_any_wall: # if there is no collision when taking into account every single wall, then
                   node.nodes_can_see.append(node2.id) # that node pathway is a valid pathway!
# this visibility graph was only for troubleshooting, now it's technically useless, except for the commented out code
# that draws every possible pathway
# i also similarly don't use render_visibility_graph(), it was only for debugging
def render_visibility_graph():
   for node in nodes:
       for other_node_index in node.nodes_can_see:
           pass
           node.render_temp_line(node, nodes[other_node_index])
       # shows the bot's pathways to all nodes
       for bot in bots:
           never_collided = True
           for wall in walls: # unfortunately do have to redo visibility for the bots every frame
               if line_to_rect_collision(wall, bot, node):
                   never_collided = False
           if never_collided:
               pass
               node.render_temp_line(node, bot)
       # and player
       never_collided = True
       for wall in walls:
           if line_to_rect_collision(wall, player, node):
               never_collided = False
       if never_collided:
           pass
           node.render_temp_line(node, player)


def handle_misc_keys_pressed(actual_key): # most keys are related to the player (arrows, space, and s) but some aren't and they are here
   if actual_key == 'q':
       for bot in bots: # the target lines should only render when you hold Q
           bot.should_render_target_line = True


def handle_misc_keys_released(actual_key): # similar to handle_misc_keys_pressed but now for release
   if actual_key == 'q':
       for bot in bots: # the target lines should only render when you hold Q
           bot.should_render_target_line = False


def render_you_lose_text():
   fill('white')
   text_align(CENTER, CENTER) # makes it so the x and y vals inputted into the text function are the center of the text
   text_font(loss_font) # Use the preloaded font
   text_size(64)


   text_leading(90)


   text("YOU LOSE", (win['width'] / 2, (win['height'] / 2))) # centers the text


class Wall:
   def __init__(self, x, y, w, h, length_coefficient, height_coefficient):
       self.x = x
       self.y = y
       self.w = w * length_coefficient
       self.h = h * height_coefficient
       self.color = s['wall_color']


   def render(self):
       fill(self.color)
       rect(self.x, self.y, self.w, self.h)


class Node:
   def __init__(self, x, y, on_bottom_of_block, on_right_of_block, id):
       self.x = x
       self.y = y
       self.on_bottom_of_block = on_bottom_of_block
       self.on_right_of_block = on_right_of_block
       self.id = id
       self.nodes_can_see = []
       self.padding = s['node_block_padding']


       if self.on_right_of_block:
           self.x += (player.d/2 + self.padding) # having padding stops very exact bot collisions with the blocks where its a pixel away
       else:
           self.x -= (player.d/2 + self.padding)
       if self.on_bottom_of_block:
           self.y += (player.d/2 + self.padding)
       else:
           self.y -= (player.d/2 + self.padding)


   def render(self): # temporary
       fill("white")
       circle(self.x, self.y, 5)


   def render_temp_line(self, node1, node2):
       stroke("white")
       line(node1.x, node1.y, node2.x, node2.y)


class Bot:
   def __init__(self, smart):
       self.d = s['bot_d']
       self.health = self.d
       self.hits_to_kill = s['bot_hits_to_kill']
       self.max_velo = s['bot_velo']
       self.x = win['width'] + self.d/2 # starts on right side of screen (slightly off it) no matter what
       self.y = random.randint(self.d, win['height']-self.d) # random y from top to bottom of screen
       self.velo = {
           'x': 0,
           'y': 0,
       }
       self.smart = smart
       self.target = None
       self.should_render_target_line = False
       self.positions_list = []
       self.stuck_timer = s['corner_stuck_reset_target_timer']


   def check_projectile_collision(self, projectile):
       if projectile.active:
           distance = distance_squared(self, projectile)
           min_distance = (self.d + projectile.d) / 2
           return distance <= min_distance**2
       return False


   def render(self):
       if self.smart:
           fill(s['smart_bot_color'])
       else:
           fill(s['dumb_bot_color'])
       circle(self.x, self.y, self.d)


       # rendering health bar
       fill(s['has_health_health_bar'])
       rect(self.x-self.d/2, self.y - self.d/1.25, self.health, 5)
       fill(s['no_health_health_bar'])
       rect(self.x-self.d/2+self.health, self.y - self.d/1.25, self.d - self.health, 5)


   def can_see_point(self, point):
       for wall in walls:
           if line_to_rect_collision(wall, self, point):
               return False # if any collision with wall, you cannot see the point
       return True # return if loop is finished, aka no walls are hit to show that the enemy can see the player 


   def subtract_health(self, projectile):
       # basically this takes into account the projectile speed to make faster projectiles do way more damage to the bot
       total_velo_abs = abs(projectile.velo['x']) + abs(projectile.velo['y'])
       if total_velo_abs < s['player_projectile_low_bot_damage_velo']:
           self.health -= self.d / self.hits_to_kill # if the projectile is slow it does 1x damage
       elif total_velo_abs < s['player_projectile_med_bot_damage_velo']:
           self.health -= 2 * self.d / self.hits_to_kill # if the projectile is medium speed is does 2x damage
       else:
           self.health -= 3 * self.d / self.hits_to_kill # if the projectile is fast it does 3x damage


       if self.health < 1: # if the health is close enough to 0, but just a littttle over
           self.health = 0


   def reset(self):
       self.x = win['width'] + self.d/2
       self.y = random.randint(self.d, win['height']-self.d) # random y from top to bottom of screen
       self.target = None
       self.health = self.d


   def get_closest_visible_point_index(self):
       closest_point_index = None
       closest_point_dist_squared = 100000000 # just really large number so that it is higher than all the other nums at the start
       for node_index in range(len(nodes)):
           if self.can_see_point(nodes[node_index]): # if the bot can see the node
               distance = distance_squared(self, nodes[node_index])


               if closest_point_dist_squared > distance:
                   closest_point_index = node_index
                   closest_point_dist_squared = distance
       return closest_point_index # return the index of the closest point!


   def get_rand_visible_point_index(self):
       visible_points = []
       for node_index in range(len(nodes)):
           if self.can_see_point(nodes[node_index]):
               visible_points.append(node_index)
       return random.choice(visible_points)


   def move_towards_point(self, point):
       self.velo['x'] = point.x-self.x # right now velos are gonna be way way too fast, but they point in the exact dir of player
       self.velo['y'] = point.y-self.y # so i need to normalize them


       sum = abs(self.velo['x']) + abs(self.velo['y'])
       ratio = sum / self.max_velo
       if ratio == 0:
           ratio = 0.001 # this prevents float division by 0 which is rare but it happens and the code dies


       self.velo['x'] /= ratio # dividing this by the ratio (normalizing kinda) so that they point in same direction but slower
       self.velo['y'] /= ratio


       already_moved_x = False
       already_moved_y = False # checker so my logic doesn't move the bot twice


       # try moving horizontally
       self.x += self.velo['x']
       if abs(self.velo['x']) < 0.5:
           already_moved_x = False # making it so if the velocity x is pretty small it gets to wall slide as well
       else: # this is because it is basically not moving and it often will get stuck because of this
           already_moved_x = True


       for wall in walls:
           if circle_to_rect_collision(self, wall):
               self.x -= self.velo['x'] # if the player collides with a wall cancel out the horizontal movement
               already_moved_x = False # if the collision happened the chekcker also needs to be reversed
               # also in most cases for the bot, it gets stuck on a corner, so to try and counteract this, i am going to move it
               # much farther in its other dimension velocity
               self.y += math.copysign(self.max_velo, self.velo['y']) # adding a bit more velocity in the direction should help the bot clip out of the corner
               already_moved_y = True
               # the velocity is also justified because one dimension of velocity will be completely cancelled out so the bot will not
               # go as fast according to the ratio defined earlier, so now all the velocity will go into the other direction
               if circle_to_rect_collision(self, wall): # checking to see if the new velocity doesn't cause a collidee
                   self.y -= math.copysign(self.max_velo, self.velo['y']) # if it does cause a collision then reverse the decision


               break
       if not already_moved_y: # if i've not already wall-slid the y, then try the vertical movement
           self.y += self.velo['y'] # try vertical


           for wall in walls:
               if circle_to_rect_collision(self, wall):
                   self.y -= self.velo['y'] # if the player collides with a wall cancel out vertical movement
                   if not already_moved_x: # if the x was already moved from the regular x movement then dont do any of ts
                       self.x += math.copysign(self.max_velo, self.velo['x'])# adding a bit more velocity in the direction should help the bot
                       #clip out of the corner
                       if circle_to_rect_collision(self, wall): # checking to see if the new velocity doesn't cause a collidee
                           self.x -= math.copysign(self.max_velo, self.velo['x']) # if it does cause a collision then reverse the decision
                   break # breaking prevents it from happening with multiple wlals


   def stuck_on_corner(self):
       if len(self.positions_list) > s['corner_stuck_check_frames_into_past']: # because this cannot happen if you are less than x frames into the game
           old_point = self.positions_list[-s['corner_stuck_check_frames_into_past']] # grabs the xth from last point in the positions list (x frames ago)


           old_x = old_point[0]
           old_y = old_point[1]


           if abs(old_x - self.x) < s['corner_stuck_check_low_dist_clamp'] and abs(old_y - self.y) < s['corner_stuck_check_low_dist_clamp']:
               # if the bot is very very close to the point it was at originally
               return True # then it is stuck on a corner!
       return False # else it is not stuck on a corner


   def pathfind(self):
       self.positions_list.append((self.x, self.y))
       if len(self.positions_list) > s['corner_stuck_check_frames_into_past']+1: # makes it so the list only contains last 6 frames (n+1)
           self.positions_list.pop(0) # it gets really a lot to have that massive of a list


       self.stuck_timer = max(0, self.stuck_timer - 1) # clamps at 0
       # self.stuck_timer is a variable that represents if the bot can / cannot lock onto the player
       # i am doing this because when the bot resets its target because it is getting stuck, it should not immediately lock onto
       # the player, because the player is probably the thing that is getting it stuck.
       # it is also just a signal that the target has been reset recently due to being stuck in generla


       if self.stuck_on_corner(): # if the bot is stuck on a corner
           self.target = None # reset the target, so that it should stop getting stuck
           self.stuck_timer = s['corner_stuck_reset_target_timer']


       if self.can_see_point(player) and self.stuck_timer == 0:
           self.target = player
       else:
           if self.target is player: # if cant see player but thats its target
               self.target = None # no more target
           # only will find a new target if there is not a target already
           if self.target is None:
               if self.smart and self.stuck_timer == 0:
                   # the reason this included stuck_timer is because that is also an all purpose timer
                   # to tell if it has been recently stuck, so it should get a random point if it has been recently stuck
                   point_chosen_index = self.get_closest_visible_point_index()
               else:
                   point_chosen_index = self.get_rand_visible_point_index()


               if point_chosen_index is not None:
                   self.target = nodes[point_chosen_index]


       if self.target is not None: # if the bot actually has a target
           if self.can_see_point(self.target): # if the bot can see its target then everything is fine
               self.move_towards_point(self.target) # move towards it!
               # draw target line (if it is currently on)
               if self.should_render_target_line:
                   line(self.target.x, self.target.y, self.x, self.y)


               if distance_squared(self, self.target) < s['bot_reached_target_clamp']**2: # if it has reached its target
                   self.target = None # get new target, aka reset the target       
           else: # if the bot cannot see its target it gets a new one
               self.target = None   


   def shoot_if_ready(self):
       if win['iters'] % s['bot_frames_per_shot'] == 0 and self.target is player: # shoot every half a second
           enemy_projectiles.append(Enemy_Projectile(self.x, self.y, self.velo.copy()))


class Enemy_Projectile:
   def __init__(self, x, y, velo):
       self.x = x
       self.y = y
       self.d = s['projectile_d']
       self.velo = velo.copy()
       self.color = "blue"
       self.active = True


       self.velo['x'] *= s['enemy_projectile_speed_factor'] # so that it moves a lot faster than the enemy because the enemy is SLOW...
       self.velo['y'] *= s['enemy_projectile_speed_factor']


       if self.velo['x'] == 0 and self.velo['y'] == 0:
           self.velo['x'] = 5


   def check_wall_collision(self, wall):
       if self.active:
           return circle_to_rect_collision(self, wall)
       return False # if inactive no collision


   def move(self):
       self.x += self.velo['x']
       self.y += self.velo['y']


   def render(self):
       if self.active:
           fill(s['bot_projectile_color'])
           circle(self.x, self.y, self.d)


   def is_outside_border(self):
       higher = self.y < 0
       lower = self.y > win['height']
       left = self.x < 0
       right = self.x > win['width']
       return (higher or lower or left or right)


   def delete_projectile(self):
       # doesn't actually delete the projectile but deactivates it
       self.active = False


   def collisions(self):
       if player.check_projectile_collision(self):
           player.health -= player.d / player.hits_to_kill
           self.delete_projectile()


       for wall in walls:
           if self.check_wall_collision(wall):
               self.delete_projectile()


class Player_Projectile:
   def __init__(self, x, y, velo, non_moving_velo):
       self.x = x
       self.y = y
       self.d = s['projectile_d']
       self.velo = velo
       self.color = "blue"
       self.active = True


       self.velo['x'] *= s['player_projectile_speed_factor'] # so that it moves at a diff speed than the player
       self.velo['y'] *= s['player_projectile_speed_factor']


       if player.sprinting:
           self.velo['x'] *= s['player_sprinting_velo_ratio'] # so that it moves faster than the player while sprinting too
           self.velo['y'] *= s['player_sprinting_velo_ratio']


       if self.velo['x'] == 0 and self.velo['y'] == 0:
           self.velo = non_moving_velo


   def move(self):
       if self.active:
           self.x += self.velo['x']
           self.y += self.velo['y']


   def check_wall_collision(self, wall):
       if self.active:
           return circle_to_rect_collision(self, wall)
       return False # if inactive no collision


   def render(self):
       fill(s['player_projectile_color'])
       if self.active:               
           circle(self.x, self.y, self.d)


   def is_outside_border(self):
       higher = self.y < 0
       lower = self.y > win['height']
       left = self.x < 0
       right = self.x > win['width']
       return (higher or lower or left or right)


   def delete_projectile(self):
       # doesn't actually delete the projectile but deactivates it so no checks will be made if inactive
       self.active = False


   def collisions(self):
       for bot in bots:
           if bot.check_projectile_collision(self):
               bot.subtract_health(self)
               self.delete_projectile()
       for wall in walls:
           if self.check_wall_collision(wall):
               self.delete_projectile()


class Player:
   def __init__(self):
       self.x = s['starting_x']
       self.y = s['starting_y']
       self.d = s['player_d']
       self.velo = {
           "x": 0,
           "y": 0
       }
       self.non_moving_projectile_velo = {
           # if the player is not moving, the projectile should default to the last direction the player is facing
           "x": 0, # so i am storing this as a vector that i can pass through to the player_projectile
           "y": 0
       }
       self.color = s['player_color']
       self.sprinting = False
       self.health = self.d
       self.stamina = self.d
       self.hits_to_kill = s['player_hits_to_kill']


   def handle_key_pressed(self, actual_key):
       if actual_key == 'left':
           self.velo['x'] -= s['player_velo']
           self.non_moving_projectile_velo['x'] = -s['player_nonmoving_projectile_velo']
           self.non_moving_projectile_velo['y'] = 0
       if actual_key == 'right':
           self.velo['x'] += s['player_velo']
           self.non_moving_projectile_velo['x'] = s['player_nonmoving_projectile_velo']
           self.non_moving_projectile_velo['y'] = 0
       if actual_key == 'up':
           self.velo['y'] -= s['player_velo']
           self.non_moving_projectile_velo['y'] = -s['player_nonmoving_projectile_velo']
           self.non_moving_projectile_velo['x'] = 0
       if actual_key == 'down':
           self.velo['y'] += s['player_velo']
           self.non_moving_projectile_velo['y'] = s['player_nonmoving_projectile_velo']
           self.non_moving_projectile_velo['x'] = 0
       if actual_key == 's':
           self.sprinting = True
       if actual_key == ' ':
           projectiles.append(Player_Projectile(self.x, self.y, self.velo.copy(), self.non_moving_projectile_velo.copy()))


   def handle_key_released(self, actual_key):
       if actual_key == 'left':
           self.velo['x'] += s['player_velo']
       if actual_key == 'right':
           self.velo['x'] -= s['player_velo']
       if actual_key == 'up':
           self.velo['y'] += s['player_velo']
       if actual_key == 'down':
           self.velo['y'] -= s['player_velo']
       if actual_key == 's':
           self.sprinting = False


   def handle_bounds(self):
       if self.x-self.d/2 > win['width']: # if the player is off the right of the screen
           self.x = -self.d/2 # move to left
       if self.x+self.d/2 < 0: # if off left side
           self.x = win['width']+self.d/2 # move to right side
       if self.y-self.d/2 > win['height']: # if off bottom side
           self.y = -self.d/2 # move to top
       if self.y+self.d/2 < 0: # if off top side
           self.y = win['height']+self.d/2 # move to bottom


   def check_projectile_collision(self, projectile):
       if projectile.active:
           distance = distance_squared(self, projectile)
           min_distance = (self.d + projectile.d) / 2
           return distance <= min_distance**2
       return False


   def subtract_rammed_health(self):
       self.health -= s['player_ram_hits_val_subtracted'] * self.d / self.hits_to_kill


   def update_stamina(self):
       player_moving = self.velo['x'] != 0 or self.velo['y'] != 0
       if self.sprinting and player_moving:
           # if you're sprinting, stamina goes down
           self.stamina = max(self.stamina-s['player_stamina_loss_rate'], 0)
       elif player_moving:
           # if you're not sprinting but you're moving, stamina goes up but at a slower rate
           self.stamina = min(self.stamina+s['player_stamina_moving_gain_rate'], player.d)
       else:
           # if you're idle, stamina goes up at a fast rate
           self.stamina = min(self.stamina+s['player_stamina_idle_gain_rate'], player.d)


       if self.stamina <= 0:
           self.sprinting = False # if you have no stamina oyu can't sprint


   def move(self):
       if self.sprinting:
           dx = self.velo['x'] * s['player_sprinting_velo_ratio']
           dy = self.velo['y'] * s['player_sprinting_velo_ratio']
       else:
           dx = self.velo['x']
           dy = self.velo['y']


       # try moving horizontally
       self.x += dx


       for wall in walls:
           if circle_to_rect_collision(self, wall):
               self.x -= dx # if the player collides with a wall cancel out the horizontal movement
               break


       self.y += dy # try vertical


       for wall in walls:
           if circle_to_rect_collision(self, wall):
               self.y -= dy # if the player collides with a wall cancel out vertical movement
               break # breaking prevents it from happening with multiple wlals


   def collides_with_enemy(self, enemy):
       if circle_collision(self, enemy):
           return True


   def render(self):
       fill(self.color)
       circle(self.x, self.y, self.d)


       # rendering health bar
       fill(s['has_health_health_bar'])
       rect(self.x-self.d/2, self.y - self.d/1.25, self.health, 5)
       fill(s['no_health_health_bar'])
       rect(self.x-self.d/2+self.health, self.y - self.d/1.25, self.d - self.health, 5)


       # rendering stanima bar
       fill(s['has_stamina_stamina_bar'])
       rect(self.x-self.d/2, self.y - self.d, self.stamina, 5)
       fill(s['no_stamina_stamina_bar'])
       rect(self.x-self.d/2+self.stamina, self.y - self.d, self.d - self.stamina, 5)


   def health_after_health_package(self):
       return min(self.health + s['player_health_package_hits_healed'] * self.d / self.hits_to_kill, self.d)


class Health_Package():
   def __init__(self, x, y, d, plus_line_width, color):
       self.x = x
       self.y = y
       self.d = d
       self.plus_line_width = plus_line_width # this represents how wide the plus rectangles are
       self.color = color
       self.active = True


   def collides_with_player(self):
       if self.active:
           return circle_collision(self, player)
           # i am treating the health package as a circle when in reality it is a plus because it is quite a bit simpler
           # and also calling two rectangle collision functions means calling 8 line collision functions and that's a little
           # expensive for what could be a lot of health packages on the board


   def render(self):
       if self.active:
           fill(self.color)
           rect(self.x - self.d/2, self.y - self.plus_line_width/2, self.d, self.plus_line_width) # draws the horizontal rectangle, centered
           rect(self.x - self.plus_line_width/2, self.y - self.d/2, self.plus_line_width, self.d) # draws the vertical rectangle, centered


player = Player()
bots = []
projectiles = []
enemy_projectiles = []
walls = []
nodes = []
health_packages = []


WALL_MAP = [
   [0, 0, 0, 0, 0, 0, 0, 0],
   [0, 0, 0, 0, 0, 0, 7, 0],
   [0, 0, 0, 1, 0, 0, 0, 0],
   [0, 0, 0, 0, 0, 0, 0, 0],
   [0, 7, 0, 0, 0, 0, 0, 0],
   [0, 0, 0, 0, 1, 0, 0, 0],
   [0, 0, 0, 0, 0, 0, 0, 0],
   [0, 0, 0, 0, 0, 0, 0, 0],
] # 1-4 correspond to walls facing left to right, with that length
 # 5-8 corresond to walls facing top to down, with that height


convert_map_to_walls()
create_all_nodes()
#create_visibility_graph() # i've commented this function out for now because i am currently not using it anymore
# and it is quite a lot of stuff to create


for i in range(s['num_dumb_bots']):
   bots.append(Bot(0)) # passing 0 into the class means bot.smart is False
for i in range(s['num_smart_bots']):
   bots.append(Bot(1)) # passing 1 into the class means bot.smart is True


def key_pressed(e):
   actual_key = e.key.name.lower()
   # reason i'm using actual_key is because key_pressed and key_released are inconsistent, and this standardizes
   # everything into lowercase keys that are actually representative of the key i pressed
   player.handle_key_pressed(actual_key)
   handle_misc_keys_pressed(actual_key)


def key_released(e):
   actual_key = e.key.name.lower()
   # reason i'm using actual_key is because key_pressed and key_released are inconsistent, and this standardizes
   # everything into lowercase keys that are actually representative of the key i pressed
   player.handle_key_released(actual_key)
   handle_misc_keys_released(actual_key)


def setup():
   size(win['width'], win['height'])
   title("Project 3 - Shooter")
   stroke(s['outline_color']) # the outline / line color is the same for everything


   global loss_font
   loss_font = create_font("Arial.ttf", 64)


def draw():
   if player.health <= 0:
       render_you_lose_text()
       return # returning the function causes the game to not do anything else, freezing the game
       # and causing nothing else to happen for the rest of the game
   win['iters'] += 1
  
   background(s['bg_color'])


   for wall in walls: # walls should render first because they are in the back
       wall.render()


   player.move() # player renders second because it should also prob be near back
   player.update_stamina()
   player.handle_bounds()
   player.render()


   for health_package in health_packages:
       health_package.render()


       if health_package.collides_with_player():
           health_package.active = False
           player.health = player.health_after_health_package()


   any_projectiles_active = False
   for projectile in projectiles:
       projectile.move()
       projectile.render()
       projectile.collisions()


       if projectile.active:
           any_projectiles_active = True
       if projectile.is_outside_border():
           projectile.delete_projectile()


   if not any_projectiles_active: # clearing the list helps with performance because even if the projectiles are inactive
       projectiles.clear() # all the checking for inactive projectiles when there are hundreds of them will become a lot


   any_enemy_projectiles_active = False
   for enemy_projectile in enemy_projectiles:
       enemy_projectile.move()
       enemy_projectile.render()
       enemy_projectile.collisions()


       if enemy_projectile.active:
           any_enemy_projectiles_active = True
       if enemy_projectile.is_outside_border():
           enemy_projectile.delete_projectile()


   # also if all the enemy projectiles are inactive (aka any_enemy_projectile_active = False), i wanna clear the enemy projectiles list
   if not any_enemy_projectiles_active:
       enemy_projectiles.clear()
  
   for bot in bots:
       bot.render()
       bot.pathfind() # pathfind() is a structural function that handles all pathfinding around walls through
       # bot target nodes, bot moving, and bot resetting nodes when it gets stuck
       bot.shoot_if_ready()


       if player.collides_with_enemy(bot):
           bot.reset() # a health package does not spawn if you collide and kill the enemy that way
           player.subtract_rammed_health() # when you ram into a player you lose some amount of health


       if bot.health <= 0:
           health_packages.append(Health_Package(bot.x, bot.y, 25, 5, "black"))
           bot.reset()
   #reason i haven't decided to render the visibility graph was because it is obstructive to player vision and kinda laggy
   #render_visibility_graph()


   if win['iters'] % 60 == 0:
       print(
           "projectiles:", len(projectiles),
           "enemy projectiles:", len(enemy_projectiles),
           "health packages", len(health_packages),
           "bot pos hist:", len(bots[0].positions_list)
       ) # diagnostics for list lengths to see if that is causing lag


run()