from pathlib import Path
import os
from core.channel import NoGraph
from saleae.automation import Manager
from core.analyzers.base_analyzer import BaseAnalyzer
from multiprocessing import Pool
from colorama.ansi import Fore as clr
from core.binary_parser import SaleaeBinaryParser, AnalogData
from typing import Dict
from .base_analyzer import parse_wrapper
from os import remove, rmdir, listdir
from os.path import dirname
import matplotlib.pyplot as plt
from shutil import get_terminal_size
from saleae.automation import (
    Manager,
    LogicDeviceConfiguration,
    CaptureConfiguration,
    TimedCaptureMode,
)


class MulitpleRecordingAnalyzer(BaseAnalyzer):
    def __init__(
        self,
        channels: tuple[NoGraph],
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
        index = 1

        while True:
            question = input(f"Do you want to measure {self.stage_name}? Yes/No: ")
            if question in yes:
                binary_data: Dict[str, Path] = self._capture(
                    duration=duration, index=index
                )
                with Pool() as pool:
                    results: list[AnalogData] = pool.map(
                        parse_wrapper,
                        [
                            (self.parser, path, name)
                            for name, path in binary_data.items()
                        ],
                    )

                for data in results:
                    for channel in self.channels:
                        if data.channel_name == channel.name:
                            channel.add_values(
                                time_s=data.timeline, values=data.samples
                            )
                            self.write_data_to_txt(channel=channel, index=index)
                            self.print_stats(channel=channel, index=index)
                dir_name = ""
                for name, path in binary_data.items():
                    if dir_name == "":
                        dir_name = dirname(path)
                    if len(listdir(dir_name)) > 0:
                        for name in listdir(dir_name):
                            p = Path(dir_name) / name
                            remove(p)
                rmdir(dir_name)
                self._plot_graph()
                index += 1
            elif question in no:
                break
            else:
                print(f'Try again, "{question}" is not answer.')

    def _capture(self, duration: float, index: int) -> Dict[str, Path]:
        """
            Comunicates with saleae automation api and starts automated measuring.

        Arguments:
            duration (float): How long the measuring will be.

        Returns:
            Dict of channel name and path to binary data that are later used in analyzer
        """

        device_configuration = LogicDeviceConfiguration(
            enabled_analog_channels=self._pins(), analog_sample_rate=self.sample_rate
        )

        capture_configuration = CaptureConfiguration(
            capture_mode=TimedCaptureMode(duration_seconds=duration)
        )

        with self.manager.start_capture(
            device_configuration=device_configuration,
            device_id=self.device_id,
            capture_configuration=capture_configuration,
        ) as capture:

            print(f"{clr.GREEN}\nStarting capture of: {self.stage_name}{clr.RESET}\n")
            capture.wait()

            sal_file_output = os.path.join(self.output_path, f"saleae_data_{index}")
            bin_data_output = os.path.join(self.output_path, "binary_data")

            os.makedirs(bin_data_output, exist_ok=True)

            capture.export_raw_data_binary(directory=bin_data_output)
            capture.save_capture(filepath=sal_file_output)

            os.listdir(bin_data_output)
            binary_data = self.link_channel_to_file(bin_data_output)

            return binary_data

    def _plot_graph(self):
        timeline = self.channels[0].keys()

        fig, ax = plt.subplots()
        ax.set_xlabel("timeline [s]")
        ax.set_ylabel("voltage [V]")
        plt.grid(visible=True)

        lines = []
        for channel in self.channels:
            (line,) = ax.plot(timeline, channel.values(), label=channel.name)
            lines.append(line)

        leg = ax.legend()

        for legline, legtext, origline in zip(leg.get_lines(), leg.get_texts(), lines):
            legline.set_picker(True)
            legtext.set_picker(True)
            legline._line = origline
            legtext._line = origline

        def on_pick(event):
            legitem = event.artist
            origline = legitem._line
            visible = not origline.get_visible()
            origline.set_visible(visible)

            if isinstance(legitem, type(leg.get_lines()[0])):
                legitem.set_alpha(1.0 if visible else 0.2)
            else:
                legitem.set_alpha(1.0 if visible else 0.2)
                idx = leg.get_texts().index(legitem)
                leg.get_lines()[idx].set_alpha(1.0 if visible else 0.2)

            fig.canvas.draw()

        fig.canvas.mpl_connect("pick_event", on_pick)
        plt.show()

    def write_data_to_txt(self, channel, index):
        """
        Writes filtered analog data for each channel to a text file.

        Args:
            channel: Channel that is being measured.
        """
        file_name = f"{channel.name}_number{index}_analyza.txt"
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

    def print_stats(self, channel, index):
        """
        Prints statistics for all analog channels, including min, max, average, threshold test, and noise.
        """
        t_width = get_terminal_size().columns
        print(f"{'=' * t_width}\n")
        print(f"{index}. Měření")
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
