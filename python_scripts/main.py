import serial
import time
import mysql.connector
import db_client

PORT = "/dev/ttyACM0"   # change if needed
BAUD = 9600

ser = serial.Serial(PORT, BAUD, timeout=1)
time.sleep(2)



cursor = db_client.init_dict_cursor()
setup_raw_data = db_client.get_setup(cursor)
default_distance = setup_raw_data["default_distance"]
jacket_trigger_temperature = setup_raw_data["jacket_trigger_temperature"]
rain_jacket_trigger_humidity = setup_raw_data["rain_jacket_trigger_humidity"]
resting_weight = setup_raw_data["resting_weight"]



def display(string_):
    #seperate lines by ;
    ser.write((string_ + "\n").encode("utf-8"))

def buzz():
    ser.write("*".encode("utf-8"))

def pause():
    ser.write("$".encode("utf-8"))

def read_serial():
    """Read incoming data (distance) from Arduino."""
    while True:
        try:
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if line.startswith("DIST:"):
                try:
                        dist = float(line.split(":")[1])
                        latest = db_client.get_bowl(cursor)
                        latest2 = db_client.get_weather(cursor)
                        if latest["storage_bowl_weight"] >= resting_weight:
                            dis_str = "[KO] Items"
                        else:
                            dis_str = "[OK] Items"
                        display(dis_str)
                        if dist <= 60:
                            if "KO" in dis_str:
                                buzz()
                                pause()

                            db_client.insert_entrance_log(cursor)

                        if float(latest2["temperature"]) <=  jacket_trigger_temperature:
                                dis_str = dis_str + ";Jacket recommended"
                        if float(latest2["humidity"]) <=  rain_jacket_trigger_humidity:
                                dis_str = dis_str + ";Umbrella recommended"


                except ValueError:
                    pass
        except serial.SerialException:
            break


read_serial()
ser.close()
