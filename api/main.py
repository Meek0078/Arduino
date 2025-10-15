import os
from datetime import date, datetime, timedelta, time
from typing import Optional, List, Dict, Any
import math

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

import pymysql
from pymysql.cursors import DictCursor

# --------- Load env ----------

load_dotenv()
PORT = int(os.getenv("PORT", "8000"))

DB_CONFIG = {
	"host": os.getenv("DB_HOST", "127.0.0.1"),
	"port": int(os.getenv("DB_PORT", "3306")),
	"user": os.getenv("DB_USER"),
	"password": os.getenv("DB_PASSWORD"),
	"database": os.getenv("DB_NAME"),
}

# --------- App setup ----------

app = FastAPI(title="Dashboard API", version="1.0.0")

origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()]
if origins:
	app.add_middleware(
		CORSMiddleware,
		allow_origins=origins,
		allow_methods=["*"],
		allow_headers=["*"],
	)

# --------- DB Connection ----------

def get_conn():
	# autocommit=True so reads don’t need explicit commit/rollback
	return pymysql.connect(
		host=DB_CONFIG["host"],
		port=DB_CONFIG["port"],
		user=DB_CONFIG["user"],
		password=DB_CONFIG["password"],
		database=DB_CONFIG["database"],
		cursorclass=DictCursor,
		autocommit=True,
		charset="utf8mb4"
	)

def query_one(sql: str):
	with get_conn() as conn:
		with conn.cursor() as cur:
			cur.execute(sql)
			return cur.fetchone() or {}

def query_one(sql: str, params: tuple = ()):
	with get_conn() as conn:
		with conn.cursor() as cur:
			cur.execute(sql, params)
			return cur.fetchone() or {}

def query_all(sql: str, params: tuple = ()):
	with get_conn() as conn:
		with conn.cursor() as cur:
			cur.execute(sql, params)
			return cur.fetchall() or []

# --------- API calls ----------

# --------- Health ----------

@app.get("/api/health")
def health():
	try:
		row = query_one("SELECT 1 AS ok")
		return {"status": "ok", "db": row.get("ok", 0) == 1}
	except Exception as e:
		return JSONResponse(status_code=500, content={"status": "error", "error": str(e)})

# --------- Helper Functions ---------

def temperature_average(from_datetime: datetime, to_datetime: datetime):
	if from_datetime > to_datetime:
		raise HTTPException(status_code=400, detail="[temperature_average]'from' must be <= 'to'")

	sql = "SELECT AVG(temperature) AS avg_temp FROM weather WHERE created_at >= %s AND created_at < %s;"

	row = query_one(sql, (from_datetime, to_datetime))

	if row is None:
		return 0

	return row.get("avg_temp")

def humidity_average(from_datetime: datetime, to_datetime: datetime):
	if from_datetime > to_datetime:
		raise HTTPException(status_code=400, detail="[humidity_average]'from' must be <= 'to'")

	sql = "SELECT AVG(humidity) AS avg_humi FROM weather WHERE created_at >= %s AND created_at < %s;"

	row = query_one(sql, (from_datetime, to_datetime))

	if row is None:
		return 0

	return row.get("avg_humi")

def count_house_left(from_datetime: datetime, to_datetime: datetime):
	if from_datetime > to_datetime:
		raise HTTPException(status_code=400, detail="[count_house_left]'from' must be <= 'to'")

	sql = "SELECT COUNT(*) as entrance_log_count FROM entrance_log WHERE created_at >= %s AND created_at < %s;"

	row = query_one(sql, (from_datetime, to_datetime))

	if row is None:
		return 0

	return row.get("entrance_log_count")

def count_bowl_interactions(from_datetime: datetime, to_datetime: datetime):
	if from_datetime > to_datetime:
		raise HTTPException(status_code=400, detail="[count_bowl_interactions]'from' must be <= 'to'")

	sql = "SELECT COUNT(*) AS storage_bowl_count FROM storage_bowl WHERE created_at >= %s AND created_at < %s;"

	row = query_one(sql, (from_datetime, to_datetime))

	if row is None:
		return 0

	return row.get("storage_bowl_count")

