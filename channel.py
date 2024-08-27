from typing import Tuple, List
from pathlib import Path
from dataclasses import dataclass

class MeasuredChannel:
    def __init__(self, name: str):
        self.name = name
        self.data = {}
        self.data_filtered = {}

    def add_values(self, time_s: List[float], values: List[float]):
        new_data = {k: v for k, v in zip(time_s, values)}
        self.data.update(new_data)

    def filter_data(self, distance: float):
        timestamps = list(self.data.keys())
        values =   list(self.data.values())

        size = len(timestamps)

        if size == 0:
            return

        new_timestamps = [timestamps[0]]
        new_values = [values[0]]

        for n in range(size):
            if abs(values[n] - new_values[-1]) > distance or n == size - 1:
                new_timestamps.append(timestamps[n]) 
                new_values.append(values[n])

        self.data_filtered = {k: v for k, v in zip(new_timestamps, new_values)}
        print("Data are filtered")

    def values(self) -> [int]:
        return [self.data[key] for key in sorted(self.data_filtered.keys())]

    def keys(self) -> [int]:
        return [key for key in sorted(self.data_filtered.keys())]

    def average(self) -> float:
        return sum(self.data.values()) / len(self.data.values())

class MeasuredChannelTrimmer(MeasuredChannel):
    def __init__(self, name: str, analog_index: int):
        super().__init__(name)
        self.pin = analog_index

class MeasuredChannelAnalog(MeasuredChannel):
    def __init__(self, name: str, analog_index: int, threshold: Tuple[float, float] = None, noise_threshold: float = None):
        super().__init__(name)
        self.threshold = threshold
        self.pin = analog_index
        self.noise_threshold = noise_threshold

    def max(self) -> float:
        return max(self.data.values())

    def min(self) -> float:
        return min(self.data.values())
    
    def ripple(self):
        average = self.average()
        average_upper = average + self.noise_threshold
        average_lower = average - self.noise_threshold

        if self.noise_threshold is None:
            return "Noise threshold neni zadany"

        for value in self.values():

            if value < average_upper and value > average_lower:
                return f"Šum je v mezi {self.noise_threshold}V"

            else:
                return f"Šum není v mezi {self.noise_threshold}V"

    def is_out_of_bounds(self) -> str:
        if self.threshold is None:
            return False

        for value in self.data.values():
            if (self.threshold[0] is not None and value < self.threshold[0]) or \
                    (self.threshold[1] is not None and value > self.threshold[1]):
                return "Je mimo mez thresholdu"
        return "Je v mezi thresholdu"
