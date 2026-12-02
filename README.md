# Pong with an AI Opponent

> Computer Sciences I (2026-III) · Universidad Distrital Francisco José de Caldas
> Team 7 · Professor: Eng. Carlos Andrés Sierra, M.Sc.

## Abstract
Pong is a classic two-player arcade game in which each player controls a paddle and tries to make the ball pass the opponent's side. In this project a human player competes against a computer-controlled paddle. The game is written in Python with Pygame and is organized in independent modules for game logic, opponent decision making and rendering, so the opponent can be tested without opening a window. The opponent predicts the ball trajectory, explores candidate paddle positions, discards the ones it cannot reach in time, and keeps the one whose return is hardest for the human player. It offers three difficulty presets (easy, normal and hard).

### Screenshot
![Gameplay](docs/img/game.png)

## Methodology
- **Design first:** rules, pseudocode, state representation and a Pygame wireframe.
- **Modular architecture:** game logic (`game.py`), opponent (`opponent.py`) and rendering (`ui.py`) are separate modules that share constants from `config.py`.
- **Iterative development:** each component is developed in its own branch (`feature/...`, `refactor/...`, `docs/...`) and merged into `main` through Pull Requests.
- **Validation:** unit tests and bot-vs-bot / human-vs-bot matches, documented in [docs/testing.md](docs/testing.md).

## Team
| Member | GitHub | Main role |
|---|---|---|
| Sergio Ruiz | [@sergioandresruizf-source](https://github.com/sergioandresruizf-source) | UI Developer |
| Juan Velasquez | [@Juanchirrix](https://github.com/Juanchirrix) | Game Logic Developer |
| Davinson Lozano | [@DavisLoz124](https://github.com/DavisLoz124) | AI Algorithm Developer |
| Daniel Fajardo | [@DANZKOR](https://github.com/DANZKOR) | Testing and Documentation |

## Requirements
- Python 3.9 or newer
- pygame 2.5 or newer (the only external dependency)

## Setup
```bash
git clone https://github.com/sergioandresruizf-source/cs1-Project-Pong.git
cd cs1-Project-Pong
pip install -r requirements.txt
```

## How to run
```bash
python src/main.py
```

## Tests and experiments
```bash
python -m unittest discover -s src -p "tests*.py"   # 33 unit tests
python experiments/bot_vs_bot.py                      # AI presets vs a ball-follower (~30 s)
```
Results are in [docs/testing.md](docs/testing.md) and `results/bot_vs_bot.csv`.

## How to play
The human player controls the **left (blue)** paddle and the computer controls the **right (red)** paddle. The first player to reach **5 points** wins.

| Key | Action |
|---|---|
| `W` / `↑` | Move paddle up |
| `S` / `↓` | Move paddle down |
| `D` / `→` | Difficulty menu right |
| `A` / `←` | Difficulty menu left |
| `W` / `S` (menu, pause) | Change the selected option |
| `Enter` / `Space` | Confirm the option (menu, pause) or play again (game over) |
| `Esc` / `P` | Pause or resume during a match |
| `M` / `Esc` | Back to the menu (game over screen) |
| `Esc` | Quit (main menu) |

### Pause and saved matches
Press `Esc` or `P` during a match to pause. **RESUME** continues the match and **MENU** saves it to `data/savegame.json` and goes back to the main menu without closing the game. Closing the window during a match also saves it. The next time, the menu shows **CONTINUE** (with the score and difficulty of the saved match) and **NEW GAME**. A finished match is not saved. See [data/README.md](data/README.md) for the file format.

Main rules: the ball speeds up 5 % after every paddle hit, the bounce angle depends on where the ball hits the paddle, and after a goal the ball is served toward the player who conceded. The complete rules are in [docs/rules.md](docs/rules.md).

## The AI opponent
The computer paddle is controlled by [BacktrackingBot](src/opponent.py). Every frame in which the ball is coming toward it, the bot:

1. Simulates the ball flight, including wall bounces, until it reaches the right paddle (arrival time and height).
2. Tries 9 candidate hit zones on the paddle; each zone produces a different bounce angle.
3. Discards a candidate if the paddle would leave the court or cannot arrive before the ball.
4. Simulates the return flight of the remaining candidates and keeps the one that is hardest for the human to reach.

The difficulty is controlled by three presets that change the paddle speed, the prediction error and how late the bot starts to react. The player chooses the preset in the menu with ←/→ (easy by default). The original SimpleBot, which only follows the ball, is kept as a reference for bot-vs-bot tests.

The pseudocode and complexity analysis are in [docs/algorithm.md](docs/algorithm.md).

## Repository structure
```
cs1-Project-Pong/
├── src/
│   ├── main.py        # Entry point, main loop and scene switching
│   ├── game.py        # Paddle, Ball and Game: physics, collisions, score
│   ├── opponent.py    # BacktrackingBot (AI) and SimpleBot (reference)
│   ├── ui.py          # Drawing functions, pixel font and sprites
│   ├── savegame.py    # Save / load the match in progress (data/savegame.json)
│   ├── config.py      # Shared constants
│   ├── tests.py       # Unit tests of the opponent
│   ├── tests_game.py  # Unit tests of the game logic
│   ├── tests_savegame.py  # Unit tests of saving and loading
│   └── assets/        # PONGfont.png, Paleta.png, Pelota.png
├── docs/              # Project documentation (see docs/README.md)
├── data/              # Saved match (savegame.json) and data files, see data/README.md
├── experiments/       # bot_vs_bot.py: AI presets against a ball-follower
├── results/           # bot_vs_bot.csv: output of the experiment
├── references/        # Bibliography and external material
├── requirements.txt
├── LICENSE
└── README.md
```

## Documentation
[Rules](docs/rules.md) · [Algorithm](docs/algorithm.md) · [Design](docs/design.md) · [Testing](docs/testing.md) · [Roles](docs/roles.md) · [Changelog](docs/changelog.md)

**Final deliverables** ([docs/report/](docs/report/)): IEEE paper, technical report, poster and slides. Week 8 checkpoint: [docs/checkpoint/](docs/checkpoint/).

## License
This project is licensed under the Apache License 2.0. See [LICENSE](LICENSE).
