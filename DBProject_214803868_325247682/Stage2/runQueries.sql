SELECT w.WardID, w.WardType,
       COUNT(*)                                          AS prescriptions_count,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS percent_of_all,
       RANK() OVER (ORDER BY COUNT(*) DESC)              AS ward_rank
FROM WARD w
JOIN PATIENT p       ON p.WardID = w.WardID
WHERE EXTRACT(YEAR  FROM pr.DateIssued) = 2026
  AND EXTRACT(MONTH FROM pr.DateIssued) = 10
  AND p.PatientID IN (SELECT PatientID FROM PRESCRIPTION)
GROUP BY w.WardID, w.WardType
ORDER BY ward_rank, w.WardType;