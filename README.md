# Atom Catcher

CHE 120 Final Project, University of Waterloo, Fall 2026

Catch falling atoms in your beaker to build real molecules from everyday life. Catch the wrong atom, or one too many, and you lose a life.

## Group members

| Name | Initials | Files |
| --- | --- | --- |
| Emerson Eliuk | EE | `rules.py`, `highscore.py` |
| Kiera Yoon | KY | `chemistry.py` |
| Umar Rawther | UR | `main.py`, `game_state.py`, `spawner.py`, `ui.py`; merging the code, bug log, rules PDF |
| Youssef Elgendy | YE | special drops and catalyst pull in `spawner.py`, screen design in `main.py`; his original versions are `main_YE.py` and `spawner_YE.py` |

The game uses no image files: every atom, the beaker and all screens are drawn in code (`ui.py`).

## How to run

1. Install pygame once: `pip install pygame`
2. From this folder, run `python main.py`

**Controls:** arrow keys or A/D to move, P to pause, F11 for full screen. On the title screen: Enter to play, H for how to play, C for chemist mode.

## Testing

Every function has doctest examples. To test a file on its own, for example:

```
python -m doctest game_state.py -v
```

## Other files

- `BUG_LOG.md`: the bugs we hit and how we fixed them
- `main_YE.py`, `spawner_YE.py`: Youssef's original versions, kept for reference (the game runs from `main.py` and `spawner.py`)
