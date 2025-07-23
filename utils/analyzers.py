from abc import ABC, abstractmethod
from pathlib import Path
import os
from binary_parser import SaleaeBinaryParser
from channel import MeasuredChannel, NoGraph, ShowGraph, WaitForSignal, Trimmer, MultipleRecordings
from datetime import datetime

class Analyzers(ABC):
    def __init__(
            self, 
            channels: list[MeasuredChannel],
            output_path: Path,
            sample_rate: int = 781250,
            device_id: str = "F4241"
            ):

        self.channels = channels,
        self.output_path = output_path
        self.sample_rate = sample_rate
        self.device_id = device_id
        self.parser = SaleaeBinaryParser()

    @abstractmethod
    def analyze(
        self,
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
    def __capture(self, duration: float) -> Path:
        """
            Comunicates with saleae automation api and starts automated measuring.

        Arguments:
            duration (float): How long the measuring will be.

        Returns:
            Path where are binary data gonna be store in format ./analog_channel_num.bin.
        """
        pass

    @staticmethod
    def __analog_channel_path(analog_data_path: Path) -> list[str]:
        """
            
        
        Args:
            analog_data_path (Path): path to where binary data are stored

        Returns:
            list[str]: Paths to binary files for each channel.
        """
        return os.listdir(path=analog_data_path)



class NoGraphAnalyzer(Analyzers):
    def __init__(self, channels: list[NoGraph], output_path: Path, sample_rate: int | None, device_id: str | None):
        super().__init__(         
            channels=channels,
            output_path=output_path,
            sample_rate=sample_rate,
            device_id=device_id
            )

    def analyze(self, duration: float):
        binary_data_folder_path: Path = self.__capture(
            duration=duration, 
        )
        binary_file_paths: list[str] = self.__analog_channel_path(
            analog_data_path=binary_data_folder_path
        )

        x = 0
        for f in binary_file_paths:
            data = self.parser.parse_file(Path(f))
            channel: NoGraph = self.channels[x]
            channel.add_values(time_s=data.timeline, values=data.samples)

    def __capture(self, duration):
        pass


    def write_data_to_txt(self, channel: NoGraph):
        """
        Writes filtered analog data for each channel to a text file.

        Args:
            channel (NoGraph): Channel that is being measured.
        """

        file_name = f'{channel.name}_analyza.txt'
        analog_mereni_path = os.path.join(self.output_path, "analyza_mereni")

        os.makedirs(analog_mereni_path, exist_ok=True)

        file_path = os.path.join(analog_mereni_path, file_name)
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(
                f"Kanál: {channel.name}, \nIndex kanálu: {channel.pin}\n"
            )
            f.write(
                f"Min: {channel.min()}, \nMax: {channel.max()}, \nAvg: {channel.average()}\n"
            )
            if channel.threshold is not None:
                f.write(
                    f"thresholdy: ({channel.threshold[0]}V, {channel.threshold[1]}V)\n"
                )
                if (t := channel.is_out_of_bounds()):
                    f.write(f"Přesažení thresholdů:\n"
                            f"  spodní o {t[0]}V\n"
                            f"  horní o {t[1]}V\n")
            if channel.noise_threshold is not None:
                f.write(f"šum napětí: {channel.noise()}V")

    def print_stats(self):
        """
        Prints statistics for all analog channels, including min, max, average, threshold test, and noise.
        """
        for channel in self.__analog_measured_channels():
            print(f"{channel.name}, Channel {channel.pin}")
            if channel.noise_threshold is not None:
                print(
                    f"Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Test thresholdů: {channel.is_out_of_bounds()}, Šum: {channel.ripple()}\n"
                )
            else:
                print(
                    f"Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Test thresholdů: {channel.is_out_of_bounds()}\n"
                )