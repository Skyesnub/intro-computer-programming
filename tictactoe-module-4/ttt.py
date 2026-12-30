#!/usr/bin/env python3
"""
Tic-tac-toe for bots. You don't need to read this file.

    python3 ttt.py you random               you play against a bot
    python3 ttt.py my_bot.py random         watch one game
    python3 ttt.py my_bot.py random --games 100   play 100, show the tally
    python3 ttt.py ana.py ben.py --games 100      two classmates' bots

House bots: random, eager, perfect.
"""
import argparse
import importlib.util
import os
import random
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from helpers import LINES, empty_squares, winner, other  # noqa: E402


def show(board):
    def cell(i):
        return board[i] if board[i] != " " else str(i)
    rows = []
    for r in range(3):
        rows.append(" " + " | ".join(cell(3 * r + c) for c in range(3)))
    return "\n---+---+---\n".join(rows)


class Crash(Exception):
    pass


def ask(bot, name, board, me):
    try:
        move = bot(list(board), me)
    except Exception:
        raise Crash(f"{name} crashed:\n\n{traceback.format_exc()}\nThe board it was given:\n{show(board)}")
    if not isinstance(move, int) or not 0 <= move <= 8 or board[move] != " ":
        raise Crash(f"{name} (playing {me}) returned {move!r}, which isn't an empty square.\n"
                    f"The board it was given:\n{show(board)}\n"
                    f"Empty squares were {empty_squares(board)}")
    return move


def play(bots, names, verbose=False, delay=0.01):
    """bots[0] plays X and goes first. Returns 'X', 'O' or 'draw'."""
    board = [" "] * 9
    turn = 0
    while True:
        me = "XO"[turn % 2]
        i = turn % 2
        if bots[i] == "human":
            print("\n" + show(board) + "\n")
            while True:
                raw = input(f"You're {me}. Which square? ").strip()
                if raw.isdigit() and int(raw) in empty_squares(board):
                    move = int(raw)
                    break
                print(f"Pick one of {empty_squares(board)}")
        else:
            move = ask(bots[i], names[i], board, me)
            if verbose:
                print(f"\n{names[i]} ({me}) takes {move}")
        board[move] = me
        if verbose:
            if bots[i] != "human":
                time.sleep(delay)
            print(show(board))
        w = winner(board)
        if w:
            return w
        if not empty_squares(board):
            return "draw"
        turn += 1


def load(spec):
    if spec == "you":
        return "human", "you"
    if spec.endswith(".py") or os.path.exists(spec):
        path = spec if os.path.exists(spec) else os.path.join(HERE, spec)
        if not os.path.exists(path):
            sys.exit(f"Can't find a file called {spec}")
        load.n = getattr(load, "n", 0) + 1
        s = importlib.util.spec_from_file_location(f"bot{load.n}", path)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        if not hasattr(m, "choose_move"):
            sys.exit(f"{spec} needs a function called choose_move(board, me)")
        return m.choose_move, os.path.splitext(os.path.basename(path))[0]
    import house_bots
    if not hasattr(house_bots, spec):
        sys.exit(f"No house bot called '{spec}'. Try random, eager or perfect.")
    return getattr(house_bots, spec), spec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--games", type=int, default=0)
    args = ap.parse_args()
    a, na = load(args.a)
    b, nb = load(args.b)
    if na == nb:
        na, nb = na + "-1", nb + "-2"

    try:
        if args.games:
            if "human" in (a, b):
                sys.exit("--games is for bots. Leave it off to play a game yourself.")
            tally = {na: [0, 0, 0], nb: [0, 0, 0]}  # wins, draws, losses
            for g in range(args.games):
                order = [(a, na), (b, nb)] if g % 2 == 0 else [(b, nb), (a, na)]
                res = play([o[0] for o in order], [o[1] for o in order])
                for k, (_, n) in enumerate(order):
                    if res == "draw":
                        tally[n][1] += 1
                    elif res == "XO"[k]:
                        tally[n][0] += 1
                    else:
                        tally[n][2] += 1
            w = max(len(na), len(nb))
            print(f"\n{args.games} games, taking turns going first\n")
            print(f"  {'':{w}}   wins  draws  losses")
            for n in (na, nb):
                print(f"  {n:{w}}   {tally[n][0]:4}  {tally[n][1]:5}  {tally[n][2]:6}")
            print()
        else:
            print(f"\n{na} is X and goes first. {nb} is O.\n")
            res = play([a, b], [na, nb], verbose=True)
            print()
            print("Draw." if res == "draw" else f"{na if res == 'X' else nb} ({res}) wins.")
    except Crash as e:
        print("\n" + str(e))
    except (KeyboardInterrupt, EOFError):
        print("\nStopped.")


if __name__ == "__main__":
    main()
