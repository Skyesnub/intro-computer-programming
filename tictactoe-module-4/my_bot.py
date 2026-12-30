"""
my_bot.py - your tic-tac-toe bot.

Every time it's your bot's turn, the game calls choose_move(board, me).

  board   a list of 9 strings, "X", "O" or " " (a space means empty)
  me      "X" or "O", whichever your bot is playing this game

Return the number of an empty square:

     0 | 1 | 2
    ---+---+---
     3 | 4 | 5
    ---+---+---
     6 | 7 | 8

Helpers (from helpers.py):
  empty_squares(board)   list of empty squares, e.g. [0, 3, 8]
  winner(board)          "X", "O" or None
  other(me)              the other player's letter
  LINES                  the 8 lines of three, e.g. (0, 4, 8)

Try it:    python3 ttt.py my_bot.py random
Series:    python3 ttt.py my_bot.py random --games 100
"""
import random

from helpers import LINES, empty_squares, winner, other

def will_win(board, me):
    for sq in empty_squares(board):
        board[sq] = me
        won = winner(board) == me
        board[sq] = " "
        if won:
            return sq
    return -1

def will_lose(board, other):
    for sq in empty_squares(board):
        board[sq] = other
        lost = winner(board) == other
        board[sq] = " "
        if lost:
            return sq
    return -1

def square_empty(square, board):
    return board[square] != "X" and board[square] != "O"

def choose_move(board, me):
    my_corner = 0
    center = 4
    corners = [0,2,6,8]
    edges = [1,5,3,7]
    non_opposing_edge_pairs = [[1, 3], [1, 5], [7, 3], [7, 5]]
    non_opposing_edge_pair_counters = [0, 2, 6, 8]
    corner_edge_fork_pairs = [[0,7], [0,5], [6,1], [6,5], [8,1], [8,3], [2,7], [2,3]]
    corner_edge_fork_pair_counters = [6, 2, 0, 8, 2, 6, 8, 0]

    # makes it so now i know who i am and who the other is
    other = 'X'
    if me == 'X':
        other = 'O'

    # will take a win when it sees it and block a win when it sees it
    if will_win(board, me) != -1:
        return will_win(board, me)
    if will_lose(board, other) != -1:
        return will_lose(board, other)

    # calculating the amount of squares left
    squares_left = 9
    for square in board:
        if square == me or square == other:
            squares_left -= 1

    if other not in board and me not in board: # if board is empty:
        return my_corner # return the corner
    # from now on, the board is not empty
    if me not in board and other in board: # if i am 2nd, and the board is empty except for 1 opponent move
        if square_empty(center, board): # if the center is empty
            return center
        else: # if the center was not empty
            for corner in corners:
                if square_empty(corner, board):
                    return corner # take any corner
    # from now on, both me and the other have made a move
    if squares_left == 7: # take corners when they are open on 2nd turn
        for edge in edges: # if the edge was taken by the bot:
            if board[edge] == other:
                return center # then go in the center
        # otherwise go in a corner
        for corner in corners:
            if square_empty(corner, board):
                return corner # take any corner
    if squares_left == 6: # im second and this is the second round of turns
        # center should already be taken by me or opponent
        # there are no wins for me or the other because that has already passed

        # EDGE CASE: diagonal x - o - x line across the middle: should not play a corner
        if board[4] == me:
            if (board[0] == other and board[8] == other) or (board[2] == other and board[6] == other): # if this edge case happens
                for edge in edges:
                    if square_empty(edge, board):
                        return edge # here, i need to play the edge to create a threat

        # EDGE CASE: bot takes two non-opposing edges
        for pair_index in range(len(non_opposing_edge_pairs)):
            edge1, edge2 = non_opposing_edge_pairs[pair_index]
            counter = non_opposing_edge_pair_counters[pair_index]
            
            if board[edge1] == other and board[edge2] == other and square_empty(counter, board):
                # if this fork threatening edge pair is taken, then return the counter to that edge pair
                return counter

        # EDGE CASE: bot takes a corner and a non-adjacent edge
        for pair_index in range(len(corner_edge_fork_pairs)):
            corner, edge = corner_edge_fork_pairs[pair_index]
            counter = corner_edge_fork_pair_counters[pair_index]
            
            if board[corner] == other and board[edge] == other and square_empty(counter, board):
                return counter

        for corner in corners: # the only way i win in this case is if i play a corner, so that i create a threat
            if square_empty(corner, board): # to avoid getting forked
                return corner # take any corner
    if squares_left == 5: # go in available corner
        for corner in corners:
            if square_empty(corner, board):
                return corner # take any corner
        
    return random.choice(empty_squares(board))
