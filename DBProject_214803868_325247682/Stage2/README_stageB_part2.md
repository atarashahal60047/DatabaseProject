# דוח הפרויקט – שלב ב (המשך)

> **איך משתמשים בקובץ הזה:** מעתיקים את התוכן ל־README של הגיט, אחרי סעיפי השאילתות. את התיקייה `screenshots` שמים באותה תיקייה שבה נמצא ה־README, וכך התמונות יוצגו אוטומטית. מתחת לכל שורת 📷 כתוב שם התמונה.

---

## 8. ROLLBACK

**תיאור:** עובד מחסן הזין בטעות הוספה של 200 יחידות לשלוש אצוות במחסן (`InventoryID` 1, 2, 3). לפני שמירת השינוי גילינו את הטעות וביטלנו אותו עם `ROLLBACK`.

הקוד נמצא ב־`RollbackCommit.sql` (דוגמה 8).

**לפני העדכון** – כמויות המלאי של 3 האצוות, וסך המלאי במחסן (132196):

📷 `8.1-before.png`

![8.1-before](screenshots/RollbackCommit/8.1-before.png)

📷 `8.1-total.png`

![8.1-total](screenshots/RollbackCommit/8.1-total.png)

**הרצת העדכון** (`BEGIN` ואז `UPDATE`):

📷 `8.2-update.png`

![8.2-update](screenshots/RollbackCommit/8.2-update.png)

**אחרי העדכון, לפני `ROLLBACK`** – הכמויות גדלו ב־200 והסך עלה ל־132796:

📷 `8.2-after.png`

![8.2-after](screenshots/RollbackCommit/8.2-after.png)

📷 `8.2-total.png`

![8.2-total](screenshots/RollbackCommit/8.2-total.png)

**אחרי `ROLLBACK`** – הכמויות והסך חזרו לערכים המקוריים (122, 455, 368 וסך 132196):

📷 `8.3-after.png`

![8.3-after](screenshots/RollbackCommit/8.3-after.png)

📷 `8.3-total.png`

![8.3-total](screenshots/RollbackCommit/8.3-total.png)

**מסקנה:** כל עוד לא בוצע `COMMIT`, השינוי קיים רק בתוך הטרנזקציה. `ROLLBACK` מבטל אותו והמצב חוזר בדיוק למה שהיה.

---

## 9. COMMIT

**תיאור:** הרוקח מאשר שלושה מרשמים שממתינים (`Pending`) ומעביר אותם לסטטוס `Active` (מרשמים 50003, 50005, 50028). השינוי נשמר עם `COMMIT`.

הקוד נמצא ב־`RollbackCommit.sql` (דוגמה 9).

**לפני העדכון** – הסטטוס של שלושת המרשמים: `Pending`:

📷 `9.1-before.png`

![9.1-before](screenshots/RollbackCommit/9.1-before.png)

**הרצת העדכון** (`BEGIN` ואז `UPDATE`):

📷 `9.2-update.png`

![9.2-update](screenshots/RollbackCommit/9.2-update.png)

**אחרי העדכון, לפני `COMMIT`** – הסטטוס: `Active`:

📷 `9.2-after.png`

![9.2-after](screenshots/RollbackCommit/9.2-after.png)

**אחרי `COMMIT`** – הסטטוס נשאר `Active`:

📷 `9.3-after.png`

![9.3-after](screenshots/RollbackCommit/9.3-after.png)

**מסקנה:** אחרי `COMMIT` השינוי נשמר סופית בבסיס הנתונים. בהרצה חוזרת של `COMMIT` התקבלה האזהרה `there is no transaction in progress`, כי הטרנזקציה כבר נסגרה והשינוי כבר נשמר.

---

## 10. אילוצים (Constraints)

הקוד נמצא ב־`Constraints.sql`.

### אילוץ 1 – סטטוס מרשם מתוך רשימה סגורה

- **השינוי:**
  ```sql
  ALTER TABLE PRESCRIPTION
  ADD CONSTRAINT chk_prescription_status
  CHECK (Status IN ('Pending', 'Active', 'Completed', 'Cancelled'));
  ```
- **מוטיבציה:** המסכים והשאילתות שלנו מסננים לפי מילים מדויקות (`'Pending'`, `'Cancelled'` ...). אם יוזן סטטוס כמו `'Approved'` או `'pending'` באות קטנה, המרשם פשוט ייעלם מהסינון בלי שאף אחד ישים לב.
- **תועלת:** שמירה על נתונים אחידים, ושאילתות שנותנות תוצאה נכונה.

