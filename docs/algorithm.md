
# Opponent Algorithm

The right paddle is controlled by `BacktrackingBot` (`src/opponent.py`). It predicts where the ball will arrive, tries several ways to hit it, discards the ones that are impossible (backtracking with pruning), and keeps the one that is hardest for the human to return.

## 1. Problem
Every frame (60 times per second) the bot must answer one question: **move the paddle up, down or stay still?** (`decide(game)` returns `-1`, `1` or `0`, the same contract as `SimpleBot`).

To answer well it must know:
- **where** the ball will cross the paddle line and **when**, even after bouncing on the top and bottom walls;
- **which part of the paddle** to hit it with, because the hit position sets the return angle (center = straight, edge = up to 60°);
- whether the paddle **can get there in time**.

The bot only **reads** the game state; it never changes it.

## 2. Data used
| Data | Source | Use |
|---|---|---|
| Ball `x, y` (top-left corner), `vx, vy` (px/s), `speed` | `game.ball` | Start of the trajectory simulation |
| Center of the bot paddle | `game.right.center_y` | Distance the paddle must travel |
| Center of the human paddle | `game.left.center_y` | How far the human is from the returned ball |
| `WIDTH, HEIGHT, FPS, PADDLE_H, PADDLE_SPEED, BALL_SIZE, MAX_BOUNCE_ANGLE, BALL_SPEED_UP, BALL_SPEED_MAX` | `config.py` | Same physics as the real game |
| `HIT_OFFSETS = (-0.8, -0.6, …, 0.8)` | `opponent.py` | The 9 candidate hit zones (-1 top edge, 0 center, 1 bottom edge) |

All the search inputs are plain numbers (no pygame, no `Game` object), so the search can be unit-tested alone.

## 3. Trajectory prediction (`simulate_flight`)
The ball is moved with **the same step (1/60 s) and the same wall-bounce rule as `Game`**, until it reaches the x of the target paddle.

```
function SIMULATE_FLIGHT(x, y, vx, vy, target_x, max_steps = 10 * FPS):
    if vx == 0: return NONE                      # never moves horizontally
    t ← 0
    repeat max_steps times:
        if ball reached target_x (in the direction of vx):
            return (t, y)                        # arrival time and height
        x ← x + vx · STEP
        y ← y + vy · STEP
        if y ≤ 0:                    y ← 0;                 vy ←  |vy|   # top wall
        else if y + BALL_SIZE ≥ HEIGHT: y ← HEIGHT − BALL_SIZE; vy ← −|vy|   # bottom wall
        t ← t + STEP
    return NONE                                  # takes too long
```

Why step by step and not a closed formula ("mirror" the court): the step-by-step version behaves **exactly** like the real physics (the test `test_prediction_matches_the_real_game_physics` checks it), and it is easy to explain and to debug.

## 4. Candidate search with pruning (`choose_paddle_target`)
This is the **backtracking** part: the bot builds a candidate (a hit zone), checks two constraints, and if one fails it abandons that candidate and goes back to try the next one. Only the candidates that survive are evaluated with a second simulation.

```
function CHOOSE_PADDLE_TARGET(ball, paddle_cy, opp_cy, paddle_speed, error, aim, prev_offset):
    arrival ← SIMULATE_FLIGHT(ball, RIGHT_CONTACT_X)
    if arrival is NONE: return (paddle_cy, NONE)            # stay where you are
    (t_arrive, y_arrive) ← arrival
    ball_cy ← y_arrive + BALL_SIZE/2 + error                # error makes the bot human
    chase ← clamp(ball_cy) inside the court
    if not aim: return (chase, NONE)                        # no search: just chase

    out_speed ← min(speed · BALL_SPEED_UP, BALL_SPEED_MAX)
    can_move ← paddle_speed · t_arrive                      # px the paddle can travel
    best ← (key = NONE, target = chase, offset = NONE)

    for offset in HIT_OFFSETS:                              # 9 candidates
        target ← ball_cy − offset · PADDLE_H/2
        if target is outside the court:  continue           # PRUNE 1 (backtrack)
        dist ← |target − paddle_cy|
        if dist > can_move:              continue           # PRUNE 2 (backtrack)

        angle ← offset · MAX_BOUNCE_ANGLE
        back ← SIMULATE_FLIGHT(RIGHT_CONTACT_X, y_arrive,
                               −out_speed·cos(angle), out_speed·sin(angle), LEFT_CONTACT_X)
        if back is NONE: continue
        (t_back, y_back) ← back
        margin ← |y_back − opp_cy| − (PADDLE_SPEED · t_back + HIT_REACH)
        bonus  ← STICKY if offset == prev_offset else 0     # avoids jitter
        key ← (1, −dist + bonus) if margin > 0              # human can NOT reach: winner
              else (0, margin + bonus)                      # human can reach: least reachable
        if key > best.key: best ← (key, target, offset)
    return (best.target, best.offset)
```

