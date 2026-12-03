"""
CHE 120 - Atom Catcher
main_YE.py: Youssef's version of the game loop and screens.
The game is run from main.py, which combines this with Umar's version.

Group members:
    Emerson Eliuk (EE)
    Kiera Yoon (KY)
    Umar Rawther (UR)
    Youssef Elgendy (YE)

Written by: Youssef Elgendy (YE)

Run the game with:
    python main.py

What main.py needs from the other files
---------------------------------------
settings.py   WIDTH, HEIGHT, FPS
chemistry.py  MOLECULES, LEVELS, SPECIAL_MESSAGES (keys 'noble', 'radical',
              'catalyst'), is_atom_needed, add_atom, is_molecule_complete,
              atoms_remaining
highscore.py  load_high_score(path), save_high_score(path, score)
entities.py   Atom(symbol, x, y, speed, kind) with .symbol .kind .x,
              update(dt), draw(screen) and rect() (rect() built from x and y)
              Beaker(x, y, width, speed) with move(direction, dt),
              draw(screen, collected) and rect(); x is the left edge
ui.py         draw_title(screen, high_score, chemist_mode)
              draw_how_to_play(screen)
              draw_background(screen)
              draw_hud(screen, state)
              draw_fact_card(screen, formula)
              draw_message(screen, text)
              draw_paused(screen)
              draw_level_end(screen, state)
              draw_game_over(screen, score, high_score)
"""

import pygame

import settings
import chemistry
import highscore
import entities
import ui
import game_state
import spawner


HIGH_SCORE_FILE = "highscore.json"

# If the window is dragged or the computer stalls, the time between two frames
# can be huge, and atoms would jump straight through the beaker. Capping dt
# makes the game slow down for that one frame instead.
MAX_DT = 0.05

FACT_CARD_TIME = 3.0        # seconds a fact card stays up after a molecule
MESSAGE_TIME = 2.5          # seconds a first-time special drop message stays up

BEAKER_WIDTH = 110
BEAKER_SPEED = 450          # pixels per second
BEAKER_BOTTOM_GAP = 90      # the beaker sits this far above the bottom
ATOM_START_Y = -30          # atoms start just above the top of the window
SPAWN_MARGIN = 30
FIRST_SPAWN_DELAY = 0.5     # short wait before the first atom of a level


def new_app():
    """ () -> dict

    Return the dictionary that holds everything the game loop keeps track of.
    The screen key is one of: 'title', 'how_to_play', 'playing', 'paused',
    'level_end', 'game_over'.

    >>> app = new_app()
    >>> (app['screen'], app['running'], app['chemist_mode'])
    ('title', True, False)
    """
    app = {}
    app["screen"] = "title"
    app["running"] = True
    app["chemist_mode"] = False
    app["high_score"] = highscore.load_high_score(HIGH_SCORE_FILE)

    # these get real values when a game starts
    app["state"] = {}
    app["atoms"] = []
    # noble gases pass through the beaker, so remember which atoms are
    # already passing through, otherwise they would count again every frame
    app["passing"] = []
    app["beaker"] = None
    app["spawn_timer"] = 0.0

    # overlay = a fact card or first-time message that pauses the game
    app["overlay"] = ""
    app["overlay_text"] = ""
    app["overlay_timer"] = 0.0
    return app
# Written by: Youssef Elgendy (YE)


def clear_atoms(app):
    """ (dict) -> NoneType

    Remove every falling atom and wait a moment before the next one.
    """
    app["atoms"] = []
    app["passing"] = []
    app["spawn_timer"] = FIRST_SPAWN_DELAY
# Written by: Youssef Elgendy (YE)


def start_game(app):
    """ (dict) -> NoneType

    Start a new game from level 1 and switch to the playing screen.
    """
    app["state"] = game_state.new_game(app["chemist_mode"])

    # centre the beaker; x is its left edge, so subtract half its width
    beaker_x = (settings.WIDTH - BEAKER_WIDTH) / 2
    beaker_y = settings.HEIGHT - BEAKER_BOTTOM_GAP
    app["beaker"] = entities.Beaker(beaker_x, beaker_y, BEAKER_WIDTH, BEAKER_SPEED)

    clear_atoms(app)
    app["overlay"] = ""
    app["overlay_timer"] = 0.0
    app["screen"] = "playing"
# Written by: Youssef Elgendy (YE)


