import hive
import random 

CONSTS = {
    'hive_pollen_collected_per_turn': 10,
    'rounds': 250,
    'num_bees': 4,
}

SETTINGS = {
    'enemy_bee_defense_weight': 10,
    'running_bee_base_penalty': 3,
    'home_coefficient': 0, # previously this was not 0, but i noticed that my pollen was way safer in my hands than in my hive, 
                           # as people would steal from it
    'pollen_diff_to_avoid': 60,
    'bee_penalty_dampener': 0.35,
    'min_bee_penalty': 0.25,
    'bee_penalty_increase_rate': 0.3,
    'dist_to_not_pursue_hive': 3,
    'rounds_buffer_to_return_home': 5,
}

c = CONSTS
s = SETTINGS

opponent_escape_data = []

for i in range(c['num_bees']-1):
    opponent_escape_data.append({
        'id': None,
        'chase_penalty': 1,
    })

def distance_between(place_1, place_2, avoid_sqs=None): # purely to simplify
    if avoid_sqs == None:
        return hive.utils.length((place_1['x'], place_1['y']), (place_2['x'], place_2['y']))
    return hive.utils.length((place_1['x'], place_1['y']), (place_2['x'], place_2['y']), avoid=avoid_sqs)

def path_between(place_1, place_2, avoid_sqs=None): # purely to simplify as well
    if avoid_sqs == None:
        return hive.utils.towards((place_1['x'], place_1['y']), (place_2['x'], place_2['y']))
    return hive.utils.towards((place_1['x'], place_1['y']), (place_2['x'], place_2['y']), avoid=avoid_sqs)

def evaluate_utility(me, goal, goal_pollen, goal_type, avoid_map, enemy=None):
    if (goal['x'], goal['y']) in avoid_map and goal_type != 'home': 
        # exception for home, because otherwise it would just not go home if there is a bee sitting on my hive (and they have low pollen)
        return -float('inf')

    distance_me_goal = distance_between(me, goal, avoid_sqs=avoid_map)
    if distance_me_goal == 0 and (me['x'], me['y']) != (goal['x'], goal['y']):
        return -float('inf')
    # this is because the hive module returns a distance of 0 when the path is impossible, which jacks up my util calculations
    # basically if the bees are forming a wall against a flower until there's no way to reach it, it will try and go to that flower bc high util
    # but since it's impossible, it will just stay
    # i want to avoid this, so this is a checker to see if the distance is 0 and if im not there

    # scoring based system, includes all ways you can get pollen
    if goal_type == 'flower':
        return goal_pollen / max(distance_me_goal, 1e-6)
    elif goal_type == 'hive':
        # most complicated one, takes into account the distance between me and the hive, 
        # how much pollen it has, 
        # and how close the enemy is
        if distance_between(goal, enemy) <= s['dist_to_not_pursue_hive']:
            return 0 # i should not pursue this goal if the defending bee is super super close

        numerator = goal_pollen
        denominator = max((
            distance_me_goal +
            goal_pollen / c['hive_pollen_collected_per_turn'] +
            s['enemy_bee_defense_weight'] / max(distance_between(goal, enemy), 1e-6)
        ), 1e-6)
        return numerator / denominator
    elif goal_type == 'bee':
        """
        my algorithm uses a personal penalty for each bee, based on how many turns I've been chasing that bee,
        and also how many times i've caught that bee. this personal penalty is calculated into the final utility
        """
        personal_penalty = None
        for opponent in opponent_escape_data:
            if goal['id'] == opponent['id']:
                personal_penalty = opponent['chase_penalty']
        # i reassign the variable personal_penalty to the penalty assigned to that bee's id sometime in the loop

        numerator = (goal_pollen - me['pollen']) / 2
        denominator = max((
            distance_me_goal * s['running_bee_base_penalty'] * personal_penalty # personalized a penalty for each individual bee based on chasing them in the past
        ), 1e-6)
        return numerator / denominator
    elif goal_type == 'home':
        return me['pollen'] / max(distance_me_goal, 1e-6) * s['home_coefficient']

def new_goal(best_goal, goal, goal_utility, goal_type): # compares new goal and best goal to replace the old best goal if necessary
    if best_goal['utility'] > goal_utility:
        return best_goal
    return {
        'utility': goal_utility,
        'goal': goal,
        'type': goal_type
    }

def clip_to_boundaries(x, y):
    new_x = min(max(x, 0), 15) 
    new_y = min(max(y, 0), 15) 
    # using both a min/max to clip it between 0 and 15, to prevent a lit error of some kind in the hive module
    return (new_x, new_y)

