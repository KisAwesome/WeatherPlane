import humidity
import machine
import time
import pressure
import sensors
import attitude




gy = attitude.AttitudeSensor(12,13,pitch_calib=-1,roll_calib=4)   
dht22 = humidity.HumiditySensor(16)
bmp = pressure.BMP280(machine.I2C(1, scl=machine.Pin(15), sda=machine.Pin(14)))


bat_adc = machine.ADC(26)
def read_bat_voltage():
    return round((bat_adc.read_u16() / 65535) * 3.35 * 5.018, 2)




sensors_conf = dict(
    dht_temp =(dht22.temperature,5,2),
    humidity =(dht22.humidity,5,2),
    bmp_temp=(bmp.temperature,5,2),
    pressure = (bmp.pressure,10,2),
    roll= (gy.read_roll,2,0.2),
    pitch =(gy.read_pitch,2,0.2),
    bat_voltage=(read_bat_voltage,10,2)

    )
sensors = sensors.SensorManager(sensors_conf)

