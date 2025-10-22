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
    num_checkpoints: Optional[int] = None
    artifact_size: str = ""
    num_artifacts: Optional[int] = None
    hyperparameters: Dict[str, Any] = field(default_factory=dict, hash=False)
    metadata: Dict[str, Any] = field(default_factory=dict, hash=False)
    metric: Optional[float] = field(default=None, hash=False)

@dataclass(frozen=True)
class Experiment:
    name: str
    path: Path
    runs: List[Run] = field(default_factory=list, hash=False)
