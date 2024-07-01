#importing modules
import time
from saleae import automation
import os.path
from datetime import datetime
from typing import Tuple, List
import json
from dataclasses import dataclass
from dataclasses_json import dataclass_json
import argparse

CONFIG_PATH = "./config.json"
OUTPUT_PATH = "./output"

@dataclass_json
@dataclass
class AnalyzerChannel:
    name: str
    index: int
    threshold: list[int | None]

@dataclass_json
@dataclass
class AnalyzerConfig:
    channels: list[AnalyzerChannel]


class MeasuredChannel:
    def __init__(self, name: str, channel: int, threshold: Tuple[float, float] = None):
        self.threshold = threshold
        self.name = name
        self.channel = channel
        self.data = {}

    def add_value(self, time_s: float, value: float):
        self.data[time_s] = value

    def values(self) -> [int]:
        return [self.data[key] for key in sorted(self.data.keys())]

    def max(self) -> float:
        return max(self.data.values())

    def min(self) -> float:
        return min(self.data.values())

    def average(self) -> float:
        return sum(self.data.values()) / len(self.data.values())

    def is_out_of_bounds(self) -> bool:
        if self.threshold is None:
            return False

        for value in self.data.values():
            if (self.threshold[0] is not None and value < self.threshold[0]) or \
                    (self.threshold[1] is not None and value > self.threshold[1]):
                return True
        return False


class Analyzer:
    def __init__(self, channels: List[MeasuredChannel], analyzer_device_id: str = 'B1403E0AA5B66EE1', port: int = 10430, analog_sample_rate: int = 781250):
        self.port = port
        self.analyzer_device_id = analyzer_device_id
        self.analog_sample_rate = analog_sample_rate
        self.channels = channels

    def __valid_channels(self) -> List[int]:
        return [x.channel for x in self.channels if x.name is not None and len(x.name) > 0]

    def __process_data(self, data_path: str):
        with open(data_path, "r") as f:
            header_cols = f.readline().replace('\n', '').split(',')
            channel_idx_map = {}

            for i in range(1, len(header_cols)):
                channel_str = header_cols[i]
                channel_num = int(channel_str.split(' ')[1])
                channel_idx_map[channel_num] = i

            for line in f:
                cols = line.replace('\n', '').split(',')
                if len(cols) < 2:
                    continue

                measure_time = float(cols[0])

                for measured in self.channels:
                    measured_idx = channel_idx_map[measured.channel]
                    measured_value = float(cols[measured_idx])
                    measured.add_value(measure_time, measured_value)

    def analyze(self, measure_seconds: float = 2, output_path: str = "."):
        with automation.Manager.connect(port=self.port) as manager:
            channels_to_analyze = self.__valid_channels()

            device_configuration = automation.LogicDeviceConfiguration(
                enabled_analog_channels=channels_to_analyze,
                analog_sample_rate=self.analog_sample_rate,
            )

            capture_configuration = automation.CaptureConfiguration(
                capture_mode=automation.TimedCaptureMode(duration_seconds=measure_seconds)
            )

            with manager.start_capture(
                    device_id=self.analyzer_device_id,
                    device_configuration=device_configuration,
                    capture_configuration=capture_configuration) as capture:

                capture.wait()

                out_dir = os.path.join(os.getcwd(), f'{output_path}/output-{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}')
                os.makedirs(out_dir)

                capture.export_raw_data_csv(directory=out_dir, analog_channels=channels_to_analyze)
                analog_filepath = os.path.join(out_dir, 'analog.csv')

                capture_filepath = os.path.join(out_dir, 'capture.sal')
                capture.save_capture(filepath=capture_filepath)

                self.__process_data(analog_filepath)

    def write_data_to_txt(self, output_path: str):
        output_suffix = f'-{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.txt'
        for channel in self.channels:
            with open(f"{output_path}/{channel.name}_{output_suffix}", 'w') as f:
                f.write(f'Channel: {channel.name}, Channel Index: {channel.channel}\n')
                f.write(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}\n')
                f.write(f'Threshold: ({channel.threshold[0]}, {channel.threshold[1]})\n')
                f.write(f'Out of bounds: {channel.is_out_of_bounds()}\n\n')
                f.write(f'{"Time": <15} | Value\n')
                for time_s, value in channel.data.items():
                    f.write(f'{time_s: <15} | {value}\n')


parser = argparse.ArgumentParser()
parser.add_argument("-o", "--output", dest="output", type=str,
                    help="Output directory path")

parser.add_argument("-c", "--config", dest="config", type=str,
                    help="Configuration path")

args = parser.parse_args()

if args.output is not None:
    OUTPUT_PATH = args.output

if args.config is not None:
    CONFIG_PATH = args.config

if not os.path.isfile(CONFIG_PATH):
    config = AnalyzerConfig(channels=[
        AnalyzerChannel(name="Example", index=1, threshold=[1, 3.3])
    ])

    with open(CONFIG_PATH, "w") as f:
        f.write(json.dumps(config.to_dict(), indent=2))

    print(f"No configuration file found, created an example in {CONFIG_PATH}")
    exit(1)

with open(CONFIG_PATH, "r") as f:
    buffer = f.read()
    config = AnalyzerConfig.from_json(buffer)

measured_channels = []

for config_channel in config.channels:
    measured_channels.append(MeasuredChannel(config_channel.name, config_channel.index, tuple(config_channel.threshold)))

a = Analyzer(measured_channels)
a.analyze(measure_seconds=1, output_path=OUTPUT_PATH)

a.write_data_to_txt(OUTPUT_PATH)

t = time.process_time()

for channel in a.channels:
    print(f'{channel.name}, Channel {channel.channel}')
    print(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Out of bounds: {channel.is_out_of_bounds()}')

elapsed = time.process_time() - t
print(f'Processing elapsed {elapsed}s')

