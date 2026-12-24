-- ==================================================================
-- fn_trace_batch(p_batch) - who received medication from a batch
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
