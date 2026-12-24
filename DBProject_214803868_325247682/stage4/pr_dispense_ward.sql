-- ==================================================================
-- pr_dispense_ward - dispenses the prescriptions of a ward by priority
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
