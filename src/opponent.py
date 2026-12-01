"""
Team 7 - Pong
Members: Sergio Ruiz, Juan Velasquez, Davinson Lozano, Daniel Fajardo
Module: AI of the right paddle (SimpleBot and BacktrackingBot).

BacktrackingBot decides where to put its paddle with a search plus pruning:
  1. Simulate the ball until it reaches the right paddle (arrival time and height).
  2. Try candidate hit zones of the paddle; each zone gives a different bounce angle.
  3. Discard a candidate (backtrack to the next one) if the paddle would leave the
     court or cannot get there before the ball.
  4. Simulate the return flight of the surviving candidates and keep the one that
     is hardest for the opponent to reach.

The search functions only use numbers and config.py. This file does not import
game.py or pygame, so it can be tested alone.
"""
import math
import random

from config import (WIDTH, HEIGHT, FPS, PADDLE_W, PADDLE_H, PADDLE_MARGIN,
                    PADDLE_SPEED, BALL_SIZE, BALL_SPEED_UP, BALL_SPEED_MAX,
                    MAX_BOUNCE_ANGLE)

STEP = 1.0 / FPS
# ball.x at the moment the ball touches each paddle
RIGHT_CONTACT_X = WIDTH - PADDLE_MARGIN - PADDLE_W - BALL_SIZE
LEFT_CONTACT_X = PADDLE_MARGIN + PADDLE_W
# max distance between ball center and paddle center that still counts as a hit
HIT_REACH = (PADDLE_H + BALL_SIZE) / 2
# candidate hit zones: -1 = top edge of the paddle, 0 = center, 1 = bottom edge
HIT_OFFSETS = (-0.8, -0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6, 0.8)
STICKY = 20.0                       # px bonus to keep the previous candidate (avoids jitter)
DEAD_ZONE = PADDLE_SPEED / FPS / 2  # px, avoids shaking when the paddle is aligned

def _clamp(value, low, high):
    return max(low, min(high, value))

def simulate_flight(x, y, vx, vy, target_x, max_steps=10 * FPS):
    """Move the ball like Game does (same step, same wall bounce) until ball.x
    reaches target_x.

    x, y: top-left corner of the ball. Returns (seconds, y) or None if the ball
    never gets there (it does not move horizontally or takes too long)."""
    if vx == 0:
        return None
    t = 0.0
    for _ in range(max_steps):
        if (vx > 0 and x >= target_x) or (vx < 0 and x <= target_x):
            return t, y
        x += vx * STEP
        y += vy * STEP
        if y <= 0:
            y = 0
            vy = abs(vy)
        elif y + BALL_SIZE >= HEIGHT:
            y = HEIGHT - BALL_SIZE
            vy = -abs(vy)
        t += STEP
    return None

def choose_paddle_target(ball_x, ball_y, ball_vx, ball_vy, ball_speed,
                         paddle_cy, opp_cy, paddle_speed=PADDLE_SPEED,
                         error=0.0, aim=True, prev_offset=None):
    """Search where the center of the right paddle should be when the ball arrives.

    Returns (target_center_y, chosen_offset). chosen_offset is the hit zone
    (-1 top edge ... 1 bottom edge) or None when it just chases the ball."""
    arrival = simulate_flight(ball_x, ball_y, ball_vx, ball_vy, RIGHT_CONTACT_X)
    if arrival is None:
        return paddle_cy, None
    t_arrive, y_arrive = arrival
    ball_cy = y_arrive + BALL_SIZE / 2 + error
    chase = _clamp(ball_cy, PADDLE_H / 2, HEIGHT - PADDLE_H / 2)
    if not aim:
        return chase, None

    out_speed = min(ball_speed * BALL_SPEED_UP, BALL_SPEED_MAX)
    can_move = paddle_speed * t_arrive
    best_key, best_target, best_offset = None, chase, None

    for offset in HIT_OFFSETS:                      # try each candidate
        target = ball_cy - offset * PADDLE_H / 2
        # prune 1: the paddle cannot leave the court
        if target < PADDLE_H / 2 or target > HEIGHT - PADDLE_H / 2:
            continue
        # prune 2: the paddle cannot get there before the ball
        dist = abs(target - paddle_cy)
        if dist > can_move:
            continue
        # simulate the return flight with the angle this zone produces
        angle = offset * MAX_BOUNCE_ANGLE
        back = simulate_flight(RIGHT_CONTACT_X, y_arrive,
                               -out_speed * math.cos(angle),
                               out_speed * math.sin(angle), LEFT_CONTACT_X)
        if back is None:
            continue
        t_back, y_back = back
        # margin > 0: the opponent cannot reach the returned ball in time
        margin = (abs(y_back + BALL_SIZE / 2 - opp_cy)
                  - (PADDLE_SPEED * t_back + HIT_REACH))
        bonus = STICKY if offset == prev_offset else 0.0
        key = (1, -dist + bonus) if margin > 0 else (0, margin + bonus)
        if best_key is None or key > best_key:      # keep the best candidate
            best_key, best_target, best_offset = key, target, offset
    return best_target, best_offset

