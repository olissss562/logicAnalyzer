from abc import ABC, abstractmethod
from pathlib import Path
import os
from binary_parser import AnalogBinaryParser
from channel import MeasuredChannel


class Analyzers(ABC):
    def __init__(
            self, 
            channels: list[MeasuredChannel],
            sample_rate: int = 781250,
            device_id: str = "F4241"
            ):

        self.device_id = device_id
        self.parser = AnalogBinaryParser()
        self.channels = channels,
        self.sample_rate = sample_rate



    @abstractmethod
    def analyze(
        self,
        output_path: Path,
        repeat_count: int = None,
        phrase: str = None,
        duration: float = None,
    ):
        """
        Main method of analyzer

        calls measuring method and defines behavior
        """
        pass

    @abstractmethod
    def __capture(self, mesure_second: float, output_path: Path) -> Path:
        """
            Comunicates with saleae automation api and starts automated measuring.

        Arguments:
            mesure_second -- how long to measure
            output_path -- where to save

        Returns:
            Path where are binary data gonna be store in format ./analog_channel_num.bin.
        """
        pass

    @staticmethod
    def __pin_getter():
        """
        method used to get pins from analog channels
        """
        pass

    @abstractmethod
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
        pass


class NoGraphAnalyzer(Analyzers):
    def __init__(self):
        super().__init__()

    def analyze(self, output_path, repeat_count=None, phrase=None, duration=None):
        binary_data_folder_path: Path = self.__capture(
            duration=duration, output_path=output_path
        )
        binary_file_paths: list[str] = self.__analog_channel_path(
            analog_data_path=binary_data_folder_path
        )
        for f in binary_file_paths:
            data = self.parser.parse_file(Path(f))
            data

    def __capture(self, duration, output_path):
        pass

    @staticmethod
    def __analog_channel_path(analog_data_path: Path) -> list[str]:
        """
        Returns paths as list of strings to all the binary files for single channels.

        Args:
            analog_data_path (Path): path to where binary data are stored

        Returns:
            Path: Path to the binary file for the given channel.
        """
        bin_files_path = os.listdir(path=analog_data_path)
        return bin_files_path
