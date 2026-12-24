-- ==================================================================
-- trg_block_recalled - no stock may leave a recalled batch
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
