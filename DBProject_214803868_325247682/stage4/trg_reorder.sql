-- ==================================================================
-- trg_reorder - automatic reorder requests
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
