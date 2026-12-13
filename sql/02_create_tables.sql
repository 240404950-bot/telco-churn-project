-- الاتصال بقاعدة churn_db أولاً
-- في pgAdmin: كليك يمين على churn_db → Query Tool

-- الجدول الرئيسي للبيانات
CREATE TABLE IF NOT EXISTS customers (
    customer_id       VARCHAR(20) PRIMARY KEY,
    gender            VARCHAR(10),
    senior_citizen    SMALLINT,
    partner           VARCHAR(5),
    dependents        VARCHAR(5),
    tenure            SMALLINT,
    phone_service     VARCHAR(5),
    multiple_lines    VARCHAR(25),
    internet_service  VARCHAR(20),
    online_security   VARCHAR(25),
    online_backup     VARCHAR(25),
    device_protection VARCHAR(25),
    tech_support      VARCHAR(25),
    streaming_tv      VARCHAR(25),
    streaming_movies  VARCHAR(25),
    contract          VARCHAR(20),
    paperless_billing VARCHAR(5),
    payment_method    VARCHAR(40),
    monthly_charges   NUMERIC(10,2),
    total_charges     NUMERIC(10,2),
    churn             VARCHAR(5)
);

-- فهارس لتسريع الاستعلامات
CREATE INDEX IF NOT EXISTS idx_churn    ON customers(churn);
CREATE INDEX IF NOT EXISTS idx_contract ON customers(contract);

-- جدول التنبؤات (التدفق العكسي: من الموديل → DB)
CREATE TABLE IF NOT EXISTS churn_predictions (
    id                SERIAL PRIMARY KEY,
    customer_id       VARCHAR(20) REFERENCES customers(customer_id),
    actual_churn      VARCHAR(5),
    predicted_churn   VARCHAR(5),
    churn_probability NUMERIC(5,4),
    model_name        VARCHAR(50),
    created_at        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_pred_model ON churn_predictions(model_name);
CREATE INDEX IF NOT EXISTS idx_pred_prob  ON churn_predictions(churn_probability DESC);

-- جدول المقاييس
CREATE TABLE IF NOT EXISTS model_metrics (
    id          SERIAL PRIMARY KEY,
    model_name  VARCHAR(50),
    accuracy    NUMERIC(5,4),
    precision   NUMERIC(5,4),
    recall      NUMERIC(5,4),
    f1_score    NUMERIC(5,4),
    trained_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- جدول سجل التشغيل (اختياري لكن يزيد احترافية التقرير)
CREATE TABLE IF NOT EXISTS run_log (
    id          SERIAL PRIMARY KEY,
    step        VARCHAR(100),
    message     TEXT,
    created_at  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);