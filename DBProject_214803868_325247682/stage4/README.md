# Stage D - PL/pgSQL programs

Pharmacy and hospital database project. Stage D adds two sets of programs on top of the integrated database from stage C.
Each program is in its own file. All schema changes are in `AlterTable.sql`. The backup after all changes is `backup4`.

| Type | Set 1 - Dispensing | Set 2 - Batch recall |
|---|---|---|
| Function (ref cursor) | `fn_dispensing_queue.sql` | `fn_trace_batch.sql` |
| Procedure | `pr_dispense_ward.sql` | `pr_recall_batch.sql` |
| Trigger | `trg_reorder.sql` (AFTER UPDATE) | `trg_block_recalled.sql` (BEFORE UPDATE) |
| Main program | `main1.sql` | `main2.sql` |
| Bonus | | `trg_audit.sql`, `tests.sql` |

**Programming elements used:** explicit cursor, implicit cursor, ref cursor returned from a function, DML (INSERT / UPDATE), branching (IF / CASE), loops (FOR / LOOP), exceptions (RAISE, EXCEPTION blocks, custom errors), records (`RECORD`, `%ROWTYPE`), row locking (`FOR UPDATE SKIP LOCKED`), triggers on UPDATE.

**Run order:** `AlterTable.sql`, then set 1 (function, procedure, trigger, `main1.sql`), then set 2 (function, procedure, two triggers, `main2.sql`), then `tests.sql`. `main2.sql` uses data created by `main1.sql`.

---

## 0. Schema changes - `AlterTable.sql`

Tables added for the programs:

- `reorder_request` - reorder requests opened by a trigger. A partial unique index allows only one open request per inventory item.
- `dispense_log` - every prescription that was dispensed or skipped, with the reason.
- `dispensing_id_seq` - sequence for new dispensing IDs, continuing after the current maximum.
- `medwarehouse` gets `is_recalled`, `recall_reason`, `recalled_at`.
- `recall_alert` - one alert per recalled batch and prescription, addressed to the doctor.
- `audit_log` - old and new row as JSONB.

<details>
<summary>Code: <code>AlterTable.sql</code></summary>

```sql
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
```

</details>

![Running AlterTable.sql (part 1: new tables and the sequence)](screenshots/01-set1-alter.png)

*Running AlterTable.sql (part 1: new tables and the sequence)*

Part 2 of the file (recall columns, `recall_alert`, `audit_log`) was run afterwards. Output:

```
NOTICE:  relation "reorder_request" already exists, skipping
NOTICE:  relation "uq_reorder_open" already exists, skipping
NOTICE:  relation "dispense_log" already exists, skipping
NOTICE:  relation "dispensing_id_seq" already exists, skipping
CREATE TABLE

Query returned successfully in 211 msec.
```

(The notices appear because part 1 was already created earlier. The file can be run more than once.)

---

# Set 1 - Dispensing

## 1. Function `fn_dispensing_queue(p_ward)`

**Description.** Builds the dispensing queue of a ward: pending prescriptions that were not dispensed yet, ordered by priority. It returns a **ref cursor**.

- An **explicit cursor** goes over the pending prescriptions of the ward.
- For each prescription it computes a score: urgency (Emergency 100, Urgent 50, other 10), plus waiting days (maximum 30), plus open lab alerts of the patient (Critical 40, High 20, other 5 each). The lab alerts are read with an **implicit cursor** (`FOR ... IN SELECT`).
- It marks the stock state: `AVAILABLE`, `INSUFFICIENT` or `EXPIRED`.
- A ward that does not exist raises an exception.


<details>
<summary>Code: <code>fn_dispensing_queue.sql</code></summary>

