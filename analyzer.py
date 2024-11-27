import time
from saleae import automation
import os.path
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Tuple, List
import json
from channel import MeasuredChannel, MeasuredChannelAnalog, MeasuredChannelTrimmer
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation as animation
import threading
from binary_parser import AnalogBinaryParser, AnalogData
from glob import glob



class RawData:
    """
        Unprocessed data queue
    """
    def __init__(self, analog_path: Path = None):
        self.analog_path = analog_path

    def analog_channel_path(self, channel: int) -> Path:
        return Path(os.path.join(self.analog_path), f'analog_{channel}.bin')

#analzyer sim id: F4241, real analyzer id: B1403E0AA5B66EE1
class Analyzer:
    def __init__(self, channels: List[MeasuredChannel], logic_path: str, analyzer_device_id: str = 'F4241',  port: int = 10430, analog_sample_rate: int = 781250):
        self.port = port
        self.analyzer_device_id = analyzer_device_id
        self.analog_sample_rate = analog_sample_rate 
        self.channels = channels
        self.logic_path = logic_path

    def __filter_measured_channels(self, *klass) -> List:
        """
            Generic filter that filters out list of measured channels by type
        """
        return [channel for channel in self.channels if type(channel) in klass]

    def __trimmer_measured_channels(self) -> List[MeasuredChannelTrimmer]:
        return self.__filter_measured_channels(MeasuredChannelTrimmer)

    def __analog_measured_channels(self) -> List[MeasuredChannelAnalog]:
        return self.__filter_measured_channels(MeasuredChannelAnalog)

    def __analog_channels_pins(self) -> List[int]:
        return [x.pin for x in self.__filter_measured_channels(MeasuredChannelAnalog, MeasuredChannelTrimmer)]

    def __process_binary_data(self, raw_data: RawData, data_filter: float):
        """
            Processing of binary analog data
        """
        print('Processing binary data')

        channel: MeasuredChannel
        for channel in self.__filter_measured_channels(MeasuredChannelAnalog, MeasuredChannelTrimmer):
            parser = AnalogBinaryParser()
            data: AnalogData = parser.parse_file(file_path=raw_data.analog_channel_path(channel.pin))

            os.remove(raw_data.analog_channel_path(channel.pin))

            channel.add_values(time_s=data.timeline, values=data.samples)
            channel.filter_data(data_filter)

    def __process_data(self, raw_data: RawData):
        """
            Processing of analog data
        """
        print('Processing data')

        df = pd.read_csv(raw_data.analog_path)
        time_column = df['Time [s]'].tolist()
        for channel_column in df.columns[1:]:
            channel_num = int(channel_column.split(' ')[1])

            channel: MeasuredChannel
            for channel in self.__filter_measured_channels(MeasuredChannelAnalog, MeasuredChannelTrimmer):
                if channel.pin != channel_num:
                    continue

                channel_values = df[channel_column].tolist()
                channel.add_values(time_column, channel_values)
                channel.filter_data(0.1)

        print('Data have been successfully processed')

    def __capture_data(self, measure_seconds: float, output_path: str) -> RawData:
        print('Starting measurement')
        with automation.Manager.connect(port=self.port) as manager:
            analog_channels = self.__analog_channels_pins()

            device_configuration = automation.LogicDeviceConfiguration(
                enabled_analog_channels=analog_channels,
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

                os.makedirs(saleae_output_dir, exist_ok=True)

                capture.export_raw_data_binary(directory=saleae_output_dir, analog_channels=analog_channels)
                analog_filepath = os.path.join(saleae_output_dir)

                capture_filepath = os.path.join(saleae_output_dir, 'capture.sal')
                capture.save_capture(filepath=capture_filepath)

                print('Measuring completed')
                return RawData(analog_path=analog_filepath)

    def analyze(self, measure_seconds: float, show_graph: bool, show_live_graph: bool, key_interrupt: bool, data_filter: float, record_rep: bool, output_path: str = "."):
        if record_rep > 0:
            self.record_repetition(record_rep=record_rep, measure_seconds=measure_seconds, output_path=output_path)
            return
        
        if key_interrupt:
            for channel in self.__filter_measured_channels(MeasuredChannelAnalog, MeasuredChannelTrimmer):
                input(f"{key_interrupt} {channel.pin}")
                
        raw_data = self.__capture_data(measure_seconds, output_path)
        self.__process_binary_data(raw_data, data_filter)

        if show_graph:
            self.__plot_data()

        elif show_live_graph:
            self.__plot_live_data(output_path=output_path)

    def record_repetition(self, record_rep, output_path, measure_seconds):
        for a in range(1, record_rep+1):
            input("Zmáčkni enter až budeš chtít měřit")
            self.analyze(measure_seconds=measure_seconds, show_graph=True, show_live_graph=False, output_path=output_path, key_interrupt=False, record_rep=False, data_filter=0)


    def __plot_data(self):
        plt.xlabel("Time [s]")
        plt.ylabel("Voltage")
        plt.title("Analog")

        lines = []
        for channel in self.__filter_measured_channels(MeasuredChannelAnalog, MeasuredChannelTrimmer):
            plt.plot(channel.keys(), channel.values(), label=channel.name)

        plt.legend()
        plt.show()
    
    def __plot_live_data(self, output_path: str):

        fig, axis = plt.subplots()

        channels_data = {}
        time_data = []
        
        channel_list = self.__filter_measured_channels(MeasuredChannelTrimmer)
        for channel in channel_list:
            channels_data[channel.name] = []

        thread_data = { 'stop': False, 'data_updated': False }

        def thread_analyze():
            while True:
                if thread_data['stop']:
                    return

                self.analyze(measure_seconds=0.0000000001, show_graph=False, show_live_graph=False, output_path=output_path, key_interrupt=False, data_filter=0, record_rep=False)

                thread_data['data_updated'] = True

        analyze_thread = threading.Thread(target=thread_analyze)
        analyze_thread.start()

        def update(frame):
            
            if not thread_data['data_updated']:
                return

            time_updated = False

            for channel in channel_list:
                if not time_updated:
                    time_data.append(frame)
                    time_updated = True

                channel_data = channels_data[channel.name]
                channel_data.append(channel.average())
                plt.plot(time_data, channel_data, label = channel.name)

            thread_data['data_updated'] = False

        anim = animation(fig, update, frames = None, interval=50)
        plt.xlabel('Time [s]')
        plt.ylabel('Voltage')
        plt.title('Trimmer')
        plt.legend()
        plt.show()

        thread_data['stop'] = True
        analyze_thread.join()

    def write_data_to_txt(self, output_path: str):
        output_suffix = f'{datetime.now().strftime("%Y-%m-%d_%H-%M-%S")}.txt'
        analog_mereni_path = os.path.join(output_path, "analog_mereni")
        
        os.makedirs(analog_mereni_path, exist_ok=True)
        
        for channel in self.__filter_measured_channels(MeasuredChannelAnalog):
            file_path = os.path.join(analog_mereni_path, f"{channel.name}-{output_suffix}")
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f'Kanál: {channel.name}, Index kanálu: {channel.pin}\n')
                f.write(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}\n')
                f.write(f'thresholdy: ({channel.threshold[0]}, {channel.threshold[1]})\n')
                if channel.threshold is not None:
                    f.write(f'test thresholdů: {channel.is_out_of_bounds()}\n\n')
                if channel.noise_threshold is not None:
                    f.write(f'šum: {channel.ripple()}\n\n')
                f.write(f'{"Čas": <15} | Hodnota\n')
                for time_s, value in channel.data_filtered.items():
                    f.write(f'{time_s: <15} | {value}\n')

    def print_stats(self):
        for channel in self.__analog_measured_channels():
            
            print(f'{channel.name}, Channel {channel.pin}')
            if channel.noise_threshold is not None:
                print(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Test thresholdů: {channel.is_out_of_bounds()}, Šum: {channel.ripple()}\n')
            else:
                print(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Test thresholdů: {channel.is_out_of_bounds()}\n')