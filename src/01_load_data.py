# src/01_load_data.py
# CSV veri setini PostgreSQL'e yükler / يحمّل بيانات CSV إلى PostgreSQL
import pandas as pd
from config import get_engine
from sqlalchemy import text
from pathlib import Path

# Proje kök dizinini belirle / تحديد مسار المشروع الجذري
PROJECT_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_DIR / "data" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"

def load():
    engine = get_engine()

    # CSV dosyasını oku / قراءة ملف CSV
    df = pd.read_csv(CSV_PATH)
    print(f"📄 CSV'deki satır sayısı: {len(df)}")

    # Sütun adlarını tabloya uyacak şekilde yeniden adlandır / إعادة تسمية الأعمدة
    rename_map = {
        "customerID": "customer_id",
        "gender": "gender",
        "SeniorCitizen": "senior_citizen",
        "Partner": "partner",
        "Dependents": "dependents",
        "tenure": "tenure",
        "PhoneService": "phone_service",
        "MultipleLines": "multiple_lines",
        "InternetService": "internet_service",
        "OnlineSecurity": "online_security",
        "OnlineBackup": "online_backup",
        "DeviceProtection": "device_protection",
        "TechSupport": "tech_support",
        "StreamingTV": "streaming_tv",
        "StreamingMovies": "streaming_movies",
        "Contract": "contract",
        "PaperlessBilling": "paperless_billing",
        "PaymentMethod": "payment_method",
        "MonthlyCharges": "monthly_charges",
        "TotalCharges": "total_charges",
        "Churn": "churn"
    }
    df = df.rename(columns=rename_map)

    # TotalCharges sütununu temizle (boşluk değerleri var) / معالجة TotalCharges
    df["total_charges"] = pd.to_numeric(df["total_charges"], errors="coerce")
    median_total = df["total_charges"].median()
    df["total_charges"] = df["total_charges"].fillna(median_total)
    print(f"🔧 TotalCharges: boş değerler medyan {median_total:.2f} ile dolduruldu")

    # Eski verileri temizle (yeniden çalıştırma güvenliği) / حذف البيانات القديمة
    with engine.begin() as conn:
        conn.execute(text(
            "TRUNCATE churn_predictions, model_metrics, customers RESTART IDENTITY CASCADE"
        ))

    # DataFrame'i PostgreSQL'e yaz / كتابة البيانات إلى PostgreSQL
    df.to_sql("customers", engine, if_exists="append", index=False)
    print(f"✅ customers tablosuna {len(df)} satır eklendi")

    # Çalışma kaydı / سجل التشغيل
    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO run_log(step, message) VALUES(:s, :m)"),
            {"s": "LOAD", "m": f"Inserted {len(df)} rows into customers"}
        )

if __name__ == "__main__":
    load()