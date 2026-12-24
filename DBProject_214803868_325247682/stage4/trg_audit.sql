-- ==================================================================
-- BONUS: trg_audit - audit trail with JSONB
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
