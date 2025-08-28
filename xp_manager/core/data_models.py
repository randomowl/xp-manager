from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Dict, Any, Optional

@dataclass
class Run:
    name: str
    path: Path
    status: str
    duration: str
    created: str
    checkpoint_info: str
    hyperparameters: Dict[str, Any] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)
    details_str: str = "" # To store the formatted details string for display

@dataclass
class Experiment:
    name: str
    path: Path
    runs: List[Run] = field(default_factory=list)
