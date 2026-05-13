class Clock:
    _time = 0.0

    @classmethod
    def reset(cls):
        cls._time = 0.0

    @classmethod
    def get(cls) -> float:
        return cls._time

    @classmethod
    def set(cls, value: float):
        cls._time = float(value)
