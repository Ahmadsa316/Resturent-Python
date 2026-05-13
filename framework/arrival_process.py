from .clock import Clock
from .event import Event

class ArrivalProcess:
    def __init__(self, generator, event_list, event_type):
        self.generator = generator
        self.event_list = event_list
        self.event_type = event_type

    def generate_next_event(self):
        self.event_list.add(Event(Clock.get() + self.generator.sample(), self.event_type))
