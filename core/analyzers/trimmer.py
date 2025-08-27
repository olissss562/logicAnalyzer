from pathlib import Path
import os
from shutil import get_terminal_size
from multiprocessing import Pool
from collections import deque
from typing import Dict
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from colorama.ansi import Fore as clr
from saleae.automation import (
    Manager,
    LogicDeviceConfiguration,
    CaptureConfiguration,
    TimedCaptureMode,
)
from core.channel import Trimmer
from core.analyzers.base_analyzer import BaseAnalyzer
from core.binary_parser import SaleaeBinaryParser, AnalogData
from os import remove, rmdir, listdir
from os.path import dirname
from .base_analyzer import parse_wrapper
from colorama import init
init(convert=True)
class TrimmerAnalyzer(BaseAnalyzer):
    def __init__(
        self,
        channels: tuple[Trimmer],
        output_path: Path,
        sample_rate: int | None,
        device_id: str | None,
        manager: Manager,
        stage_name,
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
        self.index = 0

    def get_values(self) -> dict:
        binary_data: Dict[str, Path] = self._update_capture()
        with Pool() as pool:
            results: list[AnalogData] = pool.map(
                parse_wrapper,
                [(self.parser, path, name) for name, path in binary_data.items()],
            )

        values_for_graph: Dict[str, tuple[int, float]] = {}
        for data in results:
            for channel in self.channels:
                if data.channel_name == channel.name:
                    channel.add_values(
                        time_s=[self.index] * len(data.samples), values=data.samples
                    )
                    values_for_graph[data.channel_name] = (
                        self.index,
                        channel.average(),
                    )
                    channel.clean()
        

        self.index += 1

        dir_name = ""
        for name, path in binary_data.items():
            if dir_name == "":
                dir_name = dirname(path)
            if len(listdir(dir_name)) > 0:
                for name in listdir(dir_name):
                    p = Path(dir_name) / name
                    remove(p)
        rmdir(dir_name)
        return values_for_graph

    def analyze(self):
        self._plot_graph()

    def _plot_graph(self):
        MAX_POINTS = 500
        WINDOW = MAX_POINTS

        xs = {}
        ys = {}
        lines = {}

        fig, ax = plt.subplots()

        ax.set_title("Trimmer")
        ax.set_xlabel("Measurement Index")
        ax.set_ylabel("Voltage [V]")
        ax.grid(True, which="both", linestyle="--", alpha=0.3)

        for ch in self.channels:
            xs[ch.name] = deque(maxlen=MAX_POINTS)
            ys[ch.name] = deque(maxlen=MAX_POINTS)
            (line_obj,) = ax.plot([], [], label=ch.name)
            lines[ch.name] = line_obj
        ax.legend()

        def init():
            for ln in lines.values():
                ln.set_data([], [])
            return list(lines.values())

        def update(_frame):
            new_data = self.get_values()

            for name, (idx, y) in new_data.items():
                if name not in xs:
                    xs[name] = deque(maxlen=MAX_POINTS)
                    ys[name] = deque(maxlen=MAX_POINTS)
                    (line_obj,) = ax.plot([], [], label=name)
                    lines[name] = line_obj
                    ax.legend()

                xs[name].append(idx)
                ys[name].append(y)
                lines[name].set_data(list(xs[name]), list(ys[name]))

            ax.relim()
            ax.autoscale_view(scalex=False, scaley=True)

            if xs:
                t_last = max(
                    (seq[-1] for seq in xs.values() if len(seq) > 0), default=0
                )
                ax.set_xlim(max(0, t_last - WINDOW + 1), t_last + 1)

            return list(lines.values())

        self.ani = animation.FuncAnimation(
            fig, update, init_func=init, interval=50, blit=False, save_count=MAX_POINTS
        )

        plt.show()

    def _update_capture(self) -> Dict[str, Path]:
        self.manager.connect()
        device_configuration = LogicDeviceConfiguration(
            enabled_analog_channels=self._pins(), analog_sample_rate=self.sample_rate
        )

        capture_configuration = CaptureConfiguration(
            capture_mode=TimedCaptureMode(duration_seconds=0.0000000000001)
        )

        with self.manager.start_capture(
            device_configuration=device_configuration,
            device_id=self.device_id,
            capture_configuration=capture_configuration,
        ) as capture:

            capture.wait()

            bin_data_output = os.path.join(self.output_path, "binary_data")

            os.makedirs(bin_data_output, exist_ok=True)

            capture.export_raw_data_binary(directory=bin_data_output)
            os.listdir(bin_data_output)

            binary_data = self.link_channel_to_file(bin_data_output)

            return binary_data
