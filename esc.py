import machine

import                                                                                                                                                                                                                           kutils
import time

MAX = 2000
MIN = 1000
GRAD_STEP = 10


class ESCController:
    def __init__(self, esc_pin):
        self.esc_pin = machine.Pin(esc_pin)
        self.pwm = machine.PWM(self.esc_pin, freq=50)
        self.current = 0

        self.set_throttle(0)
        time.sleep(2)

    def grad_throttle(self, target):
        while self.current < target:
            self.current = min(target, self.current + GRAD_STEP)
            duty_cycle = int(MIN + (self.current / 100) * (MAX - MIN))
            self.pwm.duty_ns(int(duty_cycle) * 1000)
            time.sleep(0.02)

        self.current = target

    def set_throttle(self, throttle):
        throttle = max(0, min(throttle, 100))
        if throttle - self.current > 30:
            self.grad_throttle(throttle)
            return
        self.current = throttle
        duty_cycle = int(MIN + (throttle / 100) * (MAX - MIN))
        self.pwm.duty_ns(int(duty_cycle) * 1000)

    def calibrate(self):
        esc.pwm.duty_ns(MAX * 1000)
        input(":")
        esc.pwm.duty_ns(MIN * 1000)

    def disarm(self):
        self.set_throttle(0)
        self.pwm.deinit()


if __name__ == "__main__":
    esc = ESCController(esc_pin=0)

    while True:
        inp = input(">")
        if inp == "1":
            esc.set_throttle(100)
        elif "s" in inp:
            esc.set_throttle(int(inp.replace("s", "")))

        else:
            esc.set_throttle(0)
