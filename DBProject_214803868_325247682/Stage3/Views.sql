-- =====================================================================
-- Stage C - Views
-- =====================================================================

-- ---------------------------------------------------------------------
-- View 1: pharmacy (our original unit)
-- Each prescription with its patient, medication and warehouse stock
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW v_pharmacy_prescriptions AS
SELECT pr.PrescriptionCode, pr.DateIssued, pr.UrgencyStatus, pr.Status,
       pr.QuantityRequested,
       p.ID AS PatientID, p.FirstName || ' ' || p.LastName AS PatientName, p.WardID,
       m.MedicationCode, m.MedName,
       mw.QuantityInStock, mw.MinimumThreshold, mw.ExpirationDate
FROM prescription pr
JOIN patient p       ON p.ID = pr.PatientID
JOIN medication m    ON m.MedicationCode = pr.MedicationCode
JOIN medwarehouse mw ON mw.InventoryID = m.InventoryID;

SELECT * FROM v_pharmacy_prescriptions LIMIT 10;

-- Query 1.1: medications below minimum stock that still have open prescriptions
SELECT MedicationCode, MedName, QuantityInStock, MinimumThreshold,
       COUNT(*) AS open_prescriptions,
       SUM(QuantityRequested) AS total_requested
FROM v_pharmacy_prescriptions
WHERE Status IN ('Active', 'Pending')
  AND QuantityInStock < MinimumThreshold
GROUP BY MedicationCode, MedName, QuantityInStock, MinimumThreshold
ORDER BY total_requested DESC;

-- Query 1.2: pending emergency prescriptions per ward
SELECT WardID, COUNT(*) AS emergency_pending,
       COUNT(DISTINCT PatientID) AS patients
FROM v_pharmacy_prescriptions
WHERE UrgencyStatus = 'Emergency' AND Status = 'Pending'
GROUP BY WardID
ORDER BY emergency_pending DESC;

-- ---------------------------------------------------------------------
-- View 2: laboratory (the unit we received)
-- Each test result with the test type, order and patient
-- ---------------------------------------------------------------------
CREATE OR REPLACE VIEW v_lab_results AS
SELECT r.ResultID, r.ResultedAt, r.NumericValue, r.TextValue, r.Unit, r.IsAbnormal,
       t.LabTestID, tt.TestName, tt.Category,
       o.OrderID, o.Priority, o.DoctorID,
       p.ID AS PatientID, p.FirstName || ' ' || p.LastName AS PatientName
FROM testresult r
JOIN labtest t    ON t.LabTestID = r.LabTestID
JOIN testtype tt  ON tt.TestTypeID = t.TestTypeID
JOIN testorder o  ON o.OrderID = t.OrderID
JOIN patient p    ON p.ID = o.PatientID;

SELECT * FROM v_lab_results LIMIT 10;


-- Query 2.1: percentage of abnormal results per test type
SELECT TestName, Category,
       COUNT(*) AS total_results,
       COUNT(*) FILTER (WHERE IsAbnormal) AS abnormal_results,
       ROUND(100.0 * COUNT(*) FILTER (WHERE IsAbnormal) / COUNT(*), 1) AS abnormal_percent
FROM v_lab_results
GROUP BY TestName, Category
ORDER BY abnormal_percent DESC;

-- Query 2.2: 10 patients with the most abnormal results (for follow-up)
SELECT PatientID, PatientName,
       COUNT(*) AS abnormal_results,
       MAX(ResultedAt) AS last_abnormal
FROM v_lab_results
WHERE IsAbnormal
GROUP BY PatientID, PatientName
ORDER BY abnormal_results DESC, last_abnormal DESC
LIMIT 10;