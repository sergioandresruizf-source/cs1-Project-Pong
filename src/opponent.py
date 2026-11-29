"""Here works the Bot or the AI of the game."""
from config import WIDTH, HEIGHT, PADDLE_W, PADDLE_H, PADDLE_MARGIN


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
        # x where the ball's right edge touches the right paddle
        self.hit_x = WIDTH - PADDLE_MARGIN - PADDLE_W
        # Paddle vertical limits (top-left y of the paddle)
        self.min_y = 0
        self.max_y = HEIGHT - PADDLE_H
        # Temporary fallback while the AI is built step by step
        self._fallback = SimpleBot()

    def predict_arrival(self, game):
        """Predicts where the ball will hit the right paddle.

        Returns (t, y_center): seconds until impact and the y of the ball's
        center at that moment. Returns None if the ball is not coming.
        """
        ball = game.ball
        if ball.vx <= 0:                      # stopped or moving away
            return None

        impact_x = self.hit_x - ball.size     # ball.x when it touches the paddle
        dist = impact_x - ball.x
        if dist <= 0:
            return None

        t = dist / ball.vx

        # Wall bounces: "unfold" the trajectory inside [0, span]
        span = HEIGHT - ball.size
        raw = (ball.y + ball.vy * t) % (2 * span)
        y = raw if raw <= span else 2 * span - raw

        return t, y + ball.size / 2

    def decide(self, game):
        """-1 (up), 0 (stay) or 1 (down) for the right paddle."""
        return self._fallback.decide(game)