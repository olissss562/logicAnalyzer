from pathlib import Path
import os
from core.channel import Basic
from saleae.automation import Manager
from core.analyzers.base_analyzer import BaseAnalyzer
from multiprocessing import Pool
from colorama import Fore
from core.binary_parser import SaleaeBinaryParser, AnalogData
from typing import Dict
from .base_analyzer import parse_wrapper
from os import remove, rmdir, listdir
from os.path import dirname
from shutil import get_terminal_size
from core import take_scrn
from core import rainbow_print
from saleae.automation import Manager
import time

def process_channel(args):
    channel, timeline, samples = args
    channel.add_values(time_s=timeline, values=samples)
    return channel


class MulitpleRecordingAnalyzer(BaseAnalyzer):
    def __init__(
        self,
        channels: tuple[Basic],
        output_path: Path,
        sample_rate: int | None,
        device_id: str | None,
        manager: Manager,
        stage_name: str,
    ):
        super().__init__(
            channels=channels,
            output_path=output_path,
            manager=manager,
            stage_name=stage_name,
            sample_rate=sample_rate,
            device_id=device_id,
        )
        self.parser = SaleaeBinaryParser()

    def analyze(self, duration: float):
        yes = ("y", "yes", "Y", "Yes", "ye", "Ye")
        no = ("n", "no", "No", "NO", "N")

        while True:
            t1 = time.time()
            question = input(f"\nDo you want to measure {Fore.GREEN}{self.stage_name}{Fore.RESET}? Yes/No: ")
            if question in yes:
                binary_data: Dict[str, Path] = self._capture(duration=duration)
                with Pool() as pool:
                    results: list[AnalogData] = pool.map(
                        parse_wrapper,
                        [
                            (self.parser, path, name)
                            for name, path in binary_data.items()
                        ],
                    )

                channel_data_list = []

                for channel in self.channels:
                    relevant_data = [d for d in results if d.channel_name == channel.name]

                    timeline = []
                    samples = []

                    for d in relevant_data:
                        timeline.extend(d.timeline)
                        samples.extend(d.samples)

                    channel_data_list.append((channel, timeline, samples))
                

                with Pool() as pool:
                    processed_channels = pool.map(process_channel, channel_data_list)

                for channel in processed_channels:
                    self.write_data_to_txt(channel=channel)
                    self.print_stats(channel=channel)   

                print(time.time() - t1)
                #deleting binary files
                dir_name = ""
                for name, path in binary_data.items():
                    if dir_name == "":
                        dir_name = dirname(path)
                    if len(listdir(dir_name)) > 0:
                        for name in listdir(dir_name):
                            p = Path(dir_name) / name
                            remove(p)
                rmdir(dir_name)
            elif question in no:
                take_screen = input("Do you want to take screenshot of last measurment? Yes/No: ")
                if take_screen in yes:
                    if not self.output_path.exists():
                        rainbow_print("First do a measurment to screenshot. \nAgain..." )
                        self.analyze(duration=duration)
                    take_scrn(file=str(f"{self.output_path}" + "/saleae_data.sal"), port=10430, out=str(f"{self.output_path}" + f"/{self.stage_name}") )
                    break
                else: 
                    break
            else:
                print(f'Try again, "{question}" is not valid.')

    def write_data_to_txt(self, channel):
        """
        Writes filtered analog data for each channel to a text file.

        Args:
            channel: Channel that is being measured.
        """
        file_name = f"{channel.name}_analyza.txt"
        analog_mereni_path = os.path.join(self.output_path, "analyza_mereni")
        os.makedirs(analog_mereni_path, exist_ok=True)
        file_path = os.path.join(analog_mereni_path, file_name)

        with open(file_path, "w", encoding="utf-8") as f:
            f.write(f"Kanál: {channel.name}, \nIndex kanálu: {channel.analog_index}\n")
            f.write(
                f"Min: {channel.min():.2f}V, \n"
                f"Average: {channel.average():.2f}V, \n"
                f"Max: {channel.max():.2f}V\n"
            )

            if channel.threshold[0] is not None and channel.threshold[1] is not None:
                f.write(
                    f"thresholdy: ({channel.threshold[0]:.2f}V, {channel.threshold[1]:.2f}V)\n"
                )
            else:
                if channel.threshold[0] is not None:
                    f.write(f"spodní threshold: {channel.threshold[0]:.2f}V\n")
                if channel.threshold[1] is not None:
                    f.write(f"horní threshold: {channel.threshold[1]:.2f}V\n")

            if t := channel.is_out_of_bounds():
                msg = "\nPřesažení thresholdů:\n"
                if t[0] is not None:
                    msg += f"  spodní o {t[0]:.2f}V\n"
                if t[1] is not None:
                    msg += f"  horní o {t[1]:.2f}V\n"
                f.write(msg)

            if channel.noise_bound is not None:
                f.write(f"šum napětí: {channel.noise():.2f}V\n")

    def print_stats(self, channel):
        """
        Prints statistics for all analog channels, including min, max, average, threshold test, and noise.
        """
        t_width = get_terminal_size().columns
        print(f"{'=' * t_width}\n")
        print(f"Název kanálu: {channel.name}, \nNa portu: {channel.analog_index}")
        print(
            f"Min: {channel.min():.2f}V, \n"
            f"Avg: {channel.average():.2f}V, \n"
            f"Max: {channel.max():.2f}V."
        )

        if t := channel.is_out_of_bounds():
            print(f"Thresholdy: {channel.threshold[0]}V a {channel.threshold[1]}V.")
            if t[0] is not None:
                print(f"Spodní threshold přesažen o: {t[0]:.2f}V.")
            if t[1] is not None:
                print(f"Horní threshold přesažen o: {t[1]:.2f}V.")

        if channel.noise_bound is not None:
            noise_val = channel.noise()
            if noise_val > channel.noise_bound:
                print(
                    f"Signál přesáhl povolenou hranici: {channel.noise_bound} o {(noise_val - channel.noise_bound):.2f}V.\n"
                )
            else:
                print(
                    f"Signál nepřesáhl hranici {channel.noise_bound}, pohyboval se v hranici {noise_val:.2f}V.\n"
                )
