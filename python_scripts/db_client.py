import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="python_user",
    password="python_pass",
    database="vergiss_mein_nicht",
)

def insert_entrance_log(cursor):
    sql = "INSERT INTO entrance_log () VALUES ()"
    cursor.execute(sql)
    conn.commit()

def get_weather(cursor):
    sql = "SELECT * FROM weather ORDER BY created_at DESC LIMIT 1"
    cursor.execute(sql)
    return cursor.fetchone()


def get_bowl(cursor):
    sql = "SELECT * FROM storage_bowl ORDER BY created_at DESC LIMIT 1"
    cursor.execute(sql)
    return cursor.fetchone()

def get_setup(cursor):
    sql = "SELECT * FROM setup"
    cursor.execute(sql)
    return cursor.fetchone()

def insert_weight(weight, cursor):
    sql = "INSERT INTO storage_bowl (storage_bowl_weight) VALUE (%s)"
    cursor.execute(sql, (weight,))
    conn.commit()
    print(f"Inserted with the values of {weight}")

def insert_temp(temp, hum, cursor):
    sql = "INSERT INTO weather (temperature, humidity) VALUE (%s, %s)"
    cursor.execute(sql, (temp, hum))
    conn.commit()
    print(f"Inserted with the values of {temp} and {hum}")


def show_table(cursor):
    cursor.execute("SELECT * FROM weather;")
    print(f"{'ID':<3} {'Temp':<6} {'Humidity':<8} {'Time'}")
    print("-" * 35)
    for row in cursor.fetchall():
        row_id, temp, hum, dt = row
        dt_str = dt.strftime("%Y-%m-%d %H:%M:%S")
        print(f"{row_id:<3} {temp:<6} {hum:<8} {dt_str}")


def init_cursor():
    return conn.cursor()

def init_dict_cursor():
    return conn.cursor(dictionary=True)

cursor = init_cursor()

