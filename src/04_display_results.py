# src/04_display_results.py
# Veritabanından sonuçları okuyup terminalde gösterir
import pandas as pd
from config import get_engine


def display():
    engine = get_engine()

    print("\n" + "=" * 70)
    print("📊 MODEL PERFORMANS METRİKLERİ")
    print("=" * 70)
    metrics = pd.read_sql(
        "SELECT * FROM model_metrics ORDER BY f1_score DESC", engine
    )
    print(metrics.to_string(index=False))

    print("\n" + "=" * 70)
    print("🔥 TERK ETME OLASILIĞI EN YÜKSEK 15 MÜŞTERİ ")
    print("=" * 70)
    query = """
        SELECT c.customer_id, c.contract, c.monthly_charges,
               c.tenure, p.actual_churn, p.predicted_churn,
               p.churn_probability, p.model_name
        FROM churn_predictions p
        JOIN customers c ON c.customer_id = p.customer_id
        ORDER BY p.churn_probability DESC
        LIMIT 15;
    """
    top = pd.read_sql(query, engine)
    print(top.to_string(index=False))

    print("\n" + "=" * 70)
    print("📈 DURUM ÖZETİ")
    print("=" * 70)
    summary = pd.read_sql("""
        SELECT predicted_churn, COUNT(*) AS count,
               ROUND(AVG(churn_probability)::numeric, 3) AS avg_prob
        FROM churn_predictions
        GROUP BY predicted_churn;
    """, engine)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    display()