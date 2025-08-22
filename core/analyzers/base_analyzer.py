from abc import abstractmethod
from pathlib import Path
import os
from core.binary_parser import SaleaeBinaryParser
from core.channel import MeasuredChannel
from saleae.automation import Manager
from typing import Dict
from shutil import get_terminal_size
from saleae.automation import (
    Manager,
    LogicDeviceConfiguration,
    CaptureConfiguration,
    TimedCaptureMode,
)
from colorama.ansi import Fore as clr
from os import remove, rmdir, listdir
from os.path import dirname
from time import time
from functools import wraps
from types import FunctionType
import matplotlib.pyplot as plt
from matplotlib.backend_bases import FigureManagerBase
from saleae.automation.errors import MissingDeviceError
from screeninfo import get_monitors

SCREEN_WIDTH = get_monitors()[0].width
SCREEN_HEIGHT = get_monitors()[0].height

def parse_wrapper(args):
    parser: SaleaeBinaryParser
    file_path: Path
    channel_name: str
    parser, file_path, channel_name = args
    return parser.parse_file(file_path=file_path, channel_name=channel_name)


class BaseAnalyzer:
    def __init__(
        self,
        channels: tuple[MeasuredChannel],
        output_path: Path,
        manager: Manager,
        stage_name: str,
        sample_rate: int = 50,
        device_id: str = "F4241",
    ):

        self.channels = channels
        self.output_path = output_path
        self.manager = manager
        self.stage_name = stage_name
        self.sample_rate = sample_rate
        self.device_id = device_id
        self.parser = SaleaeBinaryParser()

        # setting default values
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
    def analyze():
        """
        Main method of analyzer

        calls measuring method and defines behavior
        """
        pass

    def _capture(self, duration: float) -> Dict[str, Path]:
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
        try: 
            with self.manager.start_capture(
                device_configuration=device_configuration,
                device_id=self.device_id,
                capture_configuration=capture_configuration,
            ) as capture:

                print(f"{clr.GREEN}\nStarting capture of: {self.stage_name}{clr.RESET}\n")
                capture.wait()

                sal_file_output = os.path.join(self.output_path, f"saleae_data")
                bin_data_output = os.path.join(self.output_path, "binary_data")

                os.makedirs(bin_data_output, exist_ok=True)

                capture.export_raw_data_binary(directory=bin_data_output)
                capture.save_capture(filepath=sal_file_output)

                os.listdir(bin_data_output)
                binary_data = self.link_channel_to_file(bin_data_output)

                return binary_data
        except MissingDeviceError as e:
            raise 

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

    def _plot_graph(self, mode: int, export_format: str):
        """method for generating graphs in matplotlib

        Args:
            mode (int): only three modes
                0 : Graph with all channels is generated and then for each channel
                1 : Graph with all channels
                2 : Only graphs for each channel
            export_format (str): formats supported by matplolib for exporting
        """
        ouput = os.path.join(self.output_path, "analyza_mereni")

        formats = (
            "eps",
            "jpeg",
            "jpg",
            "pdf",
            "pgf",
            "png",
            "ps",
            "raw",
            "rgba",
            "svg",
            "svgz",
            "tif",
            "tiff",
            "webp",
        )
        if not export_format in formats:
            if export_format is None:
                print(f".svg used as export format")
            else:
                print(
                    f"{export_format} format is not supported by matplolib, options: {formats}\n svg used instead."
                )
            export_format = "svg"

        def _gen_em_lonely(
            self, export_format: str, output: Path, show: bool
        ):
            for channel in self.channels:
                timeline = channel.keys()

                fig, ax = plt.subplots()
                ax.set_xlabel("timeline [s]")
                ax.set_ylabel("voltage [V]")
                plt.grid(visible=True)

                (line,) = ax.plot(timeline, channel.values(), label=channel.name)

                leg = ax.legend()

                for legline, legtext in zip(leg.get_lines(), leg.get_texts()):
                    legline.set_picker(True)
                    legtext.set_picker(True)
                    legline._line = line
                    legtext._line = line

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

                manager: FigureManagerBase = plt.get_current_fig_manager()
                try:
                    manager.resize(SCREEN_WIDTH-100, SCREEN_HEIGHT-100)
                except AttributeError:
                    """try:
                        manager.window.showMaximized()
                    except Exception:"""
                    pass

                fig.savefig(f"{ouput}{channel.name}", format=export_format)

            if show:
                plt.show()

        def _gen_em_together(
            self, export_format: str, output: Path, show: bool
        ):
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

            for legline, legtext, origline in zip(
                leg.get_lines(), leg.get_texts(), lines
            ):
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

            manager = plt.get_current_fig_manager()
            try:
                manager.resize(SCREEN_WIDTH-100, SCREEN_HEIGHT-100)
            except AttributeError:
                """try:
                    manager.window.showMaximized()
                except Exception:"""
                pass

            fig.savefig(f"{ouput}{self.stage_name}", format=export_format)

            if show:
                plt.show()

        if mode == 0:
            _gen_em_together(
                self=self, export_format=export_format, output=ouput, show=True
            )
            _gen_em_lonely(
                self=self, export_format=export_format, output=ouput, show=False
            )

        if mode == 1:
            _gen_em_together(
                self=self, export_format=export_format, output=ouput, show=True
            )

        if mode == 2:
            _gen_em_lonely(
                self=self, export_format=export_format, output=ouput, show=True
            )
