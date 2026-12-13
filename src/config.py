# src/config.py
# Veritabanı yapılandırması / إعدادات قاعدة البيانات
from sqlalchemy import create_engine
import os

# ⚠️ Şifrenizi girin / أدخلي كلمة السر
DB_USER = "postgres"
DB_PASSWORD = "admin123"
DB_HOST = "localhost"
DB_PORT = 5432
DB_NAME = "churn_db"

DATABASE_URL = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

def get_engine():
    """SQLAlchemy motorunu döndürür / يعيد محرك SQLAlchemy"""
    return create_engine(DATABASE_URL, echo=False)

def test_connection():
    """Veritabanı bağlantısını test eder / يختبر الاتصال بقاعدة البيانات"""
    from sqlalchemy import text
    try:
        with get_engine().connect() as conn:
            conn.execute(text("SELECT 1"))
        print("✅ Veritabanı bağlantısı başarılı")
        return True
    except Exception as e:
        print("❌ Bağlantı başarısız:", e)
        return False

if __name__ == "__main__":
    test_connection()