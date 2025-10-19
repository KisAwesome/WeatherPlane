import machine
import esc

import json
import servo
import time
import config


# try:
#   import plane_sensors
# except:
#   print('Unable to setup sensors')
#  raise
uart = machine.UART(
    config.RADIO_UART,
    tx=machine.Pin(config.RADIO_TX),
    rx=machine.Pin(config.RADIO_RX),
    baudrate=config.RADIO_BAUD,
    timeout=config.RADIO_TIMEOUT,
)

led = machine.Pin("LED", machine.Pin.OUT)


servo0 = servo.Servo(config.SERVO0)
servo1 = servo.Servo(config.SERVO1)
servo2 = servo.Servo(config.SERVO2)
servo3 = servo.Servo(config.SERVO3)
servo4 = servo.Servo(7)
servo5 = servo.Servo(8)
motor = esc.ESCController(machine.Pin(config.MOTOR))


machine.Pin(config.FLOATING_PIN, machine.Pin.OUT).value(1)


def main():
    try:
        while True:
            if not uart.any():
                time.sleep(0.01)
                continue
            g = uart.readline()

            if g is None:
                continue

            try:
                g = g.decode("utf8").strip()
                g = json.loads(g)
            except:
                uart.write("ERROR\n")
                continue

            if not g:
                print("Missing pkt")
                continue

            led.value(g[0])
            if len(g) > 5:
                servo0.write(g[1])
                servo1.write(g[2])
                servo2.write(g[3])
                servo3.write(g[4])
                servo4.write(g[5])
                servo5.write(g[6])
                motor.set_throttle(g[7])

            #  d = []
            #  for i in plane_sensors.sensors.read_all().values():
            #     if isinstance(i,str):
            #         d.append(i)
            #        continue
            #     d.append(round(i,3))
            uart.write(f"ACK\r\n")

    except KeyboardInterrupt as e:
        pass

    except Exception as e:
        print("Error occured in main loop")
        print(e)
        if config.DEBUG:
            raise e

        with open("errors.log", "a") as f:
            f.write(repr(e))
            f.write("  ")
            f.write(str(e))
            f.write("\n")
        main()


main()
