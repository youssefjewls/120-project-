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
# main.py | starts the game, runs the game loop and switches between screens.
# Written by: Umar Rawther (UR)
# The screens, fact cards and first-time messages follow the design of
# Youssef Elgendy's (YE) main.py, which is kept in main_YE.py.
#
# Run with:  python main.py
# Needs: chemistry.py (Kiera), rules.py and highscore.py (Emerson),
#        game_state.py and spawner.py (Umar, Youssef)
# ------------------------------------------

import pygame
import chemistry
import rules
import highscore
import game_state
import spawner

WIDTH = 800
HEIGHT = 600
HIGH_SCORE_FILE = "highscore.txt"
FACT_CARD_TIME = 3.0   # seconds a fact card stays up after a molecule is finished
MESSAGE_TIME = 2.5     # seconds a first-time special drop message stays up
FLASH_TIME = 0.3       # seconds the beaker flashes red after a wrong catch

BACKGROUND = (24, 28, 38)
TEXT = (235, 235, 235)
TEXT_DIM = (150, 155, 165)
GREEN = (80, 200, 120)
RED = (220, 60, 60)
SPECIAL_COLOURS = {"OH": (240, 140, 40), "Pt": (200, 200, 210)}  # free radical and catalyst


def atom_hitbox(atom, radius):
    ''' (dict, int) -> pygame.Rect

    Returns a rectangle which serves as the hitbox for the atom.
    The "hitbox" is an invisible rectangle inside the atom that detects when the atom and the beaker have collided.
    The hitbox is smaller than the atom, so that the player has to be more precise in order to catch the atom.
    '''
    return pygame.Rect(atom["x"] - radius/2, atom["y"] - radius/2, radius, radius)

# [UR] FIX: renamed from beaker_hitbox so the function and the variable in main() don't share a name (shadowing)
def make_beaker_hitbox(beaker_x, beaker_y, beaker_width, opening_height):
    ''' (float, float, float, float) -> pygame.Rect

    Returns a rectangle which serves as the hitbox for the beaker.
    Only the opening at the top of the beaker counts, so atoms have to fall in from above.
    '''
    return pygame.Rect(beaker_x, beaker_y, beaker_width, opening_height)


def atom_colour(atom):
    ''' (dict) -> tuple

    Returns the colour to draw an atom in: the CPK colour from Kiera's ELEMENTS
    data for normal atoms and noble gases, or a set colour for the free
    radical and the catalyst.
    '''
    if atom["symbol"] in chemistry.ELEMENTS:
        return chemistry.ELEMENTS[atom["symbol"]]["colour"]
    return SPECIAL_COLOURS[atom["symbol"]]


def text_colour_for(background):
    ''' (tuple) -> tuple

    Returns dark text for a light background and light text for a dark one,
    so the letter on every atom can be read (hydrogen is white).

    >>> text_colour_for((240, 240, 240))
    (20, 20, 20)
    >>> text_colour_for((65, 65, 65))
    (235, 235, 235)
    '''
    if background[0] + background[1] + background[2] > 450:
        return (20, 20, 20)
    return TEXT


def draw_text(screen, font, text, colour, x, y):
    ''' (pygame.Surface, pygame.font.Font, str, tuple, int, int) -> NoneType

    Draws one line of text centred at (x, y).
    '''
    label = font.render(text, True, colour)
    screen.blit(label, label.get_rect(center=(x, y)))


