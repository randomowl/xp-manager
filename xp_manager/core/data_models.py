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
    hyperparameters: Dict[str, Any] = field(default_factory=dict, hash=False)
    metadata: Dict[str, Any] = field(default_factory=dict, hash=False)
    details_str: str = "" # To store the formatted details string for display

@dataclass(frozen=True)
class Experiment:
    name: str
    path: Path
    runs: List[Run] = field(default_factory=list, hash=False)
