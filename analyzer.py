import time
from saleae import automation
import os.path
from pathlib import Path
from datetime import datetime
from typing import Tuple, List
import json
from channel import MeasuredChannel, MeasuredChannelAnalog, MeasuredChannelI2c
import pandas as pd

class RawData:
    """
        Unprocessed data queue
    """
    def __init__(self, analog_path: Path = None):
        self.analog_path = analog_path

class Analyzer:
    def __init__(self, channels: List[MeasuredChannel], analyzer_device_id: str = 'B1403E0AA5B66EE1', port: int = 10430, analog_sample_rate: int = 781250):
        self.port = port
        self.analyzer_device_id = analyzer_device_id
        self.analog_sample_rate = analog_sample_rate
        self.channels = channels

    def __filter_measured_channels(self, _type) -> List:
        """
            Generic filter that filters out list of measured channels by type
        """
        return [x for x in self.channels if type(x) == _type]

    def __i2c_measured_channels(self) -> List[MeasuredChannelI2c]:
        return self.__filter_measured_channels(MeasuredChannelI2c)

    def __analog_measured_channels(self) -> List[MeasuredChannelAnalog]:
        return self.__filter_measured_channels(MeasuredChannelAnalog)

    def __analog_channels_pins(self) -> List[int]:
        return [x.pin for x in self.__analog_measured_channels()]

    def __process_data(self, raw_data: RawData):
        """
            Processing of analog data
        """

        df = pd.read_csv(raw_data.analog_path)
        time_col = df['Time [s]'].tolist()
        print(time_col)
        
        exit()
        with open(raw_data.analog_path, "r") as f:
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
                    # TODO: Odstranit tento hack
                    if type(measured) == MeasuredChannelI2c:
                        continue

                    measured_idx = channel_idx_map[measured.pin]
                    measured_value = float(cols[measured_idx])
                    measured.add_value(measure_time, measured_value)

    def __capture_data(self, measure_seconds, output_path) -> RawData:
        with automation.Manager.connect(port=self.port) as manager:
            channels_to_analyze = self.__analog_channels_pins()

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

                saleae_output_dir = os.path.join(os.getcwd(), f'{output_path}/saleae_data')
                os.makedirs(saleae_output_dir)

                capture.export_raw_data_csv(directory=saleae_output_dir, analog_channels=channels_to_analyze)
                analog_filepath = os.path.join(saleae_output_dir, 'analog.csv')

                capture_filepath = os.path.join(saleae_output_dir, 'capture.sal')
                capture.save_capture(filepath=capture_filepath)

                return RawData(analog_path=analog_filepath)

    def analyze(self, measure_seconds: float, output_path: str = "."):
        raw_data = self.__capture_data(measure_seconds, output_path)
        self.__process_data(raw_data)


    def write_data_to_txt(self, output_path: str):
        output_suffix = f'{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.txt'
        analog_mereni_path = os.path.join(output_path, "analog_mereni")
        
        os.makedirs(analog_mereni_path, exist_ok=True)
        
        for channel in self.channels:
            # TODO: Odstranit tento hack
            if type(channel) == MeasuredChannelI2c:
                print("I2C write_data_to_txt skipped")
                continue
            file_path = os.path.join(analog_mereni_path, f"{channel.name}-{output_suffix}")
            with open(file_path, 'w') as f:
                f.write(f'Kanál: {channel.name}, Index kanálu: {channel.pin}\n')
                f.write(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}\n')
                f.write(f'thresholdy: ({channel.threshold[0]}, {channel.threshold[1]})\n')
                if channel.threshold is not None:
                    f.write(f'test thresholdů: {channel.is_out_of_bounds()}\n\n')
                f.write(f'{"Čas": <15} | Hodnota\n')
                for time_s, value in channel.data.items():
                    f.write(f'{time_s: <15} | {value}\n')