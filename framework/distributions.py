import random

class Uniform:
    def __init__(self, minimum: float, maximum: float):
        self.minimum = minimum
        self.maximum = maximum

    def sample(self) -> float:
        if self.maximum <= self.minimum:
            return self.minimum
        return random.uniform(self.minimum, self.maximum)

class Negexp:
    def __init__(self, mean: float):
        self.mean = mean

    def sample(self) -> float:
        if self.mean <= 0:
            return 0.0
        return random.expovariate(1.0 / self.mean)
