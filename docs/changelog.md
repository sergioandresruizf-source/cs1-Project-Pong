# Changelog

All notable changes to this project are documented in this file. The newest changes are at the top. Some changes were first made on the team's shared board (Overleaf) and later moved to the repository, so their commit dates are later than the date the work was actually done.

## [1.0.0] - 2026-12-02
Final delivery.
### Added
- Return to the menu with `M` (or `Esc`) from the game over screen.
- Unit tests for the opponent (`tests.py`, #19), the game logic (`tests_game.py`) and saving (`tests_savegame.py`): 33 tests.
- Final IEEE paper, technical report, poster and slides in `docs/report/`; week 8 checkpoint in `docs/checkpoint/`.
- Court diagram with measurements (`docs/img/game-dimensions.png`) and pause screenshot (`docs/img/pause.png`).
- Bot-vs-bot experiment `experiments/bot_vs_bot.py` and its results in `results/bot_vs_bot.csv` and `docs/testing.md`.
- Algorithm documentation with pseudocode and complexity (`docs/algorithm.md`).
- References list (`references/README.md`).
- Pause menu (`Esc` / `P`) with RESUME and MENU: the player can leave a match without closing the game.
- Saved matches: `src/savegame.py` writes `data/savegame.json`; the main menu offers CONTINUE and NEW GAME.
- `Game.to_dict()` and `Game.load_dict()` to export and restore a match (with validation).
- `src/tests_savegame.py` and `data/README.md` (format of the save file).
### Changed
- Winning score lowered from 7 to 5 points (#18).
- `draw_menu` receives the list of options; `Esc` no longer quits during a match.
- `.gitignore` ignores `data/savegame.json`.
- Rules, design and testing docs updated for the pause menu and saved matches.
- `src/test_game.py` renamed to `src/tests_game.py` so the test command finds it.
- Screenshots in `docs/img/` updated to the final game (difficulty selector, score to 5, `M: MENU`).
### Fixed
- `Paddle.move` docstring had up and down reversed.

## [0.5.0] - 2026-11-30
### Added
- `BacktrackingBot`: trajectory simulation with wall bounces, search over 9 hit zones with pruning, and easy / normal / hard presets (#6).
- Wireframe of the game screen in `docs/img/wireframe.png` (#10).
- Testing plan in `docs/testing.md` and this changelog (#10).
### Changed
- `main.py` uses `BacktrackingBot` (easy preset) instead of `SimpleBot` (#6).
- `.gitignore` ignores the `.vscode/` folder (#6).
### Added
- Changelog of the project.

## [0.4.0] - 2026-11-29
### Added
- Root README with abstract, methodology, team, setup, how to run, controls and repository structure (#8).
- `docs/README.md` index of the documentation folder (#9).
- `docs/rules.md` with the complete rules and edge cases (#9).
- `docs/roles.md` with roles, responsibilities and timeline (#9).
- `docs/design.md` with architecture, class diagram and design decisions (#9).
- Game screenshots in `docs/img/` (menu, game and game over) (#9).
### Changed
- Translated the remaining Spanish comment in `game.py` to English.

## [0.3.0] - 2026-11-28
### Changed
- Renamed `physics.py` to `game.py` and `bot.py` to `opponent.py` to follow the course structure (#4).
- Moved the drawing functions from `main.py` to `ui.py` (#4).
- Translated color constants and comments to English (#5).
- Renamed the `rederences/` folder to `references/` (#4).
### Added
- `docs/` folder with `img/`, `checkpoint/` and `report/`, and the folders `data/`, `experiments/`, `results/` and `references/` (#3).
- `requirements.txt` 
### Fixed
- Game crash on start caused by names that did not match between `main.py` and `ui.py`.

## [0.2.0] - 2026-11-25
### Added
- Paddle and ball sprites in `src/assets/`.
- Pixel font from a spritesheet (`PONGfont.png`).
### Fixed
- `draw_game` was called with a missing parameter.

## [0.1.0] - 2026-11-05
### Added
- Game constants (#1).
- Ball physics: bounces on walls and paddles, goals and serve after a goal (#1).
- Main loop with menu, game and game over screens and player controls (#1).
- Temporary bot that follows the ball (#1).
- Initial docs in repository `.gitignore` and `LICENSE` (Apache 2.0).
