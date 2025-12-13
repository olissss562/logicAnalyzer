from pathlib import Path
import os
from core.channel import Basic
from saleae.automation import Manager
from core.analyzers.base_analyzer import BaseAnalyzer
from multiprocessing import Pool
from colorama.ansi import Fore as clr
from core.binary_parser import SaleaeBinaryParser, AnalogData
from typing import Dict
from .base_analyzer import parse_wrapper
from os import remove, rmdir, listdir
from os.path import dirname

def process_channel(args):
    channel, timeline, samples = args
    channel.add_values(time_s=timeline, values=samples)
    return channel

class BasicAnalyzer(BaseAnalyzer):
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
        binary_data: Dict[str, Path] = self._capture(duration=duration)
        with Pool() as pool:
            results: list[AnalogData] = pool.map(
                parse_wrapper,
                [(self.parser, path, name) for name, path in binary_data.items()],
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


        dir_name = ""
        for name, path in binary_data.items():
            if dir_name == "":
                dir_name = dirname(path)
            if len(listdir(dir_name)) > 0:
                for name in listdir(dir_name):
                    p = Path(dir_name) / name
                    remove(p)
        rmdir(dir_name)
