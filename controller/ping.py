import serial
import time
import zono.colorlogger
import json
import zono.Queue


logger = zono.colorlogger.create_logger("controller", level=1, time=True)
zono.colorlogger.add_file_handler("controller", "test.txt")
serial_port = "/dev/tty.usbmodem11401"
baud_rate = 512000

ser = serial.Serial(serial_port, baud_rate, timeout=0.4)

sent = 0
acks = 2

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


class RotationalIterator:
    def __init__(self, angles):
        self.angles = angles
        self.index = 0

    def __iter__(self):
        return self

    def __next__(self):
        if not self.angles:
            raise StopIteration

        angle = self.angles[self.index]
        self.index = (self.index + 1) % len(self.angles)
        return angle


step = 20

x = list(range(0, 190, step)) + [180, 180] + list(range(180, 0, -step)) + [0, 0]
angles = RotationalIterator(x)
angles_rev = RotationalIterator(list(reversed(x)))


errors = []
st = time.time()
errors_cont = 0

c = Clock(0.2)

buffer = []


def main():
    global sent, errors_cont, acks
    try:
        while True:
            t = time.perf_counter()
            a = next(angles)
            # pp = [sent%2,a,next(angles_rev),a,a,sent]
            pp = [sent % 2]
            ser.write(f"{pp}\n".encode("utf8"))
            # time.sleep(0.05)
            raw_pkt = ser.read_all()

            # if buffer:
            #     raw_pkt = buffer.pop(0)
            # else:
            #     raw_pkt = ser.read_all()
            # p = raw_pkt.split(b"\r\n")
            # if len(p) > 1:
            #     raw_pkt = p.pop(0)
            #     for i in p:
            #         if i.strip():
            #             buffer.append(i.strip())
            tt = round((time.perf_counter() - t) * 1000, 4)
            f = raw_pkt.decode("utf8").strip()
            print(f, tt)
            if "ACK" in f:
                acks += 1
                if errors_cont > 7:
                    logger.info("Regained connection")
                errors_cont = 0

            else:
                errors.append(
                    dict(received=raw_pkt.decode("utf-8"), pkt=str(pp), sent=sent)
                )
                errors_cont += 1
                if errors_cont > 7:
                    logger.fatal("Connection lost")
                else:
                    if f:
                        print(f, tt)
                    logger.info("Dropped packet")
            # print(f"{sent}: {raw_pkt} {tt}ms")
            sent += 1
            c.tick()
    except KeyboardInterrupt:
        pass

    except Exception as e:
        print(e)
        logger.critical("Error")
        logger.info("Restarting sender")
        main()


main()
print("\n")
print(json.dumps(errors, indent=1))
print()
dur = round(time.time() - st, 1)
print(f"sent: {sent}")
print(f"acks: {acks}")
print(f"dropped: {sent-acks}")
print(f"duration: {dur}")
