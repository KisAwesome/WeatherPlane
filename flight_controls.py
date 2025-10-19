TOLERANCE = 1e-2


class FlightSurface:
    def __init__(self, servo, servo_min=0, servo_max=180, rest_angle=90):
        self.s = servo
        self.servo_min = servo_min
        self.servo_max = servo_max
        self.rest_angle = rest_angle

    def map_to_degrees(self, joystick_value):
        if abs(joystick_value) < TOLERANCE:
            return self.rest_angle
        mapped_value = (joystick_value + 1) / 2 * (
            self.servo_max - self.servo_min
        ) + self.servo_min
        mapped_value = max(self.servo_min, min(self.servo_max, mapped_value))

        return int(mapped_value)

    def write(self, val):
        assert -1 <= val and val <= 1, "Input value out of range"
        self.s(self.map_to_degrees(val))


class Ailerons(FlightSurface):
    def __init__(self, servo1, servo2, servo_min=0, servo_max=180, rest_angle=90):
        self.servo_min = servo_min
        self.servo_max = servo_max
        self.rest_angle = rest_angle
        self.s1 = servo1
        self.s2 = servo2

    def write(self, val):
        assert -1 <= val and val <= 1, "Input value out of range"
        s1 = self.map_to_degrees(val)
        s2 = self.servo_max - s1
        if s1 == self.rest_angle:
            s2 = self.rest_angle

        self.s1(s1)
        self.s2(s2)


g = lambda x: print(x)
a = Ailerons(g, g, servo_max=160, servo_min=15)


a.write(0)
