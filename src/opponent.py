"""Here works the Bot or the AI of the game."""
from config import WIDTH, HEIGHT, PADDLE_W, PADDLE_H, PADDLE_MARGIN, PADDLE_SPEED, BALL_SIZE


class SimpleBot:
    def decide(self, game):
        """-1, 0 or 1 to the right paddle"""
        ball_y = game.ball.center[1]
        diff = ball_y - game.right.center_y
        if abs(diff) < PADDLE_H * 0.15:
            return 0
        return 1 if diff > 0 else -1


class BacktrackingBot:
    """Bot that predicts where the ball will arrive and uses backtracking
    to find a sequence of paddle moves that intercepts it."""

    def __init__(self):
        # Face of the right paddle where the ball is hit
        self.hit_x = WIDTH - PADDLE_MARGIN - PADDLE_W
        # Paddle vertical limits (top-left y of the paddle)
        self.min_y = 0
        self.max_y = HEIGHT - PADDLE_H
        # Temporary fallback while the AI is built step by step
        self._fallback = SimpleBot()

    def decide(self, game):
        """-1 (up), 0 (stay) or 1 (down) for the right paddle."""
        return self._fallback.decide(game)