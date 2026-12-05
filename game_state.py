# ------------------------------------------
# Atom Catcher - CHE120 Final Project
# University of Waterloo, Ontario
#
# Group members:
#   - Emerson Eliuk (EE)
#   - Kiera Yoon (KY)
#   - Umar Rawther (UR)
#   - Youssef Elgendy (YE)
#
# game_state.py | score, lives, streak and difficulty.
# Written by: Umar Rawther (UR)
# ------------------------------------------

# This file is plain Python (no pygame), so it can be tested on its own with:
#     python -m doctest game_state.py -v

import random      # For picking random molecules in endless mode (Lecture 11)
import chemistry   # Kiera's file: the molecule and level data
import rules       # Emerson's file: the catch rules


def new_game():
    """ () -> dict

    Return a dictionary holding the starting values of a new game: the
    score, lives, streak and speed step.

    Keeping everything that changes during the game in one dictionary means
    main.py doesn't need lots of separate variables, and starting a new game
    resets everything at once.

    >>> new_game()["lives"]
    3
    >>> new_game()["score"]
    0
    """
    # Sets up the starting values of a new game in a dictionary.
    state = {
        "score": 0, # The score starts at 0.
        "lives": 3, # The player starts with 3 lives.
        "streak": 0, # The streak starts at 0.
        "speed_step": 0, # The speed step starts at 0.
        "next_life_at": 1000, # The player starts with 3 lives, and will gain an extra life at 1000 points.
        "level_index": 0, # Which level we are on (0 is the first level).
        "molecule_index": 0, # Which molecule in the level we are building.
        "level_molecules": list(chemistry.LEVELS[0]["molecules"]), # Molecules to build this level (a copy, so Kiera's data never changes).
        "target_formula": chemistry.LEVELS[0]["molecules"][0], # The molecule being built right now.
        "collected": {}, # Atoms caught so far for this molecule, e.g. {"H": 1}.
        "caught_order": [], # The order atoms were caught in, so a free radical can knock out the last one.
        "catalyst_timer": 0.0, # Seconds of catalyst pull left (0 means no catalyst).
        "seen_specials": [], # Special drops the player has already seen, so each message only shows once.
    }
    return state # Returns the dictionary with the starting values of a new game.


def streak_multiplier(streak):
    """ (int) -> int

    Return the streak multiplier for the given streak. I based the streak multiplier off of a popular game called Guitar Hero.
    The streak is the number of consecutive catches. The streak multiplier is 1 for a streak of 0-9, 2 for a streak of 10-19, 3 for a streak of 20-29, and 4 for a streak of 30 or more.

    >>> streak_multiplier(0)
    1
    >>> streak_multiplier(9)
    1
    >>> streak_multiplier(10)
    2
    >>> streak_multiplier(25)
    3
    >>> streak_multiplier(500)
    4
    """
    if streak < 10:
        return 1
    elif streak < 20:
        return 2
    elif streak < 30:
        return 3
    else:
        return 4

def add_points(state, points):
    """ (dict, int) -> NoneType

    Add the given points to the game state and update the score and lives accordingly.

    >>> s = new_game()
    >>> s["lives"] = 2
    >>> add_points(s, 1000)
    >>> s["score"], s["lives"]
    (1000, 3)
    """
    state["score"] += points # add the points to the score
    while state["score"] >= state["next_life_at"]: # while, not if: one big bonus can cross more than one 1,000-point mark
        state["next_life_at"] += 1000 # the next extra life is 1,000 points further on
        if state["lives"] < 3: # lives are capped at 3
            state["lives"] += 1 # give back a life

def lose_life(state):
    """ (dict) -> NoneType

    Lose a life, reset the streak to 0, and slow the game down by 2 speed steps.

    >>> s = new_game()
    >>> s["streak"] = 12
    >>> lose_life(s)
    >>> s["lives"], s["streak"]
    (2, 0)
    """
    state["lives"] -= 1 # Lose a life.
    state["streak"] = 0 # Reset the streak to 0 when a life is lost.
    state["speed_step"] = max(0, state["speed_step"] - 2) # slow down by 2 steps; max stops it going below 0


def fall_speed(step):
    """ (int) -> float

    Return how fast atoms fall (pixels per second) at this speed step.
    Starts at 120, goes up 8% per step, and never goes above 300.

    >>> fall_speed(0)
    120.0
    >>> round(fall_speed(10), 1)
    216.0
    >>> fall_speed(1000)
    300.0
    """
    return min(120 * (1 + 0.08 * step), 300.0) # min caps the speed at 300 so the game never becomes impossible.


def spawn_interval(step):
    """ (int) -> float

    Return the number of seconds between new atoms at this speed step.
    Starts at 1.2, drops 0.05 per step, and never goes below 0.35.

    >>> spawn_interval(0)
    1.2
    >>> round(spawn_interval(10), 2)
    0.7
    >>> spawn_interval(1000)
    0.35
    """
    return max(0.35, 1.2 - 0.05 * step) # max stops it going below 0.35 seconds.


def needed_chance(step):
    """ (int) -> float

    Return the chance (0 to 1) that the next atom is one the player needs.
    Starts at 0.60, drops 0.03 per step, and never goes below 0.35.

    >>> needed_chance(0)
    0.6
    >>> round(needed_chance(5), 2)
    0.45
    >>> needed_chance(1000)
    0.35
    """
    return max(0.35, 0.60 - 0.03 * step) # max keeps the game fair by never going below 35%.


def current_target(state):
    """ (dict) -> dict

    Return the atoms needed for the molecule being built right now.

    >>> current_target(new_game())
    {'H': 2, 'O': 1}
    """
    return chemistry.MOLECULES[state["target_formula"]]["atoms"] # atom counts for the molecule being built, e.g. {'H': 2, 'O': 1}


