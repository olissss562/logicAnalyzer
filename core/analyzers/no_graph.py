from pathlib import Path
import os
from core.channel import NoGraph
from shutil import get_terminal_size
from saleae.automation import Manager, LogicDeviceConfiguration, CaptureConfiguration, TimedCaptureMode
from core.analyzers.base_analyzer import BaseAnalyzer
from multiprocessing import Pool
from colorama.ansi import Fore as clr
from core.binary_parser import SaleaeBinaryParser, AnalogData
from typing import Dict
from .base_analyzer import parse_wrapper


class NoGraphAnalyzer(BaseAnalyzer):
    def __init__(self, channels: tuple[NoGraph], output_path: Path, sample_rate: int | None, device_id: str | None, manager: Manager, stage_name: str):
        super().__init__(         
            channels=channels,
            output_path=output_path,
            manager=manager,
            stage_name=stage_name,
            sample_rate=sample_rate,
            device_id=device_id
            )
        self.parser = SaleaeBinaryParser()

    def analyze(self, duration: float):
        binary_data: Dict[str, Path] = self._capture(duration=duration)
        with Pool() as pool:
            results: list[AnalogData] = pool.map(
                parse_wrapper,
                [(self.parser, path, name) for name, path in binary_data.items()]
            )

        for data in results:
            for channel in self.channels:
                if data.channel_name == channel.name:
                    channel.add_values(time_s=data.timeline, values=data.samples)
                    self.write_data_to_txt(channel=channel)
                    self.print_stats(channel=channel)

    def _capture(self, duration: float) -> Dict[str, Path]:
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

            print(f"{clr.GREEN}\nStarting capture of: {self.stage_name}{clr.RESET}\n")
            capture.wait()

            sal_file_output = os.path.join(self.output_path, "saleae_data")
            bin_data_output = os.path.join(self.output_path, "binary_data")

            os.makedirs(bin_data_output, exist_ok=True)

            capture.export_raw_data_binary(directory=bin_data_output)
            capture.save_capture(filepath=sal_file_output)

            os.listdir(bin_data_output)
            binary_data = self.link_channel_to_file(bin_data_output)

            return binary_data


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
