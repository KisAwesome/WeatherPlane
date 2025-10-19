import machine
import esc
import json
import servo
import plane_sensors

uart = machine.UART(1, tx=machine.Pin(4), rx=machine.Pin(5), baudrate=9600, timeout=30)

led = machine.Pin("LED", machine.Pin.OUT)


servo0 = servo.Servo(machine.Pin(0))
servo1 = servo.Servo(machine.Pin(1))
servo2 = servo.Servo(machine.Pin(2))
servo3 = servo.Servo(machine.Pin(3))
motor = esc.ESCController(machine.Pin(6))

servo0.write(0)
servo1.write(0)
servo2.write(0)
servo3.write(0)
motor.set_throttle(0)


machine.Pin(23, machine.Pin.OUT).value(1)


def main():
    try:
        while True:
            g = uart.readline()

            if g is None:
                continue
            plane_sensors.update()

            try:
                g = g.decode("utf8").strip()
                g = json.loads(g)
            except:
                uart.write("ERROR\n")
                continue

            if not g:
                print("Missing pkt")
                continue

            uart.write(f"ACK {plane_sensors.sensors.read_all()}\r\n")

            led.value(g[0])
            if len(g) > 5:
                servo0.write(g[1])
                servo1.write(g[2])
                servo2.write(g[3])
                servo3.write(g[4])
                motor.set_throttle(g[5])

    except KeyboardInterrupt as e:
        pass

    except None as e:
        print(e)
        with open("errors.log", "a") as f:
            f.write(repr(e))
            f.write("  ")
            f.write(str(e))
            f.write("\n")
        main()


main()
