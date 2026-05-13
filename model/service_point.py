from collections import deque
from framework.clock import Clock
from framework.event import Event

class ServicePoint:
    def __init__(self, generator, event_list, event_type):
        self.queue = deque()
        self.generator = generator
        self.event_list = event_list
        self.event_type = event_type
        self.reserved = False

    def add_queue(self, customer):
        self.queue.append(customer)

    def remove_queue(self):
        self.reserved = False
        return self.queue.popleft() if self.queue else None

    def begin_service(self):
        if not self.queue:
            return
        self.reserved = True
        service_time = self.generator.sample()
        self.event_list.add(Event(Clock.get() + service_time, self.event_type))

    def is_on_queue(self) -> bool:
        return bool(self.queue)

    def size(self) -> int:
        return len(self.queue)
