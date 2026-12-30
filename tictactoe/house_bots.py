"""
The house bots. Each is a choose_move(board, me) function, same as yours.
They're opponents, not examples, so there's no need to read them.
"""
import random as _r

from helpers import LINES, empty_squares, winner, other


def random(board, me):
    """Any empty square."""
    return _r.choice(empty_squares(board))


def eager(board, me):
    """Takes a win when it sees one. Otherwise, any empty square."""
    for sq in empty_squares(board):
        board[sq] = me
        won = winner(board) == me
        board[sq] = " "
        if won:
            return sq
    return _r.choice(empty_squares(board))

_memo = {}


def _value(board, to_move, me):
    key = (tuple(board), to_move, me)
    if key in _memo:
        return _memo[key]
    _memo[key] = v = _value_raw(board, to_move, me)
    return v


def _value_raw(board, to_move, me):
    w = winner(board)
    if w == me:
        return 1
    if w is not None:
        return -1
    empty = empty_squares(board)
    if not empty:
        return 0
    results = []
    for sq in empty:
        board[sq] = to_move
        results.append(_value(board, other(to_move), me))
        board[sq] = " "
    return max(results) if to_move == me else min(results)


def perfect(board, me):
    """Never loses. Picks at random among its best moves, so its games vary."""
    best, best_v = [], None
    for sq in empty_squares(board):
        board[sq] = me
        v = _value(board, other(me), me)
        board[sq] = " "
        if best_v is None or v > best_v:
            best, best_v = [sq], v
        elif v == best_v:
            best.append(sq)
    return _r.choice(best)
