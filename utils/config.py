from dataclasses import dataclass
from dataclasses_json import dataclass_json
from pathlib import Path

@dataclass_json
@dataclass
class Analog:
    """
    Represents an analog channel configuration for the analyzer.

    Attributes:
        name (str): Name of the channel.
        analog_index (int): Index of the analog channel.
        threshold (list[float | None]): List containing lower and upper threshold values.
        noise_threshold (float | None): Noise threshold value for the channel.
    """
    name: str
    analog_index: int
    threshold: list[float | None]
    noise_threshold: float | None

@dataclass_json
@dataclass
class Trimmer:
    """
    Represents a trimmer channel configuration for the analyzer.
    Automatically repeats measuring until stopped.

    Attributes:
        name (str): Name of the channel.
        analog_index (int): Index of the analog channel.
    """
    name: str
    analog_index: int

@dataclass_json
@dataclass
class AnalysisStage:
    """
    Represents a measurement stage configuration.

    Attributes:
        name (str): Name of the stage.
        duration (float): Duration of the stage in seconds.
        show_graph (bool): Whether to show the result graph.
        show_live_graph (bool): Whether to show a live graph.
        key_interrupt (bool | str): Whether to wait for user input before the stage.
        record_rep (bool | int): Number of repetitions for recording.
        data_filter (float): Filter parameter for the data.
        channels (list): List of channels used in this stage.
    """
    name: str
    duration: float
    show_graph: bool
    show_live_graph: bool
    key_interrupt: bool | str
    record_rep: bool | int
    data_filter: float
    channels: list[Analog | Trimmer]

@dataclass_json
@dataclass
class AnalysisConfig:
    """
    Represents the overall analysis configuration.

    Attributes:
        stages (list[AnalyzerStage]): List of measurement stages.
    """
    stages: list[AnalysisStage]