# src/02_pull_and_train.py
# Veritabanından veri çeker, ön işler ve modeli eğitir
# يسحب البيانات من قاعدة البيانات، يعالجها، ويدرب النموذج
import pandas as pd
import numpy as np
from config import get_engine
from sqlalchemy import text
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    classification_report, roc_auc_score
)
import joblib
import os
from pathlib import Path

# Model kayıt dizini / مجلد حفظ النماذج
BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def pull():
    """
    Verileri PostgreSQL'den SQL sorgusu ile çeker.
    (Önemli: CSV değil, doğrudan veritabanından!)
    يسحب البيانات من PostgreSQL عبر SQL (مهم: من DB وليس CSV!)
    """
    engine = get_engine()
    query = """
        SELECT customer_id, gender, senior_citizen, partner, dependents, tenure,
               phone_service, multiple_lines, internet_service, online_security,
               online_backup, device_protection, tech_support, streaming_tv,
               streaming_movies, contract, paperless_billing, payment_method,
               monthly_charges, total_charges, churn
        FROM customers;
    """
    df = pd.read_sql(query, engine)
    print(f"📊 PostgreSQL'den {len(df)} satır çekildi")
    return df


def preprocess(df):
    """
    Temizleme + One-Hot Encoding (Ölçeklendirme bölmeden SONRA yapılacak).
    تنظيف + One-Hot (التطبيع بعد التقسيم فقط)
    """
    ids = df["customer_id"].copy()
    df = df.drop(columns=["customer_id"])
    df["churn"] = df["churn"].map({"No": 0, "Yes": 1})
    df_enc = pd.get_dummies(df, drop_first=True)
    return ids, df_enc


def train_and_evaluate():
    raw = pull()
    ids, encoded = preprocess(raw)

    X = encoded.drop(columns=["churn"])
    y = encoded["churn"]

    # 1) Önce bölme (stratify ile) / أولاً التقسيم مع stratify
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"🔀 Train: {len(X_train)} | Test: {len(X_test)}")
    print(f"   Sınıf dengesi (Train): {y_train.value_counts().to_dict()}")

    # 2) Ölçeklendirme SADECE Train üzerinde (Data Leakage önlemi)
    #    التطبيع على TRAIN فقط (منع تسرب البيانات)
    num_cols = ["tenure", "monthly_charges", "total_charges"]
    scaler = StandardScaler()
    X_train = X_train.copy()
    X_test = X_test.copy()
    X_train[num_cols] = scaler.fit_transform(X_train[num_cols])
    X_test[num_cols] = scaler.transform(X_test[num_cols])

    # 3) İki model eğit (class_weight='balanced' ile sınıf dengesizliği giderilir)
    #    تدريب نموذجين مع موازنة الفئات
    models = {
        "LogisticRegression": LogisticRegression(
            max_iter=2000, class_weight="balanced", random_state=42
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=200, class_weight="balanced",
            random_state=42, n_jobs=-1
        ),
    }

    results = {}
    for name, model in models.items():
        print(f"\n🚀 {name} eğitiliyor ...")
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:, 1]

        metrics = {
            "accuracy": accuracy_score(y_test, y_pred),
            "precision": precision_score(y_test, y_pred),
            "recall": recall_score(y_test, y_pred),
            "f1_score": f1_score(y_test, y_pred),
            "roc_auc": roc_auc_score(y_test, y_prob),
        }
        results[name] = {
            "model": model, "metrics": metrics,
            "y_test": y_test, "y_pred": y_pred, "y_prob": y_prob,
            "test_index": X_test.index,
        }
        print(f"   Accuracy : {metrics['accuracy']:.4f}")
        print(f"   Precision: {metrics['precision']:.4f}")
        print(f"   Recall   : {metrics['recall']:.4f}")
        print(f"   F1-Score : {metrics['f1_score']:.4f}")
        print(f"   ROC-AUC  : {metrics['roc_auc']:.4f}")
        print("\n" + classification_report(
            y_test, y_pred, target_names=["No Churn", "Churn"]
        ))

    # 4) En iyi modeli seç (F1-score'a göre) / اختر أفضل موديل بـ F1
    best_name = max(results, key=lambda k: results[k]["metrics"]["f1_score"])
    print(f"\n🏆 En iyi model: {best_name}")

    # 5) Modeli ve ön işleme araçlarını kaydet / احفظ النموذج والمعالجة
    joblib.dump(results[best_name]["model"], MODEL_DIR / "best_model.pkl")
    joblib.dump(scaler, MODEL_DIR / "scaler.pkl")
    joblib.dump(list(X.columns), MODEL_DIR / "feature_columns.pkl")
    joblib.dump(num_cols, MODEL_DIR / "num_cols.pkl")

    # 6) Geçici sonuçları kaydet / حفظ النتائج المؤقتة
    np.save(MODEL_DIR / "test_index.npy", results[best_name]["test_index"].values)
    pd.Series(
        ids.loc[results[best_name]["test_index"]].values
    ).to_csv(MODEL_DIR / "test_ids.csv", index=False, header=["customer_id"])

    pd.DataFrame({
        "actual": results[best_name]["y_test"].values,
        "predicted": results[best_name]["y_pred"],
        "prob": results[best_name]["y_prob"],
    }).to_csv(MODEL_DIR / "predictions.csv", index=False)

    # 7) Metrikleri DB'ye kaydet / حفظ المقاييس في قاعدة البيانات
    engine = get_engine()
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM model_metrics"))
        for name, r in results.items():
            m = r["metrics"]
            conn.execute(
                text("""
                    INSERT INTO model_metrics
                    (model_name, accuracy, precision, recall, f1_score)
                    VALUES (:n, :a, :p, :r, :f)
                """),
                {"n": name, "a": m["accuracy"], "p": m["precision"],
                 "r": m["recall"], "f": m["f1_score"]}
            )
        conn.execute(
            text("INSERT INTO run_log(step, message) VALUES(:s, :m)"),
            {"s": "TRAIN",
             "m": f"Best model: {best_name}, "
                  f"ROC-AUC={results[best_name]['metrics']['roc_auc']:.4f}"}
        )
    print("💾 Metrikler model_metrics tablosuna kaydedildi")


if __name__ == "__main__":
    train_and_evaluate()