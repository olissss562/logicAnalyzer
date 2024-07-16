from dataclasses import dataclass
from dataclasses_json import dataclass_json

@dataclass_json
@dataclass
class AnalyzerChannel:
    name: str
    index: int
    threshold: list[float | None]

@dataclass_json
@dataclass
class AnalyzerStage:
    name: str
    channels: list[AnalyzerChannel]

@dataclass_json
@dataclass
class AnalyzerConfig:
    stages: list[AnalyzerStage]