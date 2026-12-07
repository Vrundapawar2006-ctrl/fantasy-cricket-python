import unittest
from scoring import calculate_player_score

class ScoringTests(unittest.TestCase):
    def test_batting_and_fielding_points(self):
        row = {
            "scored": 50, "faced": 40, "fours": 4, "sixes": 2,
            "bowled": 0, "given": 0, "wkts": 0,
            "catches": 1, "stumping": 0, "run_out": 0
        }
        # 25 runs-points + 5 half-century + 4 SR + 4 fours + 4 sixes + 10 catch
        self.assertEqual(calculate_player_score(row), 52)

if __name__ == "__main__":
    unittest.main()
