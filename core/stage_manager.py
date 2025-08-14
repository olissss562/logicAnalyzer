from .config import AnalysisConfig, AnalysisStage
from .analyzers import NoGraphAnalyzer
from .channel import NoGraph, WaitForSignal, ShowGraph, MultipleRecordings, Trimmer, MeasuredChannel
import os
from pathlib import Path
from saleae.automation import Manager
from sys import exit
import psutil
import logging


class StageManager:
    def __init__(self, config: AnalysisConfig, output_path: str, logic_path: Path):
        self.stages = config.stages
        self.output_path = output_path
        self.logic_path = logic_path
        logging.getLogger("saleae.automation.manager").setLevel(logging.ERROR)
        self.__check_if_logic_running()

    # killing other instances of logic soo that script doesn't crash when started
    @staticmethod
    def __check_if_logic_running():
        try:
            with Manager.connect(port=10430, connect_timeout_seconds=0.1) as m:
                app_info = m.get_app_info()
                pid = app_info.app_pid
                process = psutil.Process(pid)
                process.terminate()
                print("Other instances of Saleae Logic software were killed.")

        except Exception:
            print("starting logic")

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

            case "wait_for_signal":
                for channel in stage.channels:
                    measurable_channels.append(
                        WaitForSignal(
                            channel.name,
                            channel.analog_index,
                            tuple(channel.threshold),
                            channel.noise_bound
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

    def __run(self, ouput_path: Path, measured_channels: tuple[MeasuredChannel], stage: AnalysisStage, manager: Manager, sample_rate: int | None, device_id: str | None):
        match stage.type:
            case "no_graph":
                a = NoGraphAnalyzer(output_path=ouput_path, 
                                    channels=measured_channels, 
                                    manager=manager, 
                                    sample_rate=sample_rate, 
                                    device_id=device_id
                )
                a.analyze(stage.duration)

            case "show_graph":
                exit(f"Not yet defined starting of stage: {stage.name}")

            case "wait_for_signal":
                exit(f"Not yet defined starting of stage: {stage.name}")


            case "multiple_recordings":
                exit(f"Not yet defined starting of stage: {stage.name}")


            case "trimmer":
                exit(f"Not yet defined starting of stage: {stage.name}")

            case _:
                raise Exception(f"Invalid channel type: {stage.type}")

    def __run_with_manager(self, to_run, manager):
        # used to run all-stage measurments, so that logic doesnt havo open and close all the time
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
        self.__run(
        ouput_path=output_path, 
        measured_channels=measurable_channels,
        stage=stage, 
        manager=manager,
        sample_rate=stage.sample_rate, 
        device_id="F4241"
        )




    def __run_without_manager(self, to_run):
        # used to run sinle stage measurments
        stage: AnalysisStage = None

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

        with Manager.launch(
            port=10430,
            application_path=self.logic_path
            ) as manager:
            self.__run(
            ouput_path=output_path, 
            measured_channels=measurable_channels,
            stage=stage, 
            manager=manager,
            sample_rate=stage.sample_rate, 
            device_id="F4241"
            )


    def run_stage(self, **kwargs):
        """
        Runs stage.

        If manager arguments is sent into function, measuring with manager will be started

        Parameters
        ----------
        stage : int, str
            Selects stage, either by index or stage name
        """
        if "to_run" in kwargs and "manager" in kwargs:
            to_run = kwargs["to_run"]
            manager = kwargs["manager"]
            self.__run_with_manager(to_run=to_run, manager=manager)

        else:
            to_run = kwargs["to_run"]
            self.__run_without_manager(to_run)

    def run_all(self):
        """
        Runs all stages.
        """
        with Manager.launch(
            port=10430,
            application_path=self.logic_path
        ) as manager:
            for i in range(len(self.stages)):
                self.run_stage(to_run=i, manager=manager)