How the best candidate is chosen (`key`, compared as a tuple):
1. First, any candidate where the human **cannot** reach the returned ball (`margin > 0`). Among those, the one that needs the **shortest** paddle move.
2. If none is a sure point, the one with the **largest margin**, which leaves the human in the worst position.
3. `STICKY` (20 px) keeps the previous choice when two candidates are almost equal, so the paddle does not shake.

If both prunes discard all 9 candidates, the bot simply **chases** the predicted ball (`chase`).

## 5. Decision and difficulty (`BacktrackingBot.decide`)
```
function DECIDE(game):
    if state ≠ "playing" or ball moves away or ball.x < react_x:
        target ← HEIGHT/2                      # rest at the center
        forget the current approach
    else:
        if a new approach starts: error ← random(−error_px, error_px)   # fixed per approach
        (target, offset) ← CHOOSE_PADDLE_TARGET(...)
    direction ← sign(target − paddle_cy)  (0 inside DEAD_ZONE)
    return direction only in a fraction speed_factor of the frames, else 0
```

| Preset | `speed_factor` | `error_px` | `react` (fraction of width) | `aim` |
|---|---|---|---|---|
| easy | 0.4 | 70 | 0.6 | True |
| normal | 0.5 | 45 | 0.5 | True |
| hard | 0.7 | 30 | 0.4 | True |

All presets use the same search. Difficulty only changes **how fast** the paddle moves, **how wrong** the prediction is and **how late** the bot starts to react. This keeps the game winnable, as the course requires.

## 6. Complexity
Let **k** = number of candidate hit zones (9) and **s** = maximum steps of one simulation (`max_steps = 10 · FPS = 600`; in practice 120–240, because the ball crosses the 876 px between paddles in about 2–4 s).

| Function | Time | Space |
|---|---|---|
| `simulate_flight` | O(s) | O(1) |
| `choose_paddle_target` | O(s + k · s) = **O(k · s)** | O(1) (only the best candidate is kept) |
| `decide` (per frame) | O(k · s) while the ball approaches, O(1) otherwise | O(1) |

- Worst case per frame: 1 + 9 = 10 simulations × 600 steps = **6 000 steps**.
- Measured case (ball served from the left paddle at 20°): 10 simulations, about **1 500 steps**, **≈ 0.2 ms** per search on a laptop. A frame at 60 FPS lasts 16.7 ms, so the AI uses about **1 %** of the frame.
- Without pruning, every candidate would always pay its return simulation. The prunes skip that cost for candidates that are impossible, which matters most when the paddle is slow (easy preset) and many zones are unreachable.

## 7. Limitations and future work
- **Depth 1:** the bot plans only its next hit. It does not simulate the human's answer and its own following hit (a deeper, recursive backtracking or minimax would).
- **Recomputed every frame:** the search runs again in each frame while the ball approaches. Caching the result until the ball bounces would save time.
- **Model of the human:** it assumes the human moves at full `PADDLE_SPEED` in a straight line, which is optimistic for a real player.
- **Fixed candidates:** 9 zones are a discretization. More zones give finer aim with linear extra cost (O(k)).
