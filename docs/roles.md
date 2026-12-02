# Roles and Work Distribution

## Team members
| Member | GitHub | Role | Owns |
|---|---|---|---|
| Sergio Ruiz | @sergioandresruizf-source | UI Developer | `ui.py`, `src/assets/`, repository structure and documentation |
| Juan Velasquez | @Juanchirrix | Game Logic Developer | `game.py`, `config.py`, `savegame.py` |
| Davinson Lozano | @DavisLoz124 | AI Algorithm Developer | `opponent.py`, `tests.py` |
| Daniel Fajardo | @DANZKOR | Testing and Documentation | `experiments/`, `results/`, technical report |

All members must be able to explain every module, especially the opponent algorithm, during the final demo.

## Responsibilities
### Sergio Ruiz — UI Developer
- Pixel font (`PONGfont.png`) and sprites (`Paleta.png`, `Pelota.png`).
- `PixelFont` class and drawing functions for the menu, game and game over scenes.
- Repository folders, README and docs.

### Juan Velasquez — Game Logic Developer
- Game constants, ball physics, wall and paddle bounces.
- Goals, score and serve after each goal.
- Pause menu and saved matches (`savegame.py`, `Game.to_dict` / `load_dict`).

### Davinson Lozano — AI Algorithm Developer
- Trajectory prediction and backtracking opponent.
- Unit tests for the game logic and the opponent (`tests.py`).

### Daniel Fajardo — Testing and Documentation
- Technical report and review of the documentation.
- Paper, slides, reports and poster.

## Workflow
- **Branches:** `feature/<name>` for new features, `refactor/<name>` for code reorganization, `docs/<name>` for documentation, `fix/<name>` for bug fixes.
- **Pull Requests:** every change reaches `main` through a Pull Request reviewed by another member.
- **Commits:** small and descriptive, with a prefix: `feat:`, `fix:`, `refactor:`, `docs:`, `style:`, `chore:` in some cases.