```sql
-- ==================================================================
-- fn_dispensing_queue(p_ward) - returns a ref cursor
-- [SET 1 - Dispensing] Function 1 of 2
-- Builds the dispensing queue of a ward: pending prescriptions that were not
-- dispensed yet, ordered by priority score.
--
-- Parameter: p_ward - ward ID.
-- Returns:   refcursor with prescriptioncode, medname, urgency, quantity,
--            open_alerts, score, stock_state. Must be read inside a transaction.
-- Raises:    no_data_found if the ward does not exist.
--
-- Score = urgency (Emergency 100, Urgent 50, other 10)
--       + waiting days (maximum 30)
--       + open lab alerts (Critical 40, High 20, other 5 each)
-- ==================================================================

CREATE OR REPLACE FUNCTION fn_dispensing_queue(p_ward INT)
RETURNS refcursor
LANGUAGE plpgsql AS $$
DECLARE
    -- Explicit cursor: pending prescriptions of the ward that have no DispenseID.
    cur_pending CURSOR FOR
        SELECT pr.prescriptioncode, pr.dateissued, pr.urgencystatus, pr.quantityrequested,
               pr.patientid, m.medname, mw.quantityinstock, mw.expirationdate
        FROM prescription pr
        JOIN patient p       ON p.id = pr.patientid
        JOIN medication m    ON m.medicationcode = pr.medicationcode
        JOIN medwarehouse mw ON mw.inventoryid = m.inventoryid
        WHERE p.wardid = p_ward AND pr.status = 'Pending' AND pr.dispenseid IS NULL;
    r         RECORD;
    a         RECORD;
    v_score   INT;
    v_alerts  INT;
    v_stock   TEXT;
    v_result  refcursor := 'dispensing_queue';
BEGIN
    -- Validate the input.
    IF NOT EXISTS (SELECT 1 FROM ward WHERE wardid = p_ward) THEN
        RAISE EXCEPTION 'Ward % does not exist', p_ward USING ERRCODE = 'no_data_found';
    END IF;

    -- Temporary table that holds the calculated queue.
    DROP TABLE IF EXISTS tmp_queue;
    CREATE TEMP TABLE tmp_queue (
        prescriptioncode INT, medname VARCHAR(50), urgency VARCHAR(20),
        quantity INT, open_alerts INT, score INT, stock_state TEXT
    );

    -- Calculate the score and stock state of each prescription.
    FOR r IN cur_pending LOOP
        -- Points for urgency.
        v_score := CASE r.urgencystatus WHEN 'Emergency' THEN 100 WHEN 'Urgent' THEN 50 ELSE 10 END;
        -- Points for waiting days, capped at 30.
        v_score := v_score + LEAST(GREATEST(CURRENT_DATE - r.dateissued, 0), 30);

        -- Implicit cursor: open lab alerts of this patient.
        v_alerts := 0;
        FOR a IN
            SELECT la.severity
            FROM labalert la
            JOIN testresult tr ON tr.resultid  = la.resultid
            JOIN labtest lt    ON lt.labtestid = tr.labtestid
            JOIN testorder o   ON o.orderid    = lt.orderid
            WHERE o.patientid = r.patientid AND la.status = 'Open'
        LOOP
            v_alerts := v_alerts + 1;
            v_score  := v_score + CASE a.severity WHEN 'Critical' THEN 40 WHEN 'High' THEN 20 ELSE 5 END;
        END LOOP;

        -- Stock state: expired, not enough, or available.
        IF r.expirationdate <= CURRENT_DATE THEN
            v_stock := 'EXPIRED';
        ELSIF r.quantityinstock < r.quantityrequested THEN
            v_stock := 'INSUFFICIENT';
        ELSE
            v_stock := 'AVAILABLE';
        END IF;

        INSERT INTO tmp_queue VALUES (r.prescriptioncode, r.medname, r.urgencystatus,
                                      r.quantityrequested, v_alerts, v_score, v_stock);
    END LOOP;

    -- Return the queue, highest priority first.
    OPEN v_result FOR SELECT * FROM tmp_queue ORDER BY score DESC, prescriptioncode;
    RETURN v_result;
EXCEPTION
    -- Report the error and re-raise it to the caller.
    WHEN no_data_found THEN
        RAISE NOTICE 'fn_dispensing_queue: %', SQLERRM;
        RAISE;
END;
$$;
```

</details>

![The function was created](screenshots/02-set1-function.png)

*The function was created*

## 2. Procedure `pr_dispense_ward(p_ward, p_pharmacist, p_max, p_done, p_skipped)`

**Description.** Dispenses up to `p_max` prescriptions of a ward, in the order given by the function.

- For each prescription it locks the row (`FOR UPDATE SKIP LOCKED`) and the warehouse row, and checks expiration date and quantity.
- On success it inserts into `dispensing` and `drawn_from`, reduces the stock, marks the prescription `Completed` and writes to `dispense_log`.
- Each prescription has its own `EXCEPTION` block: if one fails, only its changes are rolled back, it is logged as `Skipped` with the reason, and the loop continues.
- Returns the number dispensed and skipped.


<details>
<summary>Code: <code>pr_dispense_ward.sql</code></summary>

