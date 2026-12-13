-- ============================================================
-- Stage C: integrating the pharmacy system with the laboratory system
-- The lab data is first loaded into a temporary schema, lab_temp,
-- and then moved into the public schema.
-- All commands run as one transaction: if one fails, nothing is saved.
-- ============================================================

BEGIN;

-- ============================================================
-- Step 1: add a new ward (21) - Outpatient & Lab
-- Lab patients had no ward, and in our system every patient must have one.
-- Number 21 was chosen because numbers 1-20 are already taken.
-- ============================================================
INSERT INTO public.ward (wardid, floor, wardtype, capacity, headnumid, phone)
VALUES (21, 0, 'Outpatient & Lab', 200, '000000000', '03-6974000')
ON CONFLICT (wardid) DO NOTHING;

-- ============================================================
-- Step 2: merge the doctors into our doctor table
-- The integer ID is converted to a 9-character ID (left-padded with zeros).
-- A missing phone gets a default value, and an email is built from the name and ID.
-- A doctor whose ID already exists is not added.
-- ============================================================
INSERT INTO public.doctor (doctorid, licensenum, firstname, lastname, specialty, phone, email)
SELECT 
    LPAD(d.doctorid::text, 9, '0')::character(9),
    d.licensenumber,
    d.firstname,
    d.lastname,
    d.specialty,
    COALESCE(NULLIF(TRIM(d.phone), ''), '03-6970000'),
    LOWER(REGEXP_REPLACE(d.firstname || '.' || d.lastname || d.doctorid, '[^a-zA-Z0-9.]', '', 'g')) || '@ichilov.org.il'
FROM lab_temp.doctor d
ON CONFLICT (doctorid) DO NOTHING;

-- ============================================================
-- Step 3: merge the patients by national ID number
-- Gender is converted from M/F to Male/Female; any other or missing value
-- is stored as Female (our table constraint allows only these two values).
-- Missing phone and address get default values; patients are assigned to ward 21.
-- A patient whose ID number already exists is not added.
-- ============================================================
INSERT INTO public.patient (id, firstname, lastname, dateofbirth, gender, phone, address, wardid)
SELECT 
    p.idnumber::character(9),
    p.firstname,
    p.lastname,
    p.dateofbirth,
    CASE UPPER(TRIM(COALESCE(p.gender, '')))
        WHEN 'M' THEN 'Male'
        WHEN 'F' THEN 'Female'
        ELSE 'Female'
    END,
    COALESCE(NULLIF(TRIM(p.phone), ''), '050-0000000'),
    'Tel Aviv (Lab Outpatient)',
    21
FROM lab_temp.patient p
ON CONFLICT (id) DO NOTHING;

-- ============================================================
-- Step 4: create the 6 laboratory tables in the public schema
-- Test type, lab technician, test order, lab test, test result and alert.
-- Foreign keys link the test orders to the shared patients and doctors.
-- ============================================================
CREATE TABLE public.testtype (
    testtypeid integer PRIMARY KEY,
    testcode character varying NOT NULL,
    testname character varying NOT NULL,
    category character varying,
    defaultunit character varying
);

CREATE TABLE public.labtechnician (
    technicianid integer PRIMARY KEY,
    firstname character varying NOT NULL,
    lastname character varying NOT NULL,
    certificationnumber character varying NOT NULL,
    certificationexpireson date NOT NULL,
    phone character varying
);

CREATE TABLE public.testorder (
    orderid integer PRIMARY KEY,
    orderedat timestamp without time zone NOT NULL,
    priority character varying NOT NULL,
    notes text,
    patientid character(9) NOT NULL REFERENCES public.patient(id),
    doctorid character(9) NOT NULL REFERENCES public.doctor(doctorid)
);

CREATE TABLE public.labtest (
    labtestid integer PRIMARY KEY,
    status character varying NOT NULL,
    performedlocation character varying,
    scheduledat timestamp without time zone,
    startedat timestamp without time zone,
    completedat timestamp without time zone,
    orderid integer NOT NULL REFERENCES public.testorder(orderid),
    testtypeid integer NOT NULL REFERENCES public.testtype(testtypeid),
    technicianid integer REFERENCES public.labtechnician(technicianid)
);

CREATE TABLE public.testresult (
    resultid integer PRIMARY KEY,
    numericvalue numeric,
    textvalue text,
    unit character varying,
    resultedat timestamp without time zone NOT NULL,
    isabnormal boolean NOT NULL,
    labtestid integer NOT NULL REFERENCES public.labtest(labtestid)
);

CREATE TABLE public.labalert (
    alertid integer PRIMARY KEY,
    severity character varying NOT NULL,
    message text NOT NULL,
    createdat timestamp without time zone NOT NULL,
    status character varying NOT NULL,
    acknowledgedat timestamp without time zone,
    resultid integer NOT NULL REFERENCES public.testresult(resultid)
);

-- ============================================================
-- Step 5: move the lab data into the new tables
-- Order matters: parent tables first, then the tables that reference them.
-- In test orders the internal patient ID is replaced by the national ID number.
-- ============================================================
INSERT INTO public.testtype
SELECT testtypeid, testcode, testname, category, defaultunit
FROM lab_temp.testtype;

INSERT INTO public.labtechnician
SELECT technicianid, firstname, lastname, certificationnumber, certificationexpireson, phone
FROM lab_temp.labtechnician;

INSERT INTO public.testorder (orderid, orderedat, priority, notes, patientid, doctorid)
SELECT 
    o.orderid,
    o.orderedat,
    o.priority,
    o.notes,
    p.idnumber::character(9),
    LPAD(o.doctorid::text, 9, '0')::character(9)
FROM lab_temp.testorder o
JOIN lab_temp.patient p ON o.patientid = p.patientid;

INSERT INTO public.labtest
SELECT labtestid, status, performedlocation, scheduledat, startedat, completedat, orderid, testtypeid, technicianid
FROM lab_temp.labtest;

INSERT INTO public.testresult
SELECT resultid, numericvalue, textvalue, unit, resultedat, isabnormal, labtestid
FROM lab_temp.testresult;

INSERT INTO public.labalert
SELECT alertid, severity, message, createdat, status, acknowledgedat, resultid
FROM lab_temp.labalert;

-- ============================================================
-- Step 6: drop the temporary lab_temp schema after the data was moved
-- ============================================================
DROP SCHEMA lab_temp CASCADE;

COMMIT;