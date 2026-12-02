"""
Team 7 - Pong
Members: Sergio Ruiz, Juan Velasquez, Davinson Lozano, Daniel Fajardo
Module: save and load the match in progress (data/savegame.json).

The file is plain JSON so it is easy to read and to test:
    {"version": 1, "saved_at": "...", "difficulty": "normal", "game": {...}}
"game" is the dict produced by Game.to_dict(). This module never imports
pygame, so it can be tested without opening a window. Every function fails
quietly (returns False / None) instead of crashing the game.
"""
import json
import os
from datetime import datetime

VERSION = 1
DATA_DIR = os.path.normpath(
    os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "data"))
SAVE_PATH = os.path.join(DATA_DIR, "savegame.json")


def save_game(game, difficulty, path=None):
    """Write the match in progress to disk. Returns True if it was saved.

    A finished match is never saved. The file is written to a temporary file
    first and then renamed, so a crash cannot leave a half-written save."""
    if game.state not in ("serving", "playing"):
        return False
    path = path or SAVE_PATH
    payload = {
        "version": VERSION,
        "saved_at": datetime.now().isoformat(timespec="seconds"),
        "difficulty": difficulty,
        "game": game.to_dict(),
    }
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        os.replace(tmp, path)
    except OSError:
        return False
    return True


def read_save(path=None):
    """Return a summary of the saved match, or None if there is no usable save.

    The summary has the keys difficulty, saved_at, score_left, score_right
    and game (the raw dict). A missing, corrupt or old-version file gives None."""
    try:
        with open(path or SAVE_PATH, encoding="utf-8") as f:
            save = json.load(f)
        if save["version"] != VERSION:
            return None
        difficulty, game = save["difficulty"], save["game"]
        if not isinstance(difficulty, str) or not isinstance(game, dict):
            return None
        return {
            "difficulty": difficulty,
            "saved_at": save["saved_at"],
            "score_left": int(game["score"]["left"]),
            "score_right": int(game["score"]["right"]),
            "game": game,
        }
    except (OSError, ValueError, KeyError, TypeError):
        return None


def load_into(game, path=None):
    """Restore the saved match into game. Returns the difficulty name, or None
    if there is no save or the save is not valid (the game is left untouched)."""
    save = read_save(path)
    if save is None:
        return None
    try:
        game.load_dict(save["game"])
    except (KeyError, TypeError, ValueError):
        return None
    return save["difficulty"]


def delete_save(path=None):
    """Remove the save file (used when the match ends). Does nothing if absent."""
    try:
        os.remove(path or SAVE_PATH)
    except OSError:
        pass
