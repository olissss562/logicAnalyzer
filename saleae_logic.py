#importing modules
import time
from saleae import automation
import os.path
from datetime import datetime
from typing import Tuple, List


class MeasuredChannel:
    def __init__(self, name: str, channel: int, threshold: Tuple[float, float] = None):
        self.threshold = threshold
        self.name = name
        self.channel = channel
        self.data = {}

    def add_value(self, time_s: float, value: float):
        self.data[time_s] = value
        #self.data is dictionary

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
                cols = f.readline().replace('\n', '').split(',')
                if len(cols) < 2:
                    continue

                measure_time = float(cols[0])

                for measured in self.channels:
                    measured_idx = channel_idx_map[measured.channel]

                    measured_value = float(cols[measured_idx])
                    measured.add_value(measure_time, measured_value)

    def analyze(self, measure_seconds: float = 2):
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

                out_dir = os.path.join(os.getcwd(), f'output-{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}')
                os.makedirs(out_dir)

                capture.export_raw_data_csv(directory=out_dir, analog_channels=channels_to_analyze)
                analog_filepath = os.path.join(out_dir, 'analog.csv')

                capture_filepath = os.path.join(out_dir, 'capture.sal')
                capture.save_capture(filepath=capture_filepath)

                self.__process_data(analog_filepath)
#class text_file:
    #def __init__(self):
    
    #def writing_data(self):

number_of_channels = int(input("Enter how many channels do you want to measure: "))
measured_channels = []

for _ in range(number_of_channels):
    name = input("Enter name of the channel: ")
    channel = int(input("Enter index of the channel (int): "))
    lower_limit = input("Enter lower limit of threshold (leave blank if not applicable): ")
    upper_limit = input("Enter upper limit of threshold (leave blank if not applicable): ")

    if lower_limit == '':
        lower_limit = None
    else:
        lower_limit = float(lower_limit)

    if upper_limit == '':
        upper_limit = None
    else:
        upper_limit = float(upper_limit)

    threshold = (lower_limit, upper_limit)
    measured_channels.append(MeasuredChannel(name, channel, threshold))

a = Analyzer(measured_channels)
a.analyze(measure_seconds=0.001)

t = time.process_time()

for channel in a.channels:
    print(f'{channel.name}, Channel {channel.channel}')
    print(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Out of bounds: {channel.is_out_of_bounds()}')

elapsed = time.process_time() - t
print(f'Processing elapsed {elapsed}s')