import serial
import time
import db_client

# Settings
BLUETOOTH_PORT = "/dev/rfcomm1"
BAUDRATE = 9600
REQUEST_INTERVAL_MIN = 0.01

old_weight = 0

# Setup
bluetooth_serial = serial.Serial(BLUETOOTH_PORT, BAUDRATE, timeout=1)
cursor = db_client.init_cursor()
time.sleep(5)

print("Weight Sensor Active.")
while True:
    try:
        bluetooth_serial.write(b"GET\n")

        weight = bluetooth_serial.readline().decode("utf-8").strip()

        if weight:
            try:
                weight = float(weight)
                if abs(weight - old_weight) > 5:
                    time.sleep(10)
                    bluetooth_serial.write(b"GET\n")
                    time.sleep(1)

                    weight = bluetooth_serial.readline().decode("utf-8").strip()
                    weight = float(weight)

                    db_client.insert_weight(weight, cursor)
                old_weight = weight

            except ValueError:
                print("ERROR VALUE")
        else:
            a = 1

    except serial.SerialException as e:
        print(e)

    time.sleep(REQUEST_INTERVAL_MIN * 60)