```sql
-- ==================================================================
-- pr_dispense_ward - dispenses the prescriptions of a ward by priority
-- [SET 1 - Dispensing] Procedure 1 of 2
-- Parameters: p_ward       - ward ID
--             p_pharmacist - pharmacist name (required)
--             p_max        - maximum number of prescriptions to dispense
--             p_done       - (out) number dispensed
--             p_skipped    - (out) number skipped
--
-- Each prescription is handled in its own block, so a failure rolls back only
-- that prescription, logs it as Skipped and continues with the next one.
-- The procedure does not commit; the caller controls the transaction.
-- ==================================================================

CREATE OR REPLACE PROCEDURE pr_dispense_ward(
    p_ward INT, p_pharmacist VARCHAR, p_max INT,
    INOUT p_done INT DEFAULT 0, INOUT p_skipped INT DEFAULT 0)
LANGUAGE plpgsql AS $$
DECLARE
    v_queue  refcursor;
    q        RECORD;
    v_presc  prescription%ROWTYPE;
    v_item   medwarehouse%ROWTYPE;
    v_id     INT;
BEGIN
    -- Validate the input.
    IF COALESCE(TRIM(p_pharmacist), '') = '' OR COALESCE(p_max, 0) <= 0 THEN
        RAISE EXCEPTION 'Pharmacist name and a positive limit are required';
    END IF;

    p_done := 0;
    p_skipped := 0;
    -- Get the prioritized queue from the function.
    v_queue := fn_dispensing_queue(p_ward);

    LOOP
        FETCH v_queue INTO q;
        EXIT WHEN NOT FOUND OR p_done >= p_max;

        BEGIN
            -- Lock the prescription. SKIP LOCKED means another pharmacist who is
            -- handling the same row will not make us wait or dispense it twice.
            SELECT * INTO v_presc FROM prescription
            WHERE prescriptioncode = q.prescriptioncode
              AND status = 'Pending' AND dispenseid IS NULL
            FOR UPDATE SKIP LOCKED;
            IF NOT FOUND THEN
                RAISE EXCEPTION 'Prescription is locked or already handled';
            END IF;

            -- Lock the warehouse row of the medication.
            SELECT mw.* INTO STRICT v_item
            FROM medwarehouse mw
            JOIN medication m ON m.inventoryid = mw.inventoryid
            WHERE m.medicationcode = v_presc.medicationcode
            FOR UPDATE OF mw;

            -- Business rules: the batch is valid and there is enough stock.
            IF v_item.expirationdate <= CURRENT_DATE THEN
                RAISE EXCEPTION 'Batch % is expired', v_item.batchnumber;
            ELSIF v_item.quantityinstock < v_presc.quantityrequested THEN
                RAISE EXCEPTION 'Not enough stock: requested %, available %',
                    v_presc.quantityrequested, v_item.quantityinstock;
            END IF;

            -- Perform the dispensing (the stock update fires the trigger trg_reorder).
            v_id := nextval('dispensing_id_seq');
            INSERT INTO dispensing VALUES
                (v_id, p_pharmacist, CURRENT_DATE, v_presc.quantityrequested, 'Completed');
            INSERT INTO drawn_from VALUES (v_id, v_item.inventoryid);
            UPDATE medwarehouse SET quantityinstock = quantityinstock - v_presc.quantityrequested
            WHERE inventoryid = v_item.inventoryid;
            UPDATE prescription SET status = 'Completed', dispenseid = v_id
            WHERE prescriptioncode = v_presc.prescriptioncode;

            -- Log the success.
            INSERT INTO dispense_log (prescriptioncode, pharmacist, outcome)
            VALUES (v_presc.prescriptioncode, p_pharmacist, 'Dispensed');
            p_done := p_done + 1;
        EXCEPTION
            -- Log the failure with its reason and continue.
            WHEN OTHERS THEN
                INSERT INTO dispense_log (prescriptioncode, pharmacist, outcome, reason)
                VALUES (q.prescriptioncode, p_pharmacist, 'Skipped', SQLERRM);
                p_skipped := p_skipped + 1;
        END;
    END LOOP;
    CLOSE v_queue;
END;
$$;
```

</details>

![The procedure was created](screenshots/03-set1-procedure.png)

*The procedure was created*

## 3. Trigger `trg_reorder` (AFTER UPDATE)

**Description.** Fires after an update of `quantityinstock` or `minimumthreshold` in `medwarehouse`.

- If the stock fell below the minimum, it opens a reorder request, or updates the open one. The suggested quantity is the larger of the monthly average of the last 3 months and the shortage up to the threshold.
- Otherwise it closes the open request.


<details>
<summary>Code: <code>trg_reorder.sql</code></summary>

```sql
-- ==================================================================
-- trg_reorder - automatic reorder requests
-- [SET 1 - Dispensing] Trigger 1 of 2 (AFTER UPDATE)
-- Fires AFTER UPDATE of quantityinstock or minimumthreshold on medwarehouse.
-- Below the threshold: opens a request, or updates the open one.
-- Otherwise: closes the open request.
--
-- Suggested quantity = the larger of:
--   (quantity requested in the last 3 months / 3, rounded up) and
--   (minimum threshold - quantity in stock).
-- ==================================================================

CREATE OR REPLACE FUNCTION trg_fn_reorder()
RETURNS trigger
LANGUAGE plpgsql AS $$
DECLARE
    v_qty INT;
BEGIN
    -- NEW holds the row after the update.
    IF NEW.quantityinstock < NEW.minimumthreshold THEN
        -- Monthly average of the last 3 months.
        SELECT CEIL(COALESCE(SUM(pr.quantityrequested), 0) / 3.0) INTO v_qty
        FROM medication m
        JOIN prescription pr ON pr.medicationcode = m.medicationcode
        WHERE m.inventoryid = NEW.inventoryid
          AND pr.dateissued BETWEEN (CURRENT_DATE - INTERVAL '3 months') AND CURRENT_DATE;

        -- Order at least enough to get back to the minimum threshold.
        v_qty := GREATEST(v_qty, NEW.minimumthreshold - NEW.quantityinstock);

        -- Update the open request; if there is none, create one.
        UPDATE reorder_request SET suggestedqty = v_qty
        WHERE inventoryid = NEW.inventoryid AND status = 'Open';
        IF NOT FOUND THEN
            INSERT INTO reorder_request (inventoryid, suggestedqty)
            VALUES (NEW.inventoryid, v_qty);
            RAISE NOTICE 'Reorder opened: inventory %, quantity %', NEW.inventoryid, v_qty;
        END IF;
    ELSE
        -- Stock is sufficient again: close the open request.
        UPDATE reorder_request SET status = 'Closed', closedat = now()
        WHERE inventoryid = NEW.inventoryid AND status = 'Open';
    END IF;
    RETURN NULL;
END;
$$;

DROP TRIGGER IF EXISTS trg_reorder ON medwarehouse;
-- Attach the trigger function to the table.
CREATE TRIGGER trg_reorder
AFTER UPDATE OF quantityinstock, minimumthreshold ON medwarehouse
FOR EACH ROW EXECUTE FUNCTION trg_fn_reorder();
```

</details>

