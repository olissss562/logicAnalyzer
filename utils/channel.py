from typing import Tuple, List
from dataclasses import dataclass


class MeasuredChannel:
    """
    Base class representing a measured channel.

    Attributes:
        name (str): Name of the channel.
        data (dict): Dictionary with time as key and measured value as value.
        data_filtered (dict): Dictionary with filtered data.
    """

    def __init__(self, name: str):
        """
        Initializes the MeasuredChannel object.

        Args:
            name (str): Name of the channel.
        """
        self.name = name
        self.data: dict = {}
        self.data_filtered: dict = {}

    def add_values(self, time_s: List[float], values: List[float]):
        """
        Adds measured values to the channel.

        Args:
            time_s (List[float]): List of time points.
            values (List[float]): List of measured values.
        """
        new_data = dict(zip(time_s, values))
        self.data.update(new_data)

    def filter_data(self, distance: float):
        """
        Filters the data by value difference.

        Args:
            distance (float): Minimum difference between values to keep.
        """
        timestamps = list(self.data.keys())
        values = list(self.data.values())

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

    def values(self) -> List[float]:
        """
        Returns a list of filtered values.

        Returns:
            List[float]: List of filtered values.
        """
        return [self.data[key] for key in sorted(self.data_filtered.keys())]

    def keys(self) -> List[float]:
        """
        Returns a list of filtered time keys.

        Returns:
            List[float]: List of filtered time keys.
        """
        return [key for key in sorted(self.data_filtered.keys())]

    def average(self) -> float:
        """
        Calculates the average of all measured values.

        Returns:
            float: Average value.
        """
        return sum(self.data.values()) / len(self.data.values())


class MeasuredChannelTrimmer(MeasuredChannel):
    """
    Represents a trimmer channel.

    Attributes:
        pin (int): Analog index of the channel.
    """

    def __init__(self, name: str, analog_index: int):
        """
        Initializes the MeasuredChannelTrimmer object.

        Args:
            name (str): Name of the channel.
            analog_index (int): Analog index of the channel.
        """
        super().__init__(name)
        self.pin = analog_index


class MeasuredChannelAnalog(MeasuredChannel):
    """
    Represents an analog measured channel.

    Attributes:
        threshold (Tuple[float, float] or None): Threshold values for the channel.
        pin (int): Analog index of the channel.
        noise_threshold (float or None): Noise threshold value.
    """

    def __init__(
        self,
        name: str,
        analog_index: int,
        threshold: Tuple[float, float] = None,
        noise_threshold: float = None,
    ):
        """
        Initializes the MeasuredChannelAnalog object.

        Args:
            name (str): Name of the channel.
            analog_index (int): Analog index of the channel.
            threshold (Tuple[float, float], optional): Threshold values.
            noise_threshold (float, optional): Noise threshold value.
        """
        super().__init__(name)
        self.threshold = threshold
        self.pin = analog_index
        self.noise_threshold = noise_threshold

    def max(self) -> float:
        """
        Returns the maximum measured value.

        Returns:
            float: Maximum value.
        """
        return max(self.data.values())

    def min(self) -> float:
        """
        Returns the minimum measured value.

        Returns:
            float: Minimum value.
        """
        return min(self.data.values())

    def ripple(self):
        """
        Checks if the noise is within the specified threshold.

        Returns:
            str: Information about the noise.
        """
        average = self.average()
        average_upper = average + self.noise_threshold
        average_lower = average - self.noise_threshold

        if self.noise_threshold is None:
            return "Noise threshold is not set"

        for value in self.values():

            if value < average_upper and value > average_lower:
                return f"Noise is within {self.noise_threshold}V"

            else:
                return f"Noise is not within {self.noise_threshold}V"

    def is_out_of_bounds(self) -> str:
        """
        Checks if any measured value is out of the specified threshold bounds.

        Returns:
            str: Information if the value is out of bounds.
        """
        if self.threshold is None:
            return False

        for value in self.data.values():
            if (self.threshold[0] is not None and value < self.threshold[0]) or (
                self.threshold[1] is not None and value > self.threshold[1]
            ):
                return "Value is out of threshold bounds"
        return "Value is within threshold bounds"
