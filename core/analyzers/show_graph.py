from pathlib import Path
import os
from core.channel import ShowGraph
from shutil import get_terminal_size
from saleae.automation import Manager
from core.analyzers.base_analyzer import BaseAnalyzer
from multiprocessing import Pool
import matplotlib.pyplot as plt
from colorama.ansi import Fore as clr
from .base_analyzer import parse_wrapper
from os import remove, rmdir, listdir
from os.path import dirname
from colorama import init

init(convert=True)


class ShowGraphAnalyzer(BaseAnalyzer):
    def __init__(
        self,
        channels: tuple[ShowGraph],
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

    def analyze(self, duration: float, mode: int, export_format: str):
        binary_data: Dict[str, Path] = self._capture(duration=duration)
        with Pool() as pool:
            results: list[AnalogData] = pool.map(
                parse_wrapper,
                [(self.parser, path, name) for name, path in binary_data.items()],
            )

        for data in results:
            for channel in self.channels:
                if data.channel_name == channel.name:
                    channel.add_values(time_s=data.timeline, values=data.samples)
                    self.write_data_to_txt(channel=channel)
                    self.print_stats(channel=channel)

        dir_name = ""
        for name, path in binary_data.items():
            if dir_name == "":
                dir_name = dirname(path)
            if len(listdir(dir_name)) > 0:
                for name in listdir(dir_name):
                    p = Path(dir_name) / name
                    remove(p)
        rmdir(dir_name)

        self._plot_graph(mode=mode, export_format=export_format)