![The trigger was created (the notice only says there was no old trigger to drop)](screenshots/04-set1-trigger.png)

*The trigger was created (the notice only says there was no old trigger to drop)*

## 4. Main program 1 - `main1.sql`

**Description.** Demonstrates the function, procedure and trigger on ward 3.

1. **Setup (test data added on purpose).** A critical lab alert for a patient with an emergency prescription (the existing data has no such patient), and zero stock for the medication of the second prescription in the queue, to show a skip and the trigger.
2. **Main program.** Calls the function, prints the top 5 of the queue, calls the procedure for up to 5 prescriptions.
3. **Proof** that the database was updated.
4. **Trigger in the other direction:** a delivery arrives and the reorder request is closed.
5. **Exception:** a ward that does not exist.


<details>
<summary>Code: <code>main1.sql</code></summary>

```sql
-- ==================================================================
-- main1.sql - main program 1
-- [SET 1 - Dispensing] Main program 1 of 2
-- Demonstrates fn_dispensing_queue, pr_dispense_ward and trg_reorder on ward 3.
-- Run it section by section (select a section and press F5).
-- Running it again changes the data again.
-- ==================================================================

-- SECTION 1 - demo setup. This is test data that we add on purpose:
--   1. a critical lab alert for a patient with an emergency prescription
--      (the existing data has no such patient)
--   2. zero stock for the medication of the second prescription in the queue,
--      to show a skip and the trigger
BEGIN;
DO $$
DECLARE
    c         refcursor;
    q         RECORD;
    v_patient patient.id%TYPE;
    v_order   INT;
    v_test    INT;
    v_result  INT;
BEGIN
    SELECT pr.patientid INTO STRICT v_patient
    FROM prescription pr JOIN patient p ON p.id = pr.patientid
    WHERE p.wardid = 3 AND pr.status = 'Pending' AND pr.dispenseid IS NULL
      AND pr.urgencystatus = 'Emergency'
    ORDER BY pr.prescriptioncode DESC LIMIT 1;

    SELECT MAX(orderid) + 1 INTO v_order FROM testorder;
    SELECT MAX(labtestid) + 1 INTO v_test FROM labtest;
    SELECT MAX(resultid) + 1 INTO v_result FROM testresult;

    INSERT INTO testorder (orderid, orderedat, priority, notes, patientid, doctorid)
    VALUES (v_order, now(), (SELECT priority FROM testorder LIMIT 1), 'Stage D demo',
            v_patient, (SELECT doctorid FROM doctor LIMIT 1));
    INSERT INTO labtest (labtestid, status, orderid, testtypeid)
    VALUES (v_test, 'Completed', v_order, (SELECT MIN(testtypeid) FROM testtype));
    INSERT INTO testresult (resultid, resultedat, isabnormal, labtestid)
    VALUES (v_result, now(), TRUE, v_test);
    INSERT INTO labalert (alertid, severity, message, createdat, status, resultid)
    VALUES ((SELECT MAX(alertid) + 1 FROM labalert), 'Critical', 'Stage D demo alert',
            now(), 'Open', v_result);

    c := fn_dispensing_queue(3);
    FETCH c INTO q;
    FETCH c INTO q;
    CLOSE c;
    UPDATE medwarehouse SET quantityinstock = 0
    WHERE inventoryid = (SELECT m.inventoryid FROM medication m
                         JOIN prescription pr ON pr.medicationcode = m.medicationcode
                         WHERE pr.prescriptioncode = q.prescriptioncode);
END $$;
COMMIT;

-- SECTION 2 - the main program itself.
DO $$
DECLARE
    v_queue   refcursor;
    q         RECORD;
    i         INT := 0;
    v_done    INT;
    v_skipped INT;
BEGIN
    -- Call the function and print the top 5 of the queue.
    v_queue := fn_dispensing_queue(3);
    RAISE NOTICE '--- Top 5 in the queue of ward 3 ---';
    LOOP
        FETCH v_queue INTO q;
        EXIT WHEN NOT FOUND OR i = 5;
        i := i + 1;
        RAISE NOTICE '%. prescription % | % | % | alerts % | score % | %', i,
            q.prescriptioncode, q.medname, q.urgency, q.open_alerts, q.score, q.stock_state;
    END LOOP;
    CLOSE v_queue;

    -- Call the procedure: dispense up to 5 prescriptions.
    CALL pr_dispense_ward(3, 'Noa Friedman', 5, v_done, v_skipped);
    RAISE NOTICE 'Dispensed: %, skipped: %', v_done, v_skipped;
END $$;

-- SECTION 3 - proof that the database was updated.
SELECT * FROM dispense_log ORDER BY logid DESC LIMIT 10;
SELECT * FROM dispensing ORDER BY dispenseid DESC LIMIT 5;
SELECT r.*, mw.quantityinstock, mw.minimumthreshold
FROM reorder_request r JOIN medwarehouse mw USING (inventoryid)
ORDER BY requestid DESC;

-- SECTION 4 - the trigger in the other direction:
-- a delivery arrives and the reorder requests are closed.
UPDATE medwarehouse mw SET quantityinstock = mw.quantityinstock + r.suggestedqty + mw.minimumthreshold
FROM reorder_request r
WHERE r.inventoryid = mw.inventoryid AND r.status = 'Open';
SELECT * FROM reorder_request ORDER BY requestid;

-- SECTION 5 - exception: the ward does not exist (the error is expected).
SELECT fn_dispensing_queue(999);
```

