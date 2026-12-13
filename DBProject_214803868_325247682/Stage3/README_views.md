<div dir="rtl">

## מבטים (Views)

בשלב זה יצרנו שני מבטים, אחד לכל אגף מקורי: אגף בית המרקחת (האגף שלנו) ואגף המעבדה (האגף שקיבלנו). כל מבט משלב כמה טבלאות, ועליו כתבנו שתי שאילתות. כל הפקודות נמצאות בקובץ `Views.sql`.

### מבט 1: `v_pharmacy_prescriptions` (אגף בית המרקחת)

**תיאור:** המבט מציג כל מרשם יחד עם פרטי המטופל, התרופה ומצב המלאי שלה במחסן. הוא משלב את הטבלאות `prescription`, `patient`, `medication` ו־`medwarehouse`.

**הצורך העסקי:** בית המרקחת צריך לעקוב אחרי מרשמים מול המלאי, בלי לכתוב בכל פעם חיבור של ארבע טבלאות.

<div dir="ltr">

```sql
CREATE OR REPLACE VIEW v_pharmacy_prescriptions AS
SELECT pr.PrescriptionCode, pr.DateIssued, pr.UrgencyStatus, pr.Status,
       pr.QuantityRequested,
       p.ID AS PatientID, p.FirstName || ' ' || p.LastName AS PatientName, p.WardID,
       m.MedicationCode, m.MedName,
       mw.QuantityInStock, mw.MinimumThreshold, mw.ExpirationDate
FROM prescription pr
JOIN patient p       ON p.ID = pr.PatientID
JOIN medication m    ON m.MedicationCode = pr.MedicationCode
JOIN medwarehouse mw ON mw.InventoryID = m.InventoryID;
```

</div>

**שליפה מהמבט:**

<div dir="ltr">

```sql
SELECT * FROM v_pharmacy_prescriptions LIMIT 10;
```

</div>

📷 **10 רשומות ממבט בית המרקחת**

<img width="1345" height="876" alt="view1_pharmacy_select" src="https://github.com/user-attachments/assets/7e2977fb-bab4-4eb3-9df3-2c630e84b173" />


#### שאילתה 1.1: תרופות בחוסר שיש להן מרשמים פתוחים

**תיאור:** תרופות שהמלאי שלהן נמוך מהמינימום ועדיין יש להן מרשמים במצב `Active` או `Pending`, כדי לדעת מה להזמין בדחיפות. התוצאות ממוינות לפי הכמות המבוקשת.

<div dir="ltr">

```sql
SELECT MedicationCode, MedName, QuantityInStock, MinimumThreshold,
       COUNT(*) AS open_prescriptions,
       SUM(QuantityRequested) AS total_requested
FROM v_pharmacy_prescriptions
WHERE Status IN ('Active', 'Pending')
  AND QuantityInStock < MinimumThreshold
GROUP BY MedicationCode, MedName, QuantityInStock, MinimumThreshold
ORDER BY total_requested DESC;
```

</div>

**פלט:** 7 תרופות. בראש הרשימה Ketamine 139 עם 475 יחידות מבוקשות.

📷 **פלט שאילתה 1.1** 

<img width="1637" height="951" alt="view1_query1_low_stock" src="https://github.com/user-attachments/assets/8bf82a98-9a26-4ed0-bfc1-9fd42d00e70e" />

#### שאילתה 1.2: מרשמי חירום ממתינים לפי מחלקה

**תיאור:** לכל מחלקה, מספר מרשמי החירום שעדיין ממתינים ומספר המטופלים שהם שייכים להם, כדי לקבוע סדר עדיפויות בטיפול.

<div dir="ltr">

```sql
SELECT WardID, COUNT(*) AS emergency_pending,
       COUNT(DISTINCT PatientID) AS patients
FROM v_pharmacy_prescriptions
WHERE UrgencyStatus = 'Emergency' AND Status = 'Pending'
GROUP BY WardID
ORDER BY emergency_pending DESC;
```

