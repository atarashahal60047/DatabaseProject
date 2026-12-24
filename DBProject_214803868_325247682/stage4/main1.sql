-- ==================================================================
-- main1.sql - main program 1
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
