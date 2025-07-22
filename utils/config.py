from dataclasses import dataclass
from dataclasses_json import dataclass_json
from typing import Tuple


@dataclass_json
@dataclass
class ShowGraph:
    """
    Shows graph after analog measuring.

    Attributes:
        name (str): Name of the channel.
        analog_index (int): Index of the analog channel.
        threshold (list[float | None]): List containing lower and upper threshold values.
    """

    name: str
    analog_index: int
    threshold: Tuple[float | None]


@dataclass_json
@dataclass
class WaitForSignal:
    """
    Waits for terminal signal to start measuring.

    Attributes:
        name (str): Name of the channel.
        analog_index (int): Index of the analog channel.
        threshold (list[float | None]): List containing lower and upper threshold values.
    """

    name: str
    analog_index: int
    threshold: Tuple[float | None]


@dataclass_json
@dataclass
class NoGraph:
    """
    Does not show graph after recording.

    Attributes:
        name (str): Name of the channel.
        analog_index (int): Index of the analog channel.
        threshold (list[float | None]): List containing lower and upper threshold values.
    """

    name: str
    analog_index: int
    threshold: Tuple[float | None]


@dataclass_json
@dataclass
class MultipleShowGraph:
    """
    Does multiple recording depending on how many where setted. After each recording shows graph.

    Attributes:
        name (str): Name of the channel.
        analog_index (int): Index of the analog channel.
        threshold (list[float | None]): List containing lower and upper threshold values.
    """

    name: str
    analog_index: int
    threshold: Tuple[float | None]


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
        type (str): Defines which analyzer is used.
        duration (float): Duration of the stage in seconds.
        phrase (str): WaitForSignal parameter.
        repeat_count (int): MultipleShowGraph parametr.
        channels (list): List of channels used in this stage.
    """

    name: str
    type: str
    duration: float | None
    phrase: str | None
    repeat_count: int | None
    channels: list[NoGraph | ShowGraph | WaitForSignal | MultipleShowGraph | Trimmer]


@dataclass_json
@dataclass
class AnalysisConfig:
    """
    Represents the overall analysis configuration.

    Attributes:
        stages (list[AnalyzerStage]): List of measurement stages.
    """

    stages: list[AnalysisStage]
