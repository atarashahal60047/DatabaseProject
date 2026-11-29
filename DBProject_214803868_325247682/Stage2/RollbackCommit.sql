-- =====================================================================
-- Stage B - ROLLBACK and COMMIT examples
-- Run in psql / pgAdmin Query Tool as a script. Take a screenshot after
-- every SELECT (these are the "state of the database" in the report).
-- =====================================================================


-- =====================================================================
-- Example 8: ROLLBACK
-- Scenario: a warehouse worker enters a restock of +200 units for three
-- batches by mistake. We discover the mistake and cancel it.
-- Screen: "Medication & inventory management"
-- =====================================================================

-- 8.1  State BEFORE the update
SELECT InventoryID, QuantityInStock, MinimumThreshold
FROM MEDWAREHOUSE
WHERE InventoryID IN (1, 2, 3)
ORDER BY InventoryID;

SELECT SUM(QuantityInStock) AS total_stock FROM MEDWAREHOUSE;

BEGIN;

UPDATE MEDWAREHOUSE
SET QuantityInStock = QuantityInStock + 200
WHERE InventoryID IN (1, 2, 3);

-- 8.2  State AFTER the update (inside the transaction - not saved yet)
SELECT InventoryID, QuantityInStock, MinimumThreshold
FROM MEDWAREHOUSE
WHERE InventoryID IN (1, 2, 3)
ORDER BY InventoryID;

SELECT SUM(QuantityInStock) AS total_stock FROM MEDWAREHOUSE;

ROLLBACK;

-- 8.3  State AFTER the rollback - identical to 8.1
SELECT InventoryID, QuantityInStock, MinimumThreshold
FROM MEDWAREHOUSE
WHERE InventoryID IN (1, 2, 3)
ORDER BY InventoryID;

SELECT SUM(QuantityInStock) AS total_stock FROM MEDWAREHOUSE;


-- =====================================================================
-- Example 9: COMMIT
-- Scenario: the pharmacist approves three pending prescriptions
-- (Pending -> Active) and saves the change.
-- Screen: "Prescription management"
-- =====================================================================

-- 9.1  State BEFORE the update
SELECT PrescriptionCode, DateIssued, UrgencyStatus, Status, MedicationCode
FROM PRESCRIPTION
WHERE PrescriptionCode IN (50003, 50005, 50028)
ORDER BY PrescriptionCode;

BEGIN;

UPDATE PRESCRIPTION
SET Status = 'Active'
WHERE PrescriptionCode IN (50003, 50005, 50028)
  AND Status = 'Pending';

-- 9.2  State AFTER the update (inside the transaction)
SELECT PrescriptionCode, DateIssued, UrgencyStatus, Status, MedicationCode
FROM PRESCRIPTION
WHERE PrescriptionCode IN (50003, 50005, 50028)
ORDER BY PrescriptionCode;

COMMIT;

-- 9.3  State AFTER the commit - the change stays
SELECT PrescriptionCode, DateIssued, UrgencyStatus, Status, MedicationCode
FROM PRESCRIPTION
WHERE PrescriptionCode IN (50003, 50005, 50028)
ORDER BY PrescriptionCode;

-- Optional: undo example 9 (so the script can be run again from the start)
-- UPDATE PRESCRIPTION SET Status = 'Pending'
-- WHERE PrescriptionCode IN (50003, 50005, 50028);
