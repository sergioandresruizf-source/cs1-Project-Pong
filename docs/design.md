# Design

## 1. Architecture
The code is split so that game logic, opponent and rendering can change independently. Only `main.py` knows all the modules.

| Module | Responsibility | Depends on |
|---|---|---|
| `main.py` | Entry point, main loop, scene switching and keyboard input | `config`, `game`, `opponent`, `ui`, `savegame` |
| `game.py` | `Paddle`, `Ball` and `Game` classes: movement, collisions, score and match state | `config` |
| `opponent.py` | BacktrackingBot (trajectory simulation, candidate search with pruning, difficulty presets) and SimpleBot | `config` |
| `ui.py` | Drawing of each scene, pixel font (`PixelFont`) and sprite loading | `config` |
| `savegame.py` | Save, read and delete the match in progress (`data/savegame.json`) | — (uses `Game.to_dict` / `load_dict`) |
| `config.py` | Shared constants (screen, paddles, ball, colors) | — |

## 2. Class diagram
```mermaid
classDiagram
        class BacktrackingBot {
        +speed_factor: float
        +error_px: float
        +react_x: float
        +aim: bool
        +PRESETS: dict
        +from_preset(name, seed) BacktrackingBot
        +decide(game) int
        -_may_move() bool
        -_direction_to(current, target) int
    }
    class opponent_functions {
        <<module>>
        +simulate_flight(x, y, vx, vy, target_x) (t, y)
        +choose_paddle_target(...) (target_y, offset)
    }
    BacktrackingBot ..> Game : reads
    BacktrackingBot ..> opponent_functions : uses
    class Paddle {
        +x: float
        +y: float
        +w: int
        +h: int
        +move(direction, dt)
        +rect
        +center_y
    }
    class Ball {
        +x: float
        +y: float
        +vx: float
        +vy: float
        +speed: float
        +size: int
        +reset()
        +serve(direction)
        +rect
        +center
    }
    class Game {
        +left: Paddle
        +right: Paddle
        +ball: Ball
        +score: dict
        +state: str
        +winner: str
        +reset()
        +update(dt, left_dir, right_dir)
        +to_dict() dict
        +load_dict(data)
    }
    class savegame {
        <<module>>
        +save_game(game, difficulty) bool
        +read_save() dict
        +load_into(game) str
        +delete_save()
    }
    savegame ..> Game : saves / restores
    class SimpleBot {
        +decide(game) int
    }
    class PixelFont {
        +glyphs: dict
        +render(text, color) Surface
    }
    Game *-- "2" Paddle
    Game *-- "1" Ball
    SimpleBot ..> Game : reads
```

## 3. State representation
- **Score:** dictionary `{"left": int, "right": int}`.
- **Match state:** string in `Game.state` with three values: `"serving"`, `"playing"`, `"gameover"`.
- **Winner:** `Game.winner` is `None`, `"left"` or `"right"`.
- **Ball and paddles:** position and velocity stored as floats; `pygame.Rect` objects are created only to detect collisions and draw.
- **Screen scene:** `main.py` keeps a separate variable `scene` with `"menu"`, `"game"`, `"pause"` or `"gameover"`.
- **Saved match:** JSON file `data/savegame.json` with the version, date, difficulty and `Game.to_dict()` (format in `data/README.md`).

```
 scene:  [menu] --Enter--> [game] ------> [gameover] --Enter--> [game]
                            ^  |                    |
                    Esc/P   |  | Esc/P              L--M/Esc--> [menu]
                            |  v
                          [pause] --MENU (saves)--> [menu]

 state:  serving --1 s--> playing --goal--> serving ...
                           |
                          score = 5 --> gameover
```

## 4. Main loop
Each frame `main.py`:
1. Measures `dt` (time since the last frame, limited to 0.05 s).
2. Reads events (Esc / P to pause, Enter / Space to confirm, M to return to the menu, Esc in the menu or closing the window to quit).
3. Reads the keyboard for the human paddle and asks the opponent for its direction with `bot.decide(game)`.
4. Calls `game.update(dt, player_direction, bot_direction)`.
5. Draws the current scene with the functions in `ui.py`.

The opponent only **reads** the game state; it never changes it. This is what allows testing it with a game created in a test, without a window.
The search functions simulate_flight and choose_paddle_target receive only numbers (position, velocity, paddle heights) and do not import pygame or `game.py`, so they can be tested without creating a Game.

## 5. Design decisions
| Decision | Alternative | Reason |
|---|---|---|
| Opponent in its own module | Opponent inside `game.py` | The course requires the opponent to be independently testable |
| Movement based on `dt` | Fixed pixels per frame | Same speed on fast and slow computers |
| Limit `dt` to 0.05 s | No limit | Prevents the ball from passing through a paddle after a freeze |
| Bounce angle depends on hit position | Always mirror the angle | Gives the player control and makes rallies less predictable |
| Constants in `config.py` | Numbers written in each file | Changing one value updates the whole game |
| Own pixel font from a spritesheet | System font | Consistent retro look on every computer |
| One paddle sprite tinted blue/red | Two separate images | Fewer assets to maintain |
| Simulate the ball step by step with the same dt and bounce rule as Game | Closed-form "mirror" formula | Same behaviour as the real physics, easy to explain and to test |
| Search over 9 hit zones with pruning | Always aim at the paddle center | Lets the bot choose the return angle that is hardest for the human |
| Difficulty presets (speed, error, reaction distance) | A perfect bot | The course requires the game to be winnable |
| Fixed random error per approach | New random error every frame | Avoids a shaking paddle and behaves more like a human |
| Save the match as JSON | Binary file (pickle) | Readable, easy to test, and a corrupt file cannot run code |

## 6. User interface
| Scene | Contents |
|---|---|
| Menu | "PONG", "PLAY!" (or "CONTINUE" / "NEW GAME" when there is a save), "ENTER" and difficulty selector. |
| Game | Center line, blue paddle (left), red paddle (right), ball, score of each player and "AI" label |
| Game over | Final game screen with "YOU WIN" or "AI WINS", "ENTER" and "M: MENU" |
| Pause | Dimmed game screen, "PAUSED", "RESUME" and "MENU" (selected one underlined) |
### Wireframe game
![Wireframe game](img/wireframe.png)
### Wireframe menu
![Wireframe menu](img/Wireframe-Menu.png)
### Wireframe AI wins
![Wireframe AI wins](img/WireframeAIWin.png)
### Wireframe you win
![Wireframe you win](img/WireframeYouWin.png)
### Menu
![Menu](img/menu.png)
### Game
![Game](img/game.png)
### Pause
![Pause](img/pause.png)
### Game over
![Game over](img/gameover.png)
### Court measurements
![Court measurements](img/game-dimensions.png)