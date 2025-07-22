from abc import ABC, abstractmethod
from pathlib import Path
import os


class Analyzers(ABC):
    @abstractmethod
    def analyze(
        self,
        output_path: Path,
        repeat_count: int = None,
        phrase: str = None,
        duration: float = None
        ):
        """
        Main method of analyzer

        calls measuring method and defines behavior
        """
        pass

    @abstractmethod
    def __capture(
        self,
        mesure_second: float,
        output_path: Path) -> Path:
        """
            Comunicates with saleae automation api and starts automated measuring.

        Arguments:
            mesure_second -- how long to measure
            output_path -- where to save

        Returns:
            Path where are binary data gonna be store in format ./analog_<channel_num>.bin.
        """
        pass

    @staticmethod
    def __pin_getter():
        """method used to get pins from analog channels
        """
        pass

    @staticmethod
    def __analog_channel_path(analog_data_path: Path, channel: int) -> Path:
        """
        Returns the file path for the binary data of a specific analog channel.

        Args:
            analog_data_path (Path): path to where binary data are stored
            channel (int): Channel number.

        Returns:
            Path: Path to the binary file for the given channel.
        """
        return Path(os.path.join(analog_data_path), f"analog_{channel}.bin")




class No_graph_analyzer(Analyzers):
    def analyze(self, output_path, repeat_count = None, phrase = None, duration = None):
        raw_data: Path = self.__capture(duration=duration, output_path=output_path)
        binary_file_path: Path = 


    def __capture(self, duration, output_path):
        pass

    @staticmethod
    def __analog_channel_path(analog_data_path: Path, channel: list[int]) -> Path:
        """
        Returns the file path for the binary data of a specific analog channel.

        Args:
            analog_data_path (Path): path to where binary data are stored
            channel (int): Channel number.

        Returns:
            Path: Path to the binary file for the given channel.
        """
        return Path(os.path.join(analog_data_path), f"analog_{channel}.bin")