-- ==================================================================
-- pr_recall_batch - recall a defective batch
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
