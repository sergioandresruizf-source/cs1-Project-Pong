# Design

## 1. Architecture
The code is split so that game logic, opponent and rendering can change independently. Only `main.py` knows all the modules.

| Module | Responsibility | Depends on |
|---|---|---|
| `main.py` | Entry point, main loop, scene switching and keyboard input | `config`, `game`, `opponent`, `ui` |
| `game.py` | `Paddle`, `Ball` and `Game` classes: movement, collisions, score and match state | `config` |
| `opponent.py` | Computer opponent decision making | `config` |
| `ui.py` | Drawing of each scene, pixel font (`PixelFont`) and sprite loading | `config` |
| `config.py` | Shared constants (screen, paddles, ball, colors) | — |

## 2. Class diagram
```mermaid
classDiagram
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
    }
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
- **Screen scene:** `main.py` keeps a separate variable `scene` with `"menu"`, `"game"` or `"gameover"`.

```
 scene:  [menu] --Enter--> [game] ------> [gameover] --Enter--> [game]
 state:  serving --1 s--> playing --goal--> serving ...
                           |
                          score = 7 --> gameover
```

## 4. Main loop
Each frame `main.py`:
1. Measures `dt` (time since the last frame, limited to 0.05 s).
2. Reads events (Esc / close window to quit, Enter / Space to start).
3. Reads the keyboard for the human paddle and asks the opponent for its direction with `bot.decide(game)`.
4. Calls `game.update(dt, player_direction, bot_direction)`.
5. Draws the current scene with the functions in `ui.py`.

The opponent only **reads** the game state; it never changes it. This is what allows testing it with a game created in a test, without a window.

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

## 6. User interface
| Scene | Contents |
|---|---|
| Menu | "PONG" title, "PLAY!" and "ENTER" |
| Game | Center line, blue paddle (left), red paddle (right), ball, score of each player and "AI" label |
| Game over | Final game screen with "YOU WIN" or "AI WINS" and "ENTER" |

### Menu
![Menu](img/menu.png)
### Game
![Game](img/game.png)
### Game over
![Game over](img/gameover.png)
