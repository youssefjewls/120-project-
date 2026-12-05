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
# ui.py | everything that gets drawn on the screen: atoms, the beaker,
#         the HUD, fact cards and messages, and all six screens.
# Written by: Umar Rawther (UR)
# The screen layouts follow Youssef Elgendy's (YE) design from main_YE.py.
#
# main.py decides WHAT is happening in the game; this file decides how it
# LOOKS. Keeping them apart means the look can change without touching
# any of the game logic.
# ------------------------------------------

import pygame
import chemistry
import game_state

# Colours used in the game. The background is dark, so most text is light.
BACKGROUND = (24, 28, 38)
TEXT = (235, 235, 235)
TEXT_DIM = (150, 155, 165)
GREEN = (80, 200, 120)
RED = (220, 60, 60)
PURPLE = (220, 180, 255)
GLASS = (210, 225, 240)
LIQUID = (90, 170, 230)
SPECIAL_COLOURS = {"OH": (240, 140, 40), "Pt": (200, 200, 210)}  # free radical and catalyst


# ---------------- Fonts and text ----------------

# Makes the fonts once, so they don't have to be made every frame.
def make_fonts():
    """ () -> dict

    Return a dictionary of the fonts the game uses. Fonts are made once,
    since making them every frame is slow. Segoe UI and Arial are listed
    first because they can show subscripts like H₂O.
    """
    names = "segoeui,arial,dejavusans"
    fonts = {
        "title": pygame.font.SysFont(names, 64, bold=True),
        "big": pygame.font.SysFont(names, 30, bold=True),
        "normal": pygame.font.SysFont(names, 22),
        "small": pygame.font.SysFont(names, 18),
        "atom": pygame.font.SysFont(names, 20, bold=True),
    }
    return fonts


# Draws one line of text centred at (x, y).
def draw_text(screen, font, text, colour, x, y):
    """ (pygame.Surface, pygame.font.Font, str, tuple, int, int) -> NoneType

    Draw one line of text centred at (x, y).
    """
    label = font.render(text, True, colour)
    screen.blit(label, label.get_rect(center=(x, y)))


# Splits long text into lines that fit on the screen.
def wrap_text(font, text, max_width):
    """ (pygame.font.Font, str, int) -> list of str

    Split text into lines that each fit within max_width pixels, so long
    sentences like the end-of-level text don't run off the screen.
    """
    lines = [] # Creates an empty list to hold the lines of text that will be created.
    line = "" # Creates an empty string to hold the current line of text that is being built.
    for word in text.split(" "): # Loops through each word in the text, splitting it by spaces.
        if line == "": # Checks if line is empty, which means this is the first word in the line.
            test = word # Sets test to the current word.
        else: # If line is not empty, which means there are already words in the line, it adds a space before the current word to test if it fits within max_width.
            test = line + " " + word # Sets test to the current line plus a space and the current word.
        if font.size(test)[0] <= max_width: # Checks if the width of test is less than or equal to max_width, which means it fits within the allowed width.
            line = test # If it fits, it sets line to test, which means the current word is added to the current line.
        else: # If it doesn't fit, it adds the current line to lines and starts a new line with the current word.
            lines.append(line) # Adds the current line to the list of lines.
            line = word # Sets line to the current word, which means it starts a new line with the current word.
    if line != "": # Checks if line is not empty, which means there are still words in the current line that haven't been added to lines yet.
        lines.append(line) # Adds the current line to the list of lines, which means all words have been added to lines and the function can return the list of lines.
    return lines # Returns the list of lines that were created, which can be used to draw the text on the screen in a way that fits within max_width pixels.


