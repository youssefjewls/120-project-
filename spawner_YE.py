"""
CHE 120 - Atom Catcher
spawner_YE.py: Youssef's version of the spawner. It decides which atom falls next, where it starts, and how the
catalyst pulls atoms toward the beaker.
The game uses spawner.py, which combines this with Umar's version.

Group members:
    Emerson Eliuk (EE)
    Kiera Yoon (KY)
    Umar Rawther (UR)
    Youssef Elgendy (YE)

Written by: Youssef Elgendy (YE)

This file never imports pygame, so it can be tested on its own:
    python -m doctest spawner.py -v
"""

import random

import chemistry
import game_state


NORMAL_ATOMS = ["H", "O", "C", "N"]
NOBLE_GASES = ["He", "Ne", "Ar"]

# chance of each special drop per spawn (starting points, tune after playtesting)
NOBLE_CHANCE = 0.05
RADICAL_CHANCE = 0.03
CATALYST_CHANCE = 0.02
SPECIAL_BOOST_LEVEL = 5     # from this level on, special drops are twice as common

PULL_SPEED = 220.0          # how fast the catalyst pulls atoms sideways, pixels per second


def special_chances(level):
    """ (int) -> tuple

    Return the chances of a (noble gas, free radical, catalyst) drop on this
    level. From SPECIAL_BOOST_LEVEL onward every chance is doubled.

    >>> special_chances(1)
    (0.05, 0.03, 0.02)
    >>> special_chances(5)
    (0.1, 0.06, 0.04)
    """
    if level >= SPECIAL_BOOST_LEVEL:
        return (NOBLE_CHANCE * 2, RADICAL_CHANCE * 2, CATALYST_CHANCE * 2)

    return (NOBLE_CHANCE, RADICAL_CHANCE, CATALYST_CHANCE)
# Written by: Youssef Elgendy (YE)


def choose_kind(level, roll):
    """ (int, float) -> str

    Precondition: 0.0 <= roll < 1.0

    Return the kind of the next drop for a random number roll:
    'noble', 'radical', 'catalyst' or 'normal'. The roll is passed in
    (instead of made in here) so this function can be tested.

    >>> choose_kind(1, 0.01)
    'noble'
    >>> choose_kind(1, 0.06)
    'radical'
    >>> choose_kind(1, 0.09)
    'catalyst'
    >>> choose_kind(1, 0.5)
    'normal'
    >>> choose_kind(1, 0.18)
    'normal'
    >>> choose_kind(5, 0.18)
    'catalyst'
    """
    (noble, radical, catalyst) = special_chances(level)

    # split 0 to 1 into back-to-back ranges, one for each kind:
    # [0, noble) [noble, noble + radical) ... and everything left is normal
    if roll < noble:
        return "noble"
    elif roll < noble + radical:
        return "radical"
    elif roll < noble + radical + catalyst:
        return "catalyst"
    else:
        return "normal"
# Written by: Youssef Elgendy (YE)


def weighted_needed(remaining):
    """ (dict) -> list

    Return a list with each symbol in remaining repeated once for every atom
    of it still needed. Picking from this list with random.choice makes an
    atom we need two of twice as likely as an atom we need one of.

    >>> weighted_needed({'H': 2, 'O': 1})
    ['H', 'H', 'O']
    >>> weighted_needed({'H': 0, 'O': 1})
    ['O']
    >>> weighted_needed({})
    []
    """
    result = []
    for symbol in remaining:
        # range of 0 (or a negative number) is empty, so symbols we no
        # longer need are skipped automatically
        for i in range(remaining[symbol]):
            result.append(symbol)
    return result
# Written by: Youssef Elgendy (YE)


def unneeded_atoms(remaining):
    """ (dict) -> list

    Return the normal atoms the player does not need any more of.

    >>> unneeded_atoms({'H': 2, 'O': 1})
    ['C', 'N']
    >>> unneeded_atoms({'H': 0, 'O': 1})
    ['H', 'C', 'N']
    """
    result = []
    for symbol in NORMAL_ATOMS:
        if symbol not in remaining or remaining[symbol] <= 0:
            result.append(symbol)
    return result
# Written by: Youssef Elgendy (YE)


def choose_next_atom(state):
    """ (dict) -> tuple

    Return (symbol, kind) for the next atom to drop. First roll for a
    special drop. Otherwise, with probability game_state.needed_chance(state)
    drop an atom the player still needs, and if not, drop one they don't.

    >>> state = game_state.new_game(False)
    >>> (symbol, kind) = choose_next_atom(state)
    >>> kind in ['normal', 'noble', 'radical', 'catalyst']
    True
    """
    kind = choose_kind(state["level"], random.random())

    if kind == "noble":
        return (random.choice(NOBLE_GASES), "noble")
    if kind == "radical":
        return ("OH", "radical")
    if kind == "catalyst":
        return ("Pt", "catalyst")

    remaining = chemistry.atoms_remaining(state["target_atoms"], state["collected"])
    needed = weighted_needed(remaining)
    unneeded = unneeded_atoms(remaining)

    # the "otherwise" branch only picks from atoms that are NOT needed, so
    # needed_chance really is the chance of a needed atom
    pick_needed = random.random() < game_state.needed_chance(state)

    # if every normal atom is needed there is nothing else to drop
    if len(needed) > 0 and (pick_needed or len(unneeded) == 0):
        return (random.choice(needed), "normal")

    return (random.choice(unneeded), "normal")
# Written by: Youssef Elgendy (YE)


def spawn_x(width, margin):
    """ (int, int) -> int

    Return a random x position for a new atom, at least margin pixels away
    from both sides of a screen that is width pixels wide.

    >>> x = spawn_x(800, 30)
    >>> 30 <= x <= 770
    True
    """
    return random.randint(margin, width - margin)
# Written by: Youssef Elgendy (YE)


def pull_step(atom_x, target_x, max_move):
    """ (number, number, number) -> number

    Return how far an atom at atom_x should move this frame to get closer to
    target_x, never more than max_move and never past the target.

    >>> pull_step(100, 300, 5)
    5
    >>> pull_step(300, 100, 5)
    -5
    >>> pull_step(298, 300, 5)
    2
    >>> pull_step(300, 300, 5)
    0
    """
    distance = target_x - atom_x

    # close enough to land exactly on the target this frame
    if abs(distance) <= max_move:
        return distance

    if distance > 0:
        return max_move

    return -max_move
# Written by: Youssef Elgendy (YE)


if __name__ == "__main__":
    import doctest
    doctest.testmod(verbose=True)