"""
Team 7 - Pong
Members: Sergio Ruiz, Juan Velasquez, Davinson Lozano, Daniel Fajardo
Module: unit tests of saving and loading a match (savegame.py, Game.to_dict/load_dict).
Run: python -m unittest discover -s src -p "tests*.py"
"""
import os
import tempfile
import unittest

from game import Game
import savegame


class SaveGameTests(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "savegame.json")
        self.game = Game()
        self.game.reset()
        self.game.score = {"left": 2, "right": 1}

    def test_save_and_load_keeps_score_and_difficulty(self):
        self.assertTrue(savegame.save_game(self.game, "hard", self.path))
        other = Game()
        self.assertEqual(savegame.load_into(other, self.path), "hard")
        self.assertEqual(other.score, {"left": 2, "right": 1})

    def test_finished_match_is_not_saved(self):
        self.game.state = "gameover"
        self.assertFalse(savegame.save_game(self.game, "easy", self.path))
        self.assertFalse(os.path.exists(self.path))

    def test_missing_file_gives_none(self):
        self.assertIsNone(savegame.read_save(self.path))

    def test_corrupt_file_gives_none(self):
        with open(self.path, "w") as f:
            f.write("{not json")
        self.assertIsNone(savegame.read_save(self.path))

    def test_delete_save_removes_the_file(self):
        savegame.save_game(self.game, "easy", self.path)
        savegame.delete_save(self.path)
        self.assertFalse(os.path.exists(self.path))


if __name__ == "__main__":
    unittest.main()