def show_overlay(app, overlay, text, seconds):
    """ (dict, str, str, float) -> NoneType

    Pause the game for seconds while a fact card (overlay 'fact') or a
    message (overlay 'message') is on screen.
    """
    app["overlay"] = overlay
    app["overlay_text"] = text
    app["overlay_timer"] = seconds
# Written by: Youssef Elgendy (YE)


def explain_if_new(app, kind):
    """ (dict, str) -> NoneType

    Show the one-line explanation the first time a special drop is caught.
    """
    if game_state.first_time(app["state"], kind):
        show_overlay(app, "message", chemistry.SPECIAL_MESSAGES[kind], MESSAGE_TIME)
# Written by: Youssef Elgendy (YE)


def handle_key(app, key):
    """ (dict, int) -> NoneType

    React to one key press depending on which screen we are on.
    """
    screen = app["screen"]
    start_keys = [pygame.K_RETURN, pygame.K_SPACE]

    if screen == "title":
        if key in start_keys:
            start_game(app)
        elif key == pygame.K_h:
            app["screen"] = "how_to_play"
        elif key == pygame.K_c:
            app["chemist_mode"] = not app["chemist_mode"]
        elif key == pygame.K_ESCAPE:
            app["running"] = False

    elif screen == "how_to_play":
        # any key goes back
        app["screen"] = "title"

    elif screen == "playing":
        if key == pygame.K_p or key == pygame.K_ESCAPE:
            app["screen"] = "paused"
        elif key == pygame.K_SPACE and app["overlay_timer"] > 0:
            # let players skip a fact card they have already read
            app["overlay_timer"] = 0.0

    elif screen == "paused":
        if key == pygame.K_p or key == pygame.K_ESCAPE:
            app["screen"] = "playing"
        elif key == pygame.K_q:
            app["screen"] = "title"

    elif screen == "level_end":
        if key in start_keys:
            game_state.start_next_level(app["state"])
            clear_atoms(app)
            app["screen"] = "playing"

    elif screen == "game_over":
        if key in start_keys:
            app["screen"] = "title"
# Written by: Youssef Elgendy (YE)


def move_beaker(app, dt):
    """ (dict, float) -> NoneType

    Move the beaker with the arrow keys or A and D.
    """
    keys = pygame.key.get_pressed()
    direction = 0
    # pressing left and right together cancels out to 0
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        direction -= 1
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        direction += 1
    app["beaker"].move(direction, dt)
# Written by: Youssef Elgendy (YE)


def spawn_atoms(app, dt):
    """ (dict, float) -> NoneType

    Count down to the next spawn, and drop a new atom when it reaches 0.
    """
    state = app["state"]
    app["spawn_timer"] -= dt

    if app["spawn_timer"] <= 0:
        (symbol, kind) = spawner.choose_next_atom(state)
        x = spawner.spawn_x(settings.WIDTH, SPAWN_MARGIN)
        # each atom keeps the speed it was born with, so speeding up only
        # affects new atoms and nothing on screen suddenly jumps
        speed = game_state.fall_speed(state)
        app["atoms"].append(entities.Atom(symbol, x, ATOM_START_Y, speed, kind))
        app["spawn_timer"] = game_state.spawn_interval(state)
# Written by: Youssef Elgendy (YE)


def pull_needed_atoms(app, dt):
    """ (dict, float) -> NoneType

    While a catalyst is active, slide the atoms the player still needs
    sideways toward the beaker.
    """
    state = app["state"]
    if state["catalyst_timer"] <= 0:
        return

    remaining = chemistry.atoms_remaining(state["target_atoms"], state["collected"])
    beaker_centre = app["beaker"].rect().centerx
    max_move = spawner.PULL_SPEED * dt

    for atom in app["atoms"]:
        if atom.kind == "normal" and atom.symbol in remaining and remaining[atom.symbol] > 0:
            atom.x += spawner.pull_step(atom.rect().centerx, beaker_centre, max_move)
# Written by: Youssef Elgendy (YE)


