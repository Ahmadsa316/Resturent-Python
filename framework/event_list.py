import heapq
from .event import Event

class EventList:
    def __init__(self):
        self._events: list[Event] = []

    def add(self, event: Event):
        heapq.heappush(self._events, event)

    def remove(self) -> Event:
        return heapq.heappop(self._events)

    def next_time(self) -> float:
        return self._events[0].time if self._events else float("inf")

    def has_events(self) -> bool:
        return bool(self._events)
