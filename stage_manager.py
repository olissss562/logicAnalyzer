from config import *
from typing import List
from analyzer import Analyzer
from channel import MeasuredChannel, MeasuredChannelAnalog, MeasuredChannelI2c 
import time

class StageManager:
    def __init__(self, config: AnalyzerConfig, output_path: str):
        self.stages = config.stages
        self.output_path = output_path
    pass

    def __measurable_channels(self, stage_channels) -> List[MeasuredChannel]:
        """
            Converts config channels to MeasuredChannel type.
            Filters out channels without a name.

            Parameters
            ----------
            stage_channels : AnalyzerChannelAnalog | AnalyzerChannelI2c 
                List of stage channels
        """
        measurable_channels = []

        for channel in stage_channels:
            if channel.name is None or len(channel.name) < 0:
                continue

            match channel:
                case AnalyzerChannelAnalog():
                    measurable_channels.append(MeasuredChannelAnalog(channel.name, channel.analog_index, tuple(channel.threshold)))

                case AnalyzerChannelI2c():
                    measurable_channels.append(MeasuredChannelI2c(channel.name, channel.sda, channel.scl))
                
                case _:
                    raise Exception(f'Invalid channel type {type(channel)}')

        return measurable_channels




    def run_stage(self, to_run: int | str):
        """
            Runs stage.

            Parameters
            ----------
            stage : int, str
                Selects stage, either by index or stage name
        """
        stage = None

        if type(to_run) == int:
            stage = self.stages[to_run]
        else:
            for item in self.stages:
                if item.name == to_run:
                    stage = item
                    break
            if stage is None:
                raise Exception(f'Stage {to_run} not found')

        print(f'Running stage {stage.name}')

        output_path = f'{self.output_path}/{stage.name}'

        t = time.process_time()

        measurable_channels = self.__measurable_channels(stage.channels)    

        a = Analyzer(measurable_channels)
        a.analyze(measure_seconds=stage.duration, output_path=output_path)

        a.write_data_to_txt(output_path)


        for channel in a.channels:
            # TODO: Odstranit tento hack
            if type(channel) == MeasuredChannelI2c:
                print("I2C Channel printout stats skipped")
                continue
            print(f'{channel.name}, Channel {channel.pin}')
            print(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Test thresholdů: {channel.is_out_of_bounds()}')

        elapsed = time.process_time() - t
        print(f'Processing stage {stage.name} elapsed {elapsed}s')

    def run_all(self):
        """
            Runs all stages.
        """
        for i in range(len(self.stages)):
            self.run_stage(i)