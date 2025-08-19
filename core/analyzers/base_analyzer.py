from abc import abstractmethod
from pathlib import Path
import os
from core.binary_parser import SaleaeBinaryParser
from core.channel import MeasuredChannel
from saleae.automation import Manager
from typing import Dict


def parse_wrapper(args):
    parser: SaleaeBinaryParser
    file_path: Path
    channel_name: str
    parser, file_path, channel_name = args
    return parser.parse_file(file_path=file_path, channel_name=channel_name)

class BaseAnalyzer():
    def __init__(
            self, 
            channels: tuple[MeasuredChannel],
            output_path: Path,
            manager: Manager,
            stage_name: str,
            sample_rate: int = 781250,
            device_id: str = "F4241"
            ):

        self.channels = channels
        self.output_path = output_path
        self.manager = manager
        self.stage_name = stage_name
        self.sample_rate = sample_rate
        self.device_id = device_id
        self.parser = SaleaeBinaryParser()

        #setting default values
        if self.sample_rate is None:
            self.sample_rate = 781250
        if self.device_id is None:
            self.device_id = "F4241"

    def _pins(self) -> list[int]:
        pins: list[int] = []
        for channel in self.channels:
            pins.append(channel.analog_index)
        return pins

    @abstractmethod
    def analyze(
        self,
        duration: float = None,
    ):
        """
        Main method of analyzer

        calls measuring method and defines behavior
        """
        pass

    @abstractmethod
    def _capture(self, duration: float) -> Path:
        """
            Comunicates with saleae automation api and starts automated measuring.

        Arguments:
            duration (float): How long the measuring will be.

        Returns:
            Path where are binary data gonna be store in format ./analog_channel_num.bin.
        """
        pass

    @staticmethod
    def _analog_channel_path(analog_data_path: Path) -> list[str]:
        """
            
        
        Args:
            analog_data_path (Path): path to where binary data are stored

        Returns:
            list[str]: Paths to binary files for each channel.
        """
        file_names = os.listdir(path=analog_data_path)
        file_paths: list[Path] = []
        for file_name in file_names:
            file_paths.append(os.path.join(analog_data_path, file_name))
        return file_paths

    def link_channel_to_file(self, output_path) -> Dict[str, Path]:
        files: Dict[str, MeasuredChannel] = {}
        output = os.listdir(output_path)
        for path, channel in zip(output, self.channels):
            files[channel.name] = Path(output_path) / path
        return files