📷 `C1-alter.png`

![C1-alter](screenshots/Constraints/C1-alter.png)

- **ניסיון הכנסה שסותר את האילוץ:** מרשם עם `Status = 'Approved'`.
- **התוצאה:** שגיאה `violates check constraint "chk_prescription_status"`.

📷 `C1-error.png`

![C1-error](screenshots/Constraints/C1-error.png)

### אילוץ 2 – מספר אצווה ייחודי

- **השינוי:**
  ```sql
  ALTER TABLE MEDWAREHOUSE
  ADD CONSTRAINT uq_medwarehouse_batch
  UNIQUE (BatchNumber);
  ```
- **מוטיבציה:** מספר אצווה מזהה אצווה פיזית אחת במחסן. אם שתי רשומות מחזיקות את אותו מספר, אי אפשר לדעת איזו תרופה ואיזה תאריך תפוגה שייכים לה (חשוב במיוחד לאיתור אצווה פגומה).
- **תועלת:** מניעת כפילויות, ובנוסף PostgreSQL יוצר אוטומטית אינדקס על העמודה, כך שחיפוש לפי אצווה גם יהיה מהיר.

📷 `C2-alter.png`

![C2-alter](screenshots/Constraints/C2-alter.png)

- **ניסיון הכנסה שסותר את האילוץ:** רשומה חדשה עם `BatchNumber = 'BATCH-2026-B001'` שכבר קיים.
- **התוצאה:**
  ```
  ERROR:  duplicate key value violates unique constraint "uq_medwarehouse_batch"
  Key (batchnumber)=(BATCH-2026-B001) already exists.
  SQL state: 23505
  ```

### אילוץ 3 – סף מינימום חיובי

- **השינוי:**
  ```sql
  ALTER TABLE MEDWAREHOUSE
  ADD CONSTRAINT chk_medwarehouse_threshold
  CHECK (MinimumThreshold > 0);
  ```
  (הפקודה הצליחה: `Query returned successfully`)
- **מוטיבציה:** התראת "מלאי נמוך" נבדקת לפי `QuantityInStock < MinimumThreshold`. אם הסף הוא 0 או שלילי, ההתראה לעולם לא תופעל.
- **תועלת:** התראות המלאי (מסך הדשבורד) תמיד יעבדו, והמלצת ההזמנה לא תתבסס על סף חסר משמעות.
- **ניסיון הכנסה שסותר את האילוץ:** רשומה עם `MinimumThreshold = 0`.
- **התוצאה:** שגיאה `violates check constraint "chk_medwarehouse_threshold"`.

📷 `C3-error.png`

![C3-error](screenshots/Constraints/C3-error.png)

### רשימת האילוצים שנוספו

📷 `constraints-list.png`

![constraints-list](screenshots/Constraints/constraints-list.png)

---

## 11. אינדקסים

הקוד נמצא ב־`Index.sql`. בכל בדיקה הרצנו `EXPLAIN (ANALYZE, BUFFERS)` לפני יצירת האינדקס ואחריה, שלוש פעמים, ורשמנו את זמן ההרצה האחרון (`Execution Time`).

### אינדקס 1 – שנה וחודש של `DateIssued`

```sql
CREATE INDEX idx_prescription_issued_ym
ON PRESCRIPTION ((EXTRACT(YEAR FROM DateIssued)), (EXTRACT(MONTH FROM DateIssued)));
```

- **מוטיבציה:** הרבה מהשאילתות שלנו מסננות לפי שנה וחודש עם `EXTRACT`. אינדקס רגיל על `DateIssued` לא היה עוזר, כי העמודה עטופה בפונקציה. לכן האינדקס נבנה על אותם ביטויים בדיוק.
- **שאילתת הבדיקה:** התפלגות מרשמים לפי מחלקה באוקטובר 2026 (שאילתא S6).

| | סוג סריקה על PRESCRIPTION | זמן הרצה |
|---|---|---|
| לפני | Seq Scan | 12.185 ms |
| אחרי | Bitmap Index Scan | 1.355 ms |

📷 `I1-before-query.png` (השאילתא)

![I1-before-query](screenshots/Indexes/I1-before-query.png)

📷 `I1-before.png` (לפני האינדקס)

![I1-before](screenshots/Indexes/I1-before.png)

📷 `I1-create.png` (יצירת האינדקס)

