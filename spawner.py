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
# spawner.py | decides which atom falls next and creates new atoms.
# Written by: Umar Rawther (UR) and Youssef Elgendy (YE)
# (special drops and the catalyst pull are Youssef's, from his spawner)
# ------------------------------------------

import random
import rules
import game_state

ELEMENTS = ["H", "O", "C", "N"]
NOBLE_GASES = ["He", "Ne", "Ar"]

# Chances of each special drop (booster 1)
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


def choose_next_symbol(state):
    """ (dict) -> str

    Return the symbol of the next atom to fall. Some of the time it is an
    atom the player still needs for the current molecule; otherwise it
    is any of the four elements.

    >>> choose_next_symbol(game_state.new_game()) in ELEMENTS
    True
    """
    target = game_state.current_target(state) # Get the current target molecule's atom requirements.
    remaining = rules.atoms_remaining(target, state["collected"]) # Get the atoms that are still needed for the target molecule.
    chance = game_state.needed_chance(state["speed_step"]) # Get the chance of spawning a needed atom based on the current speed step.

    if len(remaining) > 0 and random.random() < chance: # If there are still atoms needed for the target molecule and the random chance is less than the needed chance, spawn a needed atom.
        pool = [] # one entry per atom still needed, so atoms we need more of are more likely
        for symbol in remaining: # Loop through each atom that is still needed for the target molecule.
            for i in range(remaining[symbol]): # Loop through the number of that atom that is still needed for the target molecule.
                pool.append(symbol) # Add the atom to the pool of possible atoms to spawn.
        return random.choice(pool) # Return a random atom from the pool of possible atoms to spawn.

    return random.choice(ELEMENTS)


def spawn_atom(state, radius, screen_width):
    """ (dict, int, int) -> dict

    Return a new atom just above the top of the screen, at a random x
    position, falling at the current speed. Some atoms are special drops
    (noble gas, free radical or catalyst); the rest are normal atoms.

    >>> atom = spawn_atom(game_state.new_game(), 20, 800)
    >>> atom["kind"] in ["normal", "noble", "radical", "catalyst"]
    True
    >>> 20 <= atom["x"] <= 780
    True
    >>> atom["y"], atom["speed"]
    (-20, 120.0)
    """
    level_number = state["level_index"] + 1 # Adds 1 to the level index to get the current level number (since level_index starts at 0).
    kind = choose_kind(level_number, random.random()) # Chooses the kind of atom to spawn based on the current level number and a random number between 0 and 1.

    if kind == "noble": # Spawns a noble gas atom
        symbol = random.choice(NOBLE_GASES) # Chooses a random noble gas atom from the list of noble gases.
    elif kind == "radical": # Spawns a free radical atom
        symbol = "OH" # Sets the symbol of the free radical atom to "OH" (hydroxyl radical).
    elif kind == "catalyst": # Spawns a catalyst atom
        symbol = "Pt" # Sets the symbol of the catalyst atom to "Pt" (platinum).
    else:  # Spawns a normal atom
        symbol = choose_next_symbol(state)

    # Creates the atom dictionary with its properties.
    atom = {
        "symbol": symbol,
        "kind": kind,
        "x": random.randint(radius, screen_width - radius),
        "y": -radius,
        "speed": game_state.fall_speed(state["speed_step"]),
    }
    return atom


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
