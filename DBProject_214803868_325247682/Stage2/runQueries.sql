SELECT DispenseID, DispenseDate, DispenseStatus, QuantityDispensed
FROM DISPENSING
WHERE DispenseStatus = 'Completed'
  AND EXTRACT(YEAR FROM DispenseDate) = 2026
  AND EXTRACT(MONTH FROM DispenseDate) = 1
  AND QuantityDispensed < (SELECT SUM(pr.QuantityRequested)
                           FROM PRESCRIPTION pr
                           WHERE pr.DispenseID = DISPENSING.DispenseID)
LIMIT 5;