def check_catches(app):
    """ (dict) -> str

    Check every atom against the beaker and apply the catch rules. Return
    the result that matters for the rest of the frame: 'wrong', 'complete'
    or '' (nothing special).
    """
    state = app["state"]
    beaker_rect = app["beaker"].rect()

    # build new lists of the atoms that stay on screen, instead of removing
    # from the list while looping over it (the remove_neg bug in Lecture 12)
    keep = []
    keep_passing = []
    big_result = ""

    for atom in app["atoms"]:
        atom_rect = atom.rect()

        # fell off the bottom: no penalty, it just goes away
        if atom_rect.top > settings.HEIGHT:
            continue

        # a noble gas already passing through the beaker
        if atom in app["passing"]:
            keep.append(atom)
            keep_passing.append(atom)
            continue

        if not atom_rect.colliderect(beaker_rect):
            keep.append(atom)
            continue

        result = game_state.on_catch(state, atom.symbol, atom.kind)

        if result == "noble":
            keep.append(atom)
            keep_passing.append(atom)
            explain_if_new(app, "noble")
        elif result == "radical" or result == "catalyst":
            explain_if_new(app, result)
        elif result == "wrong" or result == "complete":
            # every atom on screen is cleared after these, so stop checking
            big_result = result
            break
        # 'good': the atom is caught, so it is simply not kept

    app["atoms"] = keep
    app["passing"] = keep_passing
    return big_result
# Written by: Youssef Elgendy (YE)


def update_playing(app, dt):
    """ (dict, float) -> NoneType

    Run one frame of the game itself.
    """
    state = app["state"]

    # the game waits while a fact card or first-time message is showing
    if app["overlay_timer"] > 0:
        app["overlay_timer"] -= dt
        return

    game_state.update_timers(state, dt)
    move_beaker(app, dt)
    spawn_atoms(app, dt)

    # pull first, then update, so each atom's rect matches its new x
    pull_needed_atoms(app, dt)
    for atom in app["atoms"]:
        atom.update(dt)

    result = check_catches(app)

    if result == "wrong":
        # every atom on screen pops (Kaboom!)
        clear_atoms(app)
        if game_state.is_game_over(state):
            app["high_score"] = game_state.finish_game(state, app["high_score"], HIGH_SCORE_FILE)
            app["screen"] = "game_over"

    elif result == "complete":
        clear_atoms(app)
        if game_state.next_target(state) == "level_done":
            app["screen"] = "level_end"
        else:
            show_overlay(app, "fact", "", FACT_CARD_TIME)
# Written by: Youssef Elgendy (YE)


def draw_game(app, window):
    """ (dict, pygame.Surface) -> NoneType

    Draw the background, atoms, beaker, HUD and any overlay.
    """
    state = app["state"]
    ui.draw_background(window)
    for atom in app["atoms"]:
        atom.draw(window)
    app["beaker"].draw(window, state["collected"])
    ui.draw_hud(window, state)

    if app["overlay_timer"] > 0:
        if app["overlay"] == "fact":
            ui.draw_fact_card(window, state["last_completed"])
        elif app["overlay"] == "message":
            ui.draw_message(window, app["overlay_text"])
# Written by: Youssef Elgendy (YE)


def draw(app, window):
    """ (dict, pygame.Surface) -> NoneType

    Draw whichever screen we are on, then show the finished frame.
    """
    screen = app["screen"]

    if screen == "title":
        ui.draw_title(window, app["high_score"], app["chemist_mode"])
    elif screen == "how_to_play":
        ui.draw_how_to_play(window)
    elif screen == "playing":
        draw_game(app, window)
    elif screen == "paused":
        # draw the frozen game underneath so the player can see where they were
        draw_game(app, window)
        ui.draw_paused(window)
    elif screen == "level_end":
        draw_game(app, window)
        ui.draw_level_end(window, app["state"])
    elif screen == "game_over":
        ui.draw_game_over(window, app["state"]["score"], app["high_score"])

    # everything above was drawn off-screen; flip shows it all at once
    pygame.display.flip()
# Written by: Youssef Elgendy (YE)


def main():
    """ () -> NoneType

    Open the window and run the game loop until the player quits.
    """
    pygame.init()
    window = pygame.display.set_mode((settings.WIDTH, settings.HEIGHT))
    pygame.display.set_caption("Atom Catcher")
    clock = pygame.time.Clock()

    app = new_app()

    while app["running"]:
        # tick waits so we run at FPS, and returns the milliseconds since the
        # last frame; moving by speed * dt keeps the game the same speed on
        # fast and slow computers
        dt = clock.tick(settings.FPS) / 1000.0
        dt = min(dt, MAX_DT)

        # 1. events: closing the window and key presses
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                app["running"] = False
            elif event.type == pygame.KEYDOWN:
                handle_key(app, event.key)

        # 2. update: only the playing screen has anything that moves
        if app["screen"] == "playing":
            update_playing(app, dt)

        # 3. draw
        draw(app, window)

    pygame.quit()
# Written by: Youssef Elgendy (YE)


if __name__ == "__main__":
    main()