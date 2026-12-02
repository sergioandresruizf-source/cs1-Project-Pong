"""
Team 7 - Pong
Members: Sergio Ruiz, Juan Velasquez, Davinson Lozano, Daniel Fajardo
Module: unit tests for the game logic (game.py): walls, paddles, goals, win and speed cap.
Run from the repository root: python -m unittest discover -s src -p "tests*.py"
"""
import unittest

from config import (HEIGHT, WIDTH, PADDLE_H, BALL_SPEED_MAX, WIN_SCORE, FPS)
from game import Game

DT = 1 / FPS


def playing_game():
    """A game with the ball already in play (no serve delay)."""
    game = Game()
    game.state = "playing"
    return game


class TestWalls(unittest.TestCase):
    def test_ball_bounces_on_the_top_wall(self):
        game = playing_game()
        game.ball.x, game.ball.y = WIDTH / 2, 1
        game.ball.vx, game.ball.vy = 0, -300
        game.update(DT, 0, 0)
        self.assertGreater(game.ball.vy, 0)
        self.assertGreaterEqual(game.ball.y, 0)

    def test_ball_bounces_on_the_bottom_wall(self):
        game = playing_game()
        game.ball.x, game.ball.y = WIDTH / 2, HEIGHT - game.ball.size - 1
        game.ball.vx, game.ball.vy = 0, 300
        game.update(DT, 0, 0)
        self.assertLess(game.ball.vy, 0)
        self.assertLessEqual(game.ball.y + game.ball.size, HEIGHT)


class TestPaddles(unittest.TestCase):
    def test_paddle_stays_inside_the_screen(self):
        game = playing_game()
        for _ in range(5 * FPS):                # 5 s pressing up
            game.left.move(-1, DT)
        self.assertEqual(game.left.y, 0)
        for _ in range(5 * FPS):                # 5 s pressing down
            game.left.move(1, DT)
        self.assertEqual(game.left.y, HEIGHT - PADDLE_H)


class TestScore(unittest.TestCase):
    def test_goal_on_the_left_is_a_point_for_the_right_player(self):
        game = playing_game()
        game.ball.x = -game.ball.size - 1
        game._check_goal()
        self.assertEqual(game.score, {"left": 0, "right": 1})
        self.assertEqual(game.state, "serving")

    def test_goal_on_the_right_is_a_point_for_the_left_player(self):
        game = playing_game()
        game.ball.x = WIDTH + 1
        game._check_goal()
        self.assertEqual(game.score, {"left": 1, "right": 0})

    def test_game_ends_at_win_score(self):
        game = playing_game()
        for _ in range(WIN_SCORE):
            game.ball.x = WIDTH + 1
            game._check_goal()
        self.assertEqual(game.state, "gameover")
        self.assertEqual(game.winner, "left")
        self.assertEqual(game.score["left"], WIN_SCORE)


class TestBallSpeed(unittest.TestCase):
    def test_ball_speed_is_capped(self):
        game = playing_game()
        paddle = game.right
        for _ in range(100):                    # 100 hits in the center of the paddle
            game.ball.vx, game.ball.vy = 400, 0
            game.ball.x = paddle.x - game.ball.size + 2
            game.ball.y = paddle.center_y - game.ball.size / 2
            game._bounce_paddle(paddle, going_left=False)
        self.assertLessEqual(game.ball.speed, BALL_SPEED_MAX)
        self.assertEqual(game.ball.speed, BALL_SPEED_MAX)
        self.assertLess(game.ball.vx, 0)        # it was returned to the left


if __name__ == "__main__":
    unittest.main()
