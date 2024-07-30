import time
from saleae import automation
import os.path
from pathlib import Path
from datetime import datetime
from typing import Tuple, List
import json
from channel import MeasuredChannel, MeasuredChannelAnalog, MeasuredChannelI2c, MeasuredChannelTrimmer
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.animation as animation

class RawData:
    """
        Unprocessed data queue
    """
    def __init__(self, analog_path: Path = None):
        self.analog_path = analog_path

#analzyer sim id: F4241, real analyzer id: B1403E0AA5B66EE1
class Analyzer:
    def __init__(self, channels: List[MeasuredChannel], analyzer_device_id: str = 'B1403E0AA5B66EE1', port: int = 10430, analog_sample_rate: int = 781250):
        self.port = port
        self.analyzer_device_id = analyzer_device_id
        self.analog_sample_rate = analog_sample_rate 
        self.digital_sample_rate = 6250000
        self.channels = channels

    def __filter_measured_channels(self, _type) -> List:
        """
            Generic filter that filters out list of measured channels by type
        """
        return [x for x in self.channels if type(x) == _type]

    def __i2c_measured_channels(self) -> List[MeasuredChannelI2c]:
        return self.__filter_measured_channels(MeasuredChannelI2c)
    
    def __trimmer_measured_channel(self) -> List[MeasuredChannelTrimmer]:
        return self.__filter_measured_channels(MeasuredChannelTrimmer)

    def __analog_measured_channels(self) -> List[MeasuredChannelAnalog]:
        return self.__filter_measured_channels(MeasuredChannelAnalog)

    def __analog_channels_pins(self) -> List[int]:
        return [x.pin for x in self.__analog_measured_channels() or self.__trimmer_measured_channel()]

    def __digital_channels_pins(self) -> List[int]:
        pins = []

        for channel in self.__i2c_measured_channels():
            pins.append(channel.sda)
            pins.append(channel.scl)

        return pins
    
    def animate(self):
        fig = plt.figure()
        ax1 = fig.add_subplot(1,1,1)
        pullData = open("sampleText.txt","r").read()
        dataArray = pullData.split('\n')
        time_x = []
        data_y = []
        for eachLine in dataArray:
            if len(eachLine)>1:
                x,y = eachLine.split(',')
                time_x.append(int(x))
                data_y.append(int(y))
        ax1.clear()
        ax1.plot(time_x,data_y)
        ani = animation.FuncAnimation(fig, self.animate, interval=1000)
        plt.show()  

    def __process_data(self, raw_data: RawData):
        """
            Processing of analog data
        """

        # Processing analog data
        df = pd.read_csv(raw_data.analog_path)
        time_column = df['Time [s]'].tolist()
        for channel_column in df.columns[1:]:
            channel_num = int(channel_column.split(' ')[1])

            for channel in self.__analog_measured_channels():
                if channel.pin != channel_num:
                    continue

                channel_values = df[channel_column].tolist()
                channel.add_values(time_column, channel_values)

    def __I2C_analyzer(self, capture, channel: MeasuredChannelI2c):
        return capture.add_analyzer('I2C', label=f'{channel.name}', settings={
                        'SDA': channel.sda,
                        'SCL': channel.scl                  
                    })

    def __capture_data(self, measure_seconds, output_path) -> RawData:
        with automation.Manager.connect(port=self.port) as manager:
            analog_channels = self.__analog_channels_pins()
            digital_channels = self.__digital_channels_pins()

            device_configuration = automation.LogicDeviceConfiguration(
                enabled_analog_channels=analog_channels,
                enabled_digital_channels=digital_channels,
                analog_sample_rate=self.analog_sample_rate,
                digital_sample_rate=self.digital_sample_rate,
            )

            capture_configuration = automation.CaptureConfiguration(
                capture_mode=automation.TimedCaptureMode(duration_seconds=measure_seconds)
            )

            with manager.start_capture(
                    device_id=self.analyzer_device_id,
                    device_configuration=device_configuration,
                    capture_configuration=capture_configuration) as capture:

                capture.wait()

                analyzers = []

                for channel in self.__i2c_measured_channels():
                    analyzers.append(self.__I2C_analyzer(capture, channel))

                saleae_output_dir = os.path.join(os.getcwd(), f'{output_path}/saleae_data')
                analyzer_output_dir = os.path.join(saleae_output_dir, "analyzers.csv")
                os.makedirs(saleae_output_dir)

                if len(analyzers):
                    capture.export_data_table(analyzer_output_dir, analyzers)

                capture.export_raw_data_csv(directory=saleae_output_dir, analog_channels=analog_channels)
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
        
        for channel in self.__analog_measured_channels():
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

    def print_stats(self):
        for channel in self.__analog_measured_channels():
            
            print(f'{channel.name}, Channel {channel.pin}')
            print(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Test thresholdů: {channel.is_out_of_bounds()}\n')