</details>

**Before:** the log is empty.

![dispense_log before running](screenshots/05-set1-log-before.png)

*dispense_log before running*

**Setup section.** The trigger opened a reorder request:

```
NOTICE:  table "tmp_queue" does not exist, skipping
NOTICE:  Reorder opened: inventory 417, quantity 108
COMMIT
```

**Main program output.** The queue (the lab alert raises the score to 170) and the result of the procedure. Prescription 2 has no stock, so it is skipped:

```
NOTICE:  --- Top 5 in the queue of ward 3 ---
NOTICE:  1. prescription 66031 | Trastuzumab 110 | Emergency | alerts 1 | score 170 | AVAILABLE
NOTICE:  2. prescription 67502 | Hepatitis B Vaccine 27 | Emergency | alerts 1 | score 170 | INSUFFICIENT
NOTICE:  3. prescription 68259 | Trastuzumab 49 | Emergency | alerts 1 | score 170 | AVAILABLE
NOTICE:  4. prescription 69954 | Methadone 120 | Emergency | alerts 1 | score 170 | AVAILABLE
NOTICE:  5. prescription 53615 | Infliximab 142 | Emergency | alerts 0 | score 130 | AVAILABLE
NOTICE:  Dispensed: 5, skipped: 1
DO
```


**After:** 5 prescriptions were dispensed and 1 was skipped, with the reason:

![dispense_log after running](screenshots/06-set1-log-after.png)

*dispense_log after running*

![New rows in dispensing (IDs 20001-20005)](screenshots/07-set1-dispensing.png)

*New rows in dispensing (IDs 20001-20005)*

The trigger opened a request, with stock 0:

![reorder_request is Open](screenshots/08-set1-request-open.png)

*reorder_request is Open*

After the delivery, the trigger closed the request:

![reorder_request is Closed, closedat is set](screenshots/09-set1-request-closed.png)

*reorder_request is Closed, closedat is set*

**Exception** - a ward that does not exist:

```
NOTICE:  fn_dispensing_queue: Ward 999 does not exist

ERROR:  Ward 999 does not exist
CONTEXT:  PL/pgSQL function fn_dispensing_queue(integer) line 20 at RAISE
SQL state: P0002
```

---

# Set 2 - Batch recall

A batch is a group of packages produced together (the column `batchnumber` in `medwarehouse`). A recall means that a defective batch is blocked and everyone who received medication from it is traced.

## 5. Function `fn_trace_batch(p_batch)`

**Description.** Returns a **ref cursor** with every patient who received medication from a batch, highest risk first.

- An **explicit cursor with a parameter** goes over the prescriptions that were dispensed from the batch.
- For each patient it cross-checks the lab data: `HIGH` if there is an open Critical or High lab alert, `MEDIUM` if there is an abnormal lab result after the dispensing date, otherwise `LOW`.
- An unknown batch raises `no_data_found`.


<details>
<summary>Code: <code>fn_trace_batch.sql</code></summary>

```sql
-- ==================================================================
-- fn_trace_batch(p_batch) - who received medication from a batch
-- [SET 2 - Recall] Function 2 of 2
-- Returns a ref cursor, highest risk first. Raises no_data_found for
-- an unknown batch. Must be read inside a transaction.
-- Risk: HIGH   - open Critical/High lab alert
--       MEDIUM - abnormal lab result since the dispensing date
--       LOW    - neither
-- ==================================================================
CREATE OR REPLACE FUNCTION fn_trace_batch(p_batch VARCHAR)
RETURNS refcursor
LANGUAGE plpgsql AS $$
DECLARE
    v_item     medwarehouse%ROWTYPE;
    -- Explicit cursor: prescriptions that were dispensed from this batch.
    cur_received CURSOR (p_inv INT) FOR
        SELECT pr.prescriptioncode, pr.patientid, pr.doctorid, p.wardid,
               p.firstname || ' ' || p.lastname AS patient_name, d.dispensedate
        FROM drawn_from df
        JOIN dispensing d    ON d.dispenseid  = df.dispenseid
        JOIN prescription pr ON pr.dispenseid = d.dispenseid
        JOIN patient p       ON p.id = pr.patientid
        WHERE df.inventoryid = p_inv AND d.dispensestatus <> 'Cancelled';
    r          RECORD;
    v_abnormal INT;
    v_severe   BOOLEAN;
    v_result   refcursor := 'batch_trace';
BEGIN
    SELECT * INTO v_item FROM medwarehouse WHERE batchnumber = p_batch;
    IF NOT FOUND THEN
        RAISE EXCEPTION 'Batch % does not exist', p_batch USING ERRCODE = 'no_data_found';
    END IF;

    DROP TABLE IF EXISTS tmp_trace;
    CREATE TEMP TABLE tmp_trace (
        prescriptioncode INT, patientid CHAR(9), patient_name TEXT, wardid INT,
        doctorid CHAR(9), dispensedate DATE, abnormal_results INT, risk_level VARCHAR(10)
    );

    FOR r IN cur_received(v_item.inventoryid) LOOP
        -- Cross-system check: lab data of this patient.
        SELECT COUNT(*) FILTER (WHERE tr.isabnormal AND tr.resultedat >= r.dispensedate),
               COALESCE(BOOL_OR(la.status = 'Open' AND la.severity IN ('Critical','High')), FALSE)
        INTO v_abnormal, v_severe
        FROM testorder o
        JOIN labtest lt         ON lt.orderid   = o.orderid
        JOIN testresult tr      ON tr.labtestid = lt.labtestid
        LEFT JOIN labalert la   ON la.resultid  = tr.resultid
        WHERE o.patientid = r.patientid;

        INSERT INTO tmp_trace VALUES (r.prescriptioncode, r.patientid, r.patient_name,
            r.wardid, r.doctorid, r.dispensedate, v_abnormal,
            CASE WHEN v_severe THEN 'HIGH' WHEN v_abnormal > 0 THEN 'MEDIUM' ELSE 'LOW' END);
    END LOOP;

    OPEN v_result FOR
        SELECT * FROM tmp_trace
        ORDER BY CASE risk_level WHEN 'HIGH' THEN 1 WHEN 'MEDIUM' THEN 2 ELSE 3 END,
                 dispensedate DESC, prescriptioncode;
    RETURN v_result;
END;
$$;
```

