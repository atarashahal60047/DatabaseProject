-- ==================================================================
-- fn_dispensing_queue(p_ward) - returns a ref cursor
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
