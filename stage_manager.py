from config import *
from analyzer import Analyzer
from channel import MeasuredChannel
import time

class StageManager:
    def __init__(self, config: AnalyzerConfig, output_path: str):
        self.stages = config.stages
        self.output_path = output_path
    pass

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

        measured_channels = []

        for channel in stage.channels:
            measured_channels.append(MeasuredChannel(channel.name, channel.index, tuple(channel.threshold)))

        a = Analyzer(measured_channels)
        a.analyze(measure_seconds=0.00000001, output_path=output_path)

        a.write_data_to_txt(output_path)


        for channel in a.channels:
            print(f'{channel.name}, Channel {channel.channel}')
            print(f'Min: {channel.min()}, Max: {channel.max()}, Avg: {channel.average()}, Test thresholdů: {channel.is_out_of_bounds()}')

        elapsed = time.process_time() - t
        print(f'Processing stage {stage.name} elapsed {elapsed}s')

    def run_all(self):
        """
            Runs all stages.
        """
        for i in range(len(self.stages)):
            self.run_stage(i)