import unittest


class MockAnalyzer:
    def __init__(self, min_val, max_val, threshold):
        self._min = min_val
        self._max = max_val
        self.threshold = threshold  # (low, high)

    def min(self):
        return self._min

    def max(self):
        return self._max

    def is_out_of_bounds(self) -> list[float | None] | None:
        """
        Checks if any measured value is out of the specified threshold bounds.

        Returns:
            str: Information if the value is out of bounds.
        """
        t = self.threshold
        min = self.min()
        max = self.max()

        # local variable used to store how much were bounds exceeded
        low_bound: float | None = None
        high_bound: float | None = None

        if t == None:
            return None

        if isinstance(t[1], float):
            high_bound = max - t[1] if max - t[1] > 0 else None

        if isinstance(t[0], float):
            low_bound = min - t[0] if min - t[0] < 0 else None

        if low_bound is None and high_bound is None:
            return None

        return [low_bound, high_bound]


class TestOutOfBounds(unittest.TestCase):
    def test_both_within_bounds(self):
        analyzer = MockAnalyzer(1.0, 4.0, (0.0, 5.0))
        self.assertIsNone(analyzer.is_out_of_bounds())

    def test_low_out_of_bounds(self):
        analyzer = MockAnalyzer(-2.0, 4.0, (0.0, 5.0))
        self.assertEqual(analyzer.is_out_of_bounds(), [-2.0, None])

    def test_high_out_of_bounds(self):
        analyzer = MockAnalyzer(1.0, 7.0, (0.0, 5.0))
        self.assertEqual(analyzer.is_out_of_bounds(), [None, 2.0])

    def test_both_out_of_bounds(self):
        analyzer = MockAnalyzer(-3.0, 8.0, (0.0, 5.0))
        self.assertEqual(analyzer.is_out_of_bounds(), [-3.0, 3.0])

    def test_threshold_is_none(self):
        analyzer = MockAnalyzer(1.0, 4.0, None)
        self.assertIsNone(analyzer.is_out_of_bounds())

    def test_one_sided_threshold_low_only(self):
        analyzer = MockAnalyzer(-1.0, 4.0, (0.0, None))
        self.assertEqual(analyzer.is_out_of_bounds(), [-1.0, None])

    def test_one_sided_threshold_high_only(self):
        analyzer = MockAnalyzer(1.0, 7.0, (None, 5.0))
        self.assertEqual(analyzer.is_out_of_bounds(), [None, 2.0])


if __name__ == "__main__":
    unittest.main()
