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
        self.data: dict[float, float] = {}

    def add_values(self, time_s: list[float], values: list[float]):
        """
        Adds measured values to the channel.

        Args:
            time_s (List[float]): List of time points.
            values (List[float]): List of measured values.
        """
        new_data = dict(zip(time_s, values))
        self.data.update(new_data)

    def values(self) -> list[float]:
        """
        Returns a list of filtered values.

        Returns:
            List[float]: List of filtered values.
        """
        return [self.data[key] for key in sorted(self.data_filtered.keys())]

    def keys(self) -> list[float]:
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
        threshold: tuple[float, float] = None,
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