def wrap_text(font, text, max_width):
    ''' (pygame.font.Font, str, int) -> list of str

    Splits text into lines that each fit within max_width pixels, so long
    sentences like the end-of-level text don't run off the screen.
    '''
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
    ''' (pygame.Surface, pygame.font.Font, list, tuple, int, int) -> NoneType

    Draws a list of lines centred on the screen, starting at y and moving
    down by gap pixels for each line.
    '''
    for line in lines:
        draw_text(screen, font, line, colour, WIDTH // 2, y)
        y = y + gap


def draw_hud(screen, fonts, state, chemist_mode):
    ''' (pygame.Surface, dict, dict, bool) -> NoneType

    Draws the score, lives, multiplier, level and the target molecule with
    one slot per atom ([H] [H] [O]). Slots that have been caught turn green.
    In chemist mode the molecule's name is shown instead of its formula, and
    empty slots show "?" so the player has to know the formula.
    '''
    formula = state["target_formula"]
    if chemist_mode:
        title = "Build: " + chemistry.MOLECULES[formula]["name"]
    else:
        title = "Build: " + chemistry.format_formula(formula)
    draw_text(screen, fonts["big"], title, TEXT, WIDTH // 2, 28)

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
    x = WIDTH // 2 - 30 * (len(slots) - 1)
    for slot in slots:
        draw_text(screen, fonts["normal"], slot[0], slot[1], x, 62)
        x = x + 60

    multiplier = game_state.streak_multiplier(state["streak"])
    left = [("Score: " + str(state["score"])), ("Lives: " + str(state["lives"])), ("x" + str(multiplier))]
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
    screen.blit(label, label.get_rect(topright=(WIDTH - 16, 16)))

    if state["catalyst_timer"] > 0:
        label = fonts["small"].render("Catalyst: " + str(round(state["catalyst_timer"], 1)) + " s", True, GREEN)
        screen.blit(label, label.get_rect(topright=(WIDTH - 16, 40)))


def draw_box(screen, fonts, lines, colour):
    ''' (pygame.Surface, dict, list, tuple) -> NoneType

    Draws a dark box in the middle of the screen with lines of text in it,
    used for fact cards and first-time messages.
    '''
    box = pygame.Rect(80, 210, WIDTH - 160, 40 + 34 * len(lines))
    pygame.draw.rect(screen, (40, 46, 60), box)
    pygame.draw.rect(screen, colour, box, 2)
    draw_lines(screen, fonts["normal"], lines, colour, box.y + 36, 34)


def main():

    """ () -> NoneType

    Open the game window and run the game loop until the player closes it.
    The game is always on one of six screens: 'title', 'how_to_play',
    'playing', 'paused', 'level_end' or 'game_over'.
    """

    # Pygame initialization
    pygame.init() # Calls the pygame library to initialize all imported pygame modules
    pygame.display.set_caption("Atom Catcher") # Sets the title of the window to "Atom Catcher"
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED | pygame.RESIZABLE) # SCALED keeps the game 800x600 inside but stretches it to fit the window; RESIZABLE adds the maximize button
    clock = pygame.time.Clock() # Variable to help track time and control the frame rate of the game
    running = True # Sets the running variable to True, which will be used to control the main game loop

    # Fonts are made once here, since making fonts every frame is slow.
    # Segoe UI / Arial are listed first because they can show subscripts like H₂O.
    fonts = {
        "title": pygame.font.SysFont("segoeui,arial,dejavusans", 64, bold=True),
        "big": pygame.font.SysFont("segoeui,arial,dejavusans", 30, bold=True),
        "normal": pygame.font.SysFont("segoeui,arial,dejavusans", 22),
        "small": pygame.font.SysFont("segoeui,arial,dejavusans", 18),
        "atom": pygame.font.SysFont("segoeui,arial,dejavusans", 20, bold=True),
    }

    # Beaker properties
    beaker_width = 75 # Sets the width of the beaker to 75 pixels
    beaker_height = 75 # Sets the height of the beaker to 75 pixels
    beaker_speed = 420 # Sets the speed of the beaker to 420 pixels per second
    beaker_x = 400 - beaker_width/2 # Sets the initial x position of the beaker to the center of the screen
    beaker_y = 550 - beaker_height # Sets the initial y position of the beaker to the bottom of the screen
    beaker_opening = 20 # [UR] FIX: only the top 20 pixels of the beaker count as the opening

    # Atom properties
    atoms = []           # each atom is a dict: {"symbol": "H", "kind": "normal", "x": 300, "y": -20, "speed": 120.0}
    atom_radius = 20
    spawn_timer = 0.5    # seconds until the next atom appears

    show_hitboxes = False # Draws the invisible hitboxes for testing (True), off for playing (False)

    # Game progress and screens
    screen_name = "title"     # which of the six screens is showing
    chemist_mode = False      # target shown by name only
    high_score = highscore.load_high_score(HIGH_SCORE_FILE)
    new_record = False
    state = game_state.new_game()
    overlay = ""              # "fact" or "message" while the game is paused for one, "" otherwise
    overlay_lines = []
    overlay_timer = 0.0
    flash_timer = 0.0         # beaker flashes red while this is above 0

    while running:
        # Main game Loop. Checks for user input, closes the window if user decides to exit, gives user options for resizing window, and draws the beaker on the screen.
        dt = clock.tick(60)/1000.0 # Limits FPS to 60 and calculates the time since the last frame (Δt) in seconds
        dt = min(dt, 0.05) # If the window is dragged the frame can take a long time; capping dt stops atoms jumping through the beaker

        for event in pygame.event.get(): # Gets a list of all events that have occurred since the last frame

            if event.type == pygame.QUIT: # Checks if the user has clicked the close button on the window
                running = False # If so, sets running to False, which will exit the main game loop

            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F11: # F11 switches between windowed and full screen
                pygame.display.toggle_fullscreen()

            elif event.type == pygame.KEYDOWN:
                # What each key does depends on which screen is showing
                if screen_name == "title":
                    if event.key == pygame.K_RETURN: # Start a new game
                        state = game_state.new_game()
                        atoms = []
                        spawn_timer = 0.5
                        beaker_x = 400 - beaker_width/2
                        overlay = ""
                        overlay_timer = 0.0
                        new_record = False
                        screen_name = "playing"
                    elif event.key == pygame.K_h:
                        screen_name = "how_to_play"
                    elif event.key == pygame.K_c:
                        chemist_mode = not chemist_mode
                    elif event.key == pygame.K_ESCAPE:
                        running = False

                elif screen_name == "how_to_play":
                    screen_name = "title"

                elif screen_name == "playing":
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        screen_name = "paused"

                elif screen_name == "paused":
                    if event.key == pygame.K_p:
                        screen_name = "playing"
                    elif event.key == pygame.K_ESCAPE:
                        screen_name = "title"

                elif screen_name == "level_end":
                    if event.key == pygame.K_RETURN:
                        atoms = []
                        spawn_timer = 0.5
                        screen_name = "playing"

                elif screen_name == "game_over":
                    screen_name = "title"

        # ---------------- Update (only while playing) ----------------
        if screen_name == "playing" and overlay_timer > 0:
            # A fact card or message is showing, so the game is paused
            overlay_timer -= dt
            if overlay_timer <= 0:
                if overlay == "fact":
                    # Move on to the next molecule, or end the level
                    if game_state.next_target(state) == "level":
                        screen_name = "level_end"
                overlay = ""

        elif screen_name == "playing":
            # Left Key Movement
            keys = pygame.key.get_pressed() # Gets a list of all keys that are currently being pressed
            if keys[pygame.K_LEFT] or keys[pygame.K_a]: # Checks if the left arrow key or the 'A' key is being pressed
                beaker_x -= beaker_speed * dt # Moves the beaker left by the speed multiplied by Δt

            # Right Key Movement
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]: # Checks if the right arrow key is being pressed or the 'D' key is being pressed
                beaker_x += beaker_speed * dt # Moves the beaker right by the speed multiplied by Δt

            # Keep the beaker inside the window
            if beaker_x < 0: # Stops the beaker going past the left edge
                beaker_x = 0
            if beaker_x > 800 - beaker_width: # The right side of the beaker is at beaker_x + beaker_width, so beaker_x can't go past 800 - beaker_width
                beaker_x = 800 - beaker_width

            # Spawn a new atom when the timer runs out (the spawner decides which one)
            spawn_timer -= dt
            if spawn_timer <= 0:
                new_atom = spawner.spawn_atom(state, atom_radius, WIDTH)
                atoms.append(new_atom)
                spawn_timer = game_state.spawn_interval(state["speed_step"])
                # The first time each special drop appears, pause and explain it
                if new_atom["kind"] != "normal" and game_state.first_time(state, new_atom["kind"]):
                    overlay = "message"
                    overlay_lines = wrap_text(fonts["normal"], chemistry.SPECIAL_DROP_MESSAGES[new_atom["kind"]], WIDTH - 200)
                    overlay_timer = MESSAGE_TIME

            # Catalyst: pull the atoms the player still needs toward the beaker
            if state["catalyst_timer"] > 0:
                remaining = rules.atoms_remaining(game_state.current_target(state), state["collected"])
                beaker_centre = beaker_x + beaker_width / 2
                for atom in atoms:
                    if atom["kind"] == "normal" and atom["symbol"] in remaining:
                        atom["x"] += spawner.pull_step(atom["x"], beaker_centre, spawner.PULL_SPEED * dt)

            # Move every atom down at its own speed
            for atom in atoms:
                atom["y"] += atom["speed"] * dt

            # [UR] FIX: the hitbox is made after the beaker moves, and stored in a variable whose name is different from the function's
            beaker_hitbox = make_beaker_hitbox(beaker_x, beaker_y, beaker_width, beaker_opening)

            # [UR] FIX: moved here so catches are checked after everything has moved; loop variable is "atom", not "atoms"
            for atom in list(atoms): # loop over a copy, since we remove from the real list
                # Noble gases are inert, so they fall straight through the beaker
                if atom["kind"] != "noble" and beaker_hitbox.colliderect(atom_hitbox(atom, atom_radius)): # Checks if the beaker hitbox and the atom hitbox are colliding
                    atoms.remove(atom) # If so, removes the atom from the list of atoms
                    result = game_state.on_catch(state, atom["symbol"], atom["kind"])

                    if result == "wrong":
                        atoms = [] # Kaboom!: every atom on screen pops after a mistake
                        flash_timer = FLASH_TIME
                        if game_state.is_game_over(state):
                            if state["score"] > high_score:
                                high_score = state["score"]
                                new_record = True
                                highscore.save_high_score(HIGH_SCORE_FILE, state["score"])
                            screen_name = "game_over"
                        break

                    if result == "complete":
                        overlay = "fact"
                        overlay_lines = chemistry.fact_card_lines(state["target_formula"])
                        overlay_timer = FACT_CARD_TIME
                        atoms = []
                        break

            # Remove atoms that fell off the bottom
            for atom in list(atoms):    # loop over a copy, since we remove from the real list
                if atom["y"] - atom_radius > 600:
                    atoms.remove(atom)

            game_state.update_timers(state, dt)
            flash_timer = max(0.0, flash_timer - dt)

        # ---------------- Draw ----------------
        screen.fill(BACKGROUND) # Fills the screen with a dark blue color (RGB: 24, 28, 38)

        if screen_name == "title":
            draw_text(screen, fonts["title"], "Atom Catcher", TEXT, WIDTH // 2, 170)
            draw_text(screen, fonts["normal"], "Enter: play    H: how to play    C: chemist mode    Esc: quit", TEXT_DIM, WIDTH // 2, 290)
            if chemist_mode:
                draw_text(screen, fonts["normal"], "Chemist mode: ON (molecules shown by name only)", GREEN, WIDTH // 2, 330)
            else:
                draw_text(screen, fonts["normal"], "Chemist mode: OFF", TEXT_DIM, WIDTH // 2, 330)
            draw_text(screen, fonts["big"], "High score: " + str(high_score), TEXT, WIDTH // 2, 400)

        elif screen_name == "how_to_play":
            lines = ["Move the beaker with the arrow keys or A and D.",
                     "Catch the atoms in the target molecule.",
                     "A wrong atom, or one too many, costs a life.",
                     "Every 10 catches in a row raises your multiplier (up to x4).",
                     "You get a life back every 1,000 points.",
                     "P pauses the game. F11 switches to full screen.",
                     "",
                     "Press any key to go back."]
            draw_text(screen, fonts["big"], "How to play", TEXT, WIDTH // 2, 90)
            draw_lines(screen, fonts["normal"], lines, TEXT, 160, 40)

        elif screen_name == "playing" or screen_name == "paused":
            for atom in atoms:
                colour = atom_colour(atom)
                centre = (int(atom["x"]), int(atom["y"]))
                pygame.draw.circle(screen, colour, centre, atom_radius)
                if atom["kind"] == "noble":
                    pygame.draw.circle(screen, (220, 180, 255), centre, atom_radius + 4, 2) # glowing ring for noble gases
                draw_text(screen, fonts["atom"], atom["symbol"], text_colour_for(colour), centre[0], centre[1])

            if flash_timer > 0:
                beaker_colour = RED
            else:
                beaker_colour = (255, 255, 255)
            pygame.draw.rect(screen, beaker_colour, (beaker_x, beaker_y, beaker_width, beaker_height), 3) # Draws the beaker (an outline for now)

            if show_hitboxes:
                for atom in atoms:
                    pygame.draw.rect(screen, (255, 0, 0), atom_hitbox(atom, atom_radius), 1) # Draws a red rectangle representing the hitbox of the atom at the specified position and size
                pygame.draw.rect(screen, (0, 255, 0), make_beaker_hitbox(beaker_x, beaker_y, beaker_width, beaker_opening), 1) # Draws a green rectangle representing the hitbox of the beaker

            draw_hud(screen, fonts, state, chemist_mode)

            if overlay == "fact":
                draw_box(screen, fonts, overlay_lines, GREEN)
            elif overlay == "message":
                draw_box(screen, fonts, overlay_lines, (220, 180, 255))

            if screen_name == "paused":
                draw_text(screen, fonts["title"], "Paused", TEXT, WIDTH // 2, 260)
                draw_text(screen, fonts["normal"], "P: resume    Esc: back to title", TEXT_DIM, WIDTH // 2, 320)

        elif screen_name == "level_end":
            finished = state["level_index"] - 1 # next_target has already moved on to the next level
            if finished < len(chemistry.LEVELS):
                level = chemistry.LEVELS[finished]
                end_text = level["end_text"]
                theme = level["theme"]
            else:
                end_text = "Keep going, it only gets faster!"
                theme = "Endless"
            draw_text(screen, fonts["big"], "Level complete: " + theme, TEXT, WIDTH // 2, 170)
            draw_lines(screen, fonts["normal"], wrap_text(fonts["normal"], end_text, WIDTH - 160), TEXT_DIM, 240, 34)
            draw_text(screen, fonts["normal"], "Press Enter to continue", TEXT, WIDTH // 2, 440)

        elif screen_name == "game_over":
            draw_text(screen, fonts["title"], "Game over", RED, WIDTH // 2, 190)
            draw_text(screen, fonts["big"], "Score: " + str(state["score"]), TEXT, WIDTH // 2, 280)
            draw_text(screen, fonts["normal"], "Reached level " + str(state["level_index"] + 1), TEXT_DIM, WIDTH // 2, 325)
            if new_record:
                draw_text(screen, fonts["big"], "New high score!", GREEN, WIDTH // 2, 380)
            else:
                draw_text(screen, fonts["normal"], "High score: " + str(high_score), TEXT_DIM, WIDTH // 2, 380)
            draw_text(screen, fonts["normal"], "Press any key", TEXT_DIM, WIDTH // 2, 450)

        pygame.display.flip() # Shows the finished frame on the window. Everything is drawn to a hidden screen first, so the player never sees a half-drawn frame.

    pygame.quit()

if __name__ == "__main__":
    main() # Calls the main function to start the game
