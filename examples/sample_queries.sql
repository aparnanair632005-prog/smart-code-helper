-- Sample SQL script with intentional smells for testing
SELECT * FROM prescriptions;

UPDATE prescriptions
SET status = 'EXPIRED';

SELECT p.id, e.expiry_date
FROM prescriptions p
JOIN expiry_batches e ON p.batch_id = e.id
WHERE e.expiry_date < CURRENT_DATE;