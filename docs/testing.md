# Testing

## 1. How to run the tests
```bash
python -m unittest discover -s src -p "tests*.py"
```

## 2. Unit tests

### 2.1 Game logic (`game.py`)
| Test | Module | What it checks | Status |
|---|---|---|---|
| Ball bounces on the top wall | game | `vy` becomes positive when the ball reaches y = 0 | pass |
| Ball bounces on the bottom wall | game | `vy` becomes negative at the bottom border | pass |
| Paddle stays inside the screen | game | `y` never goes below 0 or above `HEIGHT − PADDLE_H` | pass |
| Goal increments the score | game | the correct player gets the point when the ball leaves the court | pass |
| Game ends at 5 points | game | `state` becomes `"gameover"` and `winner` is set | pass |
| Ball speed is capped | game | speed never exceeds `BALL_SPEED_MAX` after many hits | pass |

### 2.2 Opponent (`opponent.py`)
| Test | Module | What it checks | Status |
|---|---|---|---|
| Straight flight prediction | opponent | `simulate_flight` with `vy = 0` returns the same `y` | pass |
| Prediction with one wall bounce | opponent | the predicted `y` matches the value computed by hand | pass |
| Prediction matches the game physics | opponent | `simulate_flight` and `Game.update` give the same arrival height (± 2 px) | pass |
| Ball moving away | opponent | `simulate_flight` returns `None` when the ball never reaches the target | pass |
| Unreachable candidates are pruned | opponent | with a very slow paddle, `choose_paddle_target` falls back to chasing the ball | pass |
| Target stays inside the court | opponent | the returned target is always between `PADDLE_H / 2` and `HEIGHT − PADDLE_H / 2` | pass |
| Bot waits at the center | opponent | `decide` moves toward `HEIGHT / 2` while the ball moves away | pass |
| Presets exist | opponent | `from_preset("easy")`, `"normal"` and `"hard"` create a bot without errors | pass |
| SimpleBot dead zone | opponent | returns 0 when the ball is near the paddle center | pass |
| SimpleBot direction | opponent | returns 1 when the ball is below and −1 when it is above | pass |

### 2.3 Saved matches (`savegame.py`)
| Test | Module | What it checks | Status |
|---|---|---|---|
| Save and load | savegame | score and difficulty are the same after loading | pass |
| Finished match | savegame | a match in `gameover` is not saved | pass |
| Missing file | savegame | `read_save` returns `None` | pass |
| Corrupt file | savegame | `read_save` returns `None` instead of crashing | pass |
| Delete | savegame | `delete_save` removes the file | pass |

Files: `src/tests.py` (opponent, 21 tests), `src/tests_game.py` (game logic, 7 tests), `src/tests_savegame.py` (5 tests). Total: **33 tests, all pass**.

`SimpleBot` is no longer used in the game, but it is kept as a reference opponent for the bot-vs-bot experiments.

## 3. Manual tests
| Scenario | Expected result | Result |
|---|---|---|
| Start from the menu with Enter and with Space | A match starts at 0–0 | pass |
| Move with W/S and with the arrows | The left paddle moves in the right direction | pass |
| Hit the ball with the center and with the edge of the paddle | Straight bounce / steep bounce | pass |
| Let the AI score | Point for the right player, next serve goes left | pass |
| Reach 5 points | "YOU WIN" or "AI WINS" appears | pass |
| Press Enter on game over | New match at 0–0 | pass |
| Press M on game over | Menu appears with the last difficulty | pass |
| Press Esc in the main menu | The game closes | pass |
| Press Esc | The game pauses | pass |
| Play 3 matches against each preset | Easy is winnable for a new player, hard is challenging | pass |
| Press Esc or P during a match | "PAUSED" appears and the ball stops | pass |
| Choose MENU in the pause, then CONTINUE | The match resumes with the same score and difficulty | pass |
| Finish a match, go to the menu | CONTINUE is not shown | pass |

## 4. Bot vs bot
Script: `experiments/bot_vs_bot.py`. Results: `results/`.

Each matchup plays 20 matches to 5 points with fixed seeds (0–19, so the results are the same in every run), without opening a window (only `Game.update` is called). The left paddle is a ball-follower (same idea as `SimpleBot`) at two speeds: 100 % of the frames ("perfect") and 60 % ("average human"). The right paddle is `BacktrackingBot` with each preset. A rally is the number of paddle hits per point.

Run: `python experiments/bot_vs_bot.py` (about 30 s). Raw data: `results/bot_vs_bot.csv`.

| Left player | Right preset | Matches (left / right) | Points (left / right) | Avg. rally length (hits) |
|---|---|---|---|---|
| Perfect | easy | 20 / 0 | 100 / 2 | 6.4 |
| Perfect | normal | 20 / 0 | 100 / 22 | 13.6 |
| Perfect | hard | 4 / 16 | 47 / 89 | 25.5 |
| Average | easy | 20 / 0 | 100 / 33 | 4.5 |
| Average | normal | 6 / 14 | 59 / 91 | 10.3 |
| Average | hard | 0 / 20 | 8 / 100 | 15.5 |

**Observations:**
- The difficulty increases clearly from easy to hard for both left players: the AI points and the rally length grow with every preset.
- **Easy** is winnable even for the average player (20 of 20), which fits the course requirement that the game must be winnable.
- **Normal** is the balanced preset for an average player (6 – 14). **Hard** is only beaten sometimes by a perfect player (4 of 20).
- The perfect follower beats easy and normal because those presets are slowed down on purpose (`speed_factor` 0.4 and 0.5). The search itself is the same in all presets; the difference comes from speed, prediction error and reaction distance.
- Rallies against hard are long (25 hits) because both paddles reach almost every ball; points are decided when the bot's chosen angle sends the ball where the follower cannot arrive in time.

## 5. Human vs bot
| Player | Preset | Matches | Player wins | AI wins | Observations |
|---|---|---|---|---|---|---|
| Sergio Ruiz | easy | 3 | 3 | 0 |  Bot is slow for move the paddle |
| Sergio Ruiz | normal | 3 | 2 | 1 | Has more expected moves for returns the ball |
| Sergio Ruiz | hard | 3 | 0 | 3 | It is really difficult to score against it |
