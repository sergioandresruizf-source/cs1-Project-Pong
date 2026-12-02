# Testing

## 1. How to run the tests
```bash
python -m unittest discover -s src -p "tests*.py"
```

## 2. Unit tests

### 2.1 Game logic (`game.py`)
| Test | Module | What it checks | Status |
|---|---|---|---|
| Ball bounces on the top wall | game | `vy` becomes positive when the ball reaches y = 0 | pending |
| Ball bounces on the bottom wall | game | `vy` becomes negative at the bottom border | pending |
| Paddle stays inside the screen | game | `y` never goes below 0 or above `HEIGHT − PADDLE_H` | pending |
| Goal increments the score | game | the correct player gets the point when the ball leaves the court | pending |
| Game ends at 5 points | game | `state` becomes `"gameover"` and `winner` is set | pending |
| Ball speed is capped | game | speed never exceeds `BALL_SPEED_MAX` after many hits | pending |

### 2.2 Opponent (`opponent.py`)
| Test | Module | What it checks | Status |
|---|---|---|---|
| Straight flight prediction | opponent | `simulate_flight` with `vy = 0` returns the same `y` | pending |
| Prediction with one wall bounce | opponent | the predicted `y` matches the value computed by hand | pending |
| Prediction matches the game physics | opponent | `simulate_flight` and `Game.update` give the same arrival height (± 2 px) | pending |
| Ball moving away | opponent | `simulate_flight` returns `None` when the ball never reaches the target | pending |
| Unreachable candidates are pruned | opponent | with a very slow paddle, `choose_paddle_target` falls back to chasing the ball | pending |
| Target stays inside the court | opponent | the returned target is always between `PADDLE_H / 2` and `HEIGHT − PADDLE_H / 2` | pending |
| Bot waits at the center | opponent | `decide` moves toward `HEIGHT / 2` while the ball moves away | pending |
| Presets exist | opponent | `from_preset("easy")`, `"normal"` and `"hard"` create a bot without errors | pending |
| SimpleBot dead zone | opponent | returns 0 when the ball is near the paddle center | pending |
| SimpleBot direction | opponent | returns 1 when the ball is below and −1 when it is above | pending |

`SimpleBot` is no longer used in the game, but it is kept as a reference opponent for the bot-vs-bot experiments.

## 3. Manual tests
| Scenario | Expected result | Result |
|---|---|---|
| Start from the menu with Enter and with Space | A match starts at 0–0 | pass |
| Move with W/S and with the arrows | The left paddle moves in the right direction | pass |
| Hit the ball with the center and with the edge of the paddle | Straight bounce / steep bounce | pass |
| Let the AI score | Point for the right player, next serve goes left | pass |
| Reach 5 points | "YOU WIN" or "AI WINS" appears | [ ] |
| Press Enter on game over | New match at 0–0 | pass |
| Press M on game over | Menu appears with the last difficulty | [ ] |
| Press Esc | The game pauses | [ ] |
| Play 3 matches against each preset | Easy is winnable for a new player, hard is challenging | [ ] |
| Press Esc or P during a match | "PAUSED" appears and the ball stops | [ ] |
| Choose MENU in the pause, then CONTINUE | The match resumes with the same score and difficulty | [ ] |
| Finish a match, go to the menu | CONTINUE is not shown | [ ] |

## 4. Bot vs bot
Script: `experiments/bot_vs_bot.py`. Results: `results/`.

Each matchup plays 20 matches with a fixed random seed, without opening a window (only `Game.update` is called). The left paddle is controlled by a `SimpleBot`-like player at two speeds: 100 % ("perfect") and 60 % ("average human"). The right paddle is `BacktrackingBot` with each preset.

| Left player | Right preset | Matches (left / right) | Points (left / right) | Avg. rally length |
|---|---|---|---|---|
| Perfect | easy | [ ] | [ ] | [ ] |
| Perfect | normal | [ ] | [ ] | [ ] |
| Perfect | hard | [ ] | [ ] | [ ] |
| Average | easy | [ ] | [ ] | [ ] |
| Average | normal | [ ] | [ ] | [ ] |
| Average | hard | [ ] | [ ] | [ ] |

**Observations:** [Which preset is balanced, if the difficulty increases from easy to hard, anything unexpected.]

## 5. Human vs bot
| Player | Preset | Matches | Player wins | AI wins | Final scores | Observations |
|---|---|---|---|---|---|---|
| Sergio Ruiz | easy | 3 | 3 | 0 | 5-0, 5-0, 5-1 | Bot is slow for move the paddle |
| Sergio Ruiz | normal | 3 | 
| Sergio Ruiz | hard | 3 |