# Draws a list of lines, each one gap pixels below the last.
def draw_lines(screen, font, lines, colour, y, gap):
    """ (pygame.Surface, pygame.font.Font, list, tuple, int, int) -> NoneType

    Draw a list of lines centred across the screen, starting at y and
    moving down by gap pixels for each line.
    """
    for line in lines:
        draw_text(screen, font, line, colour, screen.get_width() // 2, y)
        y = y + gap


# ---------------- Atoms ----------------

# Picks an atom's colour: its element colour, or a set colour for OH and Pt.
def atom_colour(atom):
    """ (dict) -> tuple

    Return the colour to draw an atom in: the CPK colour from Kiera's
    ELEMENTS data for normal atoms and noble gases, or a set colour for
    the free radical and the catalyst.

    >>> atom_colour({"symbol": "O"})
    (220, 40, 40)
    >>> atom_colour({"symbol": "OH"})
    (240, 140, 40)
    """
    if atom["symbol"] in chemistry.ELEMENTS:
        return chemistry.ELEMENTS[atom["symbol"]]["colour"]
    return SPECIAL_COLOURS[atom["symbol"]]


# Picks dark or light text so the letter on each atom can be read.
def text_colour_for(background):
    """ (tuple) -> tuple

    Return dark text for a light background and light text for a dark
    one, so the letter on every atom can be read (hydrogen is white).

    >>> text_colour_for((240, 240, 240))
    (20, 20, 20)
    >>> text_colour_for((65, 65, 65))
    (235, 235, 235)
    """
    if background[0] + background[1] + background[2] > 450:
        return (20, 20, 20)
    return TEXT


# Works out the 6 corners of the catalyst's hexagon (draw_atom draws it).
def hexagon_points(x, y, size):
    """ (int, int, int) -> list of tuple

    Return the 6 corners of a flat-sided hexagon centred at (x, y), used
    to draw the catalyst. The corners are worked out from the centre
    using half the size and the full size, so no trigonometry is needed.

    >>> hexagon_points(100, 100, 20)
    [(80, 100), (90, 83), (110, 83), (120, 100), (110, 117), (90, 117)]
    """
    half = size // 2
    tall = int(size * 0.866)   # height of each corner above the centre (sqrt(3) / 2 of the size)
    return [(x - size, y), (x - half, y - tall), (x + half, y - tall),
            (x + size, y), (x + half, y + tall), (x - half, y + tall)]


# Draws one falling atom, with a different look for each special drop.
def draw_atom(screen, fonts, atom, radius):
    """ (pygame.Surface, dict, dict, int) -> NoneType

    Draw one falling atom with its symbol. Each special drop has its own
    look: noble gases have a glowing ring, the free radical has a dot for
    its unpaired electron, and the catalyst is a silver hexagon.
    """
    colour = atom_colour(atom)
    x = int(atom["x"])
    y = int(atom["y"])

    if atom["kind"] == "catalyst":
        pygame.draw.polygon(screen, colour, hexagon_points(x, y, radius + 2))
    else:
        pygame.draw.circle(screen, colour, (x, y), radius)

    if atom["kind"] == "noble":
        pygame.draw.circle(screen, PURPLE, (x, y), radius + 4, 2)
    elif atom["kind"] == "radical":
        pygame.draw.circle(screen, TEXT, (x + radius - 3, y - radius + 3), 4)

    draw_text(screen, fonts["atom"], atom["symbol"], text_colour_for(colour), x, y)


# ---------------- Beaker ----------------

# Works out how full the beaker is, from 0.0 (empty) to 1.0 (complete).
def beaker_fill_fraction(target, collected):
    """ (dict, dict) -> float

    Return how full the beaker should look, from 0.0 (nothing caught yet)
    to 1.0 (the molecule is complete).

    >>> beaker_fill_fraction({'H': 2, 'O': 1}, {})
    0.0
    >>> round(beaker_fill_fraction({'H': 2, 'O': 1}, {'H': 2}), 2)
    0.67
    >>> beaker_fill_fraction({'H': 2, 'O': 1}, {'H': 2, 'O': 1})
    1.0
    """
    needed = 0 # Counts the total number of atoms needed for the target molecule.
    have = 0 # Counts the total number of atoms that have been collected for the target molecule.
    for symbol in target: # Loops through each atom in the target molecule.
        needed = needed + target[symbol] # Adds the number of that atom needed for the target molecule to the total needed count.
        if symbol in collected: # Checks if the player has collected any of that atom yet.
            have = have + collected[symbol] # Adds the number of that atom caught to the total have count.
    if needed == 0: # Checks if needed is 0, which means the target molecule has no atoms (this should never happen, but it's a safety check).
        return 0.0 # avoid dividing by zero
    return have / needed # Returns the fraction of atoms collected for the target molecule, which is the total have count divided by the total needed count.


# Draws the beaker, with liquid that rises as atoms are caught.
def draw_beaker(screen, x, y, width, height, state, flashing):
    """ (pygame.Surface, float, float, int, int, dict, bool) -> NoneType

    Draw the beaker with its top-left corner at (x, y): glass sides and a
    bottom with an open top and a lip, filled with liquid that rises as
    atoms for the current molecule are caught. The glass turns red while
    flashing is True (right after a wrong catch).
    """
    x = int(x)
    y = int(y)
    if flashing:
        glass = RED
    else:
        glass = GLASS

    # Liquid: rises from the bottom as atoms are caught
    fraction = beaker_fill_fraction(game_state.current_target(state), state["collected"])
    inside = height - 12                  # leave a gap below the rim
    level = int(inside * fraction)
    if level > 0:
        pygame.draw.rect(screen, LIQUID, (x + 4, y + height - 3 - level, width - 8, level))

    # Glass: two sides and a bottom, open at the top
    pygame.draw.line(screen, glass, (x, y), (x, y + height), 3)
    pygame.draw.line(screen, glass, (x + width, y), (x + width, y + height), 3)
    pygame.draw.line(screen, glass, (x, y + height), (x + width, y + height), 3)

    # Lip: small ticks pointing outwards at the top, like a real beaker
    pygame.draw.line(screen, glass, (x - 6, y), (x, y), 3)
    pygame.draw.line(screen, glass, (x + width, y), (x + width + 6, y), 3)

    # Measurement marks on the side
    for mark in range(1, 4):
        mark_y = y + height - mark * height // 4
        pygame.draw.line(screen, glass, (x + 3, mark_y), (x + 12, mark_y), 1)


# ---------------- HUD and pop-ups ----------------

# Draws the score, lives, multiplier, level and the target molecule's slots.
def draw_hud(screen, fonts, state, chemist_mode):
    """ (pygame.Surface, dict, dict, bool) -> NoneType

    Draw the score, lives, multiplier, level and the target molecule with
    one slot per atom ([H] [H] [O]). Slots that have been caught turn
    green. In chemist mode the molecule's name is shown instead of its
    formula, and empty slots show "?" so the player has to know the formula.
    """
    width = screen.get_width()
    formula = state["target_formula"]
    if chemist_mode: # Checks if the game is in chemist mode.
        title = "Build: " + chemistry.MOLECULES[formula]["name"] # If it is, the title will show the name of the molecule instead of the formula.
    else: # If it is not, the title will show the formula of the molecule.
        title = "Build: " + chemistry.format_formula(formula) # Shows the formula with real subscripts (e.g. H₂O instead of H2O).
    draw_text(screen, fonts["big"], title, TEXT, width // 2, 28)  # Draws the title of the molecule to build at the top of the screen.

    # One slot per atom in the target, filled in as atoms are caught
    target = game_state.current_target(state) # Gets the current target molecule's atom counts from the game state.
    slots = [] # Creates an empty list to hold the slots for each atom in the target molecule.
    for symbol in target: # Loops through each atom in the target molecule.
        have = 0 # Starts the atoms at 0, since the player hasn't caught any yet.
        if symbol in state["collected"]: # Checks if the player has caught any of that atom yet.
            have = state["collected"][symbol] # Changes the number of atoms caught to the number of that atom in the collected dictionary.
        for i in range(target[symbol]): # Loops through the number of that atom in the target molecule.
            if i < have: # Checks if the player has caught that atom yet.
                slots.append(("[" + symbol + "]", GREEN)) # If they have, the slot will be green and show the atom's symbol.
            elif chemist_mode: # Checks if the game is in chemist mode.
                slots.append(("[?]", TEXT_DIM)) # If it is, the slot will be dimmed and show a question mark instead of the atom's symbol.
            else:
                slots.append(("[" + symbol + "]", TEXT_DIM)) # If it is not, the slot is dimmed and shows the atom's symbol.
    x = width // 2 - 30 * (len(slots) - 1) # Centers the slots on the screen by calculating the starting x position based on the number of slots and their width.
    for slot in slots: # Loops through each slot in the slots list.
        draw_text(screen, fonts["normal"], slot[0], slot[1], x, 62) # Draws the slot on the screen with the appropriate symbol and colour.
        x = x + 60 # Moves the x position to the right for the next slot.

    multiplier = game_state.streak_multiplier(state["streak"]) # Gets the current multiplier based on the player's streak from the game state.
    left = ["Score: " + str(state["score"]), "Lives: " + str(state["lives"]), "x" + str(multiplier)] # Creates a list of strings to display the score, lives and multiplier on the left side of the screen.
    y = 16 # Sets the starting y position for the left side text.
    for line in left: # Loops through each line in the left list.
        label = fonts["normal"].render(line, True, TEXT) # Renders the line of text with the normal font and the appropriate colour.
        screen.blit(label, (16, y)) # Draws the line of text on the screen at the appropriate position.
        y = y + 28 # Moves the y position down for the next line of text.

    level_number = state["level_index"] + 1 # Gets the current level number from the game state (level_index is 0-based, so add 1).
    if state["level_index"] < len(chemistry.LEVELS): # Checks if the current level is within the defined levels in chemistry.LEVELS.
        theme = chemistry.LEVELS[state["level_index"]]["theme"] # Gets the theme of the current level from chemistry.LEVELS.
    else:
        theme = "Endless" # If the current level is beyond the defined levels, the theme is set to "Endless".
    label = fonts["small"].render("Level " + str(level_number) + ": " + theme, True, TEXT_DIM) # Renders the level number and theme with the small font and dimmed text colour.
    screen.blit(label, label.get_rect(topright=(width - 16, 16))) # Draws the level number and theme on the top right of the screen.

    if state["catalyst_timer"] > 0: # Checks if the catalyst timer is greater than 0, indicating that the catalyst is active.
        label = fonts["small"].render("Catalyst: " + str(round(state["catalyst_timer"], 1)) + " s", True, GREEN) # Renders the catalyst timer with the small font and green text colour, rounding the time to 1 decimal place.
        screen.blit(label, label.get_rect(topright=(width - 16, 40))) # Draws the catalyst timer on the top right of the screen, below the level number and theme.


# Draws the box used for fact cards and first-time messages.
def draw_box(screen, fonts, lines, colour):
    """ (pygame.Surface, dict, list, tuple) -> NoneType

    Draw a dark box in the middle of the screen with lines of text in it,
    used for fact cards and first-time messages.
    """
    box = pygame.Rect(80, 210, screen.get_width() - 160, 40 + 34 * len(lines))
    pygame.draw.rect(screen, (40, 46, 60), box)
    pygame.draw.rect(screen, colour, box, 2)
    draw_lines(screen, fonts["normal"], lines, colour, box.y + 36, 34)


# ---------------- Screens ----------------

# Draws the title screen.
def draw_title(screen, fonts, high_score, chemist_mode):
    """ (pygame.Surface, dict, int, bool) -> NoneType

    Draw the title screen.
    """
    mid = screen.get_width() // 2
    draw_text(screen, fonts["title"], "Atom Catcher", TEXT, mid, 170)
    draw_text(screen, fonts["normal"], "Enter: play    H: how to play    C: chemist mode    Esc: quit", TEXT_DIM, mid, 290)
    if chemist_mode:
        draw_text(screen, fonts["normal"], "Chemist mode: ON (molecules shown by name only)", GREEN, mid, 330)
    else:
        draw_text(screen, fonts["normal"], "Chemist mode: OFF", TEXT_DIM, mid, 330)
    draw_text(screen, fonts["big"], "High score: " + str(high_score), TEXT, mid, 400)


# Draws the how-to-play screen with the rules.
def draw_how_to_play(screen, fonts):
    """ (pygame.Surface, dict) -> NoneType

    Draw the how-to-play screen.
    """
    lines = ["Move the beaker with the arrow keys or A and D.",
             "Catch the atoms in the target molecule.",
             "A wrong atom, or one too many, costs a life.",
             "Every 10 catches in a row raises your multiplier (up to x4).",
             "You get a life back every 1,000 points.",
             "P pauses the game. F11 switches to full screen.",
             "",
             "Press any key to go back."]
    draw_text(screen, fonts["big"], "How to play", TEXT, screen.get_width() // 2, 90)
    draw_lines(screen, fonts["normal"], lines, TEXT, 160, 40)


# Draws the pause message and its keys.
def draw_paused(screen, fonts):
    """ (pygame.Surface, dict) -> NoneType

    Draw the pause message on top of the game.
    """
    mid = screen.get_width() // 2
    draw_text(screen, fonts["title"], "Paused", TEXT, mid, 260)
    draw_text(screen, fonts["normal"], "P: resume    Esc: back to title", TEXT_DIM, mid, 320)


# Draws the end-of-level screen with Kiera's end text.
def draw_level_end(screen, fonts, state):
    """ (pygame.Surface, dict, dict) -> NoneType

    Draw the end-of-level screen with Kiera's end text for the level that
    was just finished.
    """
    mid = screen.get_width() // 2
    finished = state["level_index"] - 1   # next_target has already moved on to the next level
    if finished < len(chemistry.LEVELS):
        level = chemistry.LEVELS[finished]
        end_text = level["end_text"]
        theme = level["theme"]
    else:
        end_text = "Keep going, it only gets faster!"
        theme = "Endless"
    draw_text(screen, fonts["big"], "Level complete: " + theme, TEXT, mid, 170)
    draw_lines(screen, fonts["normal"], wrap_text(fonts["normal"], end_text, screen.get_width() - 160), TEXT_DIM, 240, 34)
    draw_text(screen, fonts["normal"], "Press Enter to continue", TEXT, mid, 440)


# Draws the game over screen with the final score and high score.
def draw_game_over(screen, fonts, state, high_score, new_record):
    """ (pygame.Surface, dict, dict, int, bool) -> NoneType

    Draw the game over screen with the final score and high score.
    """
    mid = screen.get_width() // 2
    draw_text(screen, fonts["title"], "Game over", RED, mid, 190)
    draw_text(screen, fonts["big"], "Score: " + str(state["score"]), TEXT, mid, 280)
    draw_text(screen, fonts["normal"], "Reached level " + str(state["level_index"] + 1), TEXT_DIM, mid, 325)
    if new_record:
        draw_text(screen, fonts["big"], "New high score!", GREEN, mid, 380)
    else:
        draw_text(screen, fonts["normal"], "High score: " + str(high_score), TEXT_DIM, mid, 380)
    draw_text(screen, fonts["normal"], "Press any key", TEXT_DIM, mid, 450)
