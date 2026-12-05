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
#        game_state.py, spawner.py and ui.py (Umar, Youssef)
#
# main.py decides WHAT happens each frame; ui.py draws it.
# ------------------------------------------

import pygame
import chemistry
import rules
import highscore
import game_state
import spawner
import ui

WIDTH = 800
HEIGHT = 600
HIGH_SCORE_FILE = "highscore.txt"
FACT_CARD_TIME = 3.0   # seconds a fact card stays up after a molecule is finished
MESSAGE_TIME = 2.5     # seconds a first-time special drop message stays up
FLASH_TIME = 0.3       # seconds the beaker flashes red after a wrong catch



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

    fonts = ui.make_fonts() # Fonts are made once, since making them every frame is slow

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
                        state = game_state.new_game() # Resets the game state to a new game
                        atoms = [] # Resets the list of atoms to an empty list
                        spawn_timer = 0.5 # Resets the spawn timer to 0.5 seconds
                        beaker_x = 400 - beaker_width/2 # Resets the beaker's x position to the center of the screen
                        overlay = "" # Resets the overlay to an empty string, which means no overlay is showing
                        overlay_timer = 0.0 # Resets the overlay timer to 0.0 seconds
                        new_record = False # Resets the new_record variable to False, which means the player has not set a new high score yet
                        screen_name = "playing" # Switches the screen to the playing screen
                    elif event.key == pygame.K_h: # Switch to the how_to_play screen
                        screen_name = "how_to_play" # Switches the screen to the how_to_play screen
                    elif event.key == pygame.K_c: # Switch between chemist mode and normal mode
                        chemist_mode = not chemist_mode # Toggles the chemist_mode variable between True and False, which switches between chemist mode and normal mode
                    elif event.key == pygame.K_ESCAPE: # Exit the game
                        running = False

                elif screen_name == "how_to_play": # Switch back to the title screen
                    screen_name = "title" # Switches the screen to the title screen

                elif screen_name == "playing": # Pause the game
                    if event.key == pygame.K_p or event.key == pygame.K_ESCAPE: # Switches the screen to the paused screen
                        screen_name = "paused" # Switches the screen to the paused screen

                elif screen_name == "paused":
                    if event.key == pygame.K_p: # P again resumes
                        screen_name = "playing"
                    elif event.key == pygame.K_ESCAPE: # Esc quits to the title (the game is thrown away)
                        screen_name = "title"

                elif screen_name == "level_end": # Enter starts the next level
                    if event.key == pygame.K_RETURN:
                        atoms = [] # start the new level with an empty sky
                        spawn_timer = 0.5 # short gap before the first atom falls
                        screen_name = "playing"

                elif screen_name == "game_over": # any key goes back to the title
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
                    overlay_lines = ui.wrap_text(fonts["normal"], chemistry.SPECIAL_DROP_MESSAGES[new_atom["kind"]], WIDTH - 200)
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
                    result = game_state.on_catch(state, atom["symbol"], atom["kind"]) # game_state does the scoring; main.py reacts to the result

                    if result == "wrong":
                        atoms = [] # Kaboom!: every atom on screen pops after a mistake
                        flash_timer = FLASH_TIME # beaker flashes red for a moment
                        if game_state.is_game_over(state): # that was the last life
                            if state["score"] > high_score: # only save if the old record was beaten
                                high_score = state["score"]
                                new_record = True # so the game over screen says "New high score!"
                                highscore.save_high_score(HIGH_SCORE_FILE, state["score"])
                            screen_name = "game_over"
                        break # the atoms list was just emptied, so stop checking catches this frame

                    if result == "complete": # molecule finished: pause on a fact card
                        overlay = "fact"
                        overlay_lines = chemistry.fact_card_lines(state["target_formula"]) # Kiera's name, molar mass, shape and fact
                        overlay_timer = FACT_CARD_TIME
                        atoms = [] # clear the screen so the next molecule starts fresh
                        break # same reason as above: the list was emptied

            # Remove atoms that fell off the bottom
            for atom in list(atoms):    # loop over a copy, since we remove from the real list
                if atom["y"] - atom_radius > 600:
                    atoms.remove(atom)

            game_state.update_timers(state, dt)
            flash_timer = max(0.0, flash_timer - dt)

        # ---------------- Draw ----------------
        # Every drawing function is in ui.py; main.py only decides which one to call.
        screen.fill(ui.BACKGROUND) # Fills the screen with a dark blue color

        if screen_name == "title":
            ui.draw_title(screen, fonts, high_score, chemist_mode)

        elif screen_name == "how_to_play":
            ui.draw_how_to_play(screen, fonts)

        elif screen_name == "playing" or screen_name == "paused":
            for atom in atoms:
                ui.draw_atom(screen, fonts, atom, atom_radius)

            ui.draw_beaker(screen, beaker_x, beaker_y, beaker_width, beaker_height, state, flash_timer > 0)

            if show_hitboxes:
                for atom in atoms:
                    pygame.draw.rect(screen, (255, 0, 0), atom_hitbox(atom, atom_radius), 1) # Draws a red rectangle representing the hitbox of the atom at the specified position and size
                pygame.draw.rect(screen, (0, 255, 0), make_beaker_hitbox(beaker_x, beaker_y, beaker_width, beaker_opening), 1) # Draws a green rectangle representing the hitbox of the beaker

            ui.draw_hud(screen, fonts, state, chemist_mode)

            if overlay == "fact":
                ui.draw_box(screen, fonts, overlay_lines, ui.GREEN)
            elif overlay == "message":
                ui.draw_box(screen, fonts, overlay_lines, ui.PURPLE)

            if screen_name == "paused":
                ui.draw_paused(screen, fonts)

        elif screen_name == "level_end":
            ui.draw_level_end(screen, fonts, state)

        elif screen_name == "game_over":
            ui.draw_game_over(screen, fonts, state, high_score, new_record)

        pygame.display.flip() # Shows the finished frame on the window. Everything is drawn to a hidden screen first, so the player never sees a half-drawn frame.

    pygame.quit()

if __name__ == "__main__":
    main() # Calls the main function to start the game
