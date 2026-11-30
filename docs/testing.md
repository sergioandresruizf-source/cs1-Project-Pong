# Testing

## 1. How to run the tests
```bash
python -m unittest discover -s src -p "tests.py"
```

## 2. Unit tests
| Test | Module | What it checks | Status |
|---|---|---|---|
| Ball bounces on the top wall | game | `vy` becomes positive when the ball reaches y = 0 | pending |
| Ball bounces on the bottom wall | game | `vy` becomes negative at the bottom border | pending |
| Paddle stays inside the screen | game | `y` never goes below 0 or above `HEIGHT − PADDLE_H` | pending |
| Goal increments the score | game | the correct player gets the point when the ball leaves the court | pending |
| Game ends at 7 points | game | `state` becomes `"gameover"` and `winner` is set | pending |
| Ball speed is capped | game | speed never exceeds `BALL_SPEED_MAX` after many hits | pending |
| SimpleBot dead zone | opponent | returns 0 when the ball is near the paddle center | pending |
| SimpleBot direction | opponent | returns 1 when the ball is below and −1 when it is above | pending |

## 3. Manual tests
| Scenario | Expected result | Result |
|---|---|---|
| Start from the menu with Enter and with Space | A match starts at 0–0 | [pass / fail] |
| Move with W/S and with the arrows | The left paddle moves in the right direction | [ ] |
| Hit the ball with the center and with the edge of the paddle | Straight bounce / steep bounce | [ ] |
| Let the AI score | Point for the right player, next serve goes left | [ ] |
| Reach 7 points | "YOU WIN" or "AI WINS" appears | [ ] |
| Press Enter on game over | New match at 0–0 | [ ] |
| Press Esc | The game closes | [ ] |

## 4. Bot vs bot
[Pending — when the backtracking opponent is merged: number of matches, matchups, return rate and average rally length.]

## 5. Human vs bot
| Player | Matches | Player wins | AI wins | Final scores | Observations |
|---|---|---|---|---|---|
| [Name] | [ ] | [ ] | [ ] | [ ] | [ ] |
