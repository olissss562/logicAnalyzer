from utils.config import AnalysisConfig
from typing import List
from utils.analyzer import Analyzer
from utils.channel import NoGraph, WaitForSignal, ShowGraph, MultipleRecordings, Trimmer
import os
from pathlib import Path
from saleae.automation import Manager
from sys import exit
import psutil
import logging


class StageManager:
    def __init__(self, config: AnalysisConfig, output_path: str):
        self.stages = config.stages
        self.output_path = output_path
        logging.getLogger("saleae.automation.manager").setLevel(logging.ERROR)
        self.__check_if_logic_running()

    # killing other instances of logic soo that script doesn't crash when started
    @staticmethod
    def __check_if_logic_running():
        try:
            with Manager.connect(port=10430, connect_timeout_seconds=0.1) as m:
                with Manager.connect(port=10430) as m:
                    app_info = m.get_app_info()
                    pid = app_info.app_pid
                    to_kill = psutil.Process(pid=pid)
                    to_kill.terminate()
                    print("Other instances of Saleae logic software were killed.")
        except Exception as e:
            print(f"Could not kill other insances of logic {e}")
            exit()

    def __measurable_channels(self, stage) -> List[Trimmer | NoGraph | ShowGraph | WaitForSignal | MultipleRecordings]:
        """
        Converts config channels to MeasuredChannel types.
        Filters out channels without a name.

        Parameters
        ----------
        stage : AnalysisStage
            Defines measuring behaviour.
        """
        measurable_channels = []


        if stage.type is None:
            raise Exception(f"{stage.name} haven't got type.")

        match stage.type:
            case "no_graph":
                for channel in stage.channels:
                    measurable_channels.append(
                        NoGraph(
                            name=channel.name,
                            analog_index=channel.analog_index,
                            threshold=tuple(channel.threshold),
                            noise_bound=channel.noise
                        )
                    )

            case "show_graph":
                for channel in stage.channels:
                    measurable_channels.append(
                        ShowGraph(
                            channel.name,
                            channel.analog_index,
                            tuple(channel.threshold),
                            channel.noise
                        )
                    )

            case "wait_for_signal":
                for channel in stage.channels:
                    measurable_channels.append(
                        WaitForSignal(
                            channel.name,
                            channel.analog_index,
                            tuple(channel.threshold),
                            channel.noise
                        )
                    )

            case "multiple_recordings":
                for channel in stage.channels:
                    measurable_channels.append(
                        MultipleRecordings(
                            channel.name,
                            channel.analog_index,
                            tuple(channel.threshold),
                            channel.noise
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
                raise Exception(f"Invalid channel type {type(channel)}")

        return measurable_channels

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

        a = Analyzer(
            channels=measurable_channels, manager=manager, analyzer_device_id="F4241"
        )
        a.analyze(
            measure_seconds=stage.duration,
            show_graph=stage.show_graph,
            show_live_graph=stage.show_live_graph,
            output_path=output_path,
            key_interrupt=stage.key_interrupt,
            record_rep=stage.record_rep,
            data_filter=stage.data_filter,
        )

        a.write_data_to_txt(output_path)
        a.print_stats()

    def __run_without_manager(self, to_run):
        # used to run sinle stage measurments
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

        measurable_channels = self.__measurable_channels(stage.channels)

        with Manager.launch(port=10430) as manager:
            a = Analyzer(
                channels=measurable_channels,
                manager=manager,
                analyzer_device_id="F4241",
            )
            a.analyze(
                measure_seconds=stage.duration,
                show_graph=stage.show_graph,
                show_live_graph=stage.show_live_graph,
                output_path=output_path,
                key_interrupt=stage.key_interrupt,
                record_rep=stage.record_rep,
                data_filter=stage.data_filter,
            )
            a.write_data_to_txt(output_path)
            a.print_stats()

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
        with Manager.launch(port=10430) as manager:
            for i in range(len(self.stages)):
                self.run_stage(to_run=i, manager=manager)
