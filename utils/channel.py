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
        threshold: list[float] = None,
        noise_bound: float = None,
    ):
        """
        Initializes the MeasuredChannelAnalog object.

        Args:
            name (str): Name of the channel.
            analog_index (int): Analog index of the channel.
            threshold (Tuple[float, float], optional): Threshold values.
            noise (float, optional): Noise threshold value.
        """
        super().__init__(name)
        self.threshold = threshold
        self.pin = analog_index
        self.noise_bound = noise_bound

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

    def noise(self) -> float:
        """
        returns actual signal noise

        Returns:
            actual_noise (float): value of noise 
        """

        if self.noise_bound is None:
            return None

        actual_noise = self.max() - self.min()
        return actual_noise

    def is_out_of_bounds(self) -> list[float | None] | None:
        """
        Checks if any measured value is out of the specified threshold bounds.

        Returns:
            str: Information if the value is out of bounds.
        """
        t = self.threshold
        min = self.min()
        max = self.max()

        #local variable used to store how much were bounds exceeded
        low_bound: float | None = None
        high_bound: float | None = None

        if t == None:
            return None

        if isinstance(t[1], float):
            high_bound = max - t[1] if max - t[1] > 0 else None

        if isinstance(t[0], float):
            low_bound =  min - t[0] if min - t[0] < 0 else None

        if low_bound is None and high_bound is None:
            return None

        return [low_bound, high_bound]