def on_catch(state, symbol, kind="normal"):
    """ (dict, str, str) -> str

    Apply the rules for an atom caught in the beaker and return what
    happened: 'wrong', 'good', 'complete', 'radical' or 'catalyst'.
    kind is 'normal', 'radical' or 'catalyst' (noble gases are never
    caught, because they pass straight through the beaker).

    >>> s = new_game()
    >>> on_catch(s, "N")
    'wrong'
    >>> s["lives"]
    2
    >>> on_catch(s, "H")
    'good'
    >>> on_catch(s, "H")
    'good'
    >>> on_catch(s, "H")
    'wrong'
    >>> on_catch(s, "O")
    'complete'
    >>> s = new_game()
    >>> on_catch(s, "H")
    'good'
    >>> on_catch(s, "OH", "radical")
    'radical'
    >>> s["collected"], s["score"]
    ({}, 0)
    >>> on_catch(s, "Pt", "catalyst")
    'catalyst'
    >>> s["catalyst_timer"]
    6.0
    """
    # Free radical: knocks the last atom caught out of the beaker, takes
    # away 50 points and cancels any catalyst. No life is lost.
    if kind == "radical":
        if len(state["caught_order"]) > 0: # only undo if something has been caught
            last = state["caught_order"].pop() # the most recent catch
            state["collected"][last] = state["collected"][last] - 1 # take one of that atom back out
            if state["collected"][last] == 0: # none of that atom left
                del state["collected"][last] # so remove its entry completely
        state["score"] = max(0, state["score"] - 50) # lose 50 points, but never go below 0
        state["catalyst_timer"] = 0.0 # a radical also cancels the catalyst
        return "radical" # tell main.py a radical was caught

    # Catalyst: pulls needed atoms toward the beaker for 6 seconds.
    if kind == "catalyst":
        state["catalyst_timer"] = 6.0 # the pull lasts 6 seconds
        return "catalyst" # tell main.py a catalyst was caught

    target = current_target(state) # atoms needed for the current molecule

    # Emerson's function decides if the atom is needed. This covers both
    # wrong atoms and the "one too many" rule.
    if not rules.is_atom_needed(target, state["collected"], symbol): # wrong atom, or one too many
        lose_life(state) # lose a life, reset the streak, slow down
        return "wrong" # main.py flashes the beaker red and clears the screen

    rules.add_atom(state["collected"], symbol) # count the atom (Emerson's function)
    state["caught_order"].append(symbol) # remember the order so a radical can undo the last catch
    state["streak"] = state["streak"] + 1 # one more correct catch in a row
    multiplier = streak_multiplier(state["streak"]) # x1 to x4, based on the streak
    add_points(state, 10 * multiplier) # 10 points per atom, times the multiplier

    if rules.is_molecule_complete(target, state["collected"]): # every atom in the molecule has been caught
        level_number = state["level_index"] + 1 # level_index starts at 0, so add 1
        add_points(state, 100 * level_number * multiplier) # finishing bonus: bigger on later levels and longer streaks
        state["speed_step"] = state["speed_step"] + 1 # The game speeds up after every finished molecule.
        return "complete"

    return "good"


def next_target(state):
    """ (dict) -> str

    Move on to the next molecule after one is finished. Return
    'molecule' if there is another molecule in this level, or 'level'
    if the level is finished and the next level has been set up.
    After the last level, every level is 5 random molecules (endless mode).

    >>> s = new_game()
    >>> next_target(s)
    'molecule'
    >>> next_target(s)
    'molecule'
    >>> next_target(s)
    'level'
    >>> s["level_index"]
    1
    """
    state["collected"] = {} # empty the beaker for the next molecule
    state["caught_order"] = [] # nothing to undo in a new molecule
    state["molecule_index"] = state["molecule_index"] + 1 # move on to the next molecule

    # Still molecules left in this level
    if state["molecule_index"] < len(state["level_molecules"]):
        state["target_formula"] = state["level_molecules"][state["molecule_index"]]
        return "molecule"

    # The level is finished, so set up the next one
    state["level_index"] = state["level_index"] + 1
    state["molecule_index"] = 0

    # Next level's molecules, or Endless mode once every level is done
    if state["level_index"] < len(chemistry.LEVELS):
        state["level_molecules"] = list(chemistry.LEVELS[state["level_index"]]["molecules"])
    else:
        # Endless mode: 5 random molecules per level
        all_formulas = list(chemistry.MOLECULES.keys())
        state["level_molecules"] = []
        for i in range(5):
            state["level_molecules"].append(random.choice(all_formulas))

    state["target_formula"] = state["level_molecules"][0]
    return "level"


def first_time(state, kind):
    """ (dict, str) -> bool

    Return True the first time this kind of special drop is seen in a
    game, and remember it so the next time returns False.

    >>> s = new_game()
    >>> first_time(s, "noble")
    True
    >>> first_time(s, "noble")
    False
    """
    if kind in state["seen_specials"]: # already seen this game, so no message
        return False
    state["seen_specials"].append(kind) # remember it so the message only shows once
    return True


def update_timers(state, dt):
    """ (dict, float) -> NoneType

    Count the catalyst timer down by dt seconds, never below 0.

    >>> s = new_game()
    >>> s["catalyst_timer"] = 1.0
    >>> update_timers(s, 0.25)
    >>> s["catalyst_timer"]
    0.75
    """
    state["catalyst_timer"] = max(0.0, state["catalyst_timer"] - dt) # count down, stopping at 0


def is_game_over(state):
    """ (dict) -> bool

    Return True iff the player has no lives left.

    >>> s = new_game()
    >>> is_game_over(s)
    False
    >>> s["lives"] = 0
    >>> is_game_over(s)
    True
    """
    return state["lives"] <= 0
