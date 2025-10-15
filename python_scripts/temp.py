import serial
import time
import db_client

# Settings
BLUETOOTH_PORT = "/dev/rfcomm2"
BAUDRATE = 9600
REQUEST_INTERVAL_MIN = 5

# Setup
bluetooth_serial = serial.Serial(BLUETOOTH_PORT, BAUDRATE, timeout=1)
cursor = db_client.init_cursor()
time.sleep(5)

print("Temperature script started.")

while True:
    try:
        bluetooth_serial.write(b"GET\n")

        data = bluetooth_serial.readline().decode("utf-8").strip()

        if data:
            try:
                h_str, t_str = data.split(",")
                h = float(h_str)
                t = float(t_str)

                db_client.insert_temp(t, h, cursor)

            except SerialException:
                a = 1
        else:
            a = 2

    except serial.SerialException as e:
        a = 3

    time.sleep(REQUEST_INTERVAL_MIN * 60)