def jacket_needed(from_datetime: datetime, to_datetime: datetime):
	if from_datetime > to_datetime:
		raise HTTPException(status_code=400, detail="[jacket_needed]'from' must be <= 'to'")

	average_temperature = temperature_average(from_datetime, to_datetime)
	average_humidity = humidity_average(from_datetime, to_datetime)

	sql = "SELECT jacket_trigger_temperature, rain_jacket_trigger_humidity FROM setup WHERE primary_key=1;"

	row = query_one(sql)

	if row is None:
		return False

	if (not isinstance(average_temperature, float)) or (not isinstance(average_humidity, float)):
		return False

	return (average_temperature < row.get("jacket_trigger_temperature")) or (average_humidity >= row.get("rain_jacket_trigger_humidity"))

# --------- JSON Export for KW ---------

def iso_week_range(year: int, week: int):
	"""
	Returns naive datetimes in local (naive) time: start inclusive, end exclusive.
	Monday 00:00:00 to next Monday 00:00:00.
	"""
	start_date = date.fromisocalendar(year, week, 1)  # Monday of ISO week
	start = datetime.combine(start_date, time.min)    # 00:00:00
	end = start + timedelta(days=7)                   # next Monday 00:00:00
	return start, end

def create_day_stats_list(year: int, week: int):
	start, end = iso_week_range(year, week)
	days_list = []

	for i in range(1, 8):
		day_start = start + timedelta(days=(i-1))
		day_end = day_start + timedelta(days=1)

		count_house_left_local = count_house_left(day_start, day_end)
		if count_house_left_local == 0:
			forget_rate = 0
		else:
			forget_rate = 1 - (count_bowl_interactions(day_start, day_end) / count_house_left_local)

		days_list.append({
			"house_left_count": count_house_left_local,
			"weather": {
				"0-8h_temperature": temperature_average(day_start, (day_start + timedelta(hours=8))),
				"0-8h_humidity": humidity_average(day_start, (day_start + timedelta(hours=8))),
				"0-8h_jacket_needed": jacket_needed(day_start, (day_start + timedelta(hours=8))),
				"8-16h_temperature": temperature_average((day_start + timedelta(hours=8)), (day_start + timedelta(hours=16))),
				"8-16h_humidity": humidity_average((day_start + timedelta(hours=8)), (day_start + timedelta(hours=16))),
				"8-26h_jacket_needed": jacket_needed((day_start + timedelta(hours=8)), (day_start + timedelta(hours=16))),
				"16-24h_temperature": temperature_average((day_start + timedelta(hours=16)), day_end),
				"16-24h_humidity": humidity_average((day_start + timedelta(hours=16)), day_end),
				"16-24h_jacket_needed": jacket_needed((day_start + timedelta(hours=16)), day_end)
			},
			"item_stats": {
				"taken": math.ceil(count_bowl_interactions(day_start, day_end) / 2),
				"forgotten": math.ceil((count_house_left(day_start, day_end) - count_bowl_interactions(day_start, day_end)) / 2),
				"forget_rate": forget_rate
			}
		})

	return days_list

@app.get("/api/weekly-stats")
def export_json(
	year: int = Query(..., alias="y"),
	week: int = Query(..., alias="w")
):
	start, end = iso_week_range(year, week)

	day_list = create_day_stats_list(year, week)

	count_house_left_local = count_house_left(start, end)
	if count_house_left_local == 0:
		forget_rate = 0
	else:
		forget_rate = 1 - count_bowl_interactions(start, end) / count_house_left_local

	return {
		"totals": {
			"house_left": math.ceil(count_house_left_local / 2),
			"forget_rate": forget_rate,
			"average_temperature": temperature_average(start, end),
			"average_humidity": humidity_average(start, end)
		},
		"week_days": {
			"monday": day_list[0],
			"tuesday": day_list[1],
			"wednesday": day_list[2],
			"thursday": day_list[3],
			"friday": day_list[4],
			"saturday": day_list[5],
			"sunday": day_list[6]
		}
	}
