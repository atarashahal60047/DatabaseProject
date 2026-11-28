SELECT d.DoctorID, d.FirstName, d.LastName, d.Specialty,
       COUNT(*) AS prescriptions_in_march
FROM DOCTOR d
JOIN PRESCRIPTION pr ON pr.DoctorID = d.DoctorID
WHERE EXTRACT(YEAR FROM pr.DateIssued) = 2026
  AND EXTRACT(MONTH FROM pr.DateIssued) = 3
  AND d.DoctorID NOT IN (SELECT DoctorID
                         FROM PRESCRIPTION
                         WHERE UrgencyStatus = 'Emergency'
                           AND EXTRACT(YEAR FROM DateIssued) = 2026
                           AND EXTRACT(MONTH FROM DateIssued) = 3)
GROUP BY d.DoctorID, d.FirstName, d.LastName, d.Specialty
ORDER BY prescriptions_in_march DESC, d.LastName
LIMIT 5;