from dataclasses import dataclass, field
from dataclasses_json import dataclass_json

@dataclass_json
@dataclass
class Analog:
    """
    Measures analog data.

    Attributes:
        name (str): Name of the channel.
        analog_index (int): Index of the analog channel.
        threshold (list[float | None]): List containing lower and upper threshold values.
    """

    name: str
    analog_index: int
    threshold: tuple[float | None, float | None] | None = field(default=None)
    noise_bound: float | None = field(default=None)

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
    channels: list[Analog | Trimmer]
    duration: float | None = field(default=None)
    sample_rate: int | None = field(default=None)
    phrase: str | None = field(default=None)
    repeat_count: int | None = field(default=None)


@dataclass_json
@dataclass
class AnalysisConfig:
    """
    Represents the overall analysis configuration.

    Attributes:
        stages (list[AnalyzerStage]): List of measurement stages.
    """

    config_name: str
    default_output: str
    stages: list[AnalysisStage]
