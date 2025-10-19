import machine
import esc
import json
import servo
import sensors

# import pressure

uart = machine.UART(1, tx=machine.Pin(4), rx=machine.Pin(5), baudrate=9600, timeout=30)

led = machine.Pin("LED", machine.Pin.OUT)


temp_adc = machine.ADC(4)
bat_adc = machine.ADC(26)

# sea_level_pressure = 101994.3


def read_temp():
    adc_value = temp_adc.read_u16()
    volt = (3.3 / 65535) * adc_value
    temperature = 27 - (volt - 0.706) / 0.001721
    return round(temperature, 1)


def read_bat_voltage():
    return round((bat_adc.read_u16() / 65535) * 3.35 * 5.018, 2)


i2c = machine.I2C(0, scl=machine.Pin(21), sda=machine.Pin(20))
bmp = pressure.BMP280(i2c)


# @sensors.sensor_cache(2.1)
# def bmp_temp():
#     return bmp.temperature


# @sensors.sensor_cache(2.1)
# def bmp_pressure():
#     return bmp.pressure


# def get_altitude():
#     return round(44330.0 * (1.0 - (bmp_pressure() / sea_level_pressure) ** 0.1903), 1)


plane_sensors = sensors.Sensors.from_sensor_dict(
    5,
    onboard_temp=read_temp,
    bat_voltage=read_bat_voltage,
    # bmp_temp=bmp_temp,
    # bmp_pressure=bmp_pressure,
    # altitude=get_altitude,
)

servo0 = servo.Servo(machine.Pin(0))
servo1 = servo.Servo(machine.Pin(1))
servo2 = servo.Servo(machine.Pin(2))
servo3 = servo.Servo(machine.Pin(3))
motor = esc.ESCController(machine.Pin(4))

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

            print(g)
            if not g:
                print("Missing pkt")
                continue

            uart.write(f"ACK {plane_sensors.read_all()}\n")

            led.value(g[0])
            if len(g) > 5:
                servo0.write(g[1])
                servo1.write(g[2])
                servo2.write(g[3])
                servo3.write(g[4])
                motor.set_throttle(g[5])

    except None as e:
        print(e)
        with open("errors.log", "a") as f:
            f.write(repr(e))
            f.write("  ")
            f.write(str(e))
            f.write("\n")
        main()


main()
