"""
Helpers your bot can use. Put this line at the top of my_bot.py to get them:

    from helpers import LINES, empty_squares, winner, other

The board is a list of 9 strings, "X", "O" or " " (a space means empty),
numbered like this:

     0 | 1 | 2
    ---+---+---
     3 | 4 | 5
    ---+---+---
     6 | 7 | 8
"""

# The 8 ways to get three in a row
LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
]


def empty_squares(board):
    """A list of the squares nobody has taken yet, e.g. [0, 3, 8]."""
    return [i for i in range(9) if board[i] == " "]


def winner(board):
    """'X' or 'O' if somebody has three in a row, otherwise None."""
    for a, b, c in LINES:
        if board[a] != " " and board[a] == board[b] == board[c]:
            return board[a]
    return None


def other(player):
    """other('X') is 'O', and other('O') is 'X'."""
    return "O" if player == "X" else "X"
