-- ==================================================================
-- main2.sql - main program 2: recall of a batch used by main1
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
