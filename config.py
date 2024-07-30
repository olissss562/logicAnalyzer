from dataclasses import dataclass
from dataclasses_json import dataclass_json

@dataclass_json
@dataclass
class AnalyzerChannelAnalog:
    name: str
    analog_index: int
    threshold: list[float | None]

@dataclass_json
@dataclass
class AnalyzerChannelTrimmer:
    name: str
    analog_index: int

@dataclass_json
@dataclass
class AnalyzerChannelI2c:
    name: str
    sda: int
    scl: int

@dataclass_json
@dataclass
class AnalyzerStage:
    name: str
    duration: float
    channels: list[AnalyzerChannelAnalog | AnalyzerChannelI2c | AnalyzerChannelTrimmer]

@dataclass_json
@dataclass
class AnalyzerConfig:
    stages: list[AnalyzerStage]