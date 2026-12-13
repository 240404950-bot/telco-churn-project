# src/03_save_predictions.py
# Model çıktılarını veritabanına kaydeder (iki yönlü akışın ikinci yarısı)
# يحفظ مخرجات النموذج في قاعدة البيانات (النصف الثاني من التدفق العكسي)
import pandas as pd
from config import get_engine
from sqlalchemy import text
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"


def save_predictions():
    engine = get_engine()

    # Önceki adımda kaydedilen sonuçları oku / اقرأ النتائج من الخطوة السابقة
    ids = pd.read_csv(MODEL_DIR / "test_ids.csv")["customer_id"]
    preds = pd.read_csv(MODEL_DIR / "predictions.csv")

    # En iyi modelin adını DB'den al / احصل على اسم أفضل موديل من DB
    with engine.connect() as conn:
        best = conn.execute(text(
            "SELECT model_name FROM model_metrics "
            "ORDER BY f1_score DESC LIMIT 1"
        )).scalar()

    results = pd.DataFrame({
        "customer_id":       ids.values,
        "actual_churn":      preds["actual"].map({0: "No", 1: "Yes"}).values,
        "predicted_churn":   preds["predicted"].map({0: "No", 1: "Yes"}).values,
        "churn_probability": preds["prob"].round(4).values,
        "model_name":        best,
    })

    # Aynı model için eski kayıtları sil (tekrarı önle) / احذف السجلات القديمة
    with engine.begin() as conn:
        conn.execute(
            text("DELETE FROM churn_predictions WHERE model_name=:m"),
            {"m": best}
        )

    # Yeni sonuçları yaz / اكتب النتائج الجديدة
    results.to_sql("churn_predictions", engine, if_exists="append", index=False)
    print(f"✅ {len(results)} tahmin churn_predictions tablosuna kaydedildi "
          f"(Model: {best})")

    # Çalışma kaydı / سجل التشغيل
    with engine.begin() as conn:
        conn.execute(
            text("INSERT INTO run_log(step, message) VALUES(:s, :m)"),
            {"s": "SAVE_PRED",
             "m": f"Inserted {len(results)} predictions"}
        )


if __name__ == "__main__":
    save_predictions()