def create_avoid_map(me, bees, my_hive):
    bees_to_avoid = []
    squares_to_avoid = [(my_hive['x'], my_hive['y'])]
    squares_to_avoid_without_my_hive = []
    # i've separated these two lists, because i should not avoid my own hive when returning home at the end.
    # i seek to actively avoid my hive because i would get stolen from otherwise

    for bee in bees:
        if me['pollen'] - s['pollen_diff_to_avoid'] > bee['pollen']: # if the difference is anything under this, it shouldnt matter much
            bees_to_avoid.append((bee['x'], bee['y']))
            squares_to_avoid.append((bee['x'], bee['y']))
            squares_to_avoid_without_my_hive.append((bee['x'], bee['y']))
    
    for bee in bees_to_avoid:
        squares_to_avoid.append(clip_to_boundaries(bee[0]-1, bee[1]))
        squares_to_avoid.append(clip_to_boundaries(bee[0]+1, bee[1]))
        squares_to_avoid.append(clip_to_boundaries(bee[0], bee[1]-1))
        squares_to_avoid.append(clip_to_boundaries(bee[0], bee[1]+1))
        # this does not create a full square around the bee, 
        # but it creates places to avoid that are all one move from the bee

    return squares_to_avoid, squares_to_avoid_without_my_hive
    
@hive.move
def move(data):
    flowers = data['flowers']
    me = data['self']
    my_hive = data['hive']
    bees = data['players']
    hives = data['hives']
    walls = data['walls']
    avoid_map, avoid_map_without_home = create_avoid_map(me, bees, my_hive)

    rounds_left = c['rounds'] - data['game']['turn'] + 1

    # SETUP, adding bee ids that arent mine to the opponent escape data list
    if rounds_left == c['rounds']:
        for bee in bees:
            if bee['id'] != me['id']:
                for opponent in opponent_escape_data:
                    if opponent['id'] == None:
                        opponent['id'] = bee['id']
                        break

    # biggest priority is to head back to hive no matter what if its the last round you can head back
    # the rounds_left - 1 check helps prevent a situation where in one frame, you are one round too early to head back,
    # but you end up running away from the hive on that turn and end up being one round too late to head back
    if distance_between(me, my_hive, avoid_sqs=avoid_map_without_home) + s['rounds_buffer_to_return_home'] >= rounds_left:
        print("returning back!")
        return path_between(me, my_hive, avoid_sqs=avoid_map_without_home)

    """
    read me if you want info:

    the rest of the algorithm is a scoring based system that combines every possible way you can get pollen 
    (as well as returning to hive)

    using the evaluate_utility() function i made, it will calculate the score of everything and choose the thing
    that produced the highest score

    the new_goal() function i made compares the old goal's and new goal's scores, and returns what the dictionary
    should be regardless of whether it was changed or not.
    """

    best_goal = {
        'utility': -float('inf'),
        'goal': None,
        'type': None,
    }

    for flower in flowers:
        goal_utility = evaluate_utility(me, flower, flower['pollen'], 'flower', avoid_map)
        best_goal = new_goal(best_goal, flower, goal_utility, 'flower')
    for beehive in hives:
        if beehive['player'] != me['id']: # checking to see if this is not my own hive
            attached_bee_id = beehive['player']
            attached_bee = None

            for bee in bees: # checking to see which bee this hive belongs to
                if bee['id'] == attached_bee_id:
                    attached_bee = bee

            goal_utility = evaluate_utility(me, beehive, beehive['pollen'], 'hive', avoid_map, enemy=attached_bee)
            best_goal = new_goal(best_goal, beehive, goal_utility, 'beehive')
    for bee in bees:
        if bee['id'] != me['id']:
            goal_utility = evaluate_utility(me, bee, bee['pollen'], 'bee', avoid_map)
            best_goal = new_goal(best_goal, bee, goal_utility, 'bee')
    # evaluating utility for home as well
    goal_utility = evaluate_utility(me, my_hive, None, 'home', avoid_map)
    best_goal = new_goal(best_goal, my_hive, goal_utility, 'home')

    print(
        f"Goal: {best_goal['type']} "
        f"at ({best_goal['goal']['x']}, {best_goal['goal']['y']})"
    )

    # BEE PERSONAL SCORES CODE
    if best_goal['type'] == 'bee':
        id = best_goal['goal']['id']
        for opponent in opponent_escape_data: # identifying that bee's id in reference to my dictionary on personalized bee penalties
            if opponent['id'] == id:
                opponent['chase_penalty'] += s['bee_penalty_increase_rate'] # increases the penalty, discouraging chasing after a while

    # if i'm in another bee, that likely means i've succeeded in chasing, since it's unlikely that i get cornered while i myself am being chased
    for bee in bees:
        id = bee['id']
        if (bee['x'], bee['y']) == (me['x'], me['y']):
            for opponent in opponent_escape_data:
                if opponent['id'] == id:
                    opponent['chase_penalty'] = max(s['min_bee_penalty'], opponent['chase_penalty'] * s['bee_penalty_dampener']) 
                    # lowering the chasing penalty because i succeeded in chasing

    return path_between(me, best_goal['goal'], avoid_sqs=avoid_map)

hive.test()