</details>

![The function was created](screenshots/10-set2-function.png)

*The function was created*

## 6. Procedure `pr_recall_batch(p_batch, p_reason, p_alerts, p_cancelled)`

**Description.** Recalls a defective batch.

1. Blocks the batch (`is_recalled`, reason, time).
2. Calls `fn_trace_batch` and inserts an alert for the doctor of each patient who received it (`ON CONFLICT DO NOTHING`, so there are no duplicates).
3. Handles waiting prescriptions of the recalled medication: if a similar medication (same base name, dosage and form) is in stock in a good batch, the prescription stays pending and a notice is printed. Otherwise it is cancelled.
4. Exceptions: an empty reason, an unknown batch, or a batch that was already recalled.


<details>
<summary>Code: <code>pr_recall_batch.sql</code></summary>

```sql
-- ==================================================================
-- pr_recall_batch - recall a defective batch
-- [SET 2 - Recall] Procedure 2 of 2
-- 1. Blocks the batch.
-- 2. Alerts the doctor of every patient who received it.
-- 3. Handles waiting prescriptions: if a similar medication is in
--    stock, the prescription stays Pending for the pharmacist to
--    decide; otherwise it is cancelled.
-- Out: p_alerts, p_cancelled. Does not commit.
-- ==================================================================
CREATE OR REPLACE PROCEDURE pr_recall_batch(
    p_batch VARCHAR, p_reason TEXT,
    INOUT p_alerts INT DEFAULT 0, INOUT p_cancelled INT DEFAULT 0)
LANGUAGE plpgsql AS $$
DECLARE
    v_item  medwarehouse%ROWTYPE;
    v_trace refcursor;
    t       RECORD;
    w       RECORD;
    v_rows  INT;
    v_alt   VARCHAR(50);
BEGIN
    IF COALESCE(TRIM(p_reason), '') = '' THEN
        RAISE EXCEPTION 'A recall reason is required';
    END IF;

    BEGIN
        SELECT * INTO STRICT v_item FROM medwarehouse WHERE batchnumber = p_batch FOR UPDATE;
    EXCEPTION
        WHEN no_data_found THEN
            RAISE EXCEPTION 'Batch % does not exist', p_batch USING ERRCODE = 'no_data_found';
    END;
    IF v_item.is_recalled THEN
        RAISE EXCEPTION 'Batch % was already recalled', p_batch;
    END IF;

    UPDATE medwarehouse SET is_recalled = TRUE, recall_reason = p_reason, recalled_at = now()
    WHERE inventoryid = v_item.inventoryid;

    -- Alerts for patients who already received the batch.
    p_alerts := 0;
    v_trace := fn_trace_batch(p_batch);
    LOOP
        FETCH v_trace INTO t;
        EXIT WHEN NOT FOUND;
        INSERT INTO recall_alert (inventoryid, prescriptioncode, patientid, doctorid, risk_level, message)
        VALUES (v_item.inventoryid, t.prescriptioncode, t.patientid, t.doctorid, t.risk_level,
                format('Recall of batch %s: %s. Please contact %s.', p_batch, p_reason, t.patient_name))
        ON CONFLICT (inventoryid, prescriptioncode) DO NOTHING;
        GET DIAGNOSTICS v_rows = ROW_COUNT;
        p_alerts := p_alerts + v_rows;
    END LOOP;
    CLOSE v_trace;

    -- Waiting prescriptions of medications that are stored in this batch.
    p_cancelled := 0;
    FOR w IN
        SELECT pr.prescriptioncode, pr.quantityrequested, m.medname, m.dosage, m.form
        FROM prescription pr
        JOIN medication m ON m.medicationcode = pr.medicationcode
        WHERE m.inventoryid = v_item.inventoryid
          AND pr.status = 'Pending' AND pr.dispenseid IS NULL
        FOR UPDATE OF pr
    LOOP
        -- Similar medication: same base name, dosage and form, in a good batch.
        SELECT m2.medname INTO v_alt
        FROM medication m2
        JOIN medwarehouse mw ON mw.inventoryid = m2.inventoryid
        WHERE regexp_replace(m2.medname, ' [0-9]+$', '') = regexp_replace(w.medname, ' [0-9]+$', '')
          AND m2.dosage = w.dosage AND m2.form = w.form
          AND NOT mw.is_recalled AND mw.expirationdate > CURRENT_DATE
          AND mw.quantityinstock >= w.quantityrequested
        LIMIT 1;

        IF FOUND THEN
            RAISE NOTICE 'Prescription %: similar medication available (%)', w.prescriptioncode, v_alt;
        ELSE
            UPDATE prescription SET status = 'Cancelled'
            WHERE prescriptioncode = w.prescriptioncode;
            p_cancelled := p_cancelled + 1;
        END IF;
    END LOOP;
END;
$$;
```

