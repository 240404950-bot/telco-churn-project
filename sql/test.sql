-- عدد العملاء
SELECT COUNT(*) AS total_customers
FROM customers;

-- عدد التنبؤات
SELECT COUNT(*) AS total_predictions
FROM churn_predictions;

-- نتائج النماذج
SELECT *
FROM model_metrics
ORDER BY trained_at DESC;

-- التوزيع الفعلي للتنبؤات
SELECT
    predicted_churn,
    COUNT(*) AS total,
    ROUND(AVG(churn_probability)::numeric, 4) AS avg_probability
FROM churn_predictions
GROUP BY predicted_churn;

-- التحقق من تكرار العملاء
SELECT
    customer_id,
    COUNT(*) AS duplicate_count
FROM customers
GROUP BY customer_id
HAVING COUNT(*) > 1;