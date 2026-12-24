-- ==================================================================
-- BONUS: tests.sql - automatic tests. Run the WHOLE file.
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