</details>

![The procedure was created](screenshots/11-set2-procedure.png)

*The procedure was created*

## 7. Trigger `trg_block_recalled` (BEFORE UPDATE)

**Description.** Stops any update that reduces the stock of a recalled batch, including a manual update, by raising an exception.


<details>
<summary>Code: <code>trg_block_recalled.sql</code></summary>

```sql
-- ==================================================================
-- trg_block_recalled - no stock may leave a recalled batch
-- [SET 2 - Recall] Trigger 2 of 2 (BEFORE UPDATE)
-- BEFORE UPDATE on medwarehouse; also protects against manual updates.
-- ==================================================================
CREATE OR REPLACE FUNCTION trg_fn_block_recalled()
RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    IF OLD.is_recalled AND NEW.quantityinstock < OLD.quantityinstock THEN
        RAISE EXCEPTION 'Batch % is recalled (%): dispensing is blocked',
            OLD.batchnumber, OLD.recall_reason;
    END IF;
    RETURN NEW;
END;
$$;

DROP TRIGGER IF EXISTS trg_block_recalled ON medwarehouse;
CREATE TRIGGER trg_block_recalled
BEFORE UPDATE ON medwarehouse
FOR EACH ROW EXECUTE FUNCTION trg_fn_block_recalled();
```

</details>

![The trigger was created](screenshots/12-set2-trigger-block.png)

*The trigger was created*

## 8. Bonus trigger `trg_audit` (audit trail with JSONB)

**Description.** One generic trigger function that records who changed a row, when, and the full row before and after, as JSONB. It is attached to `medwarehouse` and `prescription`.


<details>
<summary>Code: <code>trg_audit.sql</code></summary>

```sql
-- ==================================================================
-- BONUS: trg_audit - audit trail with JSONB
-- [SET 2 - Recall] Extra trigger (bonus)
-- One generic function records who changed a row, when, and the full
-- row before and after. Attached to two tables.
-- ==================================================================
CREATE OR REPLACE FUNCTION trg_fn_audit()
RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    INSERT INTO audit_log (tablename, changedby, oldrow, newrow)
    VALUES (TG_TABLE_NAME, current_user, to_jsonb(OLD), to_jsonb(NEW));
    RETURN NULL;
END;
$$;

DROP TRIGGER IF EXISTS trg_audit_warehouse ON medwarehouse;
CREATE TRIGGER trg_audit_warehouse AFTER UPDATE ON medwarehouse
FOR EACH ROW EXECUTE FUNCTION trg_fn_audit();

DROP TRIGGER IF EXISTS trg_audit_prescription ON prescription;
CREATE TRIGGER trg_audit_prescription AFTER UPDATE ON prescription
FOR EACH ROW EXECUTE FUNCTION trg_fn_audit();
```

</details>

![The audit triggers were created](screenshots/13-set2-trigger-audit.png)

*The audit triggers were created*

All four triggers of the project exist:

![pg_trigger](screenshots/14-set2-triggers-exist.png)

*pg_trigger*

## 9. Main program 2 - `main2.sql`

**Description.** Takes the batch of the first prescription that `main1` dispensed, traces it, recalls it, and shows the results.

1. The main program: trace, print the top 5, call `pr_recall_batch`.
2. The recalled batch and the alert to the doctor.
3. A manual update of the recalled batch, which is blocked (the error is expected).
4. Bonus: the audit trail.


<details>
<summary>Code: <code>main2.sql</code></summary>

```sql
-- ==================================================================
-- main2.sql - main program 2: recall of a batch used by main1
-- [SET 2 - Recall] Main program 2 of 2
-- Run section by section. Run SECTION 1 only once.
-- ==================================================================

-- SECTION 1 - the main program.
DO $$
DECLARE
    v_batch     medwarehouse.batchnumber%TYPE;
    v_trace     refcursor;
    t           RECORD;
    i           INT := 0;
    v_alerts    INT;
    v_cancelled INT;
BEGIN
    -- The batch of the first prescription that main1 dispensed.
    SELECT mw.batchnumber INTO STRICT v_batch
    FROM dispense_log l
    JOIN prescription pr ON pr.prescriptioncode = l.prescriptioncode
    JOIN drawn_from df   ON df.dispenseid = pr.dispenseid
    JOIN medwarehouse mw ON mw.inventoryid = df.inventoryid
    WHERE l.outcome = 'Dispensed'
    ORDER BY l.logid LIMIT 1;

    RAISE NOTICE '--- Trace of batch % (top 5) ---', v_batch;
    v_trace := fn_trace_batch(v_batch);
    LOOP
        FETCH v_trace INTO t;
        EXIT WHEN NOT FOUND OR i = 5;
        i := i + 1;
        RAISE NOTICE '%. % | ward % | prescription % | risk %',
            i, t.patient_name, t.wardid, t.prescriptioncode, t.risk_level;
    END LOOP;
    CLOSE v_trace;

    CALL pr_recall_batch(v_batch, 'Contamination found by the manufacturer', v_alerts, v_cancelled);
    RAISE NOTICE 'Doctor alerts: %, prescriptions cancelled: %', v_alerts, v_cancelled;
END $$;

-- SECTION 2 - the recalled batch (run each query separately).
SELECT inventoryid, batchnumber, quantityinstock, is_recalled, recall_reason
FROM medwarehouse WHERE is_recalled;

SELECT * FROM recall_alert ORDER BY alertid LIMIT 10;

-- SECTION 3 - manual update of a recalled batch (the error is expected).
UPDATE medwarehouse SET quantityinstock = quantityinstock - 1 WHERE is_recalled;

-- SECTION 4 - BONUS: the audit trail.
SELECT auditid, tablename, changedby, changedat,
       oldrow->>'status' AS old_status, newrow->>'status' AS new_status,
       oldrow->>'is_recalled' AS old_recalled, newrow->>'is_recalled' AS new_recalled
FROM audit_log ORDER BY auditid DESC LIMIT 10;
```

