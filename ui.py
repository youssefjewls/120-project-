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


def draw_text(screen, font, text, colour, x, y):
    """ (pygame.Surface, pygame.font.Font, str, tuple, int, int) -> NoneType

    Draw one line of text centred at (x, y).
    """
    label = font.render(text, True, colour)
    screen.blit(label, label.get_rect(center=(x, y)))


def wrap_text(font, text, max_width):
    """ (pygame.font.Font, str, int) -> list of str

    Split text into lines that each fit within max_width pixels, so long
    sentences like the end-of-level text don't run off the screen.
    """
    lines = []
    line = ""
    for word in text.split(" "):
        if line == "":
            test = word
        else:
            test = line + " " + word
        if font.size(test)[0] <= max_width:
            line = test
        else:
            lines.append(line)
            line = word
    if line != "":
        lines.append(line)
    return lines


def draw_lines(screen, font, lines, colour, y, gap):
    """ (pygame.Surface, pygame.font.Font, list, tuple, int, int) -> NoneType

    Draw a list of lines centred across the screen, starting at y and
    moving down by gap pixels for each line.
    """
    for line in lines:
        draw_text(screen, font, line, colour, screen.get_width() // 2, y)
        y = y + gap


# ---------------- Atoms ----------------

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
    needed = 0
    have = 0
    for symbol in target:
        needed = needed + target[symbol]
        if symbol in collected:
            have = have + collected[symbol]
    if needed == 0:
        return 0.0
    return have / needed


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

def draw_hud(screen, fonts, state, chemist_mode):
    """ (pygame.Surface, dict, dict, bool) -> NoneType

    Draw the score, lives, multiplier, level and the target molecule with
    one slot per atom ([H] [H] [O]). Slots that have been caught turn
    green. In chemist mode the molecule's name is shown instead of its
    formula, and empty slots show "?" so the player has to know the formula.
    """
    width = screen.get_width()
    formula = state["target_formula"]
    if chemist_mode:
        title = "Build: " + chemistry.MOLECULES[formula]["name"]
    else:
        title = "Build: " + chemistry.format_formula(formula)
    draw_text(screen, fonts["big"], title, TEXT, width // 2, 28)

    # One slot per atom in the target, filled in as atoms are caught
    target = game_state.current_target(state)
    slots = []
    for symbol in target:
        have = 0
        if symbol in state["collected"]:
            have = state["collected"][symbol]
        for i in range(target[symbol]):
            if i < have:
                slots.append(("[" + symbol + "]", GREEN))
            elif chemist_mode:
                slots.append(("[?]", TEXT_DIM))
            else:
                slots.append(("[" + symbol + "]", TEXT_DIM))
    x = width // 2 - 30 * (len(slots) - 1)
    for slot in slots:
        draw_text(screen, fonts["normal"], slot[0], slot[1], x, 62)
        x = x + 60

    multiplier = game_state.streak_multiplier(state["streak"])
    left = ["Score: " + str(state["score"]), "Lives: " + str(state["lives"]), "x" + str(multiplier)]
    y = 16
    for line in left:
        label = fonts["normal"].render(line, True, TEXT)
        screen.blit(label, (16, y))
        y = y + 28

    level_number = state["level_index"] + 1
    if state["level_index"] < len(chemistry.LEVELS):
        theme = chemistry.LEVELS[state["level_index"]]["theme"]
    else:
        theme = "Endless"
    label = fonts["small"].render("Level " + str(level_number) + ": " + theme, True, TEXT_DIM)
    screen.blit(label, label.get_rect(topright=(width - 16, 16)))

    if state["catalyst_timer"] > 0:
        label = fonts["small"].render("Catalyst: " + str(round(state["catalyst_timer"], 1)) + " s", True, GREEN)
        screen.blit(label, label.get_rect(topright=(width - 16, 40)))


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


def draw_paused(screen, fonts):
    """ (pygame.Surface, dict) -> NoneType

    Draw the pause message on top of the game.
    """
    mid = screen.get_width() // 2
    draw_text(screen, fonts["title"], "Paused", TEXT, mid, 260)
    draw_text(screen, fonts["normal"], "P: resume    Esc: back to title", TEXT_DIM, mid, 320)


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
