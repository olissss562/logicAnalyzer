from dataclasses import dataclass
from dataclasses_json import dataclass_json

@dataclass_json
@dataclass
class AnalyzerChannelAnalog:
    name: str
    analog_index: int
    threshold: list[float | None]
    noise_threshold: float | None

@dataclass_json
@dataclass
class AnalyzerChannelTrimmer:
    name: str
    analog_index: int

@dataclass_json
@dataclass
class AnalyzerStage:
    name: str
    duration: float
    show_graph: bool
    show_live_graph: bool
    key_interrupt: bool | str
    record_rep: bool | int
    data_filter: float
    channels: list[AnalyzerChannelAnalog | AnalyzerChannelTrimmer]

@dataclass_json
@dataclass
class AnalyzerConfig:
    stages: list[AnalyzerStage]