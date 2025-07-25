from abc import ABC, abstractmethod
from pathlib import Path
import os
from utils.binary_parser import SaleaeBinaryParser
from utils.channel import MeasuredChannel, NoGraph, ShowGraph, WaitForSignal, Trimmer, MultipleRecordings
from datetime import datetime
from shutil import get_terminal_size
from saleae.automation import Manager, LogicDeviceConfiguration, CaptureConfiguration, TimedCaptureMode
from sys import exit
from multiprocessing import Process, Pool

def parse_wrapper(args):
    parser, file_path = args
    return parser.parse_file(file_path)

class Analyzers():
    def __init__(
            self, 
            channels: tuple[MeasuredChannel],
            output_path: Path,
            manager: Manager,
            sample_rate: int = 781250,
            device_id: str = "F4241"
            ):

        self.channels = channels
        self.output_path = output_path
        self.manager = manager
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


class NoGraphAnalyzer(Analyzers):
    def __init__(self, channels: tuple[NoGraph], output_path: Path, sample_rate: int | None, device_id: str | None, manager: Manager):
        super().__init__(         
            channels=channels,
            output_path=output_path,
            manager=manager,
            sample_rate=sample_rate,
            device_id=device_id
            )

    def analyze(self, duration: float):
        binary_data_folder_path: Path = self._capture(duration=duration)
        binary_file_paths: list[Path] = [
            Path(p) for p in self._analog_channel_path(analog_data_path=binary_data_folder_path)
        ]

        with Pool() as pool:
            results = pool.map(parse_wrapper, [(self.parser, path) for path in binary_file_paths])

        for idx, data in enumerate(results):
            channel: NoGraph = self.channels[idx]
            channel.add_values(time_s=data.timeline, values=data.samples)
            self.write_data_to_txt(channel=channel)
            self.print_stats(channel=channel)

    def _capture(self, duration) -> Path:
        self.manager.connect()
        device_configuration = LogicDeviceConfiguration(
            enabled_analog_channels=self._pins(),
            analog_sample_rate=self.sample_rate
        )
        
        capture_configuration = CaptureConfiguration(
            capture_mode=TimedCaptureMode(duration_seconds=duration)
        )

        with self.manager.start_capture(
            device_configuration=device_configuration,
            device_id=self.device_id,
            capture_configuration=capture_configuration
            ) as capture:

            capture.wait()

            sal_file_output = os.path.join(self.output_path, "saleae_data")
            bin_data_output = os.path.join(self.output_path, "binary_data")

            os.makedirs(bin_data_output, exist_ok=True)

            capture.export_raw_data_binary(directory=bin_data_output)

            capture.save_capture(filepath=sal_file_output)

            return Path(bin_data_output)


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
                f"Kanál: {channel.name}, \nIndex kanálu: {channel.analog_index}\n"
            )
            f.write(
                f"Min: {channel.min():.2f}, \n"
                f"Average: {channel.average():.2f}, \n"
                f"Max: {channel.max():.2f}\n"
            )
            if channel.threshold is not None:
                f.write(
                    f"thresholdy: ({channel.threshold[0]:.2f}V, {channel.threshold[1]:.2f}V)\n"
                )
                if (t := channel.is_out_of_bounds()):
                    f.write(
                        f"Přesažení thresholdů:\n"
                        f"  spodní o {t[0]:.2f}V\n"
                        f"  horní o {t[1]:.2f}V\n"
                    )
            if channel.noise_bound is not None:
                f.write(f"šum napětí: {channel.noise():.2f}V")


    def print_stats(self, channel: NoGraph):
        """
        Prints statistics for all analog channels, including min, max, average, threshold test, and noise.
        """
        t_width = get_terminal_size().columns
        print(f"{'=' * t_width}\n")
        print(f"Nazev kanálu: {channel.name}, \nNa portu: {channel.analog_index}")
        print(
            f"Min: {channel.min():.2f}V, \n"
            f"Avg: {channel.average():.2f}V, \n"
            f"Max: {channel.max():.2f}V."
        )
        if (t := channel.is_out_of_bounds()) is not None: 
            print(f"Thresholdy {channel.threshold[0]}V a {channel.threshold[1]}V.")
            print(f"Spodní threshold přesažen o: {t[0]:.2f}V.\n"
                f"Horní threshold přesažen o: {t[1]:.2f}V.")
        if channel.noise_bound is not None:
            if (channel.noise() > channel.noise_bound):
                print(f"Signál přesáhl povolenou hranici: {channel.noise_bound} o {(channel.noise()-channel.noise_bound):.2f}V.\n")
            else:
                print(f"Signál nepřesáhl hranici {channel.noise_bound},\n pohyboval se v hranici {channel.noise():.2f}V.\n")
