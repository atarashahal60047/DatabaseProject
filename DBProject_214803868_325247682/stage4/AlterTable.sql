-- ==================================================================
-- AlterTable.sql - Stage D schema changes
-- Run this file first. It is safe to run more than once.
-- Adds: reorder_request, dispense_log and the sequence dispensing_id_seq.
-- ==================================================================

-- Reorder requests. Rows are created and closed by the trigger trg_reorder.
CREATE TABLE IF NOT EXISTS reorder_request (
    requestid    SERIAL PRIMARY KEY,
    inventoryid  INT NOT NULL REFERENCES medwarehouse(inventoryid),
    suggestedqty INT NOT NULL CHECK (suggestedqty > 0),
    status       VARCHAR(10) NOT NULL DEFAULT 'Open' CHECK (status IN ('Open','Closed')),
    createdat    TIMESTAMP NOT NULL DEFAULT now(),
    closedat     TIMESTAMP
);
-- Partial unique index: at most one OPEN request per inventory item.
CREATE UNIQUE INDEX IF NOT EXISTS uq_reorder_open
    ON reorder_request (inventoryid) WHERE status = 'Open';

-- Dispensing log: every dispensed or skipped prescription, with the reason.
CREATE TABLE IF NOT EXISTS dispense_log (
    logid            SERIAL PRIMARY KEY,
    prescriptioncode INT NOT NULL REFERENCES prescription(prescriptioncode),
    pharmacist       VARCHAR(50) NOT NULL,
    outcome          VARCHAR(10) NOT NULL CHECK (outcome IN ('Dispensed','Skipped')),
    reason           TEXT,
    loggedat         TIMESTAMP NOT NULL DEFAULT now()
);

-- Automatic IDs for new dispensing rows, continuing after the current maximum.
CREATE SEQUENCE IF NOT EXISTS dispensing_id_seq;
SELECT setval('dispensing_id_seq', (SELECT COALESCE(MAX(dispenseid),0) + 1 FROM dispensing), false);

-- ------------------------------------------------------------------
-- Part 2: batch recall and audit trail
-- ------------------------------------------------------------------
ALTER TABLE medwarehouse ADD COLUMN IF NOT EXISTS is_recalled   BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE medwarehouse ADD COLUMN IF NOT EXISTS recall_reason TEXT;
ALTER TABLE medwarehouse ADD COLUMN IF NOT EXISTS recalled_at   TIMESTAMP;

-- One alert per recalled batch and prescription, addressed to the doctor.
CREATE TABLE IF NOT EXISTS recall_alert (
    alertid          SERIAL PRIMARY KEY,
    inventoryid      INT NOT NULL REFERENCES medwarehouse(inventoryid),
    prescriptioncode INT NOT NULL REFERENCES prescription(prescriptioncode),
    patientid        CHAR(9) NOT NULL REFERENCES patient(id),
    doctorid         CHAR(9) NOT NULL REFERENCES doctor(doctorid),
    risk_level       VARCHAR(10) NOT NULL,
    message          TEXT NOT NULL,
    createdat        TIMESTAMP NOT NULL DEFAULT now(),
    UNIQUE (inventoryid, prescriptioncode)
);

-- Audit trail: the full row before and after every change, as JSONB.
CREATE TABLE IF NOT EXISTS audit_log (
    auditid   SERIAL PRIMARY KEY,
    tablename TEXT NOT NULL,
    changedby TEXT NOT NULL,
    changedat TIMESTAMP NOT NULL DEFAULT now(),
    oldrow    JSONB NOT NULL,
    newrow    JSONB NOT NULL
);
