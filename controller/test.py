import os
import pprint
import pygame
import serial
import time
import json


{
    "x": 0,
    "circle": 1,
    "square": 2,
    "triangle": 3,
    "share": 4,
    "PS": 5,
    "options": 6,
    "left_stick_click": 7,
    "right_stick_click": 8,
    "L1": 9,
    "R1": 10,
    "up_arrow": 11,
    "down_arrow": 12,
    "left_arrow": 13,
    "right_arrow": 14,
    "touchpad": 15,
}


class PS4Controller(object):
    controller = None
    axis_data = None
    button_data = None
    hat_data = None

    def init(self):
        pygame.init()
        pygame.joystick.init()
        self.controller = pygame.joystick.Joystick(0)
        self.controller.init()

    def update(self):
        """Listen for events to happen"""

        if not self.axis_data:
            self.axis_data = {}
            for i in range(self.controller.get_numaxes()):
                self.axis_data[i] = 0

        if not self.button_data:
            self.button_data = {}
            for i in range(self.controller.get_numbuttons()):
                self.button_data[i] = False

        if not self.hat_data:
            self.hat_data = {}
            for i in range(self.controller.get_numhats()):
                self.hat_data[i] = (0, 0)

        for event in pygame.event.get():
            if event.type == pygame.JOYAXISMOTION:
                self.axis_data[event.axis] = round(event.value, 2)
            elif event.type == pygame.JOYBUTTONDOWN:
                self.button_data[event.button] = True
            elif event.type == pygame.JOYBUTTONUP:
                self.button_data[event.button] = False
            elif event.type == pygame.JOYHATMOTION:
                self.hat_data[event.hat] = event.value

                # Insert your code on what you would like to happen for each event here!
                # In the current setup, I have the state simply printing out to the screen.


class Throttle:
    def __init__(self, interval=5):
        self.val = 0
        self.interval = interval
        self.min = 0
        self.max = 100
        self.up = 11
        self.down = 12

    def update(self, buttons):
        if buttons[self.up] and buttons[self.down]:
            return
        if buttons[self.up] is True:
            self.val += self.interval
            if self.val > self.max:
                self.val = self.max

        elif buttons[self.down] is True:
            self.val -= self.interval
            if self.val < self.min:
                self.val = self.min


class Clock:
    def __init__(self, min_delay):
        self.min_delay = min_delay
        self.last_tick = time.perf_counter()

    def tick(self):
        current_time = time.perf_counter()
        elapsed_time = current_time - self.last_tick

        if elapsed_time < self.min_delay:
            time.sleep(self.min_delay - elapsed_time)

        self.last_tick = time.perf_counter()


serial_port = "/dev/cu.usbmodem1401"
baud_rate = 38400

# Open the serial port
ser = serial.Serial(serial_port, baud_rate, timeout=1)


ps4 = PS4Controller()
ps4.init()
thr = Throttle(interval=10)
flaps = Throttle(interval=20)
flaps.up = 14
flaps.down = 13
flaps.val = 100

sent = 0
acks = 0
last_packet = None


TOLERANCE = 1e-2


class FlightSurface:
    def __init__(self, servo_min=0, servo_max=180, rest_angle=90):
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

    def map(self, val):
        assert -1 <= val and val <= 1, "Input value out of range"
        return self.map_to_degrees(val)


LAlieron = FlightSurface(servo_max=175, servo_min=25, rest_angle=76)
RAlieron = FlightSurface(servo_max=140, servo_min=30, rest_angle=90)

Elevator = FlightSurface(servo_max=120, rest_angle=90, servo_min=40)
Rudder = FlightSurface(servo_min=60, servo_max=140, rest_angle=110)
LFlap = FlightSurface(rest_angle=180 - 65, servo_min=65, servo_max=0)

RFlap = FlightSurface(servo_max=45, rest_angle=0)


last_packet = None
c = Clock(0.2)
try:
    while True:
        ps4.update()
        thr.update(ps4.button_data)
        flaps.update(ps4.button_data)

        if ps4.button_data[9] is True:
            thr.val = thr.min
        elif ps4.button_data[10] is True:
            thr.val = thr.max

        el_deg = Elevator.map(-ps4.axis_data[1])
        R_ali_deg = RAlieron.map(ps4.axis_data[0])
        L_ali_deg = LAlieron.map(ps4.axis_data[0])
        rudder_deg = Rudder.map(ps4.axis_data[2])
        pack = [
            0,
            rudder_deg,
            el_deg,
            L_ali_deg,
            # 65 * (flaps.val / 100),
            65,
            R_ali_deg,
            # 100 + (35 * ((flaps.val / 100))),
            100,
            thr.val,
        ]
        print(pack)

        g = json.dumps(pack).encode("utf-8")
        g += b"\n"

        t = time.perf_counter()
        ser.write(g)
        sent += 1
        f = ser.read_all()
        tt = round((time.perf_counter() - t) * 1000, 4)
        f = f.decode("utf8").strip()
        if "ACK" in f:
            acks += 1
        else:
            print(f"{f} {tt}ms")
        time.sleep(0.2)
        # c.tick()


except KeyboardInterrupt:
    pass

print()
print(f"sent: {sent}")
print(f"acks: {acks}")
print(f"dropped: {sent-acks}")