</details>

**Output of the main program.** One patient received the batch, with risk `HIGH` because of a critical lab alert. One alert was sent and 15 waiting prescriptions were cancelled:

![main2.sql - Messages](screenshots/16-set2-main-output.png)

*main2.sql - Messages*

**The batch is recalled:**

![medwarehouse: is_recalled = true](screenshots/17-set2-recalled-batch.png)

*medwarehouse: is_recalled = true*

**The doctor was alerted:**

![recall_alert](screenshots/18-set2-recall-alert.png)

*recall_alert*

**Exception.** A manual update of the recalled batch is blocked by the trigger:

![Error raised by trg_block_recalled](screenshots/19-set2-blocked-error.png)

*Error raised by trg_block_recalled*

**Audit trail** - the prescriptions changed from `Pending` to `Cancelled`:

![audit_log](screenshots/20-set2-audit-trail.png)

*audit_log*

## 10. Bonus: automatic tests - `tests.sql`

**Description.** Six checks using `ASSERT`: low stock opens a reorder request, restock closes it, a recall blocks the batch, recalled stock cannot be dispensed, the change is audited, and an unknown batch raises an exception. The file ends with `ROLLBACK`, so the database is not changed.


<details>
<summary>Code: <code>tests.sql</code></summary>

```sql
-- ==================================================================
-- BONUS: tests.sql - automatic tests. Run the WHOLE file.
-- [SET 2 - Recall] Extra tests (bonus)
-- Every check uses ASSERT; the ROLLBACK at the end undoes all changes.
-- ==================================================================
BEGIN;
DO $$
DECLARE
    v_item     medwarehouse%ROWTYPE;
    v_alerts   INT;
    v_canceled INT;
    v_blocked  BOOLEAN;
BEGIN
    SELECT * INTO STRICT v_item FROM medwarehouse
    WHERE NOT is_recalled AND quantityinstock > minimumthreshold
    ORDER BY inventoryid LIMIT 1;

    UPDATE medwarehouse SET quantityinstock = 0 WHERE inventoryid = v_item.inventoryid;
    ASSERT EXISTS (SELECT 1 FROM reorder_request
                   WHERE inventoryid = v_item.inventoryid AND status = 'Open'),
           'trg_reorder did not open a request';
    RAISE NOTICE 'PASSED 1: low stock opens a reorder request';

    UPDATE medwarehouse SET quantityinstock = v_item.quantityinstock WHERE inventoryid = v_item.inventoryid;
    ASSERT NOT EXISTS (SELECT 1 FROM reorder_request
                       WHERE inventoryid = v_item.inventoryid AND status = 'Open'),
           'trg_reorder did not close the request';
    RAISE NOTICE 'PASSED 2: restock closes the request';

    CALL pr_recall_batch(v_item.batchnumber, 'Test recall', v_alerts, v_canceled);
    ASSERT (SELECT is_recalled FROM medwarehouse WHERE inventoryid = v_item.inventoryid),
           'batch was not marked as recalled';
    RAISE NOTICE 'PASSED 3: recall blocks the batch';

    v_blocked := FALSE;
    BEGIN
        UPDATE medwarehouse SET quantityinstock = quantityinstock - 1
        WHERE inventoryid = v_item.inventoryid;
    EXCEPTION WHEN raise_exception THEN
        v_blocked := TRUE;
    END;
    ASSERT v_blocked, 'stock left a recalled batch';
    RAISE NOTICE 'PASSED 4: recalled stock cannot be dispensed';

    ASSERT EXISTS (SELECT 1 FROM audit_log WHERE tablename = 'medwarehouse'
                   AND (newrow->>'inventoryid')::int = v_item.inventoryid),
           'no audit row';
    RAISE NOTICE 'PASSED 5: the change was audited';

    v_blocked := FALSE;
    BEGIN
        PERFORM fn_trace_batch('NO-SUCH-BATCH');
    EXCEPTION WHEN no_data_found THEN
        v_blocked := TRUE;
    END;
    ASSERT v_blocked, 'unknown batch was accepted';
    RAISE NOTICE 'PASSED 6: unknown batch raises an exception';
END $$;
ROLLBACK;
```

</details>

![All six tests passed](screenshots/15-set2-tests.png)

*All six tests passed*
