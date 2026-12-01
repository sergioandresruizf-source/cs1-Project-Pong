"""
Team 7 - Pong
Members: Sergio Ruiz, Juan Velasquez, Davinson Lozano, Daniel Fajardo
Module: unit tests for the computer player (opponent.py).

Run from the src folder:  py -3.13 tests.py
"""
import math
import random
import unittest
from types import SimpleNamespace

from config import HEIGHT, PADDLE_H, BALL_SIZE, FPS
from game import Game
from opponent import (BacktrackingBot, SimpleBot, simulate_flight,
                      choose_paddle_target, RIGHT_CONTACT_X, HIT_OFFSETS)

STEP = 1 / FPS


def fake_game(ball_x, ball_y, vx, vy, speed=500, right_cy=HEIGHT / 2,
              left_cy=HEIGHT / 2, state="playing"):
    """Minimal object with what decide() reads, so no window is needed."""
    return SimpleNamespace(
        state=state,
        ball=SimpleNamespace(x=ball_x, y=ball_y, vx=vx, vy=vy, speed=speed,
                             center=(ball_x + BALL_SIZE / 2, ball_y + BALL_SIZE / 2)),
        right=SimpleNamespace(center_y=right_cy),
        left=SimpleNamespace(center_y=left_cy),
    )


def sure_bot(**kw):
    """Bot without handicaps: moves every frame, no error, reacts immediately."""
    args = dict(speed_factor=1.0, error_px=0.0, react=0.0, aim=True, seed=1)
    args.update(kw)
    return BacktrackingBot(**args)


class TestSimulateFlight(unittest.TestCase):
    def test_horizontal_ball_keeps_its_height(self):
        t, y = simulate_flight(100, 300, 500, 0, RIGHT_CONTACT_X)
        self.assertAlmostEqual(y, 300)

    def test_arrival_time(self):
        t, _ = simulate_flight(RIGHT_CONTACT_X - 500, 300, 500, 0, RIGHT_CONTACT_X)
        self.assertAlmostEqual(t, 1.0, delta=STEP)

    def test_ball_without_horizontal_speed_never_arrives(self):
        self.assertIsNone(simulate_flight(100, 300, 0, 200, RIGHT_CONTACT_X))

    def test_ball_stays_inside_the_court_after_bouncing(self):
        rng = random.Random(3)
        for _ in range(200):
            y = rng.uniform(0, HEIGHT - BALL_SIZE)
            vy = rng.uniform(-800, 800)
            _, y_end = simulate_flight(100, y, 500, vy, RIGHT_CONTACT_X)
            self.assertGreaterEqual(y_end, 0)
            self.assertLessEqual(y_end, HEIGHT - BALL_SIZE)

    def test_wall_bounce_reverses_vertical_direction(self):
        # starts low and goes down: it must bounce and come back up
        _, y_end = simulate_flight(100, HEIGHT - BALL_SIZE - 10, 500, 400,
                                   RIGHT_CONTACT_X)
        self.assertLess(y_end, HEIGHT - BALL_SIZE)

    def test_prediction_matches_the_real_game_physics(self):
        rng = random.Random(1)
        for i in range(100):
            random.seed(i)
            g = Game()
            g.state = "playing"
            b = g.ball
            b.speed = rng.uniform(420, 1000)
            angle = rng.uniform(-math.radians(60), math.radians(60))
            b.vx, b.vy = b.speed * math.cos(angle), b.speed * math.sin(angle)
            b.x, b.y = rng.uniform(100, 500), rng.uniform(0, HEIGHT - BALL_SIZE)
            t_pred, y_pred = simulate_flight(b.x, b.y, b.vx, b.vy, RIGHT_CONTACT_X)
            frames = 0
            while b.x < RIGHT_CONTACT_X:
                g._move_ball(STEP)
                g._bounce_walls()
                frames += 1
            self.assertAlmostEqual(b.y, y_pred, places=6)
            self.assertAlmostEqual(frames * STEP, t_pred, places=6)


