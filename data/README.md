# data/

Files that the game reads or writes while it runs.

## savegame.json

The match in progress. It is created when the player leaves a match from the
pause menu (**MENU**) or closes the window during a match, and it is deleted
when the match ends. The main menu shows **CONTINUE** only when this file
exists and is valid. It is listed in `.gitignore` because every player has
their own save.

```json
{
  "version": 1,
  "saved_at": "2026-12-01T10:30:00",
  "difficulty": "normal",
  "game": {
    "score": {"left": 2, "right": 1},
    "state": "playing",
    "serve_timer": 0.0,
    "serve_dir": -1,
    "left_y": 305.0,
    "right_y": 210.5,
    "ball": {"x": 512.0, "y": 300.0, "vx": -380.0, "vy": 90.0, "speed": 410.0}
  }
}
```

| Field | Meaning |
|---|---|
| `version` | Format of the file. A save with another version is ignored. |
| `saved_at` | Date and time of the save (ISO 8601). |
| `difficulty` | `easy`, `normal` or `hard`: the preset of the bot in that match. |
| `game.score` | Points of the human player (`left`) and the bot (`right`). |
| `game.state` | `serving` (waiting to serve) or `playing`. A finished match is never saved. |
| `game.serve_timer`, `game.serve_dir` | Seconds left before the serve and its direction (-1 left, 1 right). |
| `game.left_y`, `game.right_y` | Top edge of each paddle, in pixels. |
| `game.ball` | Top-left corner (`x`, `y`), velocity (`vx`, `vy`) in px/s and current `speed`. |

When loading, the numbers are checked and clamped to the court. A missing,
corrupt or invalid file is ignored and the menu shows **PLAY!** as usual.
The code is in `src/savegame.py` and `Game.to_dict()` / `Game.load_dict()`
in `src/game.py`; the tests are in `src/tests_savegame.py`.

## Planned

- `matches.csv`: one row per finished match (date, difficulty, score, duration), as input for the experiments.
