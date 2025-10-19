import time


class SensorManager:
    def __init__(self, sensor_config):
        self.sensors = {}
        self.sensor_data = {}

        for sensor_name, (read_func, window_size, cache_time) in sensor_config.items():
            self.sensors[sensor_name] = {"read_func": read_func, "window_size": window_size, "cache_time": cache_time}
            self.sensor_data[sensor_name] = {"values": [], "last_read_time": 0,"error":False}

    def _smooth_values(self, sensor_name, new_value):
        data = self.sensor_data[sensor_name]
        values = data["values"]
        window_size = self.sensors[sensor_name]["window_size"]

        values.append(new_value)
        if len(values) > window_size:
            values.pop(0)  # Keep only the last window_size values

        return sum(values) / len(values)
    
    def avrg(self,lst):
        if not lst:
            return 0
        return sum(lst)/len(lst)

    def read_sensor(self, sensor_name):
        current_time = time.time()
        last_read_time = self.sensor_data[sensor_name]["last_read_time"]
        cache_time = self.sensors[sensor_name]["cache_time"]
        if current_time - last_read_time >= cache_time:
            
            read_func = self.sensors[sensor_name]["read_func"]
            try:
                new_value = read_func()
            except Exception as e:
                print(f"Error reading {sensor_name}:", e)
                new_value = 'Error'

            if new_value != 'Error':
                smoothed_value = self._smooth_values(sensor_name, new_value)
                self.sensor_data[sensor_name]["last_read_time"] = current_time
                self.sensors[sensor_name]['error']=False
                return smoothed_value
            else:
                self.sensor_data[sensor_name]["last_read_time"] = current_time
                self.sensors[sensor_name]['error']=True
                return 'Error'
        else:
            if self.sensors[sensor_name]['error'] is True:
                return 'Error'
            
            return self.avrg(self.sensor_data[sensor_name]['values'])
    def read_all_sensors(self):
        sensor_values = {}
        for sensor_name in self.sensors:
            sensor_values[sensor_name] = self.read_sensor(sensor_name)
        return sensor_values