![I1-create](screenshots/Indexes/I1-create.png)

📷 `I1-after.png` (אחרי האינדקס)

![I1-after](screenshots/Indexes/I1-after.png)

- **הסבר התוצאה:** לפני האינדקס PostgreSQL קרא את כל 20,000 המרשמים, חישב לכל שורה את השנה והחודש, וזרק 18,307 שורות. אחרי האינדקס הוא מגיע ישירות ל־1,693 השורות של אוקטובר 2026. השאילתא הואצה פי 9 בערך.

### אינדקס 2 – `PRESCRIPTION(MedicationCode)`

```sql
CREATE INDEX idx_prescription_medication
ON PRESCRIPTION (MedicationCode);
```

- **מוטיבציה:** PostgreSQL לא יוצר אינדקס אוטומטית על מפתח זר. כל פתיחת "כל המרשמים של תרופה" וכל חיבור בין `MEDICATION` ל־`PRESCRIPTION` (למשל שאילתות S2 ו־S9) צריכים אותו.
- **שאילתת הבדיקה:** כל המרשמים של תרופה 1395 עם שמות המטופלים.

| | סוג סריקה על PRESCRIPTION | זמן הרצה |
|---|---|---|
| לפני | Seq Scan | 2.523 ms |
| אחרי | Bitmap Index Scan | 0.507 ms |

📷 `I2-before.png` (לפני האינדקס)

![I2-before](screenshots/Indexes/I2-before.png)

📷 `I2-create.png` (יצירת האינדקס)

![I2-create](screenshots/Indexes/I2-create.png)

📷 `I2-after.png` (אחרי האינדקס)

![I2-after](screenshots/Indexes/I2-after.png)

- **הסבר התוצאה:** התרופה מופיעה ב־62 מרשמים מתוך 20,000, כלומר חלק קטן מאוד מהטבלה. בלי אינדקס נקראת כל הטבלה וזורקים 19,938 שורות, ועם אינדקס נקראות רק 62 השורות הרלוונטיות. השאילתא הואצה פי 5 בערך.

### אינדקס 3 – `DISPENSING(DispenseStatus, DispenseDate)`

```sql
CREATE INDEX idx_dispensing_status_date
ON DISPENSING (DispenseStatus, DispenseDate);
```

- **מוטיבציה:** במסך החלוקה מסננים לפי סטטוס ואז לפי טווח תאריכים, ושאילתות D1, D3 ו־U3 משתמשות באותן שתי עמודות. העמודה עם השוויון (`DispenseStatus`) באה ראשונה והעמודה עם הטווח (`DispenseDate`) שנייה.
- **שאילתת הבדיקה:** חלוקות מבוטלות בין ינואר למרץ 2026.

| | סוג סריקה על DISPENSING | זמן הרצה |
|---|---|---|
| לפני | Seq Scan | 3.829 ms |
| אחרי | Bitmap Index Scan | 1.261 ms |

📷 `I3-before.png` (לפני האינדקס)

![I3-before](screenshots/Indexes/I3-before.png)

📷 `I3-create.png` (יצירת האינדקס)

![I3-create](screenshots/Indexes/I3-create.png)

📷 `I3-after.png` (אחרי האינדקס)

![I3-after](screenshots/Indexes/I3-after.png)

- **הסבר התוצאה:** האינדקס המורכב מצמצם קודם לפי הסטטוס ואז לפי טווח התאריכים, ולכן נקראות רק 1,004 שורות (כ־5%) במקום כל 20,000, וזורקים 18,996 שורות פחות. השאילתא הואצה פי 3 בערך.

### הערות לתוצאות (חשוב להגנה)

- אינדקס עוזר כשהשאילתא מחזירה **חלק קטן** מהטבלה. אם היא מחזירה חלק גדול, PostgreSQL ימשיך לבחור ב־Seq Scan, וזה תקין.
- אחרי יצירת אינדקס מריצים `ANALYZE` כדי שהסטטיסטיקות יתעדכנו והאופטימייזר ישתמש בו.
- בבדיקת אינדקס 3 כתבנו את טווח התאריכים עם `>=` ו־`<`. בשאילתות D1 ו־U3 משתמשים ב־`EXTRACT`, ושם אינדקס רגיל על התאריך לא ישמש.
- לאינדקס יש מחיר: הוא תופס מקום ומאט מעט `INSERT`, `UPDATE` ו־`DELETE`, ולכן לא יוצרים אינדקס על כל עמודה.
