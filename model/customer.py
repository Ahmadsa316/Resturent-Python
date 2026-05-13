from dataclasses import dataclass, field
from .types import ServiceType
from framework.clock import Clock

_next_id = 1

def reset_customer_ids():
    global _next_id
    _next_id = 1

@dataclass
class Customer:
    is_eat_in: bool
    service_type: ServiceType
    id: int = field(init=False)
    arrival_time: float = field(init=False)
    removal_time: float = 0.0

    def __post_init__(self):
        global _next_id
        self.id = _next_id
        _next_id += 1
        self.arrival_time = Clock.get()

    @property
    def stay_time(self) -> float:
        return self.removal_time - self.arrival_time
