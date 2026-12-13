# src/05_visualizations.py
# Confusion Matrix ve ROC eğrisi oluşturur
# ينشئ مصفوفة الالتباس ومنحنى ROC
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import (
    confusion_matrix, ConfusionMatrixDisplay, roc_curve, auc
)
from config import get_engine
from pathlib import Path


def visualize():
    BASE_DIR = Path(__file__).resolve().parent.parent
    engine = get_engine()

    print("📊 PostgreSQL'den tahmin sonuçları çekiliyor...")

    # En iyi modeli belirle / حدد أفضل موديل
    with engine.connect() as conn:
        from sqlalchemy import text
        best = conn.execute(text(
            "SELECT model_name FROM model_metrics "
            "ORDER BY f1_score DESC LIMIT 1"
        )).scalar()

    print(f"🏆 Görselleştirme için model: {best}")

    # Tahminleri DB'den çek / اسحب التنبؤات من DB
    query = text("""
        SELECT actual_churn, predicted_churn, churn_probability
        FROM churn_predictions
        WHERE model_name = :m
    """)
    preds = pd.read_sql(query, engine, params={"m": best})

    if preds.empty:
        print("❌ Bu model için tahmin bulunamadı")
        return

    print(f"✅ {len(preds)} tahmin çekildi")

    # Kategorik değerleri 0/1'e çevir / حوّل النصوص إلى 0/1
    mapping = {"yes": 1, "no": 0}
    y_test = (preds["actual_churn"].astype(str)
              .str.strip().str.lower().map(mapping))
    y_pred = (preds["predicted_churn"].astype(str)
              .str.strip().str.lower().map(mapping))
    y_prob = pd.to_numeric(preds["churn_probability"], errors="coerce")

    # Geçersiz kayıtları temizle / احذف القيم غير الصالحة
    valid = y_test.notna() & y_pred.notna() & y_prob.notna()
    y_test = y_test[valid].astype(int)
    y_pred = y_pred[valid].astype(int)
    y_prob = y_prob[valid]

    if len(y_test) == 0:
        print("❌ Geçerli veri yok")
        return

    # Çıktı klasörünü hazırla / جهّز مجلد الإخراج
    output_dir = BASE_DIR / "diagrams"
    output_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # 1) Confusion Matrix
    cm = confusion_matrix(y_test, y_pred, labels=[0, 1])
    ConfusionMatrixDisplay(
        confusion_matrix=cm,
        display_labels=["No Churn", "Churn"]
    ).plot(ax=axes[0], cmap="Blues")
    axes[0].set_title(f"Confusion Matrix - {best}")

    # 2) ROC Curve
    if y_test.nunique() == 2:
        fpr, tpr, _ = roc_curve(y_test, y_prob)
        roc_auc = auc(fpr, tpr)
        axes[1].plot(fpr, tpr, color="darkorange", lw=2,
                     label=f"ROC Curve (AUC = {roc_auc:.3f})")
        axes[1].plot([0, 1], [0, 1], color="navy", lw=1, linestyle="--")
        axes[1].set_xlabel("False Positive Rate")
        axes[1].set_ylabel("True Positive Rate")
        axes[1].set_title("ROC Curve")
        axes[1].legend(loc="lower right")
        print(f"📈 ROC-AUC: {roc_auc:.4f}")
    else:
        axes[1].text(0.5, 0.5, "ROC için iki sınıf gerekli",
                     ha="center", va="center")

    plt.tight_layout()

    # Kaydet / احفظ
    output_path = output_dir / "model_evaluation.png"
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    print(f"✅ Grafik kaydedildi: {output_path}")

    plt.show()


if __name__ == "__main__":
    visualize()