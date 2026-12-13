# streamlit_app.py
# Telco Churn — Basit ve Anlaşılır Kontrol Paneli
# لوحة تحكم بسيطة وواضحة لعرض النتائج

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from sqlalchemy import text
from config import get_engine

# ============================================================
# SAYFA AYARLARI / إعدادات الصفحة
# ============================================================
st.set_page_config(
    page_title="Telco Churn Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Telco Customer Churn — Proje Sonuçları")
st.markdown("**Veritabanı + Makine Öğrenmesi Entegrasyonu**")
st.markdown("---")

# Veritabanı bağlantısı / الاتصال بقاعدة البيانات
engine = get_engine()


# ============================================================
# BÖLÜM 1: MODEL PERFORMANSI / أداء الموديلات
# ============================================================
st.header("1️⃣ Model Performansı")

st.markdown("""
İki farklı makine öğrenmesi algoritması karşılaştırıldı:
**Logistic Regression** ve **Random Forest**.
""")

metrics = pd.read_sql(
    "SELECT model_name, accuracy, precision, recall, f1_score "
    "FROM model_metrics ORDER BY f1_score DESC",
    engine
)

# Sütun isimlerini Türkçe göster / أسماء أعمدة بالتركي
metrics_display = metrics.copy()
metrics_display.columns = [
    "Model", "Doğruluk", "Kesinlik", "Geri Çağırma", "F1-Skoru"
]

# Yuvarlama / تقريب
for col in ["Doğruluk", "Kesinlik", "Geri Çağırma", "F1-Skoru"]:
    metrics_display[col] = metrics_display[col].round(4)

st.dataframe(metrics_display, use_container_width=True, hide_index=True)

# En iyi modeli vurgula / أبرز أفضل موديل
best_model = metrics.iloc[0]["model_name"]
best_f1 = metrics.iloc[0]["f1_score"]

st.success(
    f"🏆 **En iyi model: {best_model}** "
    f"(F1-Skoru = {best_f1:.4f})"
)

st.markdown("---")


# ============================================================
# BÖLÜM 2: VERİTABANI ÖZETİ / ملخص قاعدة البيانات
# ============================================================
st.header("2️⃣ Veritabanı Özeti")

col1, col2, col3, col4 = st.columns(4)

# Sayıları DB'den çek / اسحب الأعداد من قاعدة البيانات
total_customers = pd.read_sql(
    "SELECT COUNT(*) AS n FROM customers", engine
).iloc[0]["n"]

total_predictions = pd.read_sql(
    "SELECT COUNT(*) AS n FROM churn_predictions", engine
).iloc[0]["n"]

n_models = pd.read_sql(
    "SELECT COUNT(*) AS n FROM model_metrics", engine
).iloc[0]["n"]

with col1:
    st.metric("👥 Toplam Müşteri", f"{total_customers:,}")
with col2:
    st.metric("🔮 Toplam Tahmin", f"{total_predictions:,}")
with col3:
    st.metric("🤖 Eğitilen Model", n_models)
with col4:
    st.metric("🗄️ Veritabanı", "PostgreSQL")

st.markdown("---")


# ============================================================
# BÖLÜM 3: CHURN DAĞILIMI / توزيع التنبؤات
# ============================================================
st.header("3️⃣ Tahmin Edilen Churn Dağılımı")

dist = pd.read_sql("""
    SELECT predicted_churn, COUNT(*) AS count
    FROM churn_predictions
    GROUP BY predicted_churn
    ORDER BY predicted_churn;
""", engine)

# Türkçeleştir / ترجمة
label_map = {"No": "Kalacak (No)", "Yes": "Ayrılacak (Yes)"}
dist["Durum"] = dist["predicted_churn"].map(label_map)
dist["Müşteri Sayısı"] = dist["count"]

col_a, col_b = st.columns([1, 1])

with col_a:
    st.markdown("**Dağılım Tablosu:**")
    st.dataframe(
        dist[["Durum", "Müşteri Sayısı"]],
        use_container_width=True,
        hide_index=True
    )

with col_b:
    fig, ax = plt.subplots(figsize=(6, 4))
    colors = ["#2ecc71" if x == "No" else "#e74c3c" for x in dist["predicted_churn"]]
    ax.bar(dist["Durum"], dist["Müşteri Sayısı"], color=colors)
    ax.set_ylabel("Müşteri Sayısı")
    ax.set_title("Tahmin Sonuçları")
    st.pyplot(fig)

st.markdown("---")


# ============================================================
# BÖLÜM 4: EN RİSKLİ MÜŞTERİLER / أعلى العملاء خطراً
# ============================================================
st.header("4️⃣ En Yüksek Riskli 15 Müşteri")

st.markdown("""
Bu müşteriler, modelin **ayrılma olasılığı en yüksek** olarak tahmin ettiği kişilerdir.
Şirket bu müşterilere özel kampanya yaparak onları elde tutabilir.
""")

top = pd.read_sql("""
    SELECT
        c.customer_id,
        c.contract,
        c.tenure,
        c.monthly_charges,
        p.churn_probability
    FROM churn_predictions p
    JOIN customers c ON c.customer_id = p.customer_id
    ORDER BY p.churn_probability DESC
    LIMIT 15;
""", engine)

# Sütun isimlerini Türkçe yap / أعمدة بالتركي
top.columns = [
    "Müşteri ID",
    "Sözleşme Tipi",
    "Kullanım Süresi (ay)",
    "Aylık Ücret (₺)",
    "Ayrılma Olasılığı"
]

# Olasılığı yüzdeye çevir / تحويل الاحتمال إلى نسبة مئوية
top["Ayrılma Olasılığı"] = (top["Ayrılma Olasılığı"] * 100).round(1)
top["Ayrılma Olasılığı"] = top["Ayrılma Olasılığı"].astype(str) + " %"

st.dataframe(top, use_container_width=True, hide_index=True)

st.markdown("---")


# ============================================================
# BÖLÜM 5: SÖZLEŞME TİPİNE GÖRE ANALİZ
# ============================================================
st.header("5️⃣ Sözleşme Tipine Göre Ayrılma Oranı")

contract_analysis = pd.read_sql("""
    SELECT
        c.contract,
        COUNT(*) AS total,
        SUM(CASE WHEN p.predicted_churn = 'Yes' THEN 1 ELSE 0 END) AS churn_count,
        ROUND(
            100.0 * SUM(CASE WHEN p.predicted_churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*),
            2
        ) AS churn_rate_pct
    FROM churn_predictions p
    JOIN customers c ON c.customer_id = p.customer_id
    GROUP BY c.contract
    ORDER BY churn_rate_pct DESC;
""", engine)

contract_analysis.columns = [
    "Sözleşme Tipi",
    "Toplam Müşteri",
    "Ayrılacak Tahmini",
    "Ayrılma Oranı (%)"
]

st.dataframe(contract_analysis, use_container_width=True, hide_index=True)

st.markdown("---")


# ============================================================
# BÖLÜM 6: SONUÇ / الخلاصة
# ============================================================
st.header("6️⃣ Sonuç ve Yorum")

st.markdown(f"""
### Proje Özeti

Bu proje kapsamında **Kaggle Telco Customer Churn** veri seti
(**{total_customers:,} müşteri**) PostgreSQL veritabanına yüklendi
ve **iki farklı makine öğrenmesi modeli** eğitildi.

#### ✅ Başarılan Adımlar:
1. **Veri Yükleme:** CSV → PostgreSQL (`customers` tablosu)
2. **Veri Çekme:** SQL sorgusu ile doğrudan veritabanından
3. **Ön İşleme:** Temizleme, One-Hot Encoding, StandardScaler
4. **Model Eğitimi:** Logistic Regression + Random Forest
5. **Sonuç Kaydetme:** `churn_predictions` tablosuna **{total_predictions:,} tahmin**
6. **Performans Metrikleri:** `model_metrics` tablosu

#### 🏆 En İyi Sonuç:
- **Model:** {best_model}
- **Doğruluk:** {metrics.iloc[0]['accuracy']:.4f}
- **F1-Skoru:** {best_f1:.4f}

#### 💡 Yorum:
Bu sistem, **iki yönlü veri akışı** (Database ↔ Machine Learning)
prensibini başarıyla uygulamıştır. Model çıktıları sadece ekranda
gösterilmekle kalmamış, **tekrar veritabanına kaydedilmiştir**.
Böylece şirket, ayrılma riski yüksek müşterileri SQL ile
sorgulayarak pazarlama stratejisi geliştirebilir.
""")


# Alt bilgi / تذييل
st.markdown("---")
st.caption("Telco Customer Churn Projesi — PostgreSQL + Machine Learning")