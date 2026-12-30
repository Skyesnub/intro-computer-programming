# Tic-Tac-Toe Bots

You know the game already. Today you're not the one playing it. You'll write a function that plays it for you, and then see how well different ways of organizing that function hold up.

**By the end you'll have:**

- a bot that almost never loses to one that picks squares at random
- the same bot built two different ways, so you can compare them


---

## 1. Play it yourself

In the terminal, from this folder:

```
python3 ttt.py you random
```

You type a square number when it's your turn. The squares are numbered like this:

```
 0 | 1 | 2
---+---+---
 3 | 4 | 5
---+---+---
 6 | 7 | 8
```

Then try `python3 ttt.py you perfect`. It's worth playing a few games against that one.

---

## 2. One function

Open `my_bot.py`. The bot is one function, `choose_move(board, me)`. The game hands it the board as a list of 9 strings (`"X"`, `"O"`, or `" "` for empty) plus `me`, the letter it's playing, and the function returns the number of a square. At the moment it picks any empty square at random.

Watch it play one game, then play a hundred:

```
python3 ttt.py my_bot.py random
python3 ttt.py my_bot.py random --games 100
```

**Make it take a win when there's one on the board.** One way to check a square is to try it: put your letter there, ask `winner(board)` whether that won, then put the space back.

```python
for sq in empty_squares(board):
    board[sq] = me
    won = winner(board) == me
    board[sq] = " "
    if won:
        ...
```

**Before you run the series again, write down how many of the 100 games you expect it to lose.** Then run it.

---

## 3. Small jobs

Here are some other things a good player does:

- blocks the other player when they're one away from a win
- takes the center if it's free
- takes a corner if one is free

Give each one **its own small function**. It takes `board` and `me`, and returns a square if it has something to do, or `None` if it doesn't. Your win check from Section 2 becomes the first of these:

```python
def win(board, me):
    ...            # a square, or None

def block(board, me):
    ...

def center(board, me):
    ...
```

`choose_move` then just asks each one in turn and takes the first answer it gets:

```python
JOBS = [win, block, center]

def choose_move(board, me):
    for job in JOBS:
        move = job(board, me)
        if move is not None:
            return move
    return random.choice(empty_squares(board))
```

Run a hundred games against `random` after each new job goes in, then against `eager`, which takes a win when it sees one and otherwise plays anywhere.

**Swap `win` and `block` in the list. Before you run it, write down what you think will change in the tally.**

**What you just built has a name.** Splitting the bot's thinking into separate jobs, each one able to say "I've got this" or "not me", and putting them in a **priority order**, is a **task-based** bot. The list is the whole strategy. Adding a behaviour means writing one more small function and deciding where it goes in the line.

---

## 4. Points instead of a queue

Here's the same idea organized a different way. Instead of asking jobs in order, give **every empty square a score** and take the highest one.

```python
def score(board, sq, me):
    points = 0
    ...
    return points

def choose_move(board, me):
    return max(empty_squares(board), key=lambda sq: score(board, sq, me))
```

A square that wins might be worth a lot of points, one that blocks a bit less, the center a few. You decide the numbers. `LINES` lists all eight lines of three, which lets a square earn points for every line it's part of.

Get it to the point where it loses no more often than your task bot. Then try a square that's worth something for two reasons at once, like a block that also sets up a line of your own. Which version of your bot handles that more easily?

**This one has a name too.** Choosing by giving every option a number is **utility-based**, and the scoring function is the utility.

| | How it decides | Easy to... | Gets awkward when... |
|---|---|---|---|
| One big function | a chain of `if`s, top to bottom | start | it grows |
| Task-based | asks each job in priority order, first answer wins | add, remove and reorder behaviours | two jobs both have a good point |
| Utility-based | scores every option, picks the best | weigh several reasons at once | the numbers need a lot of tuning |

---

## 5. Play somebody

```
python3 ttt.py my_bot.py perfect --games 100
python3 ttt.py my_bot.py their_bot.py --games 100
```

`perfect` can't lose. Against it, the best a bot can do is draw every game. Find somebody whose bot is organized differently from yours, and bet on the tally in writing before you run it.

### Big Question

Hive is much bigger than tic-tac-toe. Your bot gets far more information, has far more it could do, and comes with built-in helpers such as a pathfinder and a distance finder.

Not how to code it. **List the jobs a Hive bot would need, in priority order.** Then mark one place where you'd rather have a score than a fixed order, and say why.

---

### 🚀 Push Further (Optional)

- **Draw against `perfect` every time.** If it still beats you now and then, watch one of those games (`python3 ttt.py my_bot.py perfect`). The move that beats you is called a *fork*. What job would stop one?
- **Set up forks of your own.** A fork is a move that makes two lines at once, each one move from a win. What would a job that looks for one have to check?
- **Look ahead.** `perfect` doesn't use jobs or scores. For every move, it plays out every possible rest of the game. How many games is that from an empty board? Why does it work for tic-tac-toe, and why might it not work for Hive?
- **Break a classmate's bot.** Find a game it loses that it shouldn't. What situation did its author not think of?
