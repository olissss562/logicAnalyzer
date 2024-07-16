from typing import Tuple, List

class MeasuredChannel:
    def __init__(self, name: str, channel: int, threshold: Tuple[float, float] = None):
        self.threshold = threshold
        self.name = name
        self.channel = channel
        self.data = {}

    def add_value(self, time_s: float, value: float):
        self.data[time_s] = value

    def values(self) -> [int]:
        return [self.data[key] for key in sorted(self.data.keys())]

    def max(self) -> float:
        return max(self.data.values())

    def min(self) -> float:
        return min(self.data.values())

    def average(self) -> float:
        return sum(self.data.values()) / len(self.data.values())

    def is_out_of_bounds(self) -> str:
        if self.threshold is None:
            return False

        for value in self.data.values():
            if (self.threshold[0] is not None and value < self.threshold[0]) or \
                    (self.threshold[1] is not None and value > self.threshold[1]):
                return "Je mimo mez thresholdu"
        return "Je v mezi thresholdu"