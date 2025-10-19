import time


class Clock:
    def __init__(self, min_delay):
        self.min_delay = min_delay
        self.last_tick = 0

    def tick(self):
        current_time = time.perf_counter()
        elapsed_time = current_time - self.last_tick

        if elapsed_time < self.min_delay:
            time.sleep(self.min_delay - elapsed_time)

        self.last_tick = time.perf_counter()


class Queue(list):
    def __init__(self, limit=None):
        self.limit = limit
        super().__init__()  # Initialize the list

    def append(self, el):
        if self.limit:
            if len(self) >= self.limit:
                self.pop(0)
        super().append(el)


class ValueSmoother(Queue):
    def __init__(self, window_size):
        super().__init__(limit=window_size)  # Pass the window_size as the limit
        self.window_size = window_size
        self.add = self.append

    @property
    def value(self):
        return sum(self) / len(self)


class SmoothedSensor(ValueSmoother):
    def __init__(self, updater, window_size):
        self.updater = updater
        super().__init__(window_size)

    def update(self):
        self.add(self.updater())


class Sensors:
    def __init__(self, **kwargs):
        self.sensors = {name: sensor for name, sensor in kwargs.items()}
        self.update()

    def update(self):
        for sensor in self.sensors.values():
            sensor.update()

    def __getattr__(self, name):
        return getattr(self.sensors.get(name, None), "value", None)

    def read_all(self, order=None):
        if order:
            raise NotImplementedError()
        return [sensor.value for sensor in self.sensors.values()]


def test():
    return 5


temp = SmoothedSensor(test, 5)


s = Sensors(temp=temp)

print(s.read_all())
