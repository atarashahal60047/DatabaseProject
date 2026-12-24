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
