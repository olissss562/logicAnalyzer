from saleae import automation
import os.path
from pathlib import Path
from datetime import datetime
from typing import List
from utils.channel import MeasuredChannel, MeasuredChannelAnalog, MeasuredChannelTrimmer
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation as animation
import threading
from utils.binary_parser import AnalogBinaryParser, AnalogData
from glob import glob
import pandas as pd

class RawData:
    """
    Represents a container for unprocessed measurement data.

    Attributes:
        analog_path (Path): Path to the directory containing analog data files.
    """
    def __init__(self, analog_path: Path = None):
        """
        Initializes the RawData object.

        Args:
            analog_path (Path, optional): Path to the analog data directory.
        """
        self.analog_path = analog_path

    def analog_channel_path(self, channel: int) -> Path:
        """
        Returns the file path for the binary data of a specific analog channel.

        Args:
            channel (int): Channel number.

        Returns:
            Path: Path to the binary file for the given channel.
        """
        return Path(os.path.join(self.analog_path), f'analog_{channel}.bin')


class Analyzer:
    """
    Main class responsible for measurement and analysis of analog data.

    Attributes:
        port (int): Communication port for the analyzer.
        analyzer_device_id (str): Device ID of the analyzer.
        analog_sample_rate (int): Analog sample rate in Hz.
        channels (List[MeasuredChannel]): List of measured channels.
        logic_path (str): Path to the logic analyzer software.
    """
    def __init__(self, channels: List[MeasuredChannel], logic_path: str, analyzer_device_id: str = 'F4241',  port: int = 10430, analog_sample_rate: int = 781250):
        """
        Initializes the Analyzer object.

        Args:
            channels (List[MeasuredChannel]): List of measured channels.
            logic_path (str): Path to the logic analyzer software.
            analyzer_device_id (str, optional): Device ID of the analyzer.
            port (int, optional): Communication port.
            analog_sample_rate (int, optional): Analog sample rate in Hz.
        """
        self.port = port
        self.analyzer_device_id = analyzer_device_id
        self.analog_sample_rate = analog_sample_rate 
        self.channels = channels
        self.logic_path = logic_path

    def __filter_measured_channels(self, *klass) -> List:
        """
        Filters the list of measured channels by the given types.

        Args:
            *klass: One or more classes to filter channels by.

        Returns:
            List: A list of channels whose type matches any of the provided classes.
        """
        return [channel for channel in self.channels if type(channel) in klass]

    def __trimmer_measured_channels(self) -> List[MeasuredChannelTrimmer]:
        """
        Returns a list of all measured channels of type MeasuredChannelTrimmer.

        Returns:
            List[MeasuredChannelTrimmer]: List of trimmer channels.
        """
        return self.__filter_measured_channels(MeasuredChannelTrimmer)

    def __analog_measured_channels(self) -> List[MeasuredChannelAnalog]:
        """
        Returns a list of all measured channels of type MeasuredChannelAnalog.

        Returns:
            List[MeasuredChannelAnalog]: List of analog channels.
        """
        return self.__filter_measured_channels(MeasuredChannelAnalog)

    def __analog_channels_pins(self) -> List[int]:
        """
        Returns a list of pin numbers for all analog and trimmer channels.

        Returns:
            List[int]: List of pin numbers.
        """
        return [x.pin for x in self.__filter_measured_channels(MeasuredChannelAnalog, MeasuredChannelTrimmer)]

    def __process_binary_data(self, raw_data: RawData, data_filter: float):
        """
        Processes binary analog data and applies filtering.

        Args:
            raw_data (RawData): Raw measurement data.
            data_filter (float): Filter parameter for the data.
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
        Processes analog data from CSV and applies filtering.

        Args:
            raw_data (RawData): Raw measurement data.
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
        """
        Starts logic app, measurement and captures data from the analyzer.

        Args:
            measure_seconds (float): Duration of the measurement in seconds.
            output_path (str): Output directory for the measurement data.

        Returns:
            RawData: Object containing paths to the captured data.
        """
        print('Starting measurement')
        with automation.Manager.launch(port=self.port) as manager:
            manager.connect()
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

    def analyze(self, measure_seconds: float, show_graph: bool, show_live_graph: bool, key_interrupt: bool, data_filter: float, record_rep: bool | int, output_path: str = "."):
        """
        Main method for running the measurement and analysis process.

        Args:
            measure_seconds (float): Duration of the measurement in seconds.
            show_graph (bool): Whether to show the result graph.
            show_live_graph (bool): Whether to show a live graph.
            key_interrupt (bool): Whether to wait for user input before each channel.
            data_filter (float): Filter parameter for the data.
            record_rep (bool): Number of repetitions for recording.
            output_path (str, optional): Output directory for the measurement data.
        """
        if record_rep:
            self.__record_repetition(record_rep, measure_seconds, output_path)
        
        if key_interrupt:
            for channel in self.__filter_measured_channels(MeasuredChannelAnalog, MeasuredChannelTrimmer):
                input(f"{key_interrupt} {channel.pin}")
                
        raw_data = self.__capture_data(measure_seconds, output_path)
        self.__process_binary_data(raw_data, data_filter)

        if show_graph:
            self.__plot_data()

        elif show_live_graph:
            self.__plot_live_data(output_path=output_path)

    def __record_repetition(self, record_rep, output_path, measure_seconds):
        """
        Repeats the measurement and analysis process multiple times.

        Args:
            record_rep (int): Number of repetitions.
            output_path (str): Output directory for the measurement data.
            measure_seconds (float): Duration of the measurement in seconds.
        """
        for a in range(1, record_rep+1):
            input("Zmáčkni enter až budeš chtít měřit")
            self.analyze(measure_seconds=measure_seconds, show_graph=True, show_live_graph=False, output_path=output_path, key_interrupt=False, record_rep=False, data_filter=0)

    def __plot_data(self):
        """
        Plots the processed analog data for all channels.
        """
        plt.xlabel("Time [s]")
        plt.ylabel("Voltage")
        plt.title("Analog")

        for channel in self.__filter_measured_channels(MeasuredChannelAnalog, MeasuredChannelTrimmer):
            plt.plot(channel.keys(), channel.values(), label=channel.name)

        plt.legend()
        plt.show()
    
    def __plot_live_data(self, output_path: str):
        """
        Plots live data from trimmer channels in real time.

        Args:
            output_path (str): Output directory for the measurement data.
        """
        fig, axis = plt.subplots()

        channels_data = {}
        time_data = []
        
        channel_list = self.__filter_measured_channels(MeasuredChannelTrimmer)
        for channel in channel_list:
            channels_data[channel.name] = []

        thread_data = { 'stop': False, 'data_updated': False }

        def thread_analyze():
            """
            Thread function for live data acquisition and analysis.
            """
            while True:
                if thread_data['stop']:
                    return

                self.analyze(measure_seconds=0.0000000001, show_graph=False, show_live_graph=False, output_path=output_path, key_interrupt=False, data_filter=0, record_rep=False)

                thread_data['data_updated'] = True

        analyze_thread = threading.Thread(target=thread_analyze)
        analyze_thread.start()

        def update(frame):
            """
            Update function for the live plot animation.
            """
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
        """
        Writes filtered analog data for each channel to a text file.

        Args:
            output_path (str): Output directory for the text files.
        """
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
        """
        Prints statistics for all analog channels, including min, max, average, threshold test, and noise.
        """
        for channel in self.__analog_measured_channels():
            print(f'{channel.name}, Channel {channel.pin}')
            if channel.noise_threshold is not None:
                print(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Test thresholdů: {channel.is_out_of_bounds()}, Šum: {channel.ripple()}\n')
            else:
                print(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Test thresholdů: {channel.is_out_of_bounds()}\n')