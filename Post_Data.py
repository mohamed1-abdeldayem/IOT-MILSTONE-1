import requests
import time
import json
from datetime import datetime

# ===== CONFIG =====
API_KEY = "7b061973dd6b0c9aa655df498cfc70ac"
INTERVAL = 600  # كل 10 دقائق
API_ENDPOINT = "http://127.0.0.1:5000/solar_data"  # نقطة الـ API اللي هنبعتها
PLANT_KEY = "SOLAR_1"

# ===============================
# 1. بيانات المحطة (Static Metadata)
# ===============================
PLANT_INFO = {
    "plant_name": "Kureimat Solar Power Plant",
    "plant_id": "SOLAR_1",
    "country": "Egypt",
    "location": "Kureimat, Beni Suef",
    "latitude": 29.26,
    "longitude": 31.25,
    "elevation_m": 30,
    "technology": "Hybrid (Solar Thermal + Combined Cycle Gas)",
    "solar_tech_type": "Parabolic Trough (CSP)",
    "capacity_total_MW": 140,
    "capacity_solar_MW": 20,
    "capacity_gas_MW": 120,
    "solar_field_area_m2": 130000,
    "tilt_angle_deg": 29,
    "collector_type": "Parabolic mirrors with single-axis tracking",
    "storage_type": "No significant thermal storage",
    "grid_connection_voltage_kV": 220,
    "commissioning_year": 2011,
    "expected_lifetime_years": 25,
    "owner": "NREA (Egypt)",
    "partners": "Abengoa (Spain), Mitsubishi/JICA (Japan)",
    "funding_sources": "World Bank, GEF, JICA",
    "cooling_system": "Wet cooling",
    "land_area_km2": 1.5,
    "avg_solar_irradiance_Wm2": 2100,
    "avg_wind_speed_ms": 6.0,
    "maintenance_cycle_months": 6,
    "status": "Operational"
}

LAT, LON = PLANT_INFO["latitude"], PLANT_INFO["longitude"]

# ===============================
# 2. جلب بيانات الطقس
# ===============================
def fetch_weather(lat, lon):
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric"
        r = requests.get(url, timeout=10).json()
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        weather_data = {
            "datetime": current_time,
            "temp": float(r.get("main", {}).get("temp", 0)),
            "feels_like": float(r.get("main", {}).get("feels_like", 0)),
            "temp_min": float(r.get("main", {}).get("temp_min", 0)),
            "temp_max": float(r.get("main", {}).get("temp_max", 0)),
            "pressure": float(r.get("main", {}).get("pressure", 0)),
            "humidity": float(r.get("main", {}).get("humidity", 0)),
            "visibility": float(r.get("visibility", 0)),
            "wind_speed": float(r.get("wind", {}).get("speed", 0)),
            "wind_deg": float(r.get("wind", {}).get("deg", 0)),
            "wind_gust": float(r.get("wind", {}).get("gust", 0)),
            "clouds": float(r.get("clouds", {}).get("all", 0)),
            "weather_main": r.get("weather", [{}])[0].get("main", ""),
            "weather_desc": r.get("weather", [{}])[0].get("description", ""),
            "sunrise": float(r.get("sys", {}).get("sunrise", 0)),
            "sunset": float(r.get("sys", {}).get("sunset", 0)),
            "timezone": float(r.get("timezone", 0)),
            "base": r.get("base"),
            "coord_raw": r.get("coord")
        }

        return {**PLANT_INFO, **weather_data}

    except Exception as e:
        print(f"⚠️ خطأ أثناء جلب البيانات: {e}")
        return None

# ===============================
# 3. إرسال البيانات للـ API
# ===============================
def send_to_api(record):
    try:
        headers = {"Content-Type": "application/json"}
        response = requests.post(API_ENDPOINT, headers=headers, data=json.dumps(record))
        if response.status_code == 200:
            print("✅ تم إرسال البيانات للـ API بنجاح")
        else:
            print(f"⚠️ فشل إرسال البيانات للـ API، الحالة: {response.status_code}")
    except Exception as e:
        print(f"⚠️ خطأ أثناء الإرسال للـ API: {e}")

# ===============================
# 4. التشغيل المستمر
# ===============================
def continuous_stream():
    print(f"🌞 بدء إرسال بيانات {PLANT_INFO['plant_name']} إلى API كل {INTERVAL} ثانية...\n")
    while True:
        record = fetch_weather(LAT, LON)
        if record:
            send_to_api(record)
        print(f"⏳ في انتظار القراءة القادمة بعد {INTERVAL} ثانية...\n")
        time.sleep(INTERVAL)

# ===============================
# 5. التشغيل
# ===============================
if __name__ == "__main__":
    continuous_stream()
