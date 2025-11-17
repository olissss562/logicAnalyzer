from pathlib import Path
import os
from multiprocessing import Pool
from typing import Dict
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
import sys
import time
from pynput.keyboard import Key, Listener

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
        self.stop = False

    def _on_press(self, key):
        pass

    def _on_release(self, key):
        try:
            if hasattr(key, "char") and key.char == "q":
                print("\nStopping measurement...")
                self.stop = True
                return False
            elif key == Key.esc:
                print("\nStopping measurement...")
                self.stop = True
                return False
        except AttributeError:
            pass

    def get_values(self) -> dict:
        binary_data: Dict[str, Path] = self._capture()

        with Pool() as pool:
            results: list[AnalogData] = pool.map(
                parse_wrapper,
                [(self.parser, path, name) for name, path in binary_data.items()],
            )

        values: Dict[str, float] = {}
        for data in results:
            for channel in self.channels:
                if data.channel_name == channel.name:
                    channel.add_values(time_s=data.timeline, values=data.samples)
                    values[data.channel_name] = channel.values()[0]
                    channel.clean()

        if binary_data:
            dir_name = dirname(next(iter(binary_data.values())))
            for f in listdir(dir_name):
                p = Path(dir_name) / f
                if p.is_file():
                    remove(p)
            rmdir(dir_name)

        return values

    def analyze(self):
        print(f"{clr.GREEN}Starting stage Trimmer{clr.RESET}")
        print(f"{clr.BLUE}Press 'q' or 'Esc' to stop measuring{clr.RESET}")
        t1 = time.time()

        listener = Listener(on_press=self._on_press, on_release=self._on_release)
        listener.start()

        while not self.stop:
            try:
                values = self.get_values()
                t2 = time.time()
                t = t2 - t1
                self.console(values=values, time=t)
            except KeyboardInterrupt:
                self.stop = True
        listener.stop()

    def console(self, values: Dict[str, float], time):
        msg = " | ".join(
            f"Voltage: {value:.2f}V on {channel}" for channel, value in values.items()
        )
        sys.stdout.write(f"\r{msg}, Time from start: {time:.2f}s")
        sys.stdout.flush()

    def _capture(self) -> Dict[str, Path]:
        self.manager.connect()
        device_configuration = LogicDeviceConfiguration(
            enabled_analog_channels=self._pins(),
            analog_sample_rate=self.sample_rate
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
