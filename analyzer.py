import time
from saleae import automation
import os.path
from datetime import datetime
from typing import Tuple, List
import json
from channel import MeasuredChannel, MeasuredChannelAnalog, MeasuredChannelI2c

class Analyzer:
    def __init__(self, channels: List[MeasuredChannel], analyzer_device_id: str = 'B1403E0AA5B66EE1', port: int = 10430, analog_sample_rate: int = 781250):
        self.port = port
        self.analyzer_device_id = analyzer_device_id
        self.analog_sample_rate = analog_sample_rate
        self.channels = channels


    def __i2c_channels(self) -> List[MeasuredChannelI2c]:
        return [x for x in self.channels if type(x) == MeasuredChannelI2c]

    def __analog_channels(self) -> List[MeasuredChannelAnalog]:
        return [x for x in self.channels if type(x) == MeasuredChannelAnalog]

    # TODO: Odstranit, stara se o to stage manager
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

    def i2c_analyzer(self, measure_seconds: float = 2, output_path: str = "."):
        with automation.Manager.connect(port=self.port) as manager:
            channels_to_analyze = self.__i2c_channels()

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

                i2c_analyzer = capture.add_analzyer('I2C', label=f'I2C-test', setting={
                'SDA': 0,
                'SCL': 1
                })


                out_dir = os.path.join(os.getcwd(), f'{output_path}')
                os.makedirs(out_dir)

                capture_filepath = os.path.join(out_dir, 'i2c.sal')
                capture.export_data_table(filepath=capture_filepath,
                analyzers=[i2c_analyzer])
            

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

                out_dir = os.path.join(os.getcwd(), f'{output_path}/saleae_data')
                os.makedirs(out_dir)

                capture.export_raw_data_csv(directory=out_dir, analog_channels=channels_to_analyze)
                analog_filepath = os.path.join(out_dir, 'analog.csv')

                capture_filepath = os.path.join(out_dir, 'capture.sal')
                capture.save_capture(filepath=capture_filepath)

                self.__process_data(analog_filepath)

    def write_data_to_txt(self, output_path: str):
        output_suffix = f'{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.txt'
        analog_mereni_path = os.path.join(output_path, "analog_mereni")
        
        os.makedirs(analog_mereni_path, exist_ok=True)
        
        for channel in self.channels:
            file_path = os.path.join(analog_mereni_path, f"{channel.name}-{output_suffix}")
            with open(file_path, 'w') as f:
                f.write(f'Kanál: {channel.name}, Index kanálu: {channel.channel}\n')
                f.write(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}\n')
                f.write(f'thresholdy: ({channel.threshold[0]}, {channel.threshold[1]})\n')
                f.write(f'test thresholdů: {channel.is_out_of_bounds()}\n\n')
                f.write(f'{"Čas": <15} | Hodnota\n')
                for time_s, value in channel.data.items():
                    f.write(f'{time_s: <15} | {value}\n')