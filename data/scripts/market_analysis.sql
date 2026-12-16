-- QUERY 6: Price validation and mismatch severity

SELECT
    price_validation_status,
    mismatch_severity,
    COUNT(*) AS total_records
FROM property_transactions
GROUP BY
    price_validation_status,
    mismatch_severity
ORDER BY total_records DESC;
