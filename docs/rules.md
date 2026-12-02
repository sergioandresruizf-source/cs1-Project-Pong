# Game Rules

## Overview
Pong is played by two paddles on opposite sides of the court. The human player controls the left (blue) paddle and the computer controls the right (red) paddle. A ball bounces between them, and a player scores when the opponent fails to return it.

## Court and elements
All values come from `src/config.py`.

| Element | Value |
|---|---|
| Screen | 1024 × 768 px |
| Frame rate | 60 FPS |
| Paddle size | 34 × 158 px |
| Paddle distance to the edge | 25 px |
| Paddle speed | 620 px/s |
| Ball size | 30 × 30 px |
| Initial ball speed | 420 px/s |
| Maximum ball speed | 1000 px/s |
| Speed multiplier per hit | 1.05 |
| Maximum bounce angle | 60° |
| Delay before each serve | 1 s |
| Points to win | 5 |

## Controls
| Key | Action |
|---|---|
| `W` / `↑` | Move up |
| `S` / `↓` | Move down |
| `D` / `→` | Move right (Menu difficulty) |
| `A` / `←` | Move left (Menu difficulty) |
| `W` / `S`, `↑` / `↓` (menu, pause) | Change the selected option |
| `Enter` / `Space` | Confirm the option (menu, pause), or play again after game over |
| `Esc` / `P` | Pause or resume during a match |
| `M` / `Esc` | Back to the menu (game over) |
| `Esc` (main menu) / close window | Quit (closing the window during a match saves it) |

## Match flow
1. **Menu:** the screen shows "PONG", "PLAY!" and the difficulty ("easy", "normal", "hard"), chosen with ←/→. Pressing Enter or Space starts a match with the score at 0–0. If there is a saved match, the menu shows **CONTINUE** (with its score and difficulty) and **NEW GAME** instead of "PLAY!".
2. **Serve:** the ball waits 1 second in the center of the court. Then it is launched at the initial speed with a random angle between −25° and 25°. The first serve goes to a random side.
3. **Rally:** the ball moves and bounces on the walls and paddles until it leaves the court.
4. **Goal:** the player on the other side gets one point, the ball returns to the center and the next serve goes toward the player who conceded the goal.
5. **Pause:** `Esc` or `P` pauses the match. **RESUME** continues it; **MENU** saves it to `data/savegame.json` and returns to the menu.
6. **Game over:** when a player reaches 5 points the match ends and the screen shows "YOU WIN" or "AI WINS". Enter or Space starts a new match with the same difficulty; `M` or `Esc` returns to the menu. A finished match is never saved.

## Scoring and win condition
- The right player (AI) scores when the ball completely leaves the court through the left edge.
- The left player (human) scores when the ball completely leaves the court through the right edge.
- The first player to reach 5 points wins. There is no "win by 2" rule.


### Game over example screenshot
![AI WINS](img/gameover.png)

## Opponent Difficulty
The AI paddle can play in three presets: **easy**, **normal** and **hard**. Harder presets move faster, make smaller prediction errors and react earlier. The menu starts on easy; the player changes it with ←/→ before pressing Enter. See `algorithm.md` for details.

## Ball physics
- **Movement:** the position is updated with the real time between frames (`dt`), so the speed is the same on fast and slow computers.
- **Wall bounce:** when the ball touches the top or bottom wall, its vertical velocity changes sign and the ball is placed back inside the court.
- **Paddle bounce:** the angle depends on where the ball hits the paddle. A hit in the center sends the ball straight (0°); a hit on the edge sends it at up to 60°.
- **Speed-up:** every paddle hit multiplies the speed by 1.05, up to a maximum of 1000 px/s. The speed returns to 420 px/s on every serve.

## Edge cases
| Situation | What happens |
|---|---|
| The ball touches the paddle after its center has passed the middle of the paddle | It is not a hit: the ball continues and it counts as a goal |
| The ball hits the very edge of the paddle | The bounce uses the maximum angle (60°) |
| The ball overlaps the paddle after a hit | The ball is moved outside the paddle so it does not get stuck |
| A paddle reaches the top or bottom of the screen | It stops at the border |
| The player presses up and down at the same time | Both directions cancel and the paddle does not move |
| The game freezes or the window is dragged (very large `dt`) | `dt` is limited to 0.05 s so the ball cannot jump through a paddle |
| Paddles during the serve | Both paddles can move while the ball waits in the center |
