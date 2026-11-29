# פרויקט בבסיסי נתונים: מערכת ניהול בית מרקחת בבית חולים

* **שמות מגישות:** הודיה אריאל ועטרה שחל
* **מערכת:** מערכת ניהול בית מרקחת בבית חולים (Hospital Pharmacy Management System)
* **היחידה הנבחרת:** בית מרקחת קליני, ניהול מלאי, ניפוק תרופות ומרשמים רפואיים.

---

## תוכן עניינים
1. [מבוא והגדרת המערכת](#1-מבוא-והגדרת-המערכת)
2. [מסכי המערכת וקישור לאפליקציה](#2-מסכי-המערכת-וקישור-לאפליקציה)
3. [תרשימי ERD ו-DSD](#3-תרשימי-erd-ו-dsd)
4. [החלטות עיצוב ונימוקים](#4-החלטות-עיצוב-ונימוקים)
5. [מילון נתונים (Data Dictionary)](#5-מילון-נתונים-data-dictionary)

---

## 1. מבוא והגדרת המערכת
מערכת זו נועדה לנהל ולייעל את הפעילות השוטפת של בית המרקחת בבית חולים, תוך שמירה על בטיחות המטופלים ובקרה הדוקה על מלאי התרופות.

* **הנתונים הנשמרים במערכת:** 
  המידע המנוהל כולל את פרטי המחלקות השונות בבית החולים (קומה, סוג, קיבולת ומנהל), המטופלים המאושפזים, הרופאים המטפלים והתמחויותיהם, מלאי מחסן התרופות (כולל מעקב אחרי מספרי אצווה ותאריכי תפוגה), מרשמים רפואיים, ותיעוד פעולות הניפוק של הרוקחים. כמו כן, המערכת מנהלת קטגוריות מתקדמות של תרופות באמצעות ירושה (תרופות רגילות, תרופות הדורשות קירור, ותרופות מפוקחות/כספת).
* **הפונקציונאליות העיקרית:**
  ניהול מלאי מדויק, התראות על ספי סף, הפקת מרשמים על ידי רופאים מורשים, מעקב אחר ניפוק תרופות בפועל למחלקות ולמטופלים, וקשור ישיר בין פריטי המלאי לניפוקים.

---

## 2. מסכי המערכת וקישור לאפליקציה
אפיון וממשק המערכת פותחו באמצעות כלי בינה מלאכותית:

* **קישור לאפליקציה ב-AI Studio:** [צפייה במערכת ב-AI Studio](https://ai.studio/apps/d51ad7f2-c96a-4964-867f-897af97771a4)

### צילומי מסך של האפיון:

1. **מסך ראשי (Dashboard)**
   <div align="center">
     <img width="600" alt="Dashboard" src="https://github.com/user-attachments/assets/508b52e0-500d-4846-8f8d-3a5390931498" />
   </div>

2. **מסך ניהול תרופות ומלאי (Medications & Inventory)**
   <div align="center">
     <img width="600" alt="Medications and Inventory" src="https://github.com/user-attachments/assets/e4bf7b2e-86fd-4097-a95e-4a5511ed1df9" />
   </div>

3. **מסך ניהול מרשמים (Prescriptions)**
   <div align="center">
     <img width="600" alt="Prescriptions" src="https://github.com/user-attachments/assets/aee21311-4831-4526-b922-3bd6a5f2e277" />
   </div>

4. **מסך חלוקה וניפוק (Dispensing)**
   <div align="center">
     <img width="600" alt="Dispensing" src="https://github.com/user-attachments/assets/fb8cc37f-a5bd-405d-8af7-501af3a7656b" />
   </div>

---

## 3. תרשימי ERD ו-DSD
להלן מודל הנתונים העיצוב (ERD) ודיאגרמת מבנה הנתונים (DSD) של המערכת:

* **תרשים ERD:**
  <div align="center">
    <img width="800" alt="ERD Diagram" src="https://github.com/user-attachments/assets/7a58bac1-dc3e-46d9-9ad6-be7bb6ef5562" />
  </div>

* **תרשים DSD (בסיס הנתונים):**
  <div align="center">
    <img width="800" alt="DSD Schema" src="https://github.com/user-attachments/assets/8846d2c1-d931-4a8e-a5cd-419844f598e2" />
  </div>

---

## 4. החלטות עיצוב ונימוקים
במהלך תכנון מסד הנתונים ונירמולו לרמה השלישית (3NF), נתקבלו מספר החלטות אדריכליות מרכזיות:
1. **מימוש ירושה בתרופות (`MEDICATION` ותתי-הטבלאות):**
   * *החלטה:* קיימת טבלת אב ראשית (`MEDICATION`) המרכזת את הנתונים הכלליים של כל תרופה, לצד טבלאות מומחות (`REGULARMED`, `FRIDGEMED`, `SPECIALMED`).
   * *נימוק:* מאפשר הפרדה נקייה של מאפיינים ייחודיים (כגון טווח טמפרטורות למקרר או קוד כספת לתרופות מפוקחות) מבלי להעמיס שדות ריקים (`NULL`) מיותרים בטבלה הראשית.
2. **אילוצי תוקף ובדיקות (`CHECK` & `DEFAULT`):**
   * בטבלת המטופלים (`PATIENT`) הוגדר ערך ברירת מחדל למגדר (`Female`) יחד עם אילוץ תקינות.
   * בטבלת המחלקות (`WARD`) הוגבל מספר הקומה לטווח שבין 7- ל-10, והקיבולת חויבה להיות גדולה מ-0 לשמירה על הגיוון העסקי של המערכת.
3. **ניהול קשר רב-רבים בניפוק (`DRAWN_FROM`):**
   * *החלטה:* הפרדת פעולת הניפוק מהמלאי באמצעות טבלת קשר ייעודית.
   * *נימוק:* מאפשר מעקב מדויק במקרים שבהם ניפוק מרשם נלקח ממספר פריטי מלאי או אצוות שונות במחסן.

---

## 5. מילון נתונים (Data Dictionary)

### טבלת מחלקות (WARD)
| שם השדה | סוג נתון | מפתח | תיאור השדה |
| :--- | :--- | :--- | :--- |
| `WardID` | INT | PK | מזהה חד-חד ערכי של המחלקה |
| `Floor` | INT | - | מספר הקומה בה נמצאת המחלקה (בין 7- ל-10) |
| `WardType` | VARCHAR(50) | - | סוג המחלקה (למשל: כירורגיה, פנימית) |
| `Capacity` | INT | - | קיבולת המטופלים המקסימלית (גדול מ-0) |
| `HeadNumID` | CHAR(9) | - | תעודת הזהות של מנהל המחלקה |
| `Phone` | VARCHAR(15) | - | מספר טלפון ליצירת קשר עם המחלקה |

### טבלת מטופלים (PATIENT)
| שם השדה | סוג נתון | מפתח | תיאור השדה |
| :--- | :--- | :--- | :--- |
| `ID` | CHAR(9) | PK | תעודת זהות של המטופל |
| `FirstName` | VARCHAR(50) | - | שם פרטי של המטופל |
| `LastName` | VARCHAR(50) | - | שם משפחה של המטופל |
| `DateOfBirth` | DATE | - | תאריך לידה של המטופל |
| `Gender` | VARCHAR(10) | - | מגדר (Male / Female, ברירת מחדל: Female) |
| `Phone` | VARCHAR(15) | - | מספר טלפון אישי |
| `Address` | VARCHAR(100) | - | כתובת מגורים |
| `WardID` | INT | FK | מזהה המחלקה שבה המטופל מאושפז |

### טבלת רופאים (DOCTOR)
| שם השדה | סוג נתון | מפתח | תיאור השדה |
| :--- | :--- | :--- | :--- |
| `DoctorID` | CHAR(9) | PK | תעודת זהות של הרופא |
| `LicenseNum` | VARCHAR(20) | - | מספר רישיון רפואי |
| `FirstName` | VARCHAR(50) | - | שם פרטי של הרופא |
| `LastName` | VARCHAR(50) | - | שם משפחה של הרופא |
| `Specialty` | VARCHAR(50) | - | התמחות רפואית |
| `Phone` | VARCHAR(15) | - | מספר טלפון ליצירת קשר |
| `Email` | VARCHAR(50) | - | כתובת אימייל מקצועית |

### טבלת מחסן תרופות (MEDWAREHOUSE)
| שם השדה | סוג נתון | מפתח | תיאור השדה |
| :--- | :--- | :--- | :--- |
| `InventoryID` | INT | PK | מזהה פריט במלאי |
| `QuantityInStock` | INT | - | כמות במלאי (חייב להיות גדול או שווה ל-0) |
| `MinimumThreshold` | INT | - | רף מינימלי להתראה על חוסר במלאי |
| `BatchNumber` | VARCHAR(50) | - | מספר אצווה של התרופה |
| `ExpirationDate` | DATE | - | תאריך תפוגה של התרופה |

### טבלת תרופות (MEDICATION)
| שם השדה | סוג נתון | מפתח | תיאור השדה |
| :--- | :--- | :--- | :--- |
| `MedicationCode` | INT | PK | קוד תרופה ייחודי |
| `MedName` | VARCHAR(50) | - | שם התרופה |
| `Dosage` | VARCHAR(50) | - | מינון מומלץ |
| `Form` | VARCHAR(50) | - | צורת מתן התרופה (כדור, סירופ וכו') |
| `StorageLocation` | VARCHAR(50) | - | מיקום אחסון במרפאה |
| `InventoryID` | INT | FK | קישור למלאי במחסן התרופות |

### טבלת ניפוק תרופות (DISPENSING)
| שם השדה | סוג נתון | מפתח | תיאור השדה |
| :--- | :--- | :--- | :--- |
| `DispenseID` | INT | PK | מזהה פעולת ניפוק |
| `PharmacistName` | VARCHAR(50) | - | שם הרוקח המנפק |
| `DispenseDate` | DATE | - | תאריך הניפוק |
| `QuantityDispensed` | INT | - | כמות שנופקה (חייב להיות גדול מ-0) |
| `DispenseStatus` | VARCHAR(20) | - | סטטוס הניפוק (למשל: בוצע, ממתין) |

### טבלאות ירושה של תרופות (REGULARMED, FRIDGEMED, SPECIALMED)
* **REGULARMED** (תרופות רגילות):
  * טבלה המכילה תרופות רגילות.
  * השדה `MedicationCode` משמש כמפתח ראשי (`PK`) וכמפתח זרה (`FK`) המקושר לטבלת האב `MEDICATION`.
* **FRIDGEMED** (תרופות קירור):
  * טבלה המכילה תרופות הדורשות אחסון בקירור.
  * כוללת את טווח הטמפרטורות (`TempRange`) ואת מזהה המקרר (`FridgeID`).
* **SPECIALMED** (תרופות מיוחדות ומפוקחות):
  * טבלה המכילה תרופות מיוחדות ומפוקחות.
  * כוללת את קוד הכספת (`SafeCode`).

### טבלת מרשמים (PRESCRIPTION)
| שם השדה | סוג נתון | מפתח | תיאור השדה |
| :--- | :--- | :--- | :--- |
| `PrescriptionCode` | INT | PK | קוד מרשם ייחודי |
| `DateIssued` | DATE | - | תאריך הנפקת המרשם |
| `DoseInstructions` | VARCHAR(255) | - | הוראות מינון למטופל |
| `QuantityRequested` | INT | - | כמות מבוקשת במרשם (גדול מ-0) |
| `UrgencyStatus` | VARCHAR(20) | - | רמת דחיפות |
| `Status` | VARCHAR(20) | - | סטטוס המרשם |
| `PatientID` | VARCHAR(9) | FK | מזהה המטופל המקבל |
| `DoctorID` | VARCHAR(20) | FK | מזהה הרופא הרושם |
| `DispenseID` | INT | FK | מזהה ניפוק קשור (אופציונלי) |
| `MedicationCode` | INT | FK | קוד התרופה במרשם |

### טבלת קשר מניפוק למלאי (DRAWN_FROM)
| שם השדה | סוג נתון | מפתח | תיאור השדה |
| :--- | :--- | :--- | :--- |
| `DispenseID` | INT | PK/FK | מזהה פעולת הניפוק |
| `InventoryID` | INT | PK/FK | מזהה פריט המלאי ממנו נלקחה התרופה |



# פרויקט ניהול מסד נתונים - מערכת בית חולים (Hospital Pharmacy DB)

מסמך זה מתאר את תהליכי האכלוס (Data Seeding), הגיבוי והשחזור שבוצעו במסגרת ניהול מסד הנתונים של המערכת.

---

## 1. שיטות הכנסת הנתונים (Data Population Methods)
בפרויקט זה הוגדרו והודגמו **שלוש שיטות שונות** להכנסת נתונים לבסיס הנתונים, במיוחד לצורך טעינת נפחים גדולים (כגון למעלה מ-20,000 רשומות בטבלאות `DISPENSING` ו-`PRESCRIPTION`):

### שיטה 1: הכנסה ידנית / פקודות DML פרטניות (Manual / Direct INSERT)
* **תיאור:** שימוש בפקודות `INSERT` ישירות (או בסקריפטים קטנים המכילים נתוני בסיס סטטיים) עבור טבלאות קטנות או נתוני התחלתיים.
* **יישום בפרויקט:** הכנסת נתוני תשתית או מחלקות ראשוניות.

<img width="584" height="232" alt="צילום מסך 2026-11-18 191405" src="https://github.com/user-attachments/assets/37d72f17-6092-4cad-b567-aade36e4a9c2" />

<img width="566" height="83" alt="צילום מסך 2026-11-18 191356" src="https://github.com/user-attachments/assets/c5a77b16-6b67-4c58-9b12-38b7fba643a0" />


### שיטה 2: ייבוא אוטומטי באמצעות סקריפטי פייתון / Data Seeding Scripts
* **תיאור:** כתיבת סקריפטים מותאמים אישית (לדוגמה, סקריפטים בפייתון כמו `generate_dispensing.py`, `generate_prescriptions.py` וסביבות ייעודיות) המייצרים אוטומטית אלפי רשומות ריאליסטיות תוך שמירה מלאה על אילוצי שלמות נתונים (Foreign Keys, Primary Keys).
* **יישום בפרויקט:** יצירת מעל 20,000 רשומות בטבלאות `DISPENSING` ו-`PRESCRIPTION` וקובצי ה-SQL הנגזרים מהם.

<img width="570" height="362" alt="צילום מסך 2026-11-18 191807 (1)" src="https://github.com/user-attachments/assets/786fb8b0-06ca-41c4-be7e-c3a0181dd443" />

<img width="304" height="250" alt="צילום מסך 2026-11-18 191948 (1)" src="https://github.com/user-attachments/assets/18bdcf53-a037-4c01-8ead-678ef102e085" />


### שיטה 3: טעינת נתונים מקבצים חיצוניים / Bulk Import (CSV)
* **תיאור:** ייבוא המוני (Bulk Insert / Import Wizard) של קבצי נתונים חיצוניים מובנים (כגון קובץ המלאי `MEDWAREHOUSE.csv` או נתונים ממערכות חיצוניות כגון Mockaroo) אל תוך טבלאות מסד הנתונים.
* **יישום בפרויקט:** טעינת קובץ המחסן (`MEDWAREHOUSE.csv`) המכיל את נתוני המלאי ההתחלתיים (500 רשומות) באמצעות כלי הייבוא המובנה ב-DB.


<img width="598" height="158" alt="צילום מסך 2026-11-18 192627" src="https://github.com/user-attachments/assets/71b9ec64-d301-4aed-8c0a-b87fea207602" />

---

## 2. גיבוי ושחזור נתונים (Backup & Recovery)

כדי להבטיח את שרידות ואבטחת הנתונים במערכת, בוצעו תהליכי גיבוי ושחזור מלאים למסד הנתונים:

* **תהליך הגיבוי (Backup):**
  * הופק קובץ גיבוי מלא (Backup Dump / `.bak` / `.sql`) של המסד הכולל את כלל הטבלאות ואת נפח הנתונים המלא (מעל 20,000 הרשומות).
  * *צילום מסך נדרש:* צילום מסך של תהליך הפקת הגיבוי בכלי הניהול (למשל חלון ה-Backup Database) והודעת הסיום המוצלחת.


<img width="539" height="400" alt="צילום מסך 2026-11-18 182615" src="https://github.com/user-attachments/assets/25d1386c-9e84-40f9-8b39-b2c09e176154" />

<img width="419" height="99" alt="צילום מסך 2026-11-18 182629" src="https://github.com/user-attachments/assets/65fe4d45-1621-4c19-a9ef-ba3003775aa3" />


* **תהליך השחזור (Restore):**
  * מסד הנתונים שוחזר בהצלחה מתוך קובץ הגיבוי שיצרנו לסביבה נקיז, ונבדקה תקינות השליפות (`SELECT COUNT(*)`) כדי לוודא שכל 20,000+ הרשומות חזרו לשלמותן.

<img width="313" height="185" alt="צילום מסך 2026-11-18 185215" src="https://github.com/user-attachments/assets/e6563d16-57a6-4101-811f-0e70c1bda984" />

<img width="163" height="61" alt="צילום מסך 2026-11-18 185315" src="https://github.com/user-attachments/assets/8482aa85-9ffe-4388-bd31-7aa9fbbd3187" />


# דוח פרויקט – שלב ב': שאילתות, אילוצים, טרנזקציות ואינדקסים (`hospitalDB`)

## 1. שאילתות SELECT

### 1.1 שאילתות SELECT כפולות (4 שאילתות – שתי צורות לכל שאילתה)

#### שאילתא S1:
* **תיאור השאילתא:** השאילתא מציגה את כל המטופלים שקיבלו מרשמים לתרופות מיוחדות במהלך שנת 2026.
עבור כל מטופל מוצגים: מזהה המטופל, שם פרטי, שם משפחה, סוג המחלקה שבה הוא מאושפז, וכמה מרשמים מיוחדים הוא קיבל בסך הכול.
הרשימה מסודרת מהמטופל שקיבל הכי הרבה מרשמים להכי מעט.
* **צורה A:**
  * קוד:

```
SELECT p.ID, p.FirstName, p.LastName, w.WardType,
       COUNT(*) AS prescriptions_count
FROM PATIENT p
JOIN WARD w          ON p.WardID = w.WardID
JOIN PRESCRIPTION pr ON pr.PatientID = p.ID
JOIN SPECIALMED s    ON s.MedicationCode = pr.MedicationCode
WHERE EXTRACT(YEAR FROM pr.DateIssued) = 2026
GROUP BY p.ID, p.FirstName, p.LastName, w.WardType
ORDER BY prescriptions_count DESC, p.LastName;
```

  * צילום הרצה: `

    <img width="458" height="40" alt="image" src="https://github.com/user-attachments/assets/19534092-25a8-4dcd-b8db-03ca9129cb0c" />

  * צילום תוצאה (עד 5 שורות):

    <img width="450" height="121" alt="image" src="https://github.com/user-attachments/assets/a89efeca-78c6-4408-b373-64b513766f2e" />

* **צורה B:**
  * קוד:
  ```
  -- S1 - Form B
SELECT p.ID, p.FirstName, p.LastName, w.WardType,
       COUNT(*) AS prescriptions_count
FROM PATIENT p
JOIN WARD w          ON p.WardID = w.WardID
JOIN PRESCRIPTION pr ON pr.PatientID = p.ID
WHERE EXTRACT(YEAR FROM pr.DateIssued) = 2026
  AND pr.MedicationCode IN (SELECT MedicationCode FROM SPECIALMED)
GROUP BY p.ID, p.FirstName, p.LastName, w.WardType
ORDER BY prescriptions_count DESC, p.LastName;
```

  * צילום הרצה: `

    <img width="457" height="42" alt="image" src="https://github.com/user-attachments/assets/b2e6bdc3-d0c1-4946-bee8-63af9f43cdc8" />

  * צילום תוצאה (עד 5 שורות):

    <img width="446" height="129" alt="image" src="https://github.com/user-attachments/assets/71829593-8007-4697-98b8-0868fa31c6b8" />

* **הבדל בין שתי הצורות ומה יעיל יותר ולמה:**
  * **מה ההבדל ביניהן?** צורה A (`JOIN`) מחברת ישר בין טבלת המרשמים לטבלת התרופות המיוחדות לפי קוד התרופה, בעוד שצורה B (`IN`) קודם מביאה מתוך תת-שאילתא את רשימת קודי התרופות המיוחדות ואז בודקת אם כל מרשם נמצא בתוך הרשימה הזאת.
  * **מה יותר יעיל ולמה?** צורה A (`JOIN`) יצאה יותר מהירה ויעילה (`29.346 ms` לעומת `41.579 ms` בצורה B בבדיקת `EXPLAIN ANALYZE`). כשעושים `JOIN` ישיר, מסד הנתונים יכול לחבר ולסנן את הטבלאות ישר בצורה יעילה בלי לעבור דרך תת-שאילתא נפרדת שיוצרת רשימת ביניים[cite: 2, 3].

`

#### שאילתא S2:
* **תיאור השאילתא:** השאילתא מציגה את כל התרופות במערכת שלא הונפק עבורן אף מרשם בחודש אוקטובר 2026, יחד עם פרטי המלאי והתפוגה שלהן במחסן. עבור כל תרופה מוצגים: קוד התרופה, שם התרופה, מינון, מיקום האחסון, הכמות הנוכחית במלאי ותאריך התפוגה, ממוינים לפי תאריך התפוגה מהקרוב לרחוק ולאחר מכן לפי שם התרופה בסדר אלפביתי.

* **צורה A:**
  *קוד:
```
SELECT m.MedicationCode, m.MedName, m.Dosage, m.StorageLocation,
       w.QuantityInStock, w.ExpirationDate
FROM MEDICATION m
JOIN MEDWAREHOUSE w ON w.InventoryID = m.InventoryID
WHERE m.MedicationCode NOT IN (SELECT pr.MedicationCode
                               FROM PRESCRIPTION pr
                               WHERE EXTRACT(YEAR FROM pr.DateIssued) = 2026
                                 AND EXTRACT(MONTH FROM pr.DateIssued) = 10)
ORDER BY w.ExpirationDate, m.MedName;
```
  * צילום הרצה:

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/013acc9b-7219-495f-a60f-cc3698fe9672" />

  * צילום תוצאה (עד 5 שורות): `

<img width="453" height="180" alt="image" src="https://github.com/user-attachments/assets/dc1d3258-4ab0-4255-8bff-4164fc8dee7b" />

* **צורה B:**
  *קוד:
```
SELECT m.MedicationCode, m.MedName, m.Dosage, m.StorageLocation,
       w.QuantityInStock, w.ExpirationDate
FROM MEDICATION m
JOIN MEDWAREHOUSE w ON w.InventoryID = m.InventoryID
WHERE NOT EXISTS (SELECT 1
                  FROM PRESCRIPTION pr
                  WHERE pr.MedicationCode = m.MedicationCode
                    AND EXTRACT(YEAR FROM pr.DateIssued) = 2026
                    AND EXTRACT(MONTH FROM pr.DateIssued) = 10)
ORDER BY w.ExpirationDate, m.MedName;
```
  * צילום הרצה: `

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/90ef9bb6-86da-41d9-9d01-16f6589af817" />

  * צילום תוצאה (עד 5 שורות):

<img width="462" height="208" alt="image" src="https://github.com/user-attachments/assets/3d62ed15-9e22-4247-a089-729c820b7695" />

* **הבדל בין שתי הצורות ומה יעיל יותר ולמה:**
  *מה ההבדל ביניהן? צורה A משתמשת ב-NOT IN עם תת-שאילתא שמחזירה את קודי התרופות שהונפקו באוקטובר 2026, בעוד שצורה B משתמשת ב-NOT EXISTS עם תת-שאילתא מתואמת (Correlated Subquery) שבודקת עבור כל תרופה אם קיים מרשם באוקטובר 2026.   מה יותר יעיל ולמה? בבדיקת הביצועים אצלנו, צורה A (NOT IN) הייתה מהירה יותר (6.433 ms לעומת 25.136 ms בצורה B), מכיוון שתת-השאילתא של NOT IN מחושבת פעם אחת כרשימה ולא מופעלת מחדש כבדיקת קיום מתואמת לכל שורה בנפרד. יחד עם זאת, מבחינת בטיחות לוגית, NOT EXISTS (צורה B) נחשבת בדרך כלל לבטוחה יותר כאשר קיימת אפשרות לערכי NULL בעמודת ההשוואה (שבהם NOT IN עלול להחזיר תוצאה ריקה).  

#### שאילתא S3: 
* **תיאור השאילתא:** השאילתא מציגה את המחלקות בבית החולים (WARD) שבהן מטופלים קיבלו ב-14 הימים הראשונים של אוקטובר 2026 מרשמים שמכסים את כל סוגי התרופות הקיימים (Regular, Fridge ו-Special).
* **צורה A:**
  *קוד:
```
WITH med_types AS (
    SELECT MedicationCode, 'Regular' AS med_type FROM REGULARMED
    UNION ALL
    SELECT MedicationCode, 'Fridge'  AS med_type FROM FRIDGEMED
    UNION ALL
    SELECT MedicationCode, 'Special' AS med_type FROM SPECIALMED
)
SELECT w.WardID, w.WardType, w.Floor, w.Capacity
FROM WARD w
WHERE NOT EXISTS (
        SELECT 1
        FROM (SELECT DISTINCT med_type FROM med_types) t
        WHERE NOT EXISTS (
                SELECT 1
                FROM PRESCRIPTION pr
                JOIN PATIENT p    ON p.ID = pr.PatientID
                JOIN med_types mt ON mt.MedicationCode = pr.MedicationCode
                WHERE p.WardID = w.WardID
                  AND mt.med_type = t.med_type
                  AND EXTRACT(YEAR  FROM pr.DateIssued) = 2026
                  AND EXTRACT(MONTH FROM pr.DateIssued) = 10
                  AND EXTRACT(DAY   FROM pr.DateIssued) <= 14))
ORDER BY w.Floor, w.WardType;
```
  * צילום הרצה:

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/0688d148-1399-4e34-b2a4-c23a7e5d142e" />

  * צילום תוצאה (עד 5 שורות):

<img width="296" height="102" alt="image" src="https://github.com/user-attachments/assets/0c9d2a71-6a83-4e63-9d48-1014426ba70b" />

* **צורה B:**
  *קוד:
```
WITH med_types AS (
    SELECT MedicationCode, 'Regular' AS med_type FROM REGULARMED
    UNION ALL
    SELECT MedicationCode, 'Fridge'  AS med_type FROM FRIDGEMED
    UNION ALL
    SELECT MedicationCode, 'Special' AS med_type FROM SPECIALMED
)
SELECT w.WardID, w.WardType, w.Floor, w.Capacity
FROM WARD w
JOIN PATIENT p       ON p.WardID = w.WardID
JOIN PRESCRIPTION pr ON pr.PatientID = p.ID
JOIN med_types mt    ON mt.MedicationCode = pr.MedicationCode
WHERE EXTRACT(YEAR  FROM pr.DateIssued) = 2026
  AND EXTRACT(MONTH FROM pr.DateIssued) = 10
  AND EXTRACT(DAY   FROM pr.DateIssued) <= 14
GROUP BY w.WardID, w.WardType, w.Floor, w.Capacity
HAVING COUNT(DISTINCT mt.med_type) = (SELECT COUNT(DISTINCT med_type) FROM med_types)
ORDER BY w.Floor, w.WardType;
```
  * צילום הרצה: `

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/935ff2bb-58b6-4d1b-8c4e-6853e80e7e86" />

  * צילום תוצאה (עד 5 שורות):

<img width="294" height="95" alt="image" src="https://github.com/user-attachments/assets/7a70a05a-406b-4857-b858-1984e5cd0b0a" />

* **הבדל בין שתי הצורות ומה יעיל יותר ולמה:**
  *מה ההבדל ביניהן? צורה A מבצעת חלוקה לוגית בעזרת שני NOT EXISTS מקוננים (בודקת עבור כל מחלקה שאין סוג תרופה שלא ניתן בה), בעוד שצורה B מחברת את הטבלאות ישירות, מקבצת לפי מחלקה (GROUP BY), וסופרת כמה סוגי תרופות שונים (COUNT(DISTINCT)) ניתנו בה לעומת סך הסוגים הקיימים.

מה יותר יעיל ולמה? צורה B (GROUP BY + HAVING) מהירה ויעילה משמעותית (65.797 ms לעומת 247.223 ms בצורה A בבדיקת EXPLAIN ANALYZE). הסיבה היא שבצורה B מסד הנתונים סורק ומחבר את הרשומות במעבר אחד ומבצע אגרגציה יעילה, בעוד שבצורה A נדרשת הרצה מקוננת של תתי-שאילתות עבור כל מחלקה וכל סוג תרופה (שגם הפעילה JIT compilation והאריכה את זמן הריצה)`

#### שאילתא S4: 
* **תיאור השאילתא:**  השאילתא מציגה את המטופלים שקיבלו במחצית הראשונה של שנת 2026 (חודשים ינואר עד יוני) גם מרשם לתרופה שדורשת קירור (FRIDGEMED) וגם מרשם לתרופה מיוחדת (SPECIALMED).
* **צורה A:**
  *קוד:
```
SELECT p.ID, p.FirstName, p.LastName, p.Phone
FROM PATIENT p
JOIN PRESCRIPTION pr ON pr.PatientID = p.ID
JOIN FRIDGEMED f     ON f.MedicationCode = pr.MedicationCode
WHERE EXTRACT(YEAR FROM pr.DateIssued) = 2026
  AND EXTRACT(MONTH FROM pr.DateIssued) <= 6
INTERSECT
SELECT p.ID, p.FirstName, p.LastName, p.Phone
FROM PATIENT p
JOIN PRESCRIPTION pr ON pr.PatientID = p.ID
JOIN SPECIALMED s    ON s.MedicationCode = pr.MedicationCode
WHERE EXTRACT(YEAR FROM pr.DateIssued) = 2026
  AND EXTRACT(MONTH FROM pr.DateIssued) <= 6
ORDER BY LastName, FirstName;
```
  * צילום הרצה: `

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/dd50c033-c8f4-4925-8c16-685af25b74b2" />

  * צילום תוצאה (עד 5 שורות): `

<img width="283" height="92" alt="image" src="https://github.com/user-attachments/assets/837cd239-a333-4b76-9cc4-144df3a5f0dc" />

* **צורה B:**
  *קוד:
```
SELECT p.ID, p.FirstName, p.LastName, p.Phone
FROM PATIENT p
WHERE p.ID IN (SELECT pr.PatientID
               FROM PRESCRIPTION pr
               JOIN FRIDGEMED f ON f.MedicationCode = pr.MedicationCode
               WHERE EXTRACT(YEAR FROM pr.DateIssued) = 2026
                 AND EXTRACT(MONTH FROM pr.DateIssued) <= 6)
  AND p.ID IN (SELECT pr.PatientID
               FROM PRESCRIPTION pr
               JOIN SPECIALMED s ON s.MedicationCode = pr.MedicationCode
               WHERE EXTRACT(YEAR FROM pr.DateIssued) = 2026
                 AND EXTRACT(MONTH FROM pr.DateIssued) <= 6)
ORDER BY p.LastName, p.FirstName;
```
  * צילום הרצה: `

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/7f1951aa-6001-438b-9c88-f7cb3e78d0a0" />

  * צילום תוצאה (עד 5 שורות): `

<img width="293" height="93" alt="image" src="https://github.com/user-attachments/assets/043d477d-304b-44a9-ab32-32b73ad0d447" />

* **הבדל בין שתי הצורות ומה יעיל יותר ולמה:** `
  *מה ההבדל ביניהן? צורה A מריצה שתי שאילתות נפרדות ומבצעת ביניהן פעולת חיתוך (INTERSECT) של קבוצות, בעוד שצורה B סורקת את טבלת המטופלים (PATIENT) ומסננת אותם בעזרת שתי תתי-שאילתות IN על טבלת המרשמים.

מה יותר יעיל ולמה? בבדיקת הביצועים אצלנו, צורה A (INTERSECT) הייתה מעט מהירה יותר (22.834 ms לעומת 27.460 ms בצורה B בבדיקת EXPLAIN ANALYZE). הסיבה היא שבצורה A כל תת-קבוצה מחושבת בנפרד באמצעות חיבורים ישירים והחיתוך מתבצע ביעילות על קבוצות תוצאה מצומצמות, בעוד שבצורה B המנוע נדרש לבדוק שייכות מול שתי תתי-שאילתות IN נפרדות.`

---

### 1.2 שאילתות SELECT נוספות (4 שאילתות – S5 עד S8)

#### שאילתא S5: רשימת התראות מאוחדת למחסן (מלאי נמוך או תפוגה במחצית הראשונה של 2027)
* **תיאור השאילתא:** איחוד התראות למחסן התרופות עבור תרופות שבהן המלאי נמוך מסף המינימום או שתאריך התפוגה שלהן חל בינואר–יוני 2027, כולל סוג ההתראה, שם התרופה, מינון, כמות במלאי ותאריך תפוגה.
* **צילום הרצה:** `

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/6837cc07-8cec-4912-883c-5b1a7945a9c1" />

* **צילום תוצאה (עד 5 שורות):** `[לצרף צילום מסך תוצאה S5]`

#### שאילתא S6: 3 הרופאים המובילים בכמות מרשמים ב-2026 בכל התמחות
* **תיאור השאילתא:** דירוג הרופאים בתוך כל התמחות לפי מספר המרשמים שרשמו בשנת 2026 והצגת המקומות 1 עד 3 בכל התמחות.
* **צילום הרצה:**

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/f8f66d93-7411-4ece-b6ff-0265ca6f508f" />

* **צילום תוצאה (עד 5 שורות):** `[לצרף צילום מסך תוצאה S6]`

#### שאילתא S7: סיכום מחלקות (כולל מחלקות ללא מרשמי חירום) בימים 1–15 של מרץ 2026
* **תיאור השאילתא:** הצגת כל המחלקות בבית החולים (כולל מחלקות ללא מרשמי חירום), קומה, מספר מטופלים ומספר מרשמי חירום שהונפקו למטופליהן בימים 1–15 במרץ 2026.
* **צילום הרצה:** `

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/8d41c674-2fa9-4054-ac73-e75fb6bf302a" />

* **צילום תוצאה (עד 5 שורות):** `[לצרף צילום מסך תוצאה S7]`

#### שאילתא S8: רוקחים בעלי פעילות חודשית מעל הממוצע ב-2026 ואחוז השלמה
* **תיאור השאילתא:** הצגת רוקחים וחודשים בשנת 2026 שבהם מספר הניפוקים של הרוקח גבוה מהממוצע החודשי לרוקח ב-2026, כולל סך ניפוקים, מושלמים, מבוטלים ואחוז ההשלמה.
* **התאמה למסך GUI:** מסך ביצועי בית מרקחת ורוקחים.
* **צילום הרצה:** `[לצרף צילום מסך הרצה S8]`
* **צילום תוצאה (עד 5 שורות):** `[לצרף צילום מסך תוצאה S8]`

---

## 2. שאילתות DELETE ו-UPDATE

### 2.1 שאילתות DELETE (3 שאילתות)

#### שאילתא D1
* **תיאור השאילתא:** מחיקת שורות משיכת מלאי המשויכות לניפוקים מבוטלים שנופקו בינואר–מרץ 2026.
* **צילום בסיס הנתונים לפני העדכון:** `[לצרף צילום לפני D1]`
* **צילום הרצה:** `[לצרף צילום הרצה D1]`
* **צילום בסיס הנתונים אחרי העדכון:** `[לצרף צילום אחרי D1]`

#### שאילתא D2
* **תיאור השאילתא:** מחיקת מרשמים מבוטלים שלא נופקו עבור תרופות רגילות שהונפקו בינואר–פברואר 2026.
* **צילום בסיס הנתונים לפני העדכון:** `[לצרף צילום לפני D2]`
* **צילום הרצה:** `[לצרף צילום הרצה D2]`
* **צילום בסיס הנתונים אחרי העדכון:** `[לצרף צילום אחרי D2]`

#### שאילתא D3
* **תיאור השאילתא:** מחיקת ניפוקים מבוטלים משנת 2026 שאין אליהם הפניות ממרשמים או ממשיכות מלאי.
* **צילום בסיס הנתונים לפני העדכון:** `[לצרף צילום לפני D3]`
* **צילום הרצה:** `[לצרף צילום הרצה D3]`
* **צילום בסיס הנתונים אחרי העדכון:** `[לצרף צילום אחרי D3]`

---

### 2.2 שאילתות UPDATE (3 שאילתות)

#### שאילתא U1
* **תיאור השאילתא:** עדכון סטטוס מרשמים ממתינים ל"מבוטל" עבור תרופות רגילות שהונפקו בינואר–אפריל 2026.
* **צילום בסיס הנתונים לפני העדכון:** `[לצרף צילום לפני U1]`
* **צילום הרצה:** `[לצרף צילום הרצה U1]`
* **צילום בסיס הנתונים אחרי העדכון:** `[לצרף צילום אחרי U1]`

#### שאילתא U2
* **תיאור השאילתא:** העלאת סף המינימום ב-20% עבור אצוות מחסן של תרופות מיוחדות שפגות תוקף בשנת 2027.
* **צילום בסיס הנתונים לפני העדכון:** `[לצרף צילום לפני U2]`
* **צילום הרצה:** `[לצרף צילום הרצה U2]`
* **צילום בסיס הנתונים אחרי העדכון:** `[לצרף צילום אחרי U2]`

#### שאילתא U3
* **תיאור השאילתא:** עדכון ניפוקים שסומנו כמושלמים בינואר 2026 ל"נופק חלקית" כאשר הכמות שנופקה קטנה מסכום הכמויות המבוקשות במרשמים.
* **צילום בסיס הנתונים לפני העדכון:** `[לצרף צילום לפני U3]`
* **צילום הרצה:** `[לצרף צילום הרצה U3]`
* **צילום בסיס הנתונים אחרי העדכון:** `[לצרף צילום אחרי U3]`

---

## 3. ROLLBACK ו-COMMIT

### הדגמת ROLLBACK
* **מצב בסיס הנתונים לפני השינוי:** `[לצרף צילום]`
* **מצב בסיס הנתונים לאחר העדכון (לפני ROLLBACK):** `[לצרף צילום]`
* **ביצוע ROLLBACK ומצב בסיס הנתונים לאחר החזרה לקדמותו:** `[לצרף צילום]`

### הדגמת COMMIT
* **מצב בסיס הנתונים לפני השינוי:** `[לצרף צילום]`
* **מצב בסיס הנתונים לאחר העדכון (לפני COMMIT):** `[לצרף צילום]`
* **ביצוע COMMIT ומצב בסיס הנתונים לאחר השמירה (ובדיקה חוזרת):** `[לצרף צילום]`

---

## 4. אילוצים חדשים (ALTER TABLE) ודוח מוטיבציה ותועלת

### אילוץ 1
* **תיאור השינוי (`ALTER TABLE`):** `[נמלא יחד]`
* **מוטיבציה ותועלת:** `[נמלא יחד]`
* **ניסיון הכנסת נתונים סותרים ושגיאת הרצה:** `[לצרף צילום שגיאה]`

### אילוץ 2
* **תיאור השינוי (`ALTER TABLE`):** `[נמלא יחד]`
* **מוטיבציה ותועלת:** `[נמלא יחד]`
* **ניסיון הכנסת נתונים סותרים ושגיאת הרצה:** `[לצרף צילום שגיאה]`

### אילוץ 3
* **תיאור השינוי (`ALTER TABLE`):** `[נמלא יחד]`
* **מוטיבציה ותועלת:** `[נמלא יחד]`
* **ניסיון הכנסת נתונים סותרים ושגיאת הרצה:** `[לצרף צילום שגיאה]`

---

## 5. אינדקסים (Indexes), זמני ריצה ודוח מוטיבציה ותועלת

### אינדקס 1
* **תיאור האינדקס, מוטיבציה ותועלת:** `[נמלא יחד]`
* **זמן ריצה לפני הוספת האינדקס:** `[לצרף צילום]`
* **זמן ריצה אחרי הוספת האינדקס:** `[לצרף צילום]`
* **הסבר התוצאות:** `[נמלא יחד]`

### אינדקס 2
* **תיאור האינדקס, מוטיבציה ותועלת:** `[נמלא יחד]`
* **זמן ריצה לפני הוספת האינדקס:** `[לצרף צילום]`
* **זמן ריצה אחרי הוספת האינדקס:** `[לצרף צילום]`
* **הסבר התוצאות:** `[נמלא יחד]`

### אינדקס 3
* **תיאור האינדקס, מוטיבציה ותועלת:** `[נמלא יחד]`
* **זמן ריצה לפני הוספת האינדקס:** `[לצרף צילום]`
* **זמן ריצה אחרי הוספת האינדקס:** `[לצרף צילום]`
* **הסבר התוצאות:** `[נמלא יחד]`

---

## 6. גיבוי שלב ב' ו-Tag ב-Git
* **קובץ גיבוי מעודכן:** `backup2`
* **Tag לשלב ב':** `[שם התג ב-Git]`
