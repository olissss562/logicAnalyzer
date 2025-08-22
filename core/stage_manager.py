from .config import AnalysisConfig, AnalysisStage
from .analyzers import NoGraphAnalyzer, ShowGraphAnalyzer, TrimmerAnalyzer, MulitpleRecordingAnalyzer
from .channel import NoGraph, ShowGraph, MultipleRecordings, Trimmer, MeasuredChannel
import os
from pathlib import Path
from saleae.automation import Manager
from sys import exit
import logging



class StageManager:
    def __init__(self, config: AnalysisConfig, output_path: str):
        self.stages = config.stages
        self.output_path = output_path
        logging.getLogger("saleae.automation.manager").setLevel(logging.ERROR)


    def __measurable_channels(self, stage: AnalysisStage) -> tuple[MeasuredChannel]:
        """
        Converts config channels to MeasuredChannel types.
        Filters out channels without a name.

        Parameters
        ----------
        stage : AnalysisStage
            Defines measuring behaviour.

        Returns
        -------
        Tuple of MeasuredChannels.
        """
        measurable_channels = []

        if stage.analyzer_type is None:
            raise Exception(f"{stage.name} haven't got type.")

        match stage.analyzer_type:
            case "no_graph":
                for channel in stage.channels:
                    measurable_channels.append(
                        NoGraph(
                            name=channel.name,
                            analog_index=channel.analog_index,
                            threshold=tuple(channel.threshold),
                            noise_bound=channel.noise_bound
                        )
                    )

            case "show_graph":
                for channel in stage.channels:
                    measurable_channels.append(
                        ShowGraph(
                            name=channel.name,
                            analog_index=channel.analog_index,
                            threshold=tuple(channel.threshold),
                            noise_bound=channel.noise_bound
                        )
                    )

            case "multiple_recordings":
                for channel in stage.channels:
                    measurable_channels.append(
                        MultipleRecordings(
                            channel.name,
                            channel.analog_index,
                            tuple(channel.threshold),
                            channel.noise_bound
                        )
                    )

            case "trimmer":
                for channel in stage.channels:
                    measurable_channels.append(
                        Trimmer(
                            channel.name, 
                            channel.analog_index
                        )
                    )

            case _:
                raise Exception(f"Invalid channel type {stage.type}")

        return measurable_channels

    def __start(
        self,
        ouput_path: Path, 
        measured_channels: tuple[MeasuredChannel], 
        stage: AnalysisStage, 
        manager: Manager, 
        mode: int, 
        export_format: str,
        sample_rate: int | None, 
        device_id: str | None      
        ):
        match stage.analyzer_type:
            case "no_graph":
                a = NoGraphAnalyzer(output_path=ouput_path, 
                                    channels=measured_channels, 
                                    manager=manager, 
                                    sample_rate=sample_rate, 
                                    device_id=device_id,
                                    stage_name=stage.name
                )
                a.analyze(stage.duration)

            case "show_graph":
                a = ShowGraphAnalyzer(output_path=ouput_path, 
                                    channels=measured_channels, 
                                    manager=manager, 
                                    sample_rate=sample_rate, 
                                    device_id=device_id,
                                    stage_name=stage.name
                )
                a.analyze(stage.duration, mode=mode, export_format=export_format)

            case "multiple_recordings":
                a = MulitpleRecordingAnalyzer(output_path=ouput_path, 
                                    channels=measured_channels, 
                                    manager=manager, 
                                    sample_rate=sample_rate, 
                                    device_id=device_id,
                                    stage_name=stage.name
                )
                a.analyze(stage.duration)

            case "trimmer":
                a = TrimmerAnalyzer(output_path=ouput_path, 
                                    channels=measured_channels, 
                                    manager=manager, 
                                    sample_rate=sample_rate, 
                                    device_id=device_id,
                                    stage_name=stage.name
                )
                a.analyze()

            case _:
                raise Exception(f"Invalid channel type: {stage.type}")

    def __run(self, to_run, manager, mode, export_format, device_id):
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
                raise Exception(f"Stage {to_run} not found")

        output_path = Path(os.path.join(f"{self.output_path}/{stage.name}"))

        measurable_channels = self.__measurable_channels(stage)
        self.__start(
        ouput_path=output_path, 
        measured_channels=measurable_channels,
        stage=stage, 
        manager=manager,
        sample_rate=stage.sample_rate,
        mode=mode,
        export_format=export_format,
        device_id=device_id
        )

    def run_stage(self, to_run, manager, mode, export_format, device_id):
        """
        Runs stage.

        If manager arguments is sent into function, measuring with manager will be started

        Parameters
        ----------
        stage : int, str
            Selects stage, either by index or stage name
        """
        self.__run(to_run=to_run, manager=manager, mode=mode, export_format=export_format, device_id=device_id)


    def run_all(self, manager, mode, export_format, device_id):
        """
        Runs all stages.
        """

        for i in range(len(self.stages)):
            self.run_stage(to_run=i, manager=manager, mode=mode, export_format=export_format, device_id=device_id)
