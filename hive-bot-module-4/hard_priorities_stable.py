import hive
import random                

def distance_between(place_1, place_2, avoid_sqs=None): # purely to simplify
    if avoid_sqs == None:
        return hive.utils.length((place_1['x'], place_1['y']), (place_2['x'], place_2['y']))
    return hive.utils.length((place_1['x'], place_1['y']), (place_2['x'], place_2['y']), avoid=avoid_sqs)

def path_between(place_1, place_2, avoid_sqs=None): # purely to simplify as well
    if avoid_sqs == None:
        return hive.utils.towards((place_1['x'], place_1['y']), (place_2['x'], place_2['y']))
    return hive.utils.towards((place_1['x'], place_1['y']), (place_2['x'], place_2['y']), avoid=avoid_sqs)

def run_from(me, scary_stuff, walls): # me should be me, scary_stuff should be a list, walls should be the list of walls
    wall_coords = {(w['x'], w['y']) for w in walls} # set of all the walls
    close_valid_spots = []

    for x in range(0,15):
        for y in range(0,15):
            dict_coords = {'x': x, 'y': y}
            dist_to_spot = distance_between(me, dict_coords)
            if (x,y) in wall_coords or dist_to_spot > 5: # only close spots count, i don't wanna run all the way across the map
                continue # this will skip this x,y and move on to the next y by continuing the loop except for this iter
            close_valid_spots.append(dict_coords)

    best_spot = {
        'score': -10000, # unlike other score, this time higher score = better
        'x': 0, # all temp values, will be changed
        'y': 0,
    }

    for close_spot in close_valid_spots:
        score = 0 # lower score = better
        for scary_thing in scary_stuff:
            score += distance_between(close_spot, scary_thing)
            
        score -= distance_between(me, close_spot, avoid_sqs=[(bee['x'], bee['y']) for bee in scary_stuff])

        if score >= best_spot['score']:
            best_spot['score'] = score
            best_spot['x'] = close_spot['x']
            best_spot['y'] = close_spot['y']

    return path_between(me, best_spot, avoid_sqs=[(bee['x'], bee['y']) for bee in scary_stuff])

@hive.move
def move(data):
    flowers = data['flowers']
    me = data['self']
    my_hive = data['hive']
    bees = data['players']
    hives = data['hives']
    walls = data['walls']

    rounds_left = 250 - data['game']['turn'] + 1

    best_flower = {
        'index': 0,
        'score': 100000, # the less score the better
    }

    # first priority is to head back to hive no matter what if its the last round you can head back
    if rounds_left == distance_between(me, my_hive) or rounds_left - 1 == distance_between(me, my_hive):
        return path_between(me, my_hive)

    hives_to_avoid = []
    for beehive in hives:
        if beehive['player'] != me['id']:
            attached_bee_id = beehive['player']
            attached_bee = None

            for bee in bees:
                if bee['id'] == attached_bee_id:
                    attached_bee = bee

            if distance_between(beehive, attached_bee) <= 4: # if the bee is close to their hive, i wanna avoid allat
                hives_to_avoid.append(beehive)
            else:
                if beehive['pollen'] >= 300 and distance_between(me, beehive) < 7: # steal the hive's pollen if there is quite a bit and decently close
                    return path_between(me, beehive)

    if me['pollen'] <= 200: # if i have less than 200 pollen, go to the best flower or if a rich bee is close, chase it
        for bee in bees: # prioritizing chasing rich bees
            if bee != me: 
                travel_length = distance_between(me, bee)
                if bee['pollen'] > 300 and travel_length <= 5: # rich bee that's close
                    rich_bee_path = path_between(me, bee)
                    print("chasing a bee")
                    return rich_bee_path

        for flower_index in range(len(flowers)):
            travel_length = distance_between(me, flowers[flower_index])
            pollen = flowers[flower_index]['pollen'] + 1e-4 # 1e-4 prevents division by 0
            score = travel_length / pollen # more pollen = lower score = better, higher travel = higher score = worse
            if score < best_flower['score']:
                best_flower['index'] = flower_index # find closest flower
                best_flower['score'] = score # update the closest flower length
        return path_between(me, flowers[best_flower['index']])

    else: # if lots of money, start heading back
        bees_to_avoid = []
        plagued_bees = []
        for bee in bees:
            if bee != me:
                diff_in_pollen = me['pollen'] - bee['pollen']

                if diff_in_pollen > 30:
                    bees_to_avoid.append((bee['x'], bee['y']))
                if diff_in_pollen >= 200 and distance_between(me, bee) < 3:
                    plagued_bees.append(bee) # different because run_from requires a dict

        if plagued_bees != []: # if there are plagued bees that are nearby
            return run_from(me, plagued_bees, walls)

        for flower_index in range(len(flowers)):
            travel_length = distance_between(me, flowers[flower_index], avoid_sqs=bees_to_avoid)
            pollen = flowers[flower_index]['pollen'] + 1e-4 # 1e-4 prevents division by 0
            # quick pit stops if they're QUICK and worth it
            if pollen > 50 and travel_length <= 5:
                print("pit stop")
                return path_between(me, flowers[flower_index], avoid_sqs=bees_to_avoid)
                
        # otherwise to hive
        return path_between(me, my_hive, avoid_sqs=bees_to_avoid)

hive.test()