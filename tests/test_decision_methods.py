import unittest

import numpy as np

from src.dematel import calculate_dematel
from src.topsis import calculate_topsis


class DecisionMethodTests(unittest.TestCase):
    def test_dematel_two_criteria_case(self):
        result = calculate_dematel(
            matrix=np.array([[0, 1], [0, 0]], dtype=float),
            criteria_order=["C1", "C2"],
        )

        self.assertAlmostEqual(result.loc[0, "D"], 1.0)
        self.assertAlmostEqual(result.loc[0, "R"], 0.0)
        self.assertEqual(result.loc[0, "causal_role"], "cause")
        self.assertEqual(result.loc[1, "causal_role"], "effect")
        self.assertAlmostEqual(result["weight"].sum(), 1.0)
        self.assertTrue((result["weight"] >= 0).all())

    def test_topsis_high_vulnerability_profile_ranks_first(self):
        decision = np.array(
            [
                [0.0, 0.0],
                [1.0, 1.0],
                [0.5, 0.5],
            ],
            dtype=float,
        )
        closeness, distance_high, distance_low = calculate_topsis(decision, np.array([0.5, 0.5]))

        self.assertAlmostEqual(closeness[0], 0.0)
        self.assertAlmostEqual(closeness[1], 1.0)
        self.assertAlmostEqual(closeness[2], 0.5)
        self.assertLess(distance_high[1], distance_high[2])
        self.assertGreater(distance_low[1], distance_low[2])


if __name__ == "__main__":
    unittest.main()
