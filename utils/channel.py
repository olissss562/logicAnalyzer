class MeasuredChannel:
    """
    Base class representing a measured channel.

    Attributes:
        name (str): Name of the channel.
        data (dict): Dictionary with time as key and measured value as value.
        data_filtered (dict): Dictionary with filtered data.
    """

    def __init__(self, name: str, analog_index: int):
        """
        Initializes the MeasuredChannel object.

        Args:
            name (str): Name of the channel.
            pin (int): Index of the channel.
        """
        self.name = name
        self.analog_index = analog_index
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

    def values(self) -> tuple[float]:
        """
        Returns a list of filtered values.

        Returns:
            List[float]: List of filtered values.
        """
        return tuple(self.data.values())

    def keys(self) -> tuple[float]:
        """
        Returns a list of filtered time keys.

        Returns:
            List[float]: List of filtered time keys.
        """
        return tuple(self.data.keys())

    def average(self) -> float:
        """
        Calculates the average of all measured values.

        Returns:
            float: Average value.
        """
        values = self.data.values()
        return sum(values) / len(values)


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
        noise_bound: float = None,
    ):
        super().__init__(name=name, analog_index=analog_index)
        self.threshold = threshold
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

    def is_out_of_bounds(self) -> tuple[float | None, float | None] | None:
        """
        Checks if any measured value is out of the specified threshold bounds.

        Returns:
            tuple(float) | None: if bounds were exceeded, returns tuple(float) (low bound and high bound).
            If bounds weren't exceeded, returns None.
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

        return tuple([low_bound, high_bound])

class Trimmer(MeasuredChannel):
    """
    Represents a trimmer channel.

    Attributes:
        name (str): Name of the channel.
        pin (int): Analog index of the channel.
    """

    def __init__(self, name: str, analog_index: int):
        """
        Initializes the MeasuredChannelTrimmer object.

        Args:
            name (str): Name of the channel.
            analog_index (int): Analog index of the channel.
        """
        super().__init__(name=name, analog_index=analog_index)



class NoGraph(MeasuredChannelAnalog):
    def __init__(self, name, analog_index, threshold = None, noise_bound = None):
        super().__init__(name, analog_index, threshold, noise_bound)


class ShowGraph(MeasuredChannelAnalog):
    def __init__(self, name, analog_index, threshold = None, noise_bound = None):
        super().__init__(name, analog_index, threshold, noise_bound)


class WaitForSignal(MeasuredChannelAnalog):
    def __init__(self, name, analog_index, threshold = None, noise_bound = None):
        super().__init__(name, analog_index, threshold, noise_bound)


class MultipleRecordings(MeasuredChannelAnalog):
    def __init__(self, name, analog_index, threshold = None, noise_bound = None):
        super().__init__(name, analog_index, threshold, noise_bound)


