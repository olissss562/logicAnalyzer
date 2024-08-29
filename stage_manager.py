from config import *
from typing import List
from analyzer import Analyzer
from channel import MeasuredChannel, MeasuredChannelAnalog, MeasuredChannelTrimmer
import time
import os
from pathlib import Path

class StageManager:
    def __init__(self, config: AnalyzerConfig, output_path: str, logic_path: str):
        self.stages = config.stages
        self.output_path = output_path
        self.logic_path = logic_path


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
                    measurable_channels.append(MeasuredChannelAnalog(channel.name, channel.analog_index, tuple(channel.threshold), channel.noise_threshold))

                case AnalyzerChannelTrimmer():
                    measurable_channels.append(MeasuredChannelTrimmer(channel.name, channel.analog_index))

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
            try:
                stage = self.stages[to_run]
            except:
                raise Exception(f"Stage {to_run} not found")
        else:
            for item in self.stages:
                if item.name == to_run:
                    stage = item
                    break
            if stage is None:
                raise Exception(f'Stage {to_run} not found')

        print(f'Running stage {stage.name}')

        output_path = Path(os.path.join(f'{self.output_path}/{stage.name}'))

        t = time.process_time()

        measurable_channels = self.__measurable_channels(stage.channels)    

        a = Analyzer(channels=measurable_channels, logic_path=self.logic_path, analyzer_device_id="")
        a.analyze(measure_seconds=stage.duration, show_graph=stage.show_graph, show_live_graph=stage.show_live_graph, output_path=output_path, key_interrupt=stage.key_interrupt, record_rep=stage.record_rep, data_filter=stage.data_filter)

        if stage.record_rep == False:
            a.write_data_to_txt(output_path)
        a.print_stats()

        elapsed = time.process_time() - t
        print(f'Processing stage {stage.name} elapsed {elapsed}s\n')

    def run_all(self):
        """
            Runs all stages.
        """
        for i in range(len(self.stages)):
            self.run_stage(i)