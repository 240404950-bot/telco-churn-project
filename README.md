# Telco Customer Churn Prediction — PostgreSQL + ML

## 📋 Açıklama
Bu proje, Kaggle "Telco Customer Churn" veri seti üzerinde
PostgreSQL ile makine öğrenmesi modelini entegre ederek
müşteri kaybını tahmin eden iki yönlü bir sistemdir.

## 🏗️ Mimari
![Architecture](diagrams/architecture.png)

## 🛠️ Teknolojiler
- PostgreSQL 16
- Python 3.10+
- scikit-learn 1.5
- SQLAlchemy 2.0
- psycopg2-binary

## 🚀 Kurulum

### 1. Gereksinimler
- PostgreSQL 16 yüklü olmalı
- Python 3.10+ yüklü olmalı

### 2. Proje klonlama
git clone https://github.com/USERNAME/telco-churn-project.git
cd telco-churn-project

### 3. Sanal ortam
python -m venv venv
venv\Scripts\activate         # Windows
source venv/bin/activate      # macOS/Linux

### 4. Bağımlılıklar
pip install -r requirements.txt

### 5. Veritabanı kurulumu
- pgAdmin'de `sql/01_create_database.sql` çalıştır
- `churn_db` içinde `sql/02_create_tables.sql` çalıştır

### 6. Yapılandırma
src/config.py içinde DB_PASSWORD'u güncelle

### 7. Pipeline'ı çalıştır
python src/01_load_data.py
python src/02_pull_and_train.py
python src/03_save_predictions.py
python src/04_display_results.py

## 📊 Sonuçlar
- Random Forest: Accuracy ~0.80, F1 ~0.58
- Model çıktıları `churn_predictions` tablosunda

## 📁 Klasör Yapısı
(ağaç yapısı)

## 📚 Kaynakça
- Kaggle: https://www.kaggle.com/datasets/blastchar/telco-customer-churn
- PostgreSQL Docs: https://www.postgresql.org/docs/16/
- Scikit-learn Docs: https://scikit-learn.org/

## 📝 Lisans
MIT