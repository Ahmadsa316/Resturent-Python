from dataclasses import dataclass, field
from typing import Any

@dataclass(order=True)
class Event:
    time: float
    type: Any = field(compare=False)
