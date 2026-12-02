"""
Team 7 - Pong
Members: Sergio Ruiz, Juan Velasquez, Davinson Lozano, Daniel Fajardo
Module: bot-vs-bot experiment. A ball-follower plays the left paddle at two
speeds ("perfect" = 100 %, "average" = 60 %, like an average human) against
each BacktrackingBot preset on the right. No window is opened.
Results are printed and saved in results/bot_vs_bot.csv.

Run from the repository root:  python experiments/bot_vs_bot.py
"""
import csv
import os
import random
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"          # no window needed
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

from config import FPS, PADDLE_H                 # noqa: E402
from game import Game                            # noqa: E402
from opponent import BacktrackingBot             # noqa: E402

MATCHES = 20                     # matches per matchup (seeds 0..19)
DT = 1 / FPS
MAX_FRAMES = 30 * 60 * FPS       # safety limit: 30 minutes of game time
LEFT_PLAYERS = {"Perfect": 1.0, "Average": 0.6}
PRESETS = ("easy", "normal", "hard")


class Follower:
    """Left paddle: follows the ball (same idea as SimpleBot), moving only a
    fraction `speed` of the frames, like BacktrackingBot.speed_factor."""

    def __init__(self, speed):
        self.speed = speed
        self._acc = 0.0

    def decide(self, game):
        diff = game.ball.center[1] - game.left.center_y
        if abs(diff) < PADDLE_H * 0.15:
            return 0
        self._acc += self.speed
        if self._acc < 1.0:
            return 0
        self._acc -= 1.0
        return 1 if diff > 0 else -1


def play_match(left_speed, preset, seed):
    """Play one match. Returns (left_points, right_points, paddle_hits)."""
    random.seed(seed)                            # same serves in every run
    game = Game()
    game.reset()
    left, right = Follower(left_speed), BacktrackingBot.from_preset(preset, seed=seed)
    hits, frames = 0, 0
    while game.state != "gameover" and frames < MAX_FRAMES:
        vx_before = game.ball.vx
        game.update(DT, left.decide(game), right.decide(game))
        if game.state == "playing" and vx_before * game.ball.vx < 0:
            hits += 1                            # vx changed sign: a paddle hit
        frames += 1
    return game.score["left"], game.score["right"], hits


def main():
    rows = []
    for name, speed in LEFT_PLAYERS.items():
        for preset in PRESETS:
            wins = [0, 0]
            points = [0, 0]
            hits = 0
            for seed in range(MATCHES):
                left, right, match_hits = play_match(speed, preset, seed)
                wins[0 if left > right else 1] += 1
                points[0] += left
                points[1] += right
                hits += match_hits
            rally = hits / (points[0] + points[1])   # paddle hits per point
            rows.append([name, preset, wins[0], wins[1], points[0], points[1], round(rally, 2)])
            print(f"{name:8} vs {preset:6}  matches {wins[0]:2}/{wins[1]:2}  "
                  f"points {points[0]:3}/{points[1]:3}  avg rally {rally:.2f} hits")

    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    path = os.path.join(ROOT, "results", "bot_vs_bot.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["left_player", "right_preset", "left_wins", "right_wins",
                         "left_points", "right_points", "avg_rally_hits"])
        writer.writerows(rows)
    print("Saved", path)


if __name__ == "__main__":
    main()
