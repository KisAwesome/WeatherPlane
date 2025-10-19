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
baud_rate = 9600

# Open the serial port
ser = serial.Serial(serial_port, baud_rate, timeout=1)


ps4 = PS4Controller()
ps4.init()
thr = Throttle(interval=5)
flaps = Throttle(interval=5)
flaps.up = 14
flaps.down = 13

sent = 0
acks = 0
last_packet = None


def map_joystick_to_servo(joystick_value):
    # Assuming joystick_value is in the range -1 to 1
    # Map it to the range 0 to 180 for servo
    servo_min = 0
    servo_max = 180

    # Scale and shift the joystick value
    mapped_value = (joystick_value + 1) / 2 * (servo_max - servo_min) + servo_min

    # Ensure the result is within the valid servo range
    mapped_value = max(servo_min, min(servo_max, mapped_value))

    return int(mapped_value)  # Convert to an integer if needed


last_packet = None
c = Clock(0.2)
try:
    while True:
        ps4.update()
        thr.update(ps4.button_data)

        if ps4.button_data[9] is True:
            thr.val = thr.min
        elif ps4.button_data[10] is True:
            thr.val = thr.max

        deg = map_joystick_to_servo(ps4.axis_data[0])
        deg1 = map_joystick_to_servo(ps4.axis_data[1])
        deg2 = 180 - deg

        deg3 = map_joystick_to_servo(ps4.axis_data[2])

        # g = json.dumps(dict(servo=t.val,led=ps4.button_data[0])).encode('utf-8')
        pack = [int(ps4.button_data[0]), 0, 0, 0, 0, thr.val]
        print(pack[-1], "Throttle %")
        # if pack == last_packet:
        #     continue
        # last_packet = pack[:]
        # pack.append(sent)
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
        print(f"{f} {tt}ms")
        time.sleep(0.226)
        # c.tick()


except KeyboardInterrupt:
    pass

print()
print(f"sent: {sent}")
print(f"acks: {acks}")
print(f"dropped: {sent-acks}")
