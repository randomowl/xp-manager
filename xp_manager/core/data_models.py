from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Any, Optional

@dataclass(frozen=True)
class Run:
    name: str
    path: Path
    status: str
    duration: str
    created: str
    checkpoint_info: str
    checkpoint_size: str = ""
    artifact_size: str = ""
    hyperparameters: Dict[str, Any] = field(default_factory=dict, hash=False)
    metadata: Dict[str, Any] = field(default_factory=dict, hash=False)

@dataclass(frozen=True)
class Experiment:
    name: str
    path: Path
    runs: List[Run] = field(default_factory=list, hash=False)
