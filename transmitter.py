from machine import Pin, UART
import time
import sys

uart = UART(1, tx=Pin(4), rx=Pin(5), baudrate=9600, timeout=150, rxbuf=0)
p = Pin("LED", Pin.OUT)


print(uart.read())
while True:
    inp = sys.stdin.readline().strip()
    if not inp:
        continue
    uart.write(inp + "\n")

    g = uart.readline()

    if g is None:
        print("Nothing recieved")
        continue
    g = g.strip()
    try:
        print(g.decode("utf8"), end="\r\n")
    except UnicodeError:
        print("Unicode decode error")
    p.toggle()
