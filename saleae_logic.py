import time
from saleae import automation
import os.path
from datetime import datetime


class MeasuredChannel:
    def __init__(self, name: str, channel: int):
        self.name = name
        self.channel = channel
        self.data = {}

    def add_value(self, time_s: float, value: float):
        self.data[time_s] = value

    def values(self) -> [int]:
        return [self.data[key] for key in sorted(self.data.keys())]

measured_channels = [
    MeasuredChannel("First", 0),
    MeasuredChannel("Second", 1),
    MeasuredChannel("Third", 2),
    MeasuredChannel("Fourth", 3),
    MeasuredChannel("Fifth", 4),
]

channels = [x.channel for x in measured_channels if x.name is not None and len(x.name) > 0]





with automation.Manager.connect(port=10430) as manager:

    device_configuration = automation.LogicDeviceConfiguration(
        enabled_analog_channels=channels,
        analog_sample_rate=781250,
    )

    capture_configuration = automation.CaptureConfiguration(
        capture_mode=automation.TimedCaptureMode(duration_seconds=0.001)
    )

    with manager.start_capture(
            device_id='B1403E0AA5B66EE1',
            device_configuration=device_configuration,
            capture_configuration=capture_configuration) as capture:

        capture.wait()

        out_dir = os.path.join(os.getcwd(), f'output-{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}')
        os.makedirs(out_dir)

        capture.export_raw_data_csv(directory=out_dir, analog_channels=channels)
        analog_filepath = os.path.join(out_dir, 'analog.csv')

        capture_filepath = os.path.join(out_dir, 'capture.sal')
        capture.save_capture(filepath=capture_filepath)





        t = time.process_time()

        with open(analog_filepath, "r") as f:
            header_cols = f.readline().replace('\n', '').split(',')
            print("header", header_cols)
            channel_idx_map = {}

            print("channel_idx_map", channel_idx_map)

            for i in range(1, len(header_cols)):
                channel_str = header_cols[i]
                print("header i ", header_cols[i])

                channel_num = int(channel_str.split(' ')[1])
                print("channel num:", channel_num)

                channel_idx_map[channel_num] = i
                print("i: ", i)
                print("channel_idx_map", channel_idx_map)

            for line in f:
                cols = f.readline().replace('\n', '').split(',')
                print("cols: ", cols)
                if len(cols) < 2:
                    continue

                measure_time = float(cols[0])

                for measured in measured_channels:
                    measured_idx = channel_idx_map[measured.channel]

                    measured_value = float(cols[measured_idx])
                    measured.add_value(measure_time, measured_value)

        elapsed = time.process_time() - t
        print(f'Processing elapsed {elapsed}s')

        #print(measured_channels[0].values())