class TestSearch(unittest.TestCase):
    def test_target_is_always_inside_the_court(self):
        rng = random.Random(5)
        for _ in range(300):
            speed = rng.uniform(420, 1000)
            ang = rng.uniform(-math.radians(60), math.radians(60))
            target, _ = choose_paddle_target(
                rng.uniform(60, 600), rng.uniform(0, HEIGHT - BALL_SIZE),
                speed * math.cos(ang), speed * math.sin(ang), speed,
                rng.uniform(80, 690), rng.uniform(80, 690))
            self.assertGreaterEqual(target, PADDLE_H / 2)
            self.assertLessEqual(target, HEIGHT - PADDLE_H / 2)

    def test_with_enough_time_a_hit_zone_is_chosen(self):
        _, offset = choose_paddle_target(100, 300, 450, 0, 450, 384, 384)
        self.assertIn(offset, HIT_OFFSETS)

    def test_unreachable_candidates_are_pruned(self):
        # the ball arrives in 0.1 s and the paddle is 500 px away:
        # every candidate is discarded and the bot only chases the ball
        x = RIGHT_CONTACT_X - 50
        target, offset = choose_paddle_target(x, 600, 500, 0, 500, 100, 384)
        self.assertIsNone(offset)
        self.assertAlmostEqual(target, 600 + BALL_SIZE / 2)

    def test_without_aim_it_only_chases(self):
        _, offset = choose_paddle_target(100, 300, 450, 0, 450, 384, 384, aim=False)
        self.assertIsNone(offset)


class TestDecide(unittest.TestCase):
    def test_ball_below_moves_paddle_down(self):
        self.assertEqual(sure_bot().decide(fake_game(300, 600, 500, 0)), 1)

    def test_ball_above_moves_paddle_up(self):
        self.assertEqual(sure_bot().decide(fake_game(300, 100, 500, 0)), -1)

    def test_ball_going_away_sends_paddle_to_the_center(self):
        down = sure_bot().decide(fake_game(500, 300, -500, 0, right_cy=100))
        up = sure_bot().decide(fake_game(500, 300, -500, 0, right_cy=650))
        stay = sure_bot().decide(fake_game(500, 300, -500, 0, right_cy=HEIGHT / 2))
        self.assertEqual((down, up, stay), (1, -1, 0))

    def test_waiting_for_the_serve_keeps_the_center(self):
        g = fake_game(500, 300, 0, 0, state="serving")
        self.assertEqual(sure_bot().decide(g), 0)

    def test_reaction_distance(self):
        bot = sure_bot(react=0.5)
        far = fake_game(100, 100, 500, 0)       # ball has not crossed the middle
        near = fake_game(700, 100, 500, 0)
        self.assertEqual(bot.decide(far), 0)    # still waiting at the center
        self.assertEqual(bot.decide(near), -1)  # now it reacts

    def test_decide_returns_only_valid_values(self):
        rng = random.Random(8)
        bot = BacktrackingBot.from_preset("normal", seed=2)
        for _ in range(300):
            g = fake_game(rng.uniform(0, 900), rng.uniform(0, 738),
                          rng.uniform(-900, 900), rng.uniform(-800, 800),
                          right_cy=rng.uniform(80, 690), left_cy=rng.uniform(80, 690))
            self.assertIn(bot.decide(g), (-1, 0, 1))

    def test_speed_factor_limits_how_often_the_paddle_moves(self):
        bot = sure_bot(speed_factor=0.5)
        moves = sum(bot.decide(fake_game(300, 100, 500, 0)) != 0 for _ in range(100))
        self.assertAlmostEqual(moves, 50, delta=2)


class TestPresets(unittest.TestCase):
    def test_presets_can_be_created(self):
        for name in ("easy", "normal", "hard"):
            self.assertIsInstance(BacktrackingBot.from_preset(name), BacktrackingBot)

    def test_easy_is_slower_than_hard(self):
        easy = BacktrackingBot.from_preset("easy")
        hard = BacktrackingBot.from_preset("hard")
        self.assertLess(easy.speed_factor, hard.speed_factor)
        self.assertGreater(easy.react_x, hard.react_x)

    def test_every_preset_uses_the_backtracking_search(self):
        for name, cfg in BacktrackingBot.PRESETS.items():
            self.assertTrue(cfg["aim"], name)


class TestSimpleBot(unittest.TestCase):
    def test_follows_the_ball(self):
        self.assertEqual(SimpleBot().decide(fake_game(300, 600, 500, 0)), 1)
        self.assertEqual(SimpleBot().decide(fake_game(300, 100, 500, 0)), -1)


if __name__ == "__main__":
    unittest.main(verbosity=2)