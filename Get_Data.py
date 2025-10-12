import requests
import pandas as pd
from datetime import datetime, timedelta
import time
import os
import threading


class SolarDataMonitor:
    def __init__(self, api_url, output_csv, poll_interval=600, hf_interval=5):
        """
        مراقبة بيانات الطاقة الشمسية من API وتوليد قراءات واقعية كل بضع ثوانٍ.
        :param api_url: رابط الـ API
        :param output_csv: اسم ملف CSV للإخراج
        :param poll_interval: الفترة الزمنية بين قراءتين حقيقيتين من الـ API (بالثواني)
        :param hf_interval: الفترة بين النقاط المتولدة بالـ interpolation (بالثواني)
        """
        self.api_url = api_url
        self.output_csv = output_csv
        self.poll_interval = poll_interval
        self.hf_interval = hf_interval
        self.prev_data = None

    def fetch_data_from_api(self):
        """جلب أحدث البيانات من الـ API"""
        try:
            resp = requests.get(self.api_url, timeout=10)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            print(f"⚠️ API fetch error from {self.api_url}: {e}")
            return None

    def generate_hf_record(self, prev_data, curr_data, fraction):
        """
        إنشاء نقطة متوسطة (Interpolated Record)
        بين بيانات قديمة وجديدة بنسبة fraction (من 0 إلى 1)
        """
        record = {}
        numeric_keys = [k for k in prev_data if isinstance(prev_data[k], (int, float))]
        for key in prev_data:
            if key in numeric_keys:
                prev_val = prev_data[key]
                curr_val = curr_data[key]
                interpolated = prev_val + (curr_val - prev_val) * fraction
                jitter = interpolated * 0.002 * (0.5 - fraction)
                record[key] = round(interpolated + jitter, 4)
            else:
                record[key] = curr_data[key]
        return record

    def append_to_csv(self, record, header=False):
        """إضافة سجل جديد في CSV"""
        df = pd.DataFrame([record])
        df.to_csv(self.output_csv, index=False, mode="a", header=header)

    def run(self):
        """تشغيل المراقبة"""
        print(f"\n🚀 بدء المراقبة لـ API: {self.api_url}")

        # جلب أول record فعلي من الـ API
        self.prev_data = self.fetch_data_from_api()
        if not self.prev_data:
            raise Exception(f"❌ لا يوجد بيانات أولية من {self.api_url}")

        # إنشاء الملف بالعناوين
        if not os.path.exists(self.output_csv) or os.stat(self.output_csv).st_size == 0:
            first_row = dict(self.prev_data)
            first_row["datetime"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            first_row["source"] = "api"
            self.append_to_csv(first_row, header=True)
        else:
            print("📁 ملف CSV موجود مسبقاً — سيتم الإضافة عليه.")

        while True:
            start_time = datetime.now()

            # جلب record جديد من الـ API
            curr_data = self.fetch_data_from_api()
            if not curr_data:
                print(f"⚠️ لا توجد بيانات جديدة، إعادة المحاولة بعد {self.poll_interval} ثانية.")
                time.sleep(self.poll_interval)
                continue

            # 🔁 توليد نقاط بين القراءتين كل hf_interval ثانية
            for sec in range(0, self.poll_interval, self.hf_interval):
                fraction = sec / self.poll_interval
                hf_record = self.generate_hf_record(self.prev_data, curr_data, fraction)
                hf_record["datetime"] = (start_time + timedelta(seconds=sec)).strftime("%Y-%m-%d %H:%M:%S")
                hf_record["source"] = "generated"

                df = pd.DataFrame([hf_record])
                if not os.path.exists(self.output_csv) or os.stat(self.output_csv).st_size == 0:
                    df.to_csv(self.output_csv, index=False, mode="w")
                else:
                    df.to_csv(self.output_csv, index=False, mode="a", header=False)

                print(f"📈 سجل جديد عند {hf_record['datetime']}")
                time.sleep(self.hf_interval)

            # حفظ القراءة الجديدة كـ API record
            api_record = dict(curr_data)
            api_record["datetime"] = (start_time + timedelta(seconds=self.poll_interval)).strftime("%Y-%m-%d %H:%M:%S")
            api_record["source"] = "api"
            self.append_to_csv(api_record)

            print(f"✅ تم استلام record جديد من API عند {api_record['datetime']}")
            self.prev_data = curr_data


# ================================
# 🔹 التشغيل
# ================================
if __name__ == "__main__":
    monitor = SolarDataMonitor(
        api_url="http://127.0.0.1:5000/solar_data",
        output_csv="solar_data.csv",
        poll_interval=600,  # 10 دقائق
        hf_interval=5       # كل 5 ثواني
    )

    monitor.run()