</div>

**פלט:** 20 מחלקות. מחלקה 15 בראש עם 114 מרשמים של 33 מטופלים.

📷 **פלט שאילתה 1.2** 

<img width="1642" height="917" alt="view1_query2_emergency_by_ward" src="https://github.com/user-attachments/assets/fede1353-d9b1-489c-b008-2c50e3baf87e" />


### מבט 2: `v_lab_results` (אגף המעבדה)

**תיאור:** המבט מציג כל תוצאת בדיקה יחד עם סוג הבדיקה, ההזמנה והמטופל. הוא משלב את הטבלאות `testresult`, `labtest`, `testtype`, `testorder` ו־`patient`.

**הצורך העסקי:** צוות המעבדה מקבל תמונה מלאה של כל תוצאה ויכול לעקוב אחרי תוצאות חריגות.

<div dir="ltr">

```sql
CREATE OR REPLACE VIEW v_lab_results AS
SELECT r.ResultID, r.ResultedAt, r.NumericValue, r.TextValue, r.Unit, r.IsAbnormal,
       t.LabTestID, tt.TestName, tt.Category,
       o.OrderID, o.Priority, o.DoctorID,
       p.ID AS PatientID, p.FirstName || ' ' || p.LastName AS PatientName
FROM testresult r
JOIN labtest t    ON t.LabTestID = r.LabTestID
JOIN testtype tt  ON tt.TestTypeID = t.TestTypeID
JOIN testorder o  ON o.OrderID = t.OrderID
JOIN patient p    ON p.ID = o.PatientID;
```

</div>

**שליפה מהמבט:**

<div dir="ltr">

```sql
SELECT * FROM v_lab_results LIMIT 10;
```

</div>

📷 **10 רשומות ממבט המעבדה** 
<img width="1827" height="842" alt="view2_lab_select" src="https://github.com/user-attachments/assets/982648b8-f8ba-444b-8f86-9901026bbb8a" />


#### שאילתה 2.1: אחוז התוצאות החריגות לכל בדיקה

**תיאור:** לכל בדיקה, מספר התוצאות, מספר החריגות ואחוז החריגות, כדי לזהות בדיקות עם שיעור חריגות גבוה.

<div dir="ltr">

```sql
SELECT TestName, Category,
       COUNT(*) AS total_results,
       COUNT(*) FILTER (WHERE IsAbnormal) AS abnormal_results,
       ROUND(100.0 * COUNT(*) FILTER (WHERE IsAbnormal) / COUNT(*), 1) AS abnormal_percent
FROM v_lab_results
GROUP BY TestName, Category
ORDER BY abnormal_percent DESC;
```

</div>

**פלט:** 404 שורות. בראש הרשימה HDL Cholesterol עם 22.3% חריגות.

📷 **פלט שאילתה 2.1**

<img width="1915" height="900" alt="view2_query1_abnormal_percent" src="https://github.com/user-attachments/assets/740ed28a-c123-423c-982d-c8f30d6649f5" />

#### שאילתה 2.2: עשרת המטופלים עם הכי הרבה תוצאות חריגות

**תיאור:** המטופלים שיש להם הכי הרבה תוצאות חריגות ומועד התוצאה החריגה האחרונה שלהם, לצורך מעקב רפואי.

<div dir="ltr">

```sql
SELECT PatientID, PatientName,
       COUNT(*) AS abnormal_results,
       MAX(ResultedAt) AS last_abnormal
FROM v_lab_results
WHERE IsAbnormal
GROUP BY PatientID, PatientName
ORDER BY abnormal_results DESC, last_abnormal DESC
LIMIT 10;
```

</div>

**פלט:** 10 מטופלים, עם עד 11 תוצאות חריגות לכל אחד.

📷 **פלט שאילתה 2.2** 
<img width="1911" height="927" alt="view2_query2_top_patients" src="https://github.com/user-attachments/assets/4444ea78-cf59-435e-bc0a-f1e828c94888" />

</div>