class BacktrackingBot:
    """Computer player for the right paddle. decide(game) returns -1, 0 or 1,
    the same contract as SimpleBot.

    Paddle.move does y += direction * speed * dt, and y grows downwards on the
    screen, so 1 moves the paddle DOWN and -1 moves it UP.

    Difficulty knobs (the backtracking search is always used):
    speed_factor: fraction of PADDLE_SPEED the bot really uses (lower = easier).
    error_px: random error of the predicted height, fixed for each approach
        (higher = easier).
    react: fraction of the court width the ball must cross before the bot starts
        to react (higher = less time to get there = easier).
    aim: False = only chase the ball (no search), True = search the best hit zone."""

    PRESETS = {
        "easy": dict(speed_factor=0.4, error_px=70.0, react=0.6, aim=True),
        "normal": dict(speed_factor=0.5, error_px=45.0, react=0.5, aim=True),
        "hard": dict(speed_factor=0.7, error_px=30.0, react=0.4, aim=True),
    }

    def __init__(self, speed_factor=0.5, error_px=45.0, react=0.6, aim=True,
                 seed=None):
        self.speed_factor = speed_factor
        self.error_px = error_px
        self.react_x = react * WIDTH
        self.aim = aim
        self._rng = random.Random(seed)
        self._approaching = False
        self._error = 0.0
        self._offset = None
        self._acc = 0.0

    @classmethod
    def from_preset(cls, name, seed=None):
        return cls(seed=seed, **cls.PRESETS[name])

    def decide(self, game):
        ball = game.ball
        mine = game.right.center_y
        if game.state != "playing" or ball.vx <= 0 or ball.x < self.react_x:
            # ball going away, still far, or waiting for the serve: stay at the center
            self._approaching = False
            self._offset = None
            target = HEIGHT / 2
        else:
            if not self._approaching:       # a new approach starts
                self._approaching = True
                self._error = self._rng.uniform(-self.error_px, self.error_px)
            target, self._offset = choose_paddle_target(
                ball.x, ball.y, ball.vx, ball.vy, ball.speed,
                mine, game.left.center_y,
                paddle_speed=PADDLE_SPEED * self.speed_factor,
                error=self._error, aim=self.aim, prev_offset=self._offset)
        direction = self._direction_to(mine, target)
        return direction if self._may_move() else 0

    def _may_move(self):
        """Lets the paddle move only a fraction of the frames (speed_factor)."""
        self._acc += self.speed_factor
        if self._acc >= 1.0:
            self._acc -= 1.0
            return True
        return False

    @staticmethod
    def _direction_to(current, target):
        diff = target - current
        if abs(diff) <= DEAD_ZONE:
            return 0
        return 1 if diff > 0 else -1

class SimpleBot:
    def decide(self, game):
        """-1, 0 or 1 to the right paddle"""
        ball_y = game.ball.center[1]
        diff = ball_y - game.right.center_y
        if abs(diff) < PADDLE_H * 0.15:
            return 0
        return 1 if diff > 0 else -1