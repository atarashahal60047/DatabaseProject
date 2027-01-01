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

#### שאילתא S5:
* **תיאור השאילתא:** השאילתא מציגה דוח התראות מלאי עבור בית המרקחת, שמאחד שתי סוגי התראות על תרופות (MEDICATION ו-MEDWAREHOUSE): מלאי נמוך מהסף המינימלי ותרופות שמועד התפוגה שלהן קרוב.
*  **קוד:**

```
SELECT 'Low stock' AS alert_type, m.MedName, m.Dosage,
       w.QuantityInStock, w.ExpirationDate
FROM MEDICATION m
JOIN MEDWAREHOUSE w ON w.InventoryID = m.InventoryID
WHERE w.QuantityInStock < w.MinimumThreshold
UNION
SELECT 'Expiring soon' AS alert_type, m.MedName, m.Dosage,
       w.QuantityInStock, w.ExpirationDate
FROM MEDICATION m
JOIN MEDWAREHOUSE w ON w.InventoryID = m.InventoryID
WHERE EXTRACT(YEAR FROM w.ExpirationDate) = 2027
  AND EXTRACT(MONTH FROM w.ExpirationDate) <= 6
ORDER BY alert_type, ExpirationDate, MedName;
```

* **צילום הרצה:** `

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/6837cc07-8cec-4912-883c-5b1a7945a9c1" />

* **צילום תוצאה (עד 5 שורות):**

  <img width="454" height="122" alt="image" src="https://github.com/user-attachments/assets/565e64c2-550a-4234-ab3b-04c080a5c394" />


#### שאילתא S6:
* **תיאור השאילתא:** השאילתא מציגה דוח השוואתי של כמות המרשמים שניתנו בכל מחלקה (WARD) במהלך חודש אוקטובר 2026, כולל אחוז מכלל המרשמים באותו חודש ודירוג המחלקות מהגבוהה לנמוכה.
* **קוד:**

```
SELECT w.WardID, w.WardType,
       COUNT(*)                                          AS prescriptions_count,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS percent_of_all,
       RANK() OVER (ORDER BY COUNT(*) DESC)              AS ward_rank
FROM WARD w
JOIN PATIENT p       ON p.WardID = w.WardID
JOIN PRESCRIPTION pr ON pr.PatientID = p.ID
WHERE EXTRACT(YEAR  FROM pr.DateIssued) = 2026
  AND EXTRACT(MONTH FROM pr.DateIssued) = 10
GROUP BY w.WardID, w.WardType
ORDER BY ward_rank, w.WardType;
```

* **צילום הרצה:**

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/f8f66d93-7411-4ece-b6ff-0265ca6f508f" />

* **צילום תוצאה (עד 5 שורות):**

  <img width="464" height="176" alt="image" src="https://github.com/user-attachments/assets/93ef9c59-e4d9-4b29-ac39-ece2f17de2ab" />


#### שאילתא S7: 
* **תיאור השאילתא:** השאילתא מציגה לכל מחלקה בבית החולים (WARD) את מספר המטופלים הייחודיים שמשויכים אליה ואת מספר מרשמי החירום (Emergency) שהונפקו עבורם ב-15 הימים הראשונים של מרץ 2026, כולל מחלקות שאין בהן כלל מרשמי חירום בתקופה הזו.
* **קוד:**

```
SELECT w.WardID, w.WardType, w.Floor,
       COUNT(DISTINCT p.ID)         AS patients_count,
       COUNT(pr.PrescriptionCode)   AS emergency_prescriptions
FROM WARD w
LEFT JOIN PATIENT p       ON p.WardID = w.WardID
LEFT JOIN PRESCRIPTION pr ON pr.PatientID = p.ID
                         AND pr.UrgencyStatus = 'Emergency'
                         AND EXTRACT(YEAR FROM pr.DateIssued) = 2026
                         AND EXTRACT(MONTH FROM pr.DateIssued) = 3
                         AND EXTRACT(DAY FROM pr.DateIssued) <= 15
GROUP BY w.WardID, w.WardType, w.Floor
ORDER BY emergency_prescriptions DESC, w.WardType;
```

* **צילום הרצה:** `

<img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/8d41c674-2fa9-4054-ac73-e75fb6bf302a" />

* **צילום תוצאה (עד 5 שורות):**

  <img width="456" height="183" alt="image" src="https://github.com/user-attachments/assets/d6f79fe1-f4b0-432f-a9a7-ae3df94fa222" />


#### שאילתא S8: 
* **תיאור השאילתא:** השאילתא מציגה דוח סיכום של פעולות הניפוק (DISPENSING) שבוצעו במהלך חודש אוקטובר 2026, מחולק לפי מחלקה (WARD), כולל פירוט לפי כל סטטוס ניפוק ואחוז ההשלמה בכל מחלקה
* **קוד:**

```
SELECT w.WardID, w.WardType,
       COUNT(*) AS dispensings_count,
       SUM(CASE WHEN d.DispenseStatus = 'Pending Verification' THEN 1 ELSE 0 END) AS pending_verification,
       SUM(CASE WHEN d.DispenseStatus = 'Ready for Pickup'     THEN 1 ELSE 0 END) AS ready_for_pickup,
       SUM(CASE WHEN d.DispenseStatus = 'Partially Dispensed'  THEN 1 ELSE 0 END) AS partially_dispensed,
       SUM(CASE WHEN d.DispenseStatus = 'Completed'            THEN 1 ELSE 0 END) AS completed,
       SUM(CASE WHEN d.DispenseStatus = 'Cancelled'            THEN 1 ELSE 0 END) AS cancelled,
       ROUND(100.0 * SUM(CASE WHEN d.DispenseStatus = 'Completed' THEN 1 ELSE 0 END)
             / COUNT(*), 1) AS completion_percent
FROM DISPENSING d
JOIN PRESCRIPTION pr ON pr.DispenseID = d.DispenseID
JOIN PATIENT p       ON p.ID = pr.PatientID
JOIN WARD w          ON w.WardID = p.WardID
WHERE EXTRACT(YEAR  FROM d.DispenseDate) = 2026
  AND EXTRACT(MONTH FROM d.DispenseDate) = 10
GROUP BY w.WardID, w.WardType
ORDER BY dispensings_count DESC, w.WardType;
```
* **צילום הרצה:**
  <img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/8d41c674-2fa9-4054-ac73-e75fb6bf302a" />
  
* **צילום תוצאה (עד 5 שורות):** `

  <img width="463" height="187" alt="image" src="https://github.com/user-attachments/assets/797bc7dc-7a49-402c-ba96-96b6cab42cdb" />


  
#### שאילתא S9:
* **תיאור השאילתא:** השאילתא (S9 – בונוס) מחשבת כמות מומלצת להזמנה עבור כל תרופה שנמצאת במחסן (MEDICATION ו-MEDWAREHOUSE), על בסיס כמות הבקשות במרשמים (PRESCRIPTION) בשלושת החודשים המלאים האחרונים.
* **קוד:**

```
SELECT m.MedicationCode, m.MedName, m.Dosage, w.QuantityInStock,
       SUM(CASE WHEN EXTRACT(MONTH FROM pr.DateIssued) =
                     EXTRACT(MONTH FROM CURRENT_DATE - INTERVAL '3 months')
                THEN pr.QuantityRequested ELSE 0 END) AS three_months_ago,
       SUM(CASE WHEN EXTRACT(MONTH FROM pr.DateIssued) =
                     EXTRACT(MONTH FROM CURRENT_DATE - INTERVAL '2 months')
                THEN pr.QuantityRequested ELSE 0 END) AS two_months_ago,
       SUM(CASE WHEN EXTRACT(MONTH FROM pr.DateIssued) =
                     EXTRACT(MONTH FROM CURRENT_DATE - INTERVAL '1 month')
                THEN pr.QuantityRequested ELSE 0 END) AS last_month,
       COALESCE(SUM(pr.QuantityRequested), 0)                  AS total_last_3_months,
       CEIL(COALESCE(SUM(pr.QuantityRequested), 0) / 3.0)      AS recommended_order
FROM MEDICATION m
JOIN MEDWAREHOUSE w ON w.InventoryID = m.InventoryID
LEFT JOIN PRESCRIPTION pr ON pr.MedicationCode = m.MedicationCode
                         AND pr.DateIssued >= DATE_TRUNC('month', CURRENT_DATE) - INTERVAL '3 months'
                         AND pr.DateIssued <  DATE_TRUNC('month', CURRENT_DATE)
GROUP BY m.MedicationCode, m.MedName, m.Dosage, w.QuantityInStock
ORDER BY recommended_order DESC, m.MedName;
```
* **צילום הרצה:**
  <img width="454" height="43" alt="image" src="https://github.com/user-attachments/assets/8d41c674-2fa9-4054-ac73-e75fb6bf302a" />
  
* **צילום תוצאה (עד 5 שורות):**

  <img width="458" height="185" alt="image" src="https://github.com/user-attachments/assets/f069158c-94e6-4fb1-a1fe-4fd6a3d782c3" />


---

## 2. שאילתות DELETE ו-UPDATE

### 2.1 שאילתות DELETE (3 שאילתות)

#### שאילתא D1
* **תיאור השאילתא:** השאילתא מוחקת מטבלת הקשר המקשרת בין ניפוקים למלאי במחסן את כל הרשומות שמשויכות לפעולות ניפוק שסטטוס שלהן מבוטל ותאריך הניפוק שלהן חל בין ינואר למרץ 2026.
* **צילום בסיס הנתונים לפני העדכון:** `

  <img width="156" height="92" alt="image" src="https://github.com/user-attachments/assets/4f3d1d55-c5c5-49af-b7a1-8d166218298a" />

* **צילום הרצה:** `

  <img width="456" height="132" alt="image" src="https://github.com/user-attachments/assets/a8b825f8-325c-4bce-ad93-a02ad007ac6f" />

* **צילום בסיס הנתונים אחרי העדכון:** `

  <img width="153" height="46" alt="image" src="https://github.com/user-attachments/assets/9b8d8a39-1ea2-4513-82e8-14550b5a2e23" />


#### שאילתא D2
* **תיאור השאילתא:** השאילתא השנייה מוחקת מטבלת המרשמים (PRESCRIPTION) מרשמים מבוטלים (Cancelled) שטרם שויכו לפעולת ניפוק (אין להם מזהה ניפוק), שהונפקו בינואר או פברואר 2026, ושייכים לתרופות רגילות (REGULARMED).
* **צילום בסיס הנתונים לפני העדכון:** `

  <img width="446" height="211" alt="image" src="https://github.com/user-attachments/assets/667cdf2c-089e-4de4-b807-138ac8b35b92" />

* **צילום הרצה:**

  <img width="451" height="131" alt="image" src="https://github.com/user-attachments/assets/4b911571-2072-46a3-ae82-3891224735bf" />

* **צילום בסיס הנתונים אחרי העדכון:** `

  <img width="454" height="67" alt="image" src="https://github.com/user-attachments/assets/c430e78c-9490-44f4-a35b-faf3de43a089" />


#### שאילתא D3
* **תיאור השאילתא:** השאילתא הזו מוחקת מטבלת הניפוקים (DISPENSING) פעולות ניפוק מבוטלות (Cancelled) משנת 2026 שאין להן יותר שום שיוך בטבלת המרשמים (PRESCRIPTION) או בטבלת הוצאת המלאי מהמחסן (DRAWN_FROM).
* **צילום בסיס הנתונים לפני העדכון:**

  <img width="449" height="124" alt="image" src="https://github.com/user-attachments/assets/d5934ba4-b2a9-4a30-ad42-001b912a6e6f" />

* **צילום הרצה:**

  <img width="452" height="131" alt="image" src="https://github.com/user-attachments/assets/0c11a97f-1fcc-4261-bb1b-1420f7afa651" />

* **צילום בסיס הנתונים אחרי העדכון:**
  <img width="443" height="44" alt="image" src="https://github.com/user-attachments/assets/f455b613-cf1a-4f18-9b35-61b17791d27a" />


---

### 2.2 שאילתות UPDATE (3 שאילתות)

#### שאילתא U1
* **תיאור השאילתא:** השאילתא מעדכנת בטבלת המרשמים (PRESCRIPTION) את הסטטוס של מרשמים ממתינים (Pending) לסטטוס מבוטל (Cancelled), עבור מרשמים שהונפקו בין ינואר לאפריל 2026 ושייכים לתרופות רגילות (REGULARMED).
* **צילום בסיס הנתונים לפני העדכון:**

  <img width="392" height="93" alt="image" src="https://github.com/user-attachments/assets/ddc83790-15ba-4ee6-821e-760139f7add8" />

* **צילום הרצה:** `

  <img width="454" height="131" alt="image" src="https://github.com/user-attachments/assets/aafd1d8f-d687-4434-a740-ec5bca2eae2e" />

* **צילום בסיס הנתונים אחרי העדכון:** `

  <img width="388" height="47" alt="image" src="https://github.com/user-attachments/assets/2f0fa4df-9a5e-453d-a58a-79a60bf697a8" />


#### שאילתא U2
* **תיאור השאילתא:** השאילתא מעדכנת במחסן התרופות (MEDWAREHOUSE) את סף המינימום (MinimumThreshold) על ידי העלאתו ב-20% (ועיגול למספר שלם באמצעות ROUND), עבור פריטי מלאי שתאריך התפוגה שלהם הוא בשנת 2027 ושמשויכים לתרופות מיוחדות (SPECIALMED).
* **צילום בסיס הנתונים לפני העדכון:**

  <img width="384" height="96" alt="image" src="https://github.com/user-attachments/assets/8f22591e-bed0-4b1e-8ba5-8b4e2b7d33d0" />

* **צילום הרצה:**

  <img width="452" height="130" alt="image" src="https://github.com/user-attachments/assets/fbd09b9c-c1e2-456f-853a-b366532b5885" />

* **צילום בסיס הנתונים אחרי העדכון:**

  <img width="376" height="98" alt="image" src="https://github.com/user-attachments/assets/a6fa228d-3c10-483f-8765-df932bc94fc6" />


#### שאילתא U3
* **תיאור השאילתא:** השאילתא מתקנת בטבלת הניפוקים (DISPENSING) את הסטטוס של פעולות ניפוק שסומנו בטעות כהושלמו (Completed) לסטטוס נופק חלקית (Partially Dispensed), עבור ניפוקים מחודש ינואר 2026 שבהם הכמות שנופקה בפועל (QuantityDispensed) קטנה מסך הכמות שהתבקשה במרשמים המשויכים אליהם (SUM(pr.QuantityRequested)).
* **צילום בסיס הנתונים לפני העדכון:** `
  <img width="379" height="107" alt="image" src="https://github.com/user-attachments/assets/90bd4515-a0ee-41ac-91d5-a71c34224ba1" />

* **צילום הרצה:** `
* <img width="461" height="162" alt="image" src="https://github.com/user-attachments/assets/b37d7b3d-8cef-424b-b47c-e780f8e5033e" />

* **צילום בסיס הנתונים אחרי העדכון:** `

  <img width="366" height="48" alt="image" src="https://github.com/user-attachments/assets/285c6bdf-ed08-48c4-a2e5-36fd5d0466e7" />


---

## 8. ROLLBACK

**תיאור:** עובד מחסן הזין בטעות הוספה של 200 יחידות לשלוש אצוות במחסן (`InventoryID` 1, 2, 3). לפני שמירת השינוי גילינו את הטעות וביטלנו אותו עם `ROLLBACK`.

הקוד נמצא ב־`RollbackCommit.sql` (דוגמה 8).

**לפני העדכון** – כמויות המלאי של 3 האצוות, וסך המלאי במחסן (132196):

<img width="560" height="255" alt="8 1-before" src="https://github.com/user-attachments/assets/35bfd02d-21d3-4ae1-935a-f76d2ba45613" />



<img width="237" height="82" alt="8 1-total" src="https://github.com/user-attachments/assets/b9f060e0-7ab4-4883-8e18-c8321e1d0438" />


**הרצת העדכון** (`BEGIN` ואז `UPDATE`):

<img width="1247" height="630" alt="8 2-update" src="https://github.com/user-attachments/assets/daf658fa-6521-4aab-b7e1-48db57b91481" />


**אחרי העדכון, לפני `ROLLBACK`** – הכמויות גדלו ב־200 והסך עלה ל־132796:


<img width="1237" height="722" alt="8 2-after" src="https://github.com/user-attachments/assets/e3d5f4bc-b4c3-497f-9ccd-089814add616" />


<img width="1240" height="687" alt="8 2-total" src="https://github.com/user-attachments/assets/80c28efe-23b3-4a5a-8e81-6e895bbc2d87" />


**אחרי `ROLLBACK`** – הכמויות והסך חזרו לערכים המקוריים (122, 455, 368 וסך 132196):


<img width="1657" height="897" alt="8 3-after" src="https://github.com/user-attachments/assets/794c0c24-89dc-46f0-900d-cf81b551ebfd" />



<img width="1512" height="871" alt="8 3-total" src="https://github.com/user-attachments/assets/acf51a04-0a89-42f6-ab43-e8924aa94df5" />


**מסקנה:** כל עוד לא בוצע `COMMIT`, השינוי קיים רק בתוך הטרנזקציה. `ROLLBACK` מבטל אותו והמצב חוזר בדיוק למה שהיה.

---

## 9. COMMIT

**תיאור:** הרוקח מאשר שלושה מרשמים שממתינים (`Pending`) ומעביר אותם לסטטוס `Active` (מרשמים 50003, 50005, 50028). השינוי נשמר עם `COMMIT`.

הקוד נמצא ב־`RollbackCommit.sql` (דוגמה 9).

**לפני העדכון** – הסטטוס של שלושת המרשמים: `Pending`:


<img width="1861" height="966" alt="9 1-before" src="https://github.com/user-attachments/assets/38e8e7c3-b272-4f55-b1c9-f120ddd82046" />


**הרצת העדכון** (`BEGIN` ואז `UPDATE`):

 
 <img width="1062" height="657" alt="9 2-update" src="https://github.com/user-attachments/assets/1ccc82d8-e058-4462-a6ce-54c33bf64a87" />


**אחרי העדכון, לפני `COMMIT`** – הסטטוס: `Active`:

<img width="1737" height="877" alt="9 2-after" src="https://github.com/user-attachments/assets/e901e1c4-fe13-41a5-a739-e883e87fb049" />


**אחרי `COMMIT`** – הסטטוס נשאר `Active`:


<img width="1657" height="801" alt="9 3-after" src="https://github.com/user-attachments/assets/035adcb0-285e-44e7-a991-1b5b3daed556" />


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


<img width="1712" height="937" alt="C1-alter" src="https://github.com/user-attachments/assets/ece38e9f-02fd-424b-a6d9-29427054a9ac" />


- **ניסיון הכנסה שסותר את האילוץ:** מרשם עם `Status = 'Approved'`.
- **התוצאה:** שגיאה `violates check constraint "chk_prescription_status"`.

<img width="1592" height="852" alt="C1-error" src="https://github.com/user-attachments/assets/3f21d521-cc34-46bb-9aab-45473eca49df" />


### אילוץ 2 – מספר אצווה ייחודי

- **השינוי:**
  ```sql
  ALTER TABLE MEDWAREHOUSE
  ADD CONSTRAINT uq_medwarehouse_batch
  UNIQUE (BatchNumber);
  ```
- **מוטיבציה:** מספר אצווה מזהה אצווה פיזית אחת במחסן. אם שתי רשומות מחזיקות את אותו מספר, אי אפשר לדעת איזו תרופה ואיזה תאריך תפוגה שייכים לה (חשוב במיוחד לאיתור אצווה פגומה).
- **תועלת:** מניעת כפילויות, ובנוסף PostgreSQL יוצר אוטומטית אינדקס על העמודה, כך שחיפוש לפי אצווה גם יהיה מהיר.

<img width="1730" height="930" alt="C2-alter" src="https://github.com/user-attachments/assets/48ee3af7-5267-487e-8c6a-27b174a738ba" />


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

<img width="1635" height="802" alt="C3-error" src="https://github.com/user-attachments/assets/9ba1e261-8d91-49d9-b471-c754a31bbd32" />


### רשימת האילוצים שנוספו

<img width="1822" height="957" alt="constraints-list" src="https://github.com/user-attachments/assets/ea9f188c-f8d8-4db8-ba91-d55a0dfb4ba5" />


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

<img width="1751" height="902" alt="I1-before-query" src="https://github.com/user-attachments/assets/d7ab39b5-0548-4c84-a28e-91044a0b1604" />


<img width="1605" height="825" alt="I1-before" src="https://github.com/user-attachments/assets/cecee447-251a-4028-8037-f7210befd4af" />


<img width="1591" height="862" alt="I1-create" src="https://github.com/user-attachments/assets/0aaeb333-4248-46d3-bb64-8e0fd91d9308" />


<img width="1640" height="772" alt="I1-after" src="https://github.com/user-attachments/assets/bd93ac89-eb4f-4966-8391-a8fba24c002f" />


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

<img width="1562" height="812" alt="I2-before" src="https://github.com/user-attachments/assets/a3c134dc-164c-422f-8884-9fcdcc28e921" />


<img width="1736" height="852" alt="I2-create" src="https://github.com/user-attachments/assets/cdfc0b89-6678-4659-be14-b6d7cecad78c" />

<img width="1156" height="742" alt="I2-after" src="https://github.com/user-attachments/assets/dcc98e31-6bec-46cf-9791-28069b485750" />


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



<img width="1541" height="657" alt="I3-before" src="https://github.com/user-attachments/assets/c47822aa-9c71-4ccb-99ef-cf19d9ccf986" />

<img width="1767" height="902" alt="I3-create" src="https://github.com/user-attachments/assets/1e0f800f-63fd-4e20-86c7-90a8b2fd7e84" />

<img width="1220" height="786" alt="I3-after" src="https://github.com/user-attachments/assets/2a5a7731-ae38-46e5-8ad6-74d6f173e41c" />




- **הסבר התוצאה:** האינדקס המורכב מצמצם קודם לפי הסטטוס ואז לפי טווח התאריכים, ולכן נקראות רק 1,004 שורות (כ־5%) במקום כל 20,000, וזורקים 18,996 שורות פחות. השאילתא הואצה פי 3 בערך.

### הערות לתוצאות (חשוב להגנה)

- אינדקס עוזר כשהשאילתא מחזירה **חלק קטן** מהטבלה. אם היא מחזירה חלק גדול, PostgreSQL ימשיך לבחור ב־Seq Scan, וזה תקין.
- אחרי יצירת אינדקס מריצים `ANALYZE` כדי שהסטטיסטיקות יתעדכנו והאופטימייזר ישתמש בו.
- בבדיקת אינדקס 3 כתבנו את טווח התאריכים עם `>=` ו־`<`. בשאילתות D1 ו־U3 משתמשים ב־`EXTRACT`, ושם אינדקס רגיל על התאריך לא ישמש.
- לאינדקס יש מחיר: הוא תופס מקום ומאט מעט `INSERT`, `UPDATE` ו־`DELETE`, ולכן לא יוצרים אינדקס על כל עמודה.
* **הסבר התוצאות:** `
* בכל שלוש הבדיקות המעבר מסריקה מלאה של הטבלה לסריקת אינדקס ביטמפ קיצר משמעותית את זמן הביצוע (מפי 3 ועד פי 9 בערך) ואת כמות השורות שנסרקו ונפסלו ללא צורך.

באינדקס הראשון השאילתא הואצה מ־12.185 מילישניות ל־1.355 מילישניות עבור חודש אוקטובר 2026 מתוך 20,000 מרשמים.

באינדקס השני השאילתא הואצה מ־2.523 מילישניות ל־0.507 מילישניות עבור שליפת 62 מרשמים של תרופה 1395 מתוך 20,000 רשומות.

באינדקס השלישי השאילתא המורכבת הואצה מ־3.829 מילישניות ל־1.261 מילישניות על ידי צמצום מוקדם לפי סטטוס וטווח תאריכים (כ־1,004 שורות רלוונטיות מתוך 20,000).

התוצאות ממחישות את חשיבות התאמת האינדקס לאופן הסינון בשאילתא (כולל אינדקס על ביטויי תאריך או סדר עמודות נכון באינדקס מורכב) וביצוע עדכון סטטיסטיקות לאחר 
היצירה.






# שלב ג' – אינטגרציה ומבטים (Views)

## 1. הקדמה ומטרת השלב
בשלב זה ביצענו אינטגרציה מלאה בין מערכת ניהול בית החולים ובית המרקחת הקיימת שלנו (hospitalDB) לבין מערכת חיצונית של אגף המעבדות הרפואיות אשר התקבלה מצוות אחר (ויוצאה על ידינו לקובץ lab_dump.sql לצורך תהליך המיזוג).


## 2. הינדוס לאחור (Reverse Engineering) – תרשימי DSD ו-ERD של אגף המעבדה
בשלב הראשון טענו את המערכת של אגף המעבדה (מתוך קובץ ה-dump שיצרנו, lab_dump.sql) לתוך סכמת עזר זמנית (lab_temp) כדי לנתח את מבנה הטבלאות, טיפוסי הנתונים, המפתחות הראשיים (PK) והמפתחות הזרים (FK).

### אלגוריתם ההינדוס לאחור (Reverse Engineering):
### שלב 1 — זיהוי ישויות, קשר רבים לרבים, ירושה וישויות חלשות

עוברים על כל פקודות `CREATE TABLE` בסקריפט ומסווגים כל טבלה לפי המבנה שלה:

- **קשר רבים לרבים (`M:N`) / ישות מקשרת (`Associative Entity`):** טבלה שהמפתח הראשי (`PRIMARY KEY`) שלה מורכב משני מפתחות זרים או יותר המפנים לטבלאות אחרות — אם אין לה עמודות עצמאיות נוספות היא מתקפלת לקשר `M:N` בין טבלאות האב, ואם יש לה עמודות עצמאיות נוספות היא הופכת לישות מקשרת עם קשרי `1:N` מכל טבלת אב.
- **ירושה (`ISA` – Supertype / Subtype):** טבלה שהמפתח הראשי (`PRIMARY KEY`) שלה זהה בדיוק למפתח זר (`FOREIGN KEY`) יחיד המפנה לטבלת אב — מסומנת כתת-סוג (`Subtype`) היורש מישות האב בקשר `ISA`.
- **ישות חלשה (`Weak Entity`):** טבלה שהמפתח הראשי (`PRIMARY KEY`) שלה משלב מפתח זר (`FOREIGN KEY`) לטבלת אב יחד עם עמודה נוספת לפחות (מפתח חלקי / `Partial Key`) — מסומנת כישות חלשה והקשר לטבלת האב מסומן כקשר מזהה (`Identifying Relationship`).
- **ישות רגילה (`Regular Entity`):** כל טבלה שמייצגת אובייקט עצמאי או רשומה מרכזית (למשל `PATIENT` = מטופל, `DOCTOR` = רופא, `TESTTYPE` = סוג בדיקה, `LABTECHNICIAN` = טכנאי מעבדה, וכן טבלאות האירועים/הזמנות כמו `TESTORDER` = הזמנת בדיקה, `LABTEST` = בדיקת מעבדה, `TESTRESULT` = תוצאת בדיקה, `LABALERT` = התראת מעבדה).

### שלב 2 — מיפוי תכונות ומפתחות (`Attributes`, `PK`, `Partial Key`, `UK`)

כל עמודה עצמאית בטבלה הופכת לתכונה (`Attribute`) של הישות (עמודות `FOREIGN KEY` מיוצגות באמצעות הקשרים).

- עמודת `PRIMARY KEY` מסומנת כמפתח הראשי שמזהה כל רשומה באופן ייחודי (או כמפתח חלקי בישות חלשה).
- עמודות `UNIQUE` מסומנות כאילוץ ייחודיות (כמו תעודת זהות או מספר רישיון).

### שלב 3 — זיהוי קשרים (`Relationships`) דרך `FOREIGN KEY`

כל מפתח זר (`FOREIGN KEY`) בטבלה ילדה שמצביע על טבלה הורה מייצג קשר בין שתי הישויות (למעט קשר `M:N` שמתקפל לקשר ישיר או קשר `ISA` לירושה, כאשר `FK` שהוא חלק מ-`PK` בישות חלשה מהווה קשר מזהה).

### שלב 4 — קביעת קרדינליות (`1:1`, `1:N` ו-`M:N`)

- אם על עמודת המפתח הזר קיימת גם מגבלת `UNIQUE` — הקשר הוא `1:1` (לכל בדיקת מעבדה יכולה להיות לכל היותר תוצאת בדיקה אחת).
- אם על עמודת המפתח הזר אין `UNIQUE` — הקשר הוא `1:N` (הורה אחד יכול להופיע ברשומות רבות בצד השני, למשל מטופל אחד יכול להזמין בדיקות רבות).
- אם זוהתה טבלת קישור של `M:N` ללא שדות נוספים — הקשר הוא רבים לרבים (`M:N`) בין הישויות המשתתפות.

### שלב 5 — קביעת השתתפות (חובה מול אופציונלי)

- אם עמודת המפתח הזר מוגדרת `NOT NULL` — ההשתתפות של הצד התלוי היא חובה (ובישות חלשה / ירושה ההשתתפות בטבלת האב היא חובה מטבעה).
- אם עמודת המפתח הזר מאפשרת `NULL` (ללא `NOT NULL`) — ההשתתפות היא אופציונלית (למשל `TechnicianID` ב-`LABTEST` שמאפשר לבדיקה להתקיים עוד לפני ששובץ לה טכנאי).).


<img width="1376" height="768" alt="WhatsApp Image 2026-12-06 at 12 05 40" src="https://github.com/user-attachments/assets/c8d1c09a-7034-42aa-a0ea-c50e1b1baa86" />


<img width="7584" height="3021" alt="erdplus (11)" src="https://github.com/user-attachments/assets/53a83b75-683c-4062-b28b-279c8a55f06e" />

---
## 3. עיצוב ERD משולב והחלטות אינטגרציה
לאחר בניית ה-ERD של מערכת המעבדה והשוואתו ל-ERD המקורי של בית החולים ובית המרקחת, ביצענו אינטגרציה ברמת העיצוב (ב-ERDPlus) ליצירת בסיס נתונים אחיד וקוהרנטי, תוך מניעת כפילויות ויצירת קשרים קליניים ותפעוליים בין שני העולמות.

### החלטות מרכזיות שהתקבלו בתהליך האינטגרציה:

1. **איחוד ישויות משותפות (`Patient` ו-`Doctor`):**
   * **איחוד ישות המטופל (`Patient`):** מיזוג טבלאות המטופלים משתי המערכות לטבלה מרכזית אחת (`public.patient`) המכילה את כלל השדות (זיהוי, פרטים דמוגרפיים, טלפון וכתובת), תוך שמירה על מפתח ראשי אחיד וחיבור ישיר הן למרשמים (`Prescription`) והן להזמנות מעבדה (`TestOrder`).
   * **איחוד ישות הרופא (`Doctor`):** מיזוג טבלאות הרופאים משתי המערכות לטבלה מרכזית אחת (`public.doctor`) הכוללת מספר רישיון (`LicenseNum`), התמחות (`Specialty`), פרטי התקשרות ומייל (`Email`), כך שרופא אחד משויך הן להנפקת מרשמים והן ליצירת הזמנות בדיקה.
   * **הרציונל:** מניעת כפילות נתונים (Data Redundancy), שמירה על מקור אמת יחיד (Single Source of Truth) ושלמות המידע, ויכולת לבצע שאילתות חוצות-מערכות על היסטוריית המטופל ופעילות הרופא (מומש באמצעות `ON CONFLICT DO NOTHING`).

2. **יצירת קשר קליני בין מרשמים להזמנות מעבדה (`Triggers_Test`):**
   * **המבנה והקרדינליות:** קשר `1:N` אופציונלי (`0..1` בצד של `Prescription` מול `0..N` בצד של `TestOrder`), הכולל תכונת קשר `MonitoringReason` (סיבת המעקב).
   * **הרציונל:** טיפולים תרופתיים מסוימים דורשים בדיקות מעבדה לניטור (כגון בדיקת תפקודי כבד/כליה, רמת תרופה בדם או בדיקת רגישות לפני/אחרי מתן תרופה).
     * *למה אופציונלי (`0..1`)?* לא כל הזמנת מעבדה נובעת ממרשם תרופתי (רוב הבדיקות מוזמנות בשגרה או במיון), ולא כל מרשם דורש בדיקת מעבדה.
     * *למה `1:N`?* מרשם בודד יכול להוביל למספר הזמנות בדיקה לאורך תקופת הטיפול (בדיקה מקדימה ובדיקות ביקורת).
   * **יישום ב-DSD ובסכמה:** המפתח הזר `PrescriptionCode` והעמודה `MonitoringReason` נוספו כעמודות אופציונליות (`NULL`) לטבלת `TestOrder`.

3. **שיוך הזמנות מעבדה למחלקות האשפוז (`Orders_For_Ward`):**
   * **המבנה והקרדינליות:** קשר `1:N` אופציונלי (`0..1` בצד של `Ward` מול `0..N` בצד של `TestOrder`).
   * **הרציונל:** לאפשר מעקב תפעולי וניהולי אחר עומסי בדיקות המעבדה לפי מחלקות בית החולים, תוך השארת הקשר כאופציונלי כדי לתמוך גם בהזמנות שמגיעות ממרפאות חוץ או מחוץ למחלקות האשפוז.
   * **יישום ב-DSD ובסכמה:** המפתח הזר `WardID` נוסף כעמודה אופציונלית (`NULL`) לטבלת `TestOrder`.

4. **פתרון התנגשויות מפתחות וטיפוסי נתונים (Schema & Type Alignment):**
   * **מפתח ראשי של מטופלים (`Patient`):** במערכת המעבדה המפתח הראשי היה מספר רץ (`patientid`), בעוד שתעודת הזהות (`idnumber`) נשמרה כעמודה נפרדת. במערכת בית החולים המפתח הראשי הוא תעודת הזהות (`id` מטיפוס `character(9)`). החלטנו למפות את כל הקשרים (`TestOrder.patientid`) לפי תעודת הזהות בת 9 הספרות (`idnumber::character(9)`).
   * **מזהה רופאים (`Doctor`):** במעבדה `doctorid` נשמר כ-`integer`, ואילו בבית החולים `doctorid` הוא `character(9)`. כדי למנוע שגיאות מפתח זר ולשמור על תאימות מלאה לשאילתות קיימות, המרנו את מזהי הרופאים מהמעבדה לפורמט 9 ספרות מרופד באפסים באמצעות `LPAD(doctorid::text, 9, '0')::character(9)`.

5. **התאמת אילוצי תקינות וערכי ברירת מחדל (`Constraints & Defaults`):**
   * **אילוץ מין המטופל (`patient_gender_check`):** טבלת `public.patient` מאפשרת רק את הערכים `'Male'` ו-`'Female'`, בעוד שבמעבדה הופיעו קיצורים (`'M'`, `'F'`) או ערכים חסרים. ביצענו נורמליזציה מלאה באמצעות `CASE` למיפוי ערכים חוקיים.
   * **שיוך מחלקתי למטופלי מעבדה (`wardid`):** בטבלת `public.patient` קיים אילוץ `NOT NULL` על המחלקה (`wardid`). מאחר שמטופלי מעבדה חיצוניים אינם מאושפזים במחלקות קיימות, הוספנו רשומה ייעודית בטבלת `ward` (`wardid = 11`, `'Outpatient & Lab'`) ושייכנו אליה את מטופלי המעבדה החדשים.
   * **שדות חובה חסרים (`email`, `phone`, `address`):** השלמנו ערכי ברירת מחדל תקינים לרופאים ולמטופלים מהמעבדה עבור שדות המוגדרים `NOT NULL` במערכת בית החולים.

6. **שילוב הטבלאות הייחודיות של אגף המעבדה:**
   * שש הטבלאות הייחודיות לפעילות המעבדה (`testtype`, `labtechnician`, `testorder`, `labtest`, `testresult`, `labalert`) נוספו לסכמה `public` וקושרו באמצעות מפתחות זרים (`FOREIGN KEY`) לטבלאות `public.patient`, `public.doctor`, `public.prescription` ו-`public.ward`.
   * בסיום התהליך התקבלה סכמה מאוחדת הכוללת **17 טבלאות** בסכמה `public`.

<img width="1600" height="637" alt="WhatsApp Image 2026-12-09 at 22 13 59" src="https://github.com/user-attachments/assets/ae6ddbe5-0c01-46a6-823a-cb0df293a6cd" />


<img width="1600" height="637" alt="WhatsApp Image 2026-12-09 at 22 26 12 (1)" src="https://github.com/user-attachments/assets/7d894c6b-3334-4a2d-9282-26501e5969ba" />



---

## 4. מימוש האינטגרציה ומיגרציית הנתונים (`Integrate.sql`)
האינטגרציה בוצעה בתוך טרנזקציה אטומית (`BEGIN ... COMMIT`) בקובץ `Integrate.sql` מבלי למחוק או לייצר מחדש את הטבלאות הקיימות של בית החולים:
1. טעינת נתוני מערכת המעבדה (lab_dump.sql) לסכמת עזר זמנית lab_temp.
2. הוספת מחלקת `Outpatient & Lab` לטבלת `ward`.
3. מיזוג 500 רופאים ו-3,000 מטופלים מ-`lab_temp` לתוך `public.doctor` ו-`public.patient` תוך התאמת טיפוסים ואילוצים.
4. יצירת 6 טבלאות המעבדה הייחודיות ב-`public` עם קשרי `FOREIGN KEY` לטבלאות הממוזגות, ואכלוסן בכל הנתונים (500 סוגי בדיקות, 500 טכנאים, 5,000 הזמנות, 30,000 בדיקות, 24,000 תוצאות ו-3,157 התראות).
5. מחיקת סכמת העזר הזמנית (`DROP SCHEMA lab_temp CASCADE`) ואישור השינויים (`COMMIT`).


<img width="610" height="639" alt="WhatsApp Image 2026-12-12 at 22 34 47" src="https://github.com/user-attachments/assets/7747b3e3-b70c-4af1-8c05-f3450b91d94f" />


---

## 5. אימות השאילתות משלב ב' על בסיס הנתונים המשולב
לאחר השלמת האינטגרציה, הרצנו את קובץ השאילתות משלב ב' (`Stage2/Queries.sql`) על בסיס הנתונים המשולב `hospitalDB`. כל שאילתות השליפה (`SELECT`), העדכון (`UPDATE`) והמחיקה (`DELETE`) רצו בהצלחה מלאה וללא שגיאות, מה שמוכיח כי איחוד הטבלאות והתאמת האילוצים שמרו על תאימות מלאה לאחור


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





```python
import zipfile, os

zip_path = "bonus_erd_package.zip"
print("Exists:", os.path.exists(zip_path))
if os.path.exists(zip_path):
    with zipfile.ZipFile(zip_path, 'r') as zf:
        for name in zf.namelist():
            if name.endswith(('.md', '.sql', '.py')) and '__pycache__' not in name:
                print("===", name, "===")
                data = zf.read(name).decode('utf-8', errors='replace')
                if name.endswith('.py'):
                    print(data[:2000])
                    print("... (len:", len(data), ")")
                else:
                    print(data)


```

```text
Exists: True
=== bonus_erd_package/bonus_erd/graphviz_erd/schema_erd_graphviz.py ===
﻿import argparse
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple


@dataclass
class FKRef:
    columns: List[str]
    ref_table: str
    ref_columns: List[str] = field(default_factory=list)
    not_null: bool = False


@dataclass
class TableDef:
    name: str
    columns: List[str] = field(default_factory=list)
    not_null_cols: Set[str] = field(default_factory=set)
    unique_cols: Set[str] = field(default_factory=set)
    pk_cols: List[str] = field(default_factory=list)
    fks: List[FKRef] = field(default_factory=list)
    kind: str = "regular"
    source: str = "base"


def _clean_ident(raw: str) -> str:
    return raw.strip().strip('"`[]').split(".")[-1]


def _norm_ident(raw: str) -> str:
    return _clean_ident(raw).upper()


def _split_top_level(body: str) -> List[str]:
    parts, buf, depth = [], [], 0
    in_quote: Optional[str] = None
    for ch in body:
        if ch in ("'", '"', "`") and (in_quote is None or in_quote == ch):
            in_quote = None if in_quote == ch else ch
        if in_quote is None:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            elif ch == "," and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
                continue
        buf.append(ch)
    if buf:
        parts.append("".join(buf).strip())
    return [p for p in parts if p]


def parse_sql(sql_text: str, source_tag: str = "base") -> Dict[str, TableDef]:
    cleaned = re.sub(r"--[^\n]*", "", sql_text)
    cleaned = re.sub(r"/\*.*?\*/", "", cleaned, flags=re.S)
    tables: Dict[str, TableDef] = {}
    create_pattern = re.compile(
        r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([`\x22\[]?[\w\.]+[`\x22\]]?)\s*\((.*?)\)\s*(?:ENGINE[^;]*|WITH[^;]*|TABLESPACE[^;]*)?;",
        re.I | re.S,
    )
    for match in create_pattern.finditer(cleaned):
        raw
... (len: 16662 )
=== bonus_erd_package/bonus_erd/outputs/erd_integrated_sample_summary.md ===
# ERD Summary (erd_integrated_sample)

| Table | Kind | Source | PK | FKs |
|---|---|---|:---:|:---:|
| `Hotel` | `regular` | `shared` | `hotel_id` | 0 |
| `Room` | `weak` | `base` | `hotel_id, room_number` | 1 |
| `VIPGuest` | `isa` | `base` | `guest_id` | 1 |
| `Restaurant` | `regular` | `integrate` | `restaurant_id` | 1 |
=== bonus_erd_package/bonus_erd/outputs/erd_sample_summary.md ===
# ERD Summary (erd_sample)

| Table | Kind | Source | PK | FKs |
|---|---|---|:---:|:---:|
| `Hotel` | `regular` | `base` | `hotel_id` | 0 |
| `Room` | `weak` | `base` | `hotel_id, room_number` | 1 |
| `VIPGuest` | `isa` | `base` | `guest_id` | 1 |
=== bonus_erd_package/bonus_erd/README.md ===
# Bonus ERD (ERDPlus-Style JPG Generator)

## Folder Structure
- `schema_erd.py` — Generic reverse-engineering script for any `CREATE TABLE` SQL file.
- `outputs/` — Generated `.jpg` diagrams and summary `.md` files.

## Run (Single Schema)
```powershell
python .\bonus_erd\schema_erd.py .\bonus_erd\sample_create_tables.sql --out .\bonus_erd\outputs --name erd_sample

```

## Run (Merged / Integrated View)

```powershell
python .\bonus_erd\schema_erd.py .\bonus_erd\sample_create_tables.sql --integrate .\bonus_erd\sample_integrate.sql --out .\bonus_erd\outputs --name erd_integrated_sample

```

=== bonus_erd_package/bonus_erd/sample_create_tables.sql ===
CREATE TABLE Hotel (
hotel_id INT PRIMARY KEY,
name VARCHAR(100) NOT NULL,
city VARCHAR(50)
);

CREATE TABLE Room (
hotel_id INT NOT NULL,
room_number VARCHAR(10) NOT NULL,
beds INT NOT NULL,
PRIMARY KEY (hotel_id, room_number),
FOREIGN KEY (hotel_id) REFERENCES Hotel(hotel_id)
);

CREATE TABLE VIPGuest (
guest_id INT PRIMARY KEY,
tier VARCHAR(20) NOT NULL,
FOREIGN KEY (guest_id) REFERENCES Hotel(hotel_id)
);

=== bonus_erd_package/bonus_erd/sample_integrate.sql ===
CREATE TABLE Hotel (
hotel_id INT PRIMARY KEY,
brand VARCHAR(50)
);

CREATE TABLE Restaurant (
restaurant_id INT PRIMARY KEY,
hotel_id INT NOT NULL,
cuisine VARCHAR(50),
FOREIGN KEY (hotel_id) REFERENCES Hotel(hotel_id)
);

=== bonus_erd_package/bonus_erd/schema_erd.py ===
﻿import argparse
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple
from PIL import Image, ImageDraw, ImageFont

@dataclass
class FKRef:
columns: List[str]
ref_table: str
ref_columns: List[str] = field(default_factory=list)
not_null: bool = False

@dataclass
class TableDef:
name: str
columns: List[str] = field(default_factory=list)
not_null_cols: Set[str] = field(default_factory=set)
unique_cols: Set[str] = field(default_factory=set)
pk_cols: List[str] = field(default_factory=list)
fks: List[FKRef] = field(default_factory=list)
kind: str = "regular"
source: str = "base"

def _clean_ident(raw: str) -> str:
return raw.strip().strip('"`[]').split(".")[-1]

def _norm_ident(raw: str) -> str:
return _clean_ident(raw).upper()

def _split_top_level(body: str) -> List[str]:
parts, buf, depth = [], [], 0
in_quote: Optional[str] = None
for ch in body:
if ch in ("'", '"', "`") and (in_quote is None or in_quote == ch):
in_quote = None if in_quote == ch else ch
if in_quote is None:
if ch == "(":
depth += 1
elif ch == ")":
depth -= 1
elif ch == "," and depth == 0:
parts.append("".join(buf).strip())
buf = []
continue
buf.append(ch)
if buf:
parts.append("".join(buf).strip())
return [p for p in parts if p]

def parse_sql(sql_text: str, source_tag: str = "base") -> Dict[str, TableDef]:
cleaned = re.sub(r"--[^\n]*", "", sql_text)
cleaned = re.sub(r"/*.*?*/", "", cleaned, flags=re.S)
tables: Dict[str, TableDef] = {}
create_pattern = re.compile(
r"CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?([`\x22\[]?[\w\.]+[`\x22]]?)\s*$(.*?)$\s*(?:ENGINE[^;]*|WITH[^;]*|TABLESPACE[^;]*)?;",

... (len: 32148 )

```

```markdown
# בונוס: יצירת ERD משולב וויזואלי (Pillow → Graphviz)

## מטרת הבונוס
המטרה המרכזית של הבונוס היא להפוך את תרשים ה-ERD של מסד הנתונים להרבה יותר **ויזואלי, קריא ומובן** — הן עבור סכמה בודדת (קובץ יצירת טבלאות) והן עבור מודל משולב (שילוב קובץ יצירת טבלאות עם קובץ אינטגרציה), תוך זיהוי ברור של ישויות משותפות, היררכיית `ISA`, קשרי `M:N`, קרדינליות (`1:1`, `1:N`) וקשרים שנוספו בשלב האינטגרציה[cite: 1, 2, 3, 4].

---

## מבנה החבילה (`bonus_erd_package`)
* `schema_erd.py` — סקריפט Python ראשוני (מבוסס `Pillow`) להנדסה לאחור של קובץ `CREATE TABLE` בודד או שילוב עם קובץ אינטגרציה (`--integrate`)[cite: 4].
* `sample_create_tables.sql` ו-`sample_integrate.sql` — קובצי דוגמה לבדיקה מהירה של הסקריפט הראשוני[cite: 4].
* `outputs/` — תוצרי הניסיונות והגרסאות של `Pillow` (כולל `erd_sample.jpg`, `erd_integrated_sample.jpg`, `erd_stage1_create_tables.png`, `erd_clean_unified.jpg`, סדרת `stage_integrated_erd_*.jpg` וקובצי סיכום `.md`)[cite: 4].
* `graphviz_erd/` — המעבר ל-Graphviz[cite: 1, 2, 3, 4]:
  * `schema_erd_graphviz.py` — סקריפט ה-Python המייצר קובץ `.dot`, `.svg` ו-`.png` עם תמיכה בדגלים (`--shared`, `--no-fk-shared`, `--mn-tables`, `--rel-overrides`, `--extra-edges`)[cite: 1, 3, 4].
  * `dot/erd_integrated_gv.dot` — קובץ ה-DOT של התרשים המשולב[cite: 4].
  * `outputs/erd_integrated_gv.png` ו-`outputs/erd_integrated_gv.svg` — התוצרים שנוצרו ישירות מ-Graphviz[cite: 1, 2, 3, 4].
  * `comparison/erd_integrated_gv.png` — העותק הסופי המיועד להשוואה[cite: 3, 4].

---

## השתלשלות העבודה: מ-Pillow ל-Graphviz

### שלב 1 — הסקריפט הראשוני ב-Python (`schema_erd.py`)
בהתחלה בנינו סקריפט ב-Python שמקבל קובץ `SQL` של יצירת טבלאות (`CREATE TABLE`) ומייצר ממנו ERD (כפי שהודגם על `sample_create_tables.sql` → `erd_sample.jpg` ו-`erd_sample_summary.md`), ולאחר מכן הרחבנו אותו לקבל גם קובץ אינטגרציה (`--integrate`) כדי ליצור ERD משולב של שתי הסכמות 

> <img width="3426" height="1776" alt="erd_stage1_create_tables" src="https://github.com/user-attachments/assets/91b12a5d-b500-4cb8-a58e-c58f6e28131e" />

<img width="6526" height="1831" alt="erd_clean_png" src="https://github.com/user-attachments/assets/fbcd64a0-dd1d-49fe-ab98-448db6b57891" />



### שלב 2 — ניסיונות ליטוש ב-`Pillow` וחוסר שביעות רצון מהתוצאה
במהלך העבודה על הסכמה המלאה ניסינו לשפר את הנראות בתוך `outputs/`. למרות ההתקדמות, עדיין לא היינו מסופקים מהצפיפות, מהניתוב ומהקריאות הכוללת של המודל המשולב, ולכן החלטנו לעבור למנוע תרשימים ייעודי ב-Graphviz


### שלב 3 — המעבר ל-Graphviz והרחבת הסמנטיקה
עברנו ל-`graphviz_erd/schema_erd_graphviz.py` והפעלנו אותו על סכמת הבסיס והאינטגרציה תוך התאמות סמנטיות וויזואליות:
* שמירה על `DOCTOR` ו-`PATIENT` כישויות משותפות ללא כפילות קשרי FK ישירים (`--shared`, `--no-fk-shared`).
* הצגת `DRAWN_FROM` כמעוין `M:N` (`--mn-tables "DRAWN_FROM"`).
* עדכון הקשר בין `TESTRESULT` ל-`LABTEST` ל-`1:1` (`--rel-overrides "TESTRESULT>LABTEST=1:1"`).
* הוספת קשרים מקווקווים מאוחרים (`TESTORDER` → `WARD` ו-`PRESCRIPTION` → `TESTORDER`) באמצעות `--extra-edges`, ואימות השורות ב-`dot/erd_integrated_gv.dot` באמצעות `Select-String`.



---

## התוצאה הסופית
<img width="1972" height="1949" alt="erd_integrated_gv" src="https://github.com/user-attachments/assets/bb3f869d-30c5-4c31-952c-3fa162b879cb" />



## מפה לקריאת תרשים ה-ERD (מקרא)

### צבעי ישויות (מקור הטבלה)
* **מלבן כתום (מסגרת כפולה):** ישויות משותפות לשני המודלים (`DOCTOR`, `PATIENT`)[cite: 1, 3].
* **מלבן כחול:** ישויות מתחום בית המרקחת והמלאי (כמו `MEDICATION`, `PRESCRIPTION`, `DISPENSING`, `MEDWAREHOUSE`, `WARD`)[cite: 1, 3].
* **מלבן ירוק:** ישויות מתחום המעבדה (כמו `TESTORDER`, `LABTEST`, `TESTTYPE`, `TESTRESULT`, `LABALERT`, `LABTECHNICIAN`)[cite: 1, 3].
* **מעוין כתום/זהב:** קשר רבים-לרבים (`M:N`) שנוצר מטבלה מקשרת (`DRAWN_FROM`)[cite: 1, 3].

### סוגי קווים וקשרים
* **קו רציף ירוק-טורקיז:** קשר יחיד-לרבים (`1:N`) רגיל בין טבלאות (מפתח זר)[cite: 1, 3].
* **קו סגול עם תווית `ISA` / `sub`:** קשר ירושה (`ISA`) מהיררכיית התרופות (`FRIDGEMED`, `REGULARMED`, `SPECIALMED` → `MEDICATION`)[cite: 1, 3].
* **קו מקווקו כחול:** קשר חד-חד-ערכי (`1:1`), כמו `TESTRESULT` ↔ `LABTEST`[cite: 1, 3].
* **קו מנוקד חום/זהב:** קשתות של קשר רבים-לרבים (`M:N`) היוצאות ממעוין `DRAWN_FROM` אל `DISPENSING` ואל `MEDWAREHOUSE`[cite: 1, 3].
* **קו מקווקו ירוק-טורקיז:** קשרים מאוחרים שנוספו בשלב האינטגרציה (`post-integ`): `TESTORDER` → `WARD` ו-`PRESCRIPTION` → `TESTORDER`[cite: 1, 3].

### סימונים בתוך הטבלאות
* **`PK`:** מפתח ראשי (Primary Key)[cite: 1, 3].
* **`FK`:** מפתח זר (Foreign Key)[cite: 1, 3].
* **`1` / `N` / `M` בקצוות הקווים:** הקרדינליות של הקשר[cite: 1, 3].
* **`+X more`:** קיימות עמודות נוספות בטבלה שלא הוצגו כדי לשמור על תרשים קומפקטי וקריא[cite: 1, 3].





```

# שלב 4 - תוכניות PL/pgSQL

פרויקט בסיסי נתונים של בית מרקחת ובית חולים. שלב D מוסיף שני סטים של תוכניות על גבי בסיס הנתונים המשולב משלב C.
כל תוכנית נמצאת בקובץ משלה. כל שינויי הסכימה נמצאים בקובץ `AlterTable.sql`. הגיבוי לאחר כל השינויים הוא `backup4`.

| סוג | סט 1 - ניפוק (Dispensing) | סט 2 - ריקול אצווה (Batch recall) |
|---|---|---|
| פונקציה (ref cursor) | `fn_dispensing_queue.sql` | `fn_trace_batch.sql` |
| פרוצדורה | `pr_dispense_ward.sql` | `pr_recall_batch.sql` |
| טריגר | `trg_reorder.sql` (AFTER UPDATE) | `trg_block_recalled.sql` (BEFORE UPDATE) |
| תוכנית ראשית | `main1.sql` | `main2.sql` |
| בונוס | | `trg_audit.sql`, `tests.sql` |

**אלמנטים תכנותיים שנעשה בהם שימוש:** מצביע (cursor) מפורש, מצביע משתמע (implicit), ref cursor שמוחזר מפונקציה, פקודות DML (INSERT / UPDATE), הסתעפויות (IF / CASE), לולאות (FOR / LOOP), חריגות (RAISE, בלוקי EXCEPTION, שגיאות מותאמות אישית), רשומות (`RECORD`, `%ROWTYPE`), נעילת שורות (`FOR UPDATE SKIP LOCKED`), טריגרים על UPDATE.

**סדר ההרצה:** `AlterTable.sql`, לאחר מכן סט 1 (פונקציה, פרוצדורה, טריגר, `main1.sql`), לאחר מכן סט 2 (פונקציה, פרוצדורה, שני טריגרים, `main2.sql`), ולבסוף `tests.sql`. הקובץ `main2.sql` משתמש בנתונים שנוצרו על ידי `main1.sql`.

---

## 0. שינויי סכימה - `AlterTable.sql`

טבלאות שנוספו עבור התוכניות:

- `reorder_request` - בקשות הזמנה מחדש שנפתחות על ידי טריגר. אינדקס ייחודי חלקי מאפשר בקשה פתוחה אחת בלבד לכל פריט מלאי.
- `dispense_log` - כל מרשם שנופק או שדולג עליו, יחד עם הסיבה.
- `dispensing_id_seq` - רצף (sequence) למזהי ניפוק חדשים, שממשיך מהמקסימום הנוכחי.
- `medwarehouse` מקבלת את העמודות `is_recalled`, `recall_reason`, `recalled_at`.
- `recall_alert` - התראה אחת לכל אצווה שעברה ריקול ומרשם, ממוענת לרופא.
- `audit_log` - השורה הישנה והחדשה בפורמט JSONB.

<details>
<summary>קוד: <code>AlterTable.sql</code></summary>

```sql
-- ==================================================================
-- AlterTable.sql - שינויי סכימה לשלב D
-- יש להריץ קובץ זה ראשון. בטוח להרצה יותר מפעם אחת.
-- מוסיף: reorder_request, dispense_log ואת הרצף dispensing_id_seq.
-- ==================================================================

-- בקשות הזמנה מחדש. שורות נוצרות ונסגרות על ידי הטריגר trg_reorder.
CREATE TABLE IF NOT EXISTS reorder_request (
    requestid    SERIAL PRIMARY KEY,
    inventoryid  INT NOT NULL REFERENCES medwarehouse(inventoryid),
    suggestedqty INT NOT NULL CHECK (suggestedqty > 0),
    status       VARCHAR(10) NOT NULL DEFAULT 'Open' CHECK (status IN ('Open','Closed')),
    createdat    TIMESTAMP NOT NULL DEFAULT now(),
    closedat     TIMESTAMP
);
-- אינדקס ייחודי חלקי: לכל היותר בקשה פתוחה אחת (Open) לכל פריט מלאי.
CREATE UNIQUE INDEX IF NOT EXISTS uq_reorder_open
    ON reorder_request (inventoryid) WHERE status = 'Open';

-- יומן ניפוקים: כל מרשם שנופק או שדולג עליו, יחד עם הסיבה.
CREATE TABLE IF NOT EXISTS dispense_log (
    logid            SERIAL PRIMARY KEY,
    prescriptioncode INT NOT NULL REFERENCES prescription(prescriptioncode),
    pharmacist       VARCHAR(50) NOT NULL,
    outcome          VARCHAR(10) NOT NULL CHECK (outcome IN ('Dispensed','Skipped')),
    reason           TEXT,
    loggedat         TIMESTAMP NOT NULL DEFAULT now()
);

-- מזהים אוטומטיים לשורות ניפוק חדשות, בהמשך למקסימום הנוכחי.
CREATE SEQUENCE IF NOT EXISTS dispensing_id_seq;
SELECT setval('dispensing_id_seq', (SELECT COALESCE(MAX(dispenseid),0) + 1 FROM dispensing), false);

-- ------------------------------------------------------------------
-- חלק 2: ריקול אצווה ומעקב ביקורת (audit trail)
-- ------------------------------------------------------------------
ALTER TABLE medwarehouse ADD COLUMN IF NOT EXISTS is_recalled   BOOLEAN NOT NULL DEFAULT FALSE;
ALTER TABLE medwarehouse ADD COLUMN IF NOT EXISTS recall_reason TEXT;
ALTER TABLE medwarehouse ADD COLUMN IF NOT EXISTS recalled_at   TIMESTAMP;

-- התראה אחת לכל אצווה שעברה ריקול ומרשם, ממוענת לרופא.
CREATE TABLE IF NOT EXISTS recall_alert (
    alertid          SERIAL PRIMARY KEY,
    inventoryid      INT NOT NULL REFERENCES medwarehouse(inventoryid),
    prescriptioncode INT NOT NULL REFERENCES prescription(prescriptioncode),
    patientid        CHAR(9) NOT NULL REFERENCES patient(id),
    doctorid         CHAR(9) NOT NULL REFERENCES doctor(doctorid),
    risk_level       VARCHAR(10) NOT NULL,
    message          TEXT NOT NULL,
    createdat        TIMESTAMP NOT NULL DEFAULT now(),
    UNIQUE (inventoryid, prescriptioncode)
);

-- מעקב ביקורת (Audit trail): השורה המלאה לפני ואחרי כל שינוי, כ-JSONB.
CREATE TABLE IF NOT EXISTS audit_log (
    auditid   SERIAL PRIMARY KEY,
    tablename TEXT NOT NULL,
    changedby TEXT NOT NULL,
    changedat TIMESTAMP NOT NULL DEFAULT now(),
    oldrow    JSONB NOT NULL,
    newrow    JSONB NOT NULL
);
```

</details>

<img width="1912" height="1002" alt="01-set1-alter" src="https://github.com/user-attachments/assets/d749cd22-44e5-40fc-92bb-c1cf56d81b1a" />



*הרצת AlterTable.sql (חלק 1: טבלאות חדשות והרצף)*

חלק 2 של הקובץ (עמודות ריקול, `recall_alert`, `audit_log`) הורץ לאחר מכן. פלט:

```
NOTICE:  relation "reorder_request" already exists, skipping
NOTICE:  relation "uq_reorder_open" already exists, skipping
NOTICE:  relation "dispense_log" already exists, skipping
NOTICE:  relation "dispensing_id_seq" already exists, skipping
CREATE TABLE

Query returned successfully in 211 msec.
```

(ההודעות מופיעות מכיוון שחלק 1 כבר נוצר קודם לכן. ניתן להריץ את הקובץ יותר מפעם אחת.)

---

# סט 1 - ניפוק (Dispensing)

## 1. פונקציה `fn_dispensing_queue(p_ward)`

**תיאור.** בונה את תור הניפוק של מחלקה: מרשמים ממתינים שטרם נופקו, ממוינים לפי עדיפות. הפונקציה מחזירה **ref cursor**.

- **מצביע מפורש (explicit cursor)** עובר על המרשמים הממתינים של המחלקה.
- עבור כל מרשם היא מחשבת ניקוד: דחיפות (Emergency 100, Urgent 50, אחר 10), בתוספת ימי המתנה (מקסימום 30), בתוספת התראות מעבדה פתוחות של המטופל (Critical 40, High 20, אחר 5 כל אחת). התראות המעבדה נקראות באמצעות **מצביע משתמע (implicit cursor)** (`FOR ... IN SELECT`).
- היא מסמנת את מצב המלאי: `AVAILABLE`, `INSUFFICIENT` או `EXPIRED`.
- מחלקה שלא קיימת מעלה חריגה (exception).


<details>
<summary>קוד: <code>fn_dispensing_queue.sql</code></summary>

```sql
-- ==================================================================
-- fn_dispensing_queue(p_ward) - מחזירה ref cursor
-- [סט 1 - ניפוק] פונקציה 1 מתוך 2
-- בונה את תור הניפוק של מחלקה: מרשמים ממתינים שטרם נופקו,
-- ממוינים לפי ציון עדיפות.
--
-- פרמטר: p_ward - מזהה מחלקה.
-- מחזירה: refcursor עם העמודות prescriptioncode, medname, urgency, quantity,
--         open_alerts, score, stock_state. יש לקרוא בתוך טרנזקציה.
-- חריגות: no_data_found אם המחלקה אינה קיימת.
--
-- ציון = דחיפות (Emergency 100, Urgent 50, אחר 10)
--      + ימי המתנה (מקסימום 30)
--      + התראות מעבדה פתוחות (Critical 40, High 20, אחר 5 כל אחת)
-- ==================================================================

CREATE OR REPLACE FUNCTION fn_dispensing_queue(p_ward INT)
RETURNS refcursor
LANGUAGE plpgsql AS $$ DECLARE -- מצביע מפורש: מרשמים ממתינים של המחלקה שאין להם DispenseID. cur_pending CURSOR FOR SELECT pr.prescriptioncode, pr.dateissued, pr.urgencystatus, pr.quantityrequested, pr.patientid, m.medname, mw.quantityinstock, mw.expirationdate FROM prescription pr JOIN patient p       ON p.id = pr.patientid JOIN medication m    ON m.medicationcode = pr.medicationcode JOIN medwarehouse mw ON mw.inventoryid = m.inventoryid WHERE p.wardid = p_ward AND pr.status = 'Pending' AND pr.dispenseid IS NULL; r         RECORD; a         RECORD; v_score   INT; v_alerts  INT; v_stock   TEXT; v_result  refcursor := 'dispensing_queue'; BEGIN -- אימות הקלט. IF NOT EXISTS (SELECT 1 FROM ward WHERE wardid = p_ward) THEN RAISE EXCEPTION 'Ward \% does not exist', p_ward USING ERRCODE = 'no_data_found'; END IF;      -- טבלה זמנית המחזיקה את התור המחושב. DROP TABLE IF EXISTS tmp_queue; CREATE TEMP TABLE tmp_queue ( prescriptioncode INT, medname VARCHAR(50), urgency VARCHAR(20), quantity INT, open_alerts INT, score INT, stock_state TEXT );      -- חישוב הציון ומצב המלאי של כל מרשם. FOR r IN cur_pending LOOP -- ניקוד עבור דחיפות. v_score := CASE r.urgencystatus WHEN 'Emergency' THEN 100 WHEN 'Urgent' THEN 50 ELSE 10 END; -- ניקוד עבור ימי המתנה, חסום ב-30. v_score := v_score + LEAST(GREATEST(CURRENT_DATE - r.dateissued, 0), 30);          -- מצביע משתמע: התראות מעבדה פתוחות של מטופל זה. v_alerts := 0; FOR a IN SELECT la.severity FROM labalert la JOIN testresult tr ON tr.resultid  = la.resultid JOIN labtest lt    ON lt.labtestid = tr.labtestid JOIN testorder o   ON o.orderid    = lt.orderid WHERE o.patientid = r.patientid AND la.status = 'Open' LOOP v_alerts := v_alerts + 1; v_score  := v_score + CASE a.severity WHEN 'Critical' THEN 40 WHEN 'High' THEN 20 ELSE 5 END; END LOOP;          -- מצב מלאי: פג תוקף, לא מספיק, או זמין. IF r.expirationdate <= CURRENT_DATE THEN v_stock := 'EXPIRED'; ELSIF r.quantityinstock < r.quantityrequested THEN v_stock := 'INSUFFICIENT'; ELSE v_stock := 'AVAILABLE'; END IF;          INSERT INTO tmp_queue VALUES (r.prescriptioncode, r.medname, r.urgencystatus, r.quantityrequested, v_alerts, v_score, v_stock); END LOOP;      -- החזרת התור, מהעדיפות הגבוהה לנמוכה. OPEN v_result FOR SELECT * FROM tmp_queue ORDER BY score DESC, prescriptioncode; RETURN v_result; EXCEPTION -- דיווח על השגיאה והעברתה (re-raise) לקורא. WHEN no_data_found THEN RAISE NOTICE 'fn_dispensing_queue: \%', SQLERRM; RAISE; END; $$;
```

</details>

<img width="1902" height="1007" alt="02-set1-function" src="https://github.com/user-attachments/assets/52e4ba58-57ba-4b24-8897-42918dd3ba78" />

*הפונקציה נוצרה*

## 2. פרוצדורה `pr_dispense_ward(p_ward, p_pharmacist, p_max, p_done, p_skipped)`

**תיאור.** מנפקת עד `p_max` מרשמים של מחלקה, לפי הסדר שמוחזר מהפונקציה.

- עבור כל מרשם היא נועלת את השורה (`FOR UPDATE SKIP LOCKED`) ואת שורת המחסן, ובודקת תאריך תפוגה וכמות.
- בהצלחה היא מכניסה רשומות ל-`dispensing` ו-`drawn_from`, מפחיתה מהמלאי, מסמנת את המרשם כ-`Completed` וכותבת ל-`dispense_log`.
- לכל מרשם יש בלוק `EXCEPTION` משלו: אם אחד נכשל, רק השינויים שלו מבוטלים (rolled back), הוא נרשם כ-`Skipped` עם הסיבה, והלולאה ממשיכה.
- מחזירה את מספר המרשמים שנופקו ואת מספר המרשמים שדולגו.


<details>
<summary>קוד: <code>pr_dispense_ward.sql</code></summary>

```sql
-- ==================================================================
-- pr_dispense_ward - מנפקת את המרשמים של מחלקה לפי עדיפות
-- [סט 1 - ניפוק] פרוצדורה 1 מתוך 2
-- פרמטרים: p_ward       - מזהה מחלקה
--          p_pharmacist - שם הרוקח (חובה)
--          p_max        - מספר מרשמים מקסימלי לניפוק
--          p_done       - (פלט) כמות שנופקה
--          p_skipped    - (פלט) כמות שדולגה
--
-- כל מרשם מטופל בבלוק משלו, כך שכישלון מבטל (rollback) רק את
-- אותו מרשם, רושם אותו כ-Skipped וממשיך לבא.
-- הפרוצדורה אינה מבצעת commit; הקורא שולט בטרנזקציה.
-- ==================================================================

CREATE OR REPLACE PROCEDURE pr_dispense_ward(
    p_ward INT, p_pharmacist VARCHAR, p_max INT,
    INOUT p_done INT DEFAULT 0, INOUT p_skipped INT DEFAULT 0)
LANGUAGE plpgsql AS $$ DECLARE v_queue  refcursor; q        RECORD; v_presc  prescription\%ROWTYPE; v_item   medwarehouse\%ROWTYPE; v_id     INT; BEGIN -- אימות הקלט. IF COALESCE(TRIM(p_pharmacist), '') = '' OR COALESCE(p_max, 0) <= 0 THEN RAISE EXCEPTION 'Pharmacist name and a positive limit are required'; END IF;      p_done := 0; p_skipped := 0; -- קבלת התור המתועדף מהפונקציה. v_queue := fn_dispensing_queue(p_ward);      LOOP FETCH v_queue INTO q; EXIT WHEN NOT FOUND OR p_done >= p_max;          BEGIN -- נעילת המרשם. SKIP LOCKED אומר שאם רוקח אחר מטפל באותה שורה, -- לא נמתין לו ולא ננפק אותה פעמיים. SELECT * INTO v_presc FROM prescription WHERE prescriptioncode = q.prescriptioncode AND status = 'Pending' AND dispenseid IS NULL FOR UPDATE SKIP LOCKED; IF NOT FOUND THEN RAISE EXCEPTION 'Prescription is locked or already handled'; END IF;              -- נעילת שורת המחסן של התרופה. SELECT mw.* INTO STRICT v_item FROM medwarehouse mw JOIN medication m ON m.inventoryid = mw.inventoryid WHERE m.medicationcode = v_presc.medicationcode FOR UPDATE OF mw;              -- כללים עסקיים: האצווה בתוקף ויש מספיק מלאי. IF v_item.expirationdate <= CURRENT_DATE THEN RAISE EXCEPTION 'Batch \% is expired', v_item.batchnumber; ELSIF v_item.quantityinstock < v_presc.quantityrequested THEN RAISE EXCEPTION 'Not enough stock: requested \%, available \%', v_presc.quantityrequested, v_item.quantityinstock; END IF;              -- ביצוע הניפוק (עדכון המלאי מפעיל את הטריגר trg_reorder). v_id := nextval('dispensing_id_seq'); INSERT INTO dispensing VALUES (v_id, p_pharmacist, CURRENT_DATE, v_presc.quantityrequested, 'Completed'); INSERT INTO drawn_from VALUES (v_id, v_item.inventoryid); UPDATE medwarehouse SET quantityinstock = quantityinstock - v_presc.quantityrequested WHERE inventoryid = v_item.inventoryid; UPDATE prescription SET status = 'Completed', dispenseid = v_id WHERE prescriptioncode = v_presc.prescriptioncode;              -- תיעוד ההצלחה. INSERT INTO dispense_log (prescriptioncode, pharmacist, outcome) VALUES (v_presc.prescriptioncode, p_pharmacist, 'Dispensed'); p_done := p_done + 1; EXCEPTION -- תיעוד הכישלון עם הסיבה והמשך ללולאה הבאה. WHEN OTHERS THEN INSERT INTO dispense_log (prescriptioncode, pharmacist, outcome, reason) VALUES (q.prescriptioncode, p_pharmacist, 'Skipped', SQLERRM); p_skipped := p_skipped + 1; END; END LOOP; CLOSE v_queue; END; $$;
```

</details>

<img width="1916" height="982" alt="03-set1-procedure" src="https://github.com/user-attachments/assets/c007f802-8d0d-4edc-ba4b-3d8dfc4989a5" />

*הפרוצדורה נוצרה*

## 3. טריגר `trg_reorder` (AFTER UPDATE)

**תיאור.** מופעל לאחר עדכון של `quantityinstock` או `minimumthreshold` בטבלה `medwarehouse`.

- אם המלאי ירד מתחת למינימום, הוא פותח בקשת הזמנה מחדש, או מעדכן את הבקשה הפתוחה הקיימת. הכמות המוצעת היא הגבוהה מבין הממוצע החודשי של 3 החודשים האחרונים לבין החוסר עד לסף המינימום.
- אחרת, הוא סוגר את הבקשה הפתוחה.


<details>
<summary>קוד: <code>trg_reorder.sql</code></summary>

```sql
-- ==================================================================
-- trg_reorder - בקשות הזמנה מחדש אוטומטיות
-- [סט 1 - ניפוק] טריגר 1 מתוך 2 (AFTER UPDATE)
-- מופעל AFTER UPDATE של quantityinstock או minimumthreshold ב-medwarehouse.
-- מתחת לסף: פותח בקשה, או מעדכן את הפתוחה.
-- אחרת: סוגר את הבקשה הפתוחה.
--
-- כמות מוצעת = הגבוה מבין:
--   (כמות מבוקשת ב-3 החודשים האחרונים / 3, מעוגל כלפי מעלה) ו-
--   (סף מינימום - כמות במלאי).
-- ==================================================================

CREATE OR REPLACE FUNCTION trg_fn_reorder()
RETURNS trigger
LANGUAGE plpgsql AS $$ DECLARE v_qty INT; BEGIN -- NEW מחזיק את השורה שלאחר העדכון. IF NEW.quantityinstock < NEW.minimumthreshold THEN -- ממוצע חודשי של 3 החודשים האחרונים. SELECT CEIL(COALESCE(SUM(pr.quantityrequested), 0) / 3.0) INTO v_qty FROM medication m JOIN prescription pr ON pr.medicationcode = m.medicationcode WHERE m.inventoryid = NEW.inventoryid AND pr.dateissued BETWEEN (CURRENT_DATE - INTERVAL '3 months') AND CURRENT_DATE;          -- הזמן לפחות מספיק כדי לחזור לסף המינימום. v_qty := GREATEST(v_qty, NEW.minimumthreshold - NEW.quantityinstock);          -- עדכון הבקשה הפתוחה; אם אין כזו, יצירת חדשה. UPDATE reorder_request SET suggestedqty = v_qty WHERE inventoryid = NEW.inventoryid AND status = 'Open'; IF NOT FOUND THEN INSERT INTO reorder_request (inventoryid, suggestedqty) VALUES (NEW.inventoryid, v_qty); RAISE NOTICE 'Reorder opened: inventory \%, quantity \%', NEW.inventoryid, v_qty; END IF; ELSE -- המלאי מספיק שוב: סגירת הבקשה הפתוחה. UPDATE reorder_request SET status = 'Closed', closedat = now() WHERE inventoryid = NEW.inventoryid AND status = 'Open'; END IF; RETURN NULL; END; $$;

DROP TRIGGER IF EXISTS trg_reorder ON medwarehouse;
-- הצמדת פונקציית הטריגר לטבלה.
CREATE TRIGGER trg_reorder
AFTER UPDATE OF quantityinstock, minimumthreshold ON medwarehouse
FOR EACH ROW EXECUTE FUNCTION trg_fn_reorder();
```

</details>


<img width="1916" height="955" alt="04-set1-trigger" src="https://github.com/user-attachments/assets/52e92102-b889-4c46-912c-b305de14b3f8" />

*הטריגר נוצר (ההודעה רק אומרת שלא היה טריגר ישן למחוק)*

## 4. תוכנית ראשית 1 - `main1.sql`

**תיאור.** מדגימה את הפונקציה, הפרוצדורה והטריגר על מחלקה 3.

1. **הכנה (נתוני בדיקה שנוספו בכוונה).** התראת מעבדה קריטית למטופל עם מרשם חירום (בנתונים הקיימים אין מטופל כזה), ואיפוס מלאי לתרופה של המרשם השני בתור, כדי להדגים דילוג (skip) ואת הטריגר.
2. **תוכנית ראשית.** קוראת לפונקציה, מדפיסה את 5 הראשונים בתור, קוראת לפרוצדורה עבור עד 5 מרשמים.
3. **הוכחה** שבסיס הנתונים עודכן.
4. **טריגר בכיוון ההפוך:** מגיע משלוח ובקשת ההזמנה מחדש נסגרת.
5. **חריגה:** מחלקה שאינה קיימת.


<details>
<summary>קוד: <code>main1.sql</code></summary>

```sql
-- ==================================================================
-- main1.sql - תוכנית ראשית 1
-- [סט 1 - ניפוק] תוכנית ראשית 1 מתוך 2
-- מדגימה את fn_dispensing_queue, pr_dispense_ward ו-trg_reorder על מחלקה 3.
-- יש להריץ חלק אחר חלק (בחירת חלק ולחיצה על F5).
-- הרצה חוזרת משנה את הנתונים שוב.
-- ==================================================================

-- חלק 1 - הכנה להדגמה. אלו נתוני בדיקה שנוסיף בכוונה:
--   1. התראת מעבדה קריטית למטופל עם מרשם חירום
--      (בנתונים הקיימים אין מטופל כזה)
--   2. אפס מלאי לתרופה של המרשם השני בתור,
--      כדי להראות דילוג ואת פעולת הטריגר
BEGIN;
DO $$ DECLARE c         refcursor; q         RECORD; v_patient patient.id\%TYPE; v_order   INT; v_test    INT; v_result  INT; BEGIN SELECT pr.patientid INTO STRICT v_patient FROM prescription pr JOIN patient p ON p.id = pr.patientid WHERE p.wardid = 3 AND pr.status = 'Pending' AND pr.dispenseid IS NULL AND pr.urgencystatus = 'Emergency' ORDER BY pr.prescriptioncode DESC LIMIT 1;      SELECT MAX(orderid) + 1 INTO v_order FROM testorder; SELECT MAX(labtestid) + 1 INTO v_test FROM labtest; SELECT MAX(resultid) + 1 INTO v_result FROM testresult;      INSERT INTO testorder (orderid, orderedat, priority, notes, patientid, doctorid) VALUES (v_order, now(), (SELECT priority FROM testorder LIMIT 1), 'Stage D demo', v_patient, (SELECT doctorid FROM doctor LIMIT 1)); INSERT INTO labtest (labtestid, status, orderid, testtypeid) VALUES (v_test, 'Completed', v_order, (SELECT MIN(testtypeid) FROM testtype)); INSERT INTO testresult (resultid, resultedat, isabnormal, labtestid) VALUES (v_result, now(), TRUE, v_test); INSERT INTO labalert (alertid, severity, message, createdat, status, resultid) VALUES ((SELECT MAX(alertid) + 1 FROM labalert), 'Critical', 'Stage D demo alert', now(), 'Open', v_result);      c := fn_dispensing_queue(3); FETCH c INTO q; FETCH c INTO q; CLOSE c; UPDATE medwarehouse SET quantityinstock = 0 WHERE inventoryid = (SELECT m.inventoryid FROM medication m JOIN prescription pr ON pr.medicationcode = m.medicationcode WHERE pr.prescriptioncode = q.prescriptioncode); END $$;
COMMIT;

-- חלק 2 - התוכנית הראשית עצמה.
DO $$ DECLARE v_queue   refcursor; q         RECORD; i         INT := 0; v_done    INT; v_skipped INT; BEGIN -- קריאה לפונקציה והדפסת 5 הראשונים בתור. v_queue := fn_dispensing_queue(3); RAISE NOTICE '--- Top 5 in the queue of ward 3 ---'; LOOP FETCH v_queue INTO q; EXIT WHEN NOT FOUND OR i = 5; i := i + 1; RAISE NOTICE '\%. prescription \% \vert{} \% \vert{} \% \vert{} alerts \% \vert{} score \% \vert{} \%', i, q.prescriptioncode, q.medname, q.urgency, q.open_alerts, q.score, q.stock_state; END LOOP; CLOSE v_queue;      -- קריאה לפרוצדורה: ניפוק עד 5 מרשמים. CALL pr_dispense_ward(3, 'Noa Friedman', 5, v_done, v_skipped); RAISE NOTICE 'Dispensed: \%, skipped: \%', v_done, v_skipped; END $$;

-- חלק 3 - הוכחה שבסיס הנתונים עודכן.
SELECT * FROM dispense_log ORDER BY logid DESC LIMIT 10;
SELECT * FROM dispensing ORDER BY dispenseid DESC LIMIT 5;
SELECT r.*, mw.quantityinstock, mw.minimumthreshold
FROM reorder_request r JOIN medwarehouse mw USING (inventoryid)
ORDER BY requestid DESC;

-- חלק 4 - הטריגר בכיוון ההפוך:
-- מגיע משלוח ובקשות ההזמנה מחדש נסגרות.
UPDATE medwarehouse mw SET quantityinstock = mw.quantityinstock + r.suggestedqty + mw.minimumthreshold
FROM reorder_request r
WHERE r.inventoryid = mw.inventoryid AND r.status = 'Open';
SELECT * FROM reorder_request ORDER BY requestid;

-- חלק 5 - חריגה: המחלקה אינה קיימת (השגיאה צפויה).
SELECT fn_dispensing_queue(999);
```

</details>

**לפני:** היומן ריק.

<img width="1907" height="1016" alt="05-set1-log-before" src="https://github.com/user-attachments/assets/d3cb7930-9a47-4cc3-bf26-de0038c00071" />

*dispense_log לפני ההרצה*

**חלק ההכנה.** הטריגר פתח בקשת הזמנה מחדש:

```
NOTICE:  table "tmp_queue" does not exist, skipping
NOTICE:  Reorder opened: inventory 417, quantity 108
COMMIT
```

**פלט התוכנית הראשית.** התור (התראת המעבדה מעלה את הציון ל-170) ותוצאת הפרוצדורה. למרשם 2 אין מלאי, ולכן מדלגים עליו:

```
NOTICE:  --- Top 5 in the queue of ward 3 ---
NOTICE:  1. prescription 66031 | Trastuzumab 110 | Emergency | alerts 1 | score 170 | AVAILABLE
NOTICE:  2. prescription 67502 | Hepatitis B Vaccine 27 | Emergency | alerts 1 | score 170 | INSUFFICIENT
NOTICE:  3. prescription 68259 | Trastuzumab 49 | Emergency | alerts 1 | score 170 | AVAILABLE
NOTICE:  4. prescription 69954 | Methadone 120 | Emergency | alerts 1 | score 170 | AVAILABLE
NOTICE:  5. prescription 53615 | Infliximab 142 | Emergency | alerts 0 | score 130 | AVAILABLE
NOTICE:  Dispensed: 5, skipped: 1
DO
```


**אחרי:** 5 מרשמים נופקו ו-1 דולג, עם הסיבה:

<img width="1286" height="367" alt="06-set1-log-after" src="https://github.com/user-attachments/assets/ad2e1fbd-55c5-4107-af70-36e2b93d76ae" />

*dispense_log לאחר ההרצה*

<img width="1910" height="962" alt="07-set1-dispensing" src="https://github.com/user-attachments/assets/0f8eb833-31b7-4b7e-a00f-135ee2a9786b" />

*שורות חדשות ב-dispensing (מזהים 20001-20005)*

הטריגר פתח בקשה, עם מלאי 0:

<img width="1910" height="971" alt="08-set1-request-open" src="https://github.com/user-attachments/assets/d287f986-cf5a-48a1-b840-4363e1476465" />

*reorder_request בסטטוס Open*

לאחר המשלוח, הטריגר סגר את הבקשה:


<img width="1907" height="962" alt="09-set1-request-closed" src="https://github.com/user-attachments/assets/f9dd8bf8-2788-455b-805d-37123a980427" />

*reorder_request בסטטוס Closed, העמודה closedat מעודכנת*

**חריגה** - מחלקה שאינה קיימת:

```
NOTICE:  fn_dispensing_queue: Ward 999 does not exist

ERROR:  Ward 999 does not exist
CONTEXT:  PL/pgSQL function fn_dispensing_queue(integer) line 20 at RAISE
SQL state: P0002
```

---

# סט 2 - ריקול אצווה (Batch recall)

אצווה (batch) היא קבוצה של אריזות שיוצרו יחד (העמודה `batchnumber` בטבלה `medwarehouse`). ריקול (החזרה) אומר שאצווה פגומה נחסמת וכל מי שקיבל ממנה תרופה מאותר.

## 5. פונקציה `fn_trace_batch(p_batch)`

**תיאור.** מחזירה **ref cursor** עם כל מטופל שקיבל תרופה מאצווה מסוימת, מהסיכון הגבוה לנמוך.

- **מצביע מפורש עם פרמטר** עובר על המרשמים שנופקו מהאצווה.
- עבור כל מטופל היא מצליבה את נתוני המעבדה: `HIGH` אם יש התראת מעבדה פתוחה ברמת Critical או High, `MEDIUM` אם יש תוצאת מעבדה חריגה לאחר תאריך הניפוק, אחרת `LOW`.
- אצווה לא מוכרת מעלה `no_data_found`.


<details>
<summary>קוד: <code>fn_trace_batch.sql</code></summary>

```sql
-- ==================================================================
-- fn_trace_batch(p_batch) - מי קיבל תרופה מאצווה מסוימת
-- [סט 2 - ריקול] פונקציה 2 מתוך 2
-- מחזירה ref cursor, מהסיכון הגבוה לנמוך. מעלה no_data_found עבור
-- אצווה לא מוכרת. יש לקרוא בתוך טרנזקציה.
-- סיכון: HIGH   - התראת מעבדה פתוחה ברמת Critical/High
--        MEDIUM - תוצאת מעבדה חריגה מאז תאריך הניפוק
--        LOW    - אף אחד מהם
-- ==================================================================
CREATE OR REPLACE FUNCTION fn_trace_batch(p_batch VARCHAR)
RETURNS refcursor
LANGUAGE plpgsql AS $$ DECLARE v_item     medwarehouse\%ROWTYPE; -- מצביע מפורש: מרשמים שנופקו מאצווה זו. cur_received CURSOR (p_inv INT) FOR SELECT pr.prescriptioncode, pr.patientid, pr.doctorid, p.wardid, p.firstname \vert{}\vert{} ' ' \vert{}\vert{} p.lastname AS patient_name, d.dispensedate FROM drawn_from df JOIN dispensing d    ON d.dispenseid  = df.dispenseid JOIN prescription pr ON pr.dispenseid = d.dispenseid JOIN patient p       ON p.id = pr.patientid WHERE df.inventoryid = p_inv AND d.dispensestatus <> 'Cancelled'; r          RECORD; v_abnormal INT; v_severe   BOOLEAN; v_result   refcursor := 'batch_trace'; BEGIN SELECT * INTO v_item FROM medwarehouse WHERE batchnumber = p_batch; IF NOT FOUND THEN RAISE EXCEPTION 'Batch \% does not exist', p_batch USING ERRCODE = 'no_data_found'; END IF;      DROP TABLE IF EXISTS tmp_trace; CREATE TEMP TABLE tmp_trace ( prescriptioncode INT, patientid CHAR(9), patient_name TEXT, wardid INT, doctorid CHAR(9), dispensedate DATE, abnormal_results INT, risk_level VARCHAR(10) );      FOR r IN cur_received(v_item.inventoryid) LOOP -- בדיקה בין-מערכתית: נתוני המעבדה של מטופל זה. SELECT COUNT(*) FILTER (WHERE tr.isabnormal AND tr.resultedat >= r.dispensedate), COALESCE(BOOL_OR(la.status = 'Open' AND la.severity IN ('Critical','High')), FALSE) INTO v_abnormal, v_severe FROM testorder o JOIN labtest lt         ON lt.orderid   = o.orderid JOIN testresult tr      ON tr.labtestid = lt.labtestid LEFT JOIN labalert la   ON la.resultid  = tr.resultid WHERE o.patientid = r.patientid;          INSERT INTO tmp_trace VALUES (r.prescriptioncode, r.patientid, r.patient_name, r.wardid, r.doctorid, r.dispensedate, v_abnormal, CASE WHEN v_severe THEN 'HIGH' WHEN v_abnormal > 0 THEN 'MEDIUM' ELSE 'LOW' END); END LOOP;      OPEN v_result FOR SELECT * FROM tmp_trace ORDER BY CASE risk_level WHEN 'HIGH' THEN 1 WHEN 'MEDIUM' THEN 2 ELSE 3 END, dispensedate DESC, prescriptioncode; RETURN v_result; END; $$;
```

</details>

<img width="1907" height="912" alt="10-set2-function" src="https://github.com/user-attachments/assets/c450219e-70f2-4058-a570-38cc0e714430" />

*הפונקציה נוצרה*

## 6. פרוצדורה `pr_recall_batch(p_batch, p_reason, p_alerts, p_cancelled)`

**תיאור.** מבצעת ריקול לאצווה פגומה.

1. חוסמת את האצווה (`is_recalled`, סיבה, זמן).
2. קוראת ל-`fn_trace_batch` ומכניסה התראה לרופא של כל מטופל שקיבל ממנה (`ON CONFLICT DO NOTHING`, כך שאין כפילויות).
3. מטפלת במרשמים ממתינים של התרופה שעברה ריקול: אם תרופה דומה (אותו שם בסיסי, מינון וצורה) נמצאת במלאי באצווה תקינה, המרשם נשאר ממתין ומודפסת הודעה. אחרת הוא מבוטל.
4. חריגות: סיבה ריקה, אצווה לא מוכרת, או אצווה שכבר עברה ריקול.


<details>
<summary>קוד: <code>pr_recall_batch.sql</code></summary>

```sql
-- ==================================================================
-- pr_recall_batch - ריקול לאצווה פגומה
-- [סט 2 - ריקול] פרוצדורה 2 מתוך 2
-- 1. חוסמת את האצווה.
-- 2. מתריעה לרופא של כל מטופל שקיבל אותה.
-- 3. מטפלת במרשמים ממתינים: אם תרופה דומה נמצאת במלאי,
--    המרשם נשאר Pending להחלטת הרוקח; אחרת הוא מבוטל.
-- פלט: p_alerts, p_cancelled. אינה מבצעת commit.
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

    -- התראות עבור מטופלים שכבר קיבלו את האצווה.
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

    -- מרשמים ממתינים של תרופות המאוחסנות באצווה זו.
    p_cancelled := 0;
    FOR w IN
        SELECT pr.prescriptioncode, pr.quantityrequested, m.medname, m.dosage, m.form
        FROM prescription pr
        JOIN medication m ON m.medicationcode = pr.medicationcode
        WHERE m.inventoryid = v_item.inventoryid
          AND pr.status = 'Pending' AND pr.dispenseid IS NULL
        FOR UPDATE OF pr
    LOOP
        -- תרופה דומה: אותו שם בסיס, מינון וצורה, באצווה תקינה.
        SELECT m2.medname INTO v_alt
        FROM medication m2
        JOIN medwarehouse mw ON mw.inventoryid = m2.inventoryid
        WHERE regexp_replace(m2.medname, ' [0-9]+$', '') = regexp_replace(w.medname, ' [0-9]+$', '') AND m2.dosage = w.dosage AND m2.form = w.form AND NOT mw.is_recalled AND mw.expirationdate > CURRENT_DATE AND mw.quantityinstock >= w.quantityrequested LIMIT 1;          IF FOUND THEN RAISE NOTICE 'Prescription \%: similar medication available (\%)', w.prescriptioncode, v_alt; ELSE UPDATE prescription SET status = 'Cancelled' WHERE prescriptioncode = w.prescriptioncode; p_cancelled := p_cancelled + 1; END IF; END LOOP; END; $$;
```

</details>

<img width="1292" height="872" alt="11-set2-procedure" src="https://github.com/user-attachments/assets/172ccd9a-4264-44fb-b77f-83db7ee4be02" />

*הפרוצדורה נוצרה*

## 7. טריגר `trg_block_recalled` (BEFORE UPDATE)

**תיאור.** עוצר כל עדכון שמפחית את המלאי של אצווה שעברה ריקול, כולל עדכון ידני, על ידי העלאת חריגה (exception).


<details>
<summary>קוד: <code>trg_block_recalled.sql</code></summary>

```sql
-- ==================================================================
-- trg_block_recalled - אין להוציא מלאי מאצווה שעברה ריקול
-- [סט 2 - ריקול] טריגר 2 מתוך 2 (BEFORE UPDATE)
-- BEFORE UPDATE ב-medwarehouse; מגן גם מפני עדכונים ידניים.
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
```

</details>


<img width="1321" height="877" alt="12-set2-trigger-block" src="https://github.com/user-attachments/assets/fae21457-c8d9-4372-ba20-5d74711c1204" />

*הטריגר נוצר*

## 8. טריגר בונוס `trg_audit` (מעקב ביקורת עם JSONB)

**תיאור.** פונקציית טריגר גנרית אחת שמתעדת מי שינה שורה, מתי, ואת השורה המלאה לפני ואחרי בפורמט JSONB. היא מוצמדת לטבלאות `medwarehouse` ו-`prescription`.


<details>
<summary>קוד: <code>trg_audit.sql</code></summary>

```sql
-- ==================================================================
-- בונוס: trg_audit - מעקב ביקורת (audit trail) עם JSONB
-- [סט 2 - ריקול] טריגר נוסף (בונוס)
-- פונקציה גנרית אחת שמתעדת מי שינה שורה, מתי, ואת השורה
-- המלאה לפני ואחרי. מוצמדת לשתי טבלאות.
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
```

</details>


<img width="1287" height="902" alt="13-set2-trigger-audit" src="https://github.com/user-attachments/assets/f3fdf653-da13-49f6-bf2f-765165bc0c2c" />

*טריגרי הביקורת נוצרו*

כל ארבעת הטריגרים של הפרויקט קיימים:

<img width="1297" height="837" alt="14-set2-triggers-exist" src="https://github.com/user-attachments/assets/bbf47669-b50a-497f-b758-8244749218f8" />

*pg_trigger*

## 9. תוכנית ראשית 2 - `main2.sql`

**תיאור.** לוקחת את האצווה של המרשם הראשון שנופק על ידי `main1`, עוקבת אחריה, מבצעת לה ריקול ומציגה את התוצאות.

1. התוכנית הראשית: מעקב, הדפסת 5 הראשונים, קריאה ל-`pr_recall_batch`.
2. האצווה שעברה ריקול וההתראה לרופא.
3. עדכון ידני של האצווה שעברה ריקול, אשר נחסם (השגיאה צפויה).
4. בונוס: יומן הביקורת (audit trail).


<details>
<summary>קוד: <code>main2.sql</code></summary>

```sql
-- ==================================================================
-- main2.sql - תוכנית ראשית 2: ריקול של אצווה ששימשה את main1
-- [סט 2 - ריקול] תוכנית ראשית 2 מתוך 2
-- יש להריץ חלק אחר חלק. יש להריץ את חלק 1 פעם אחת בלבד.
-- ==================================================================

-- חלק 1 - התוכנית הראשית.
DO $$
DECLARE
    v_batch     medwarehouse.batchnumber%TYPE;
    v_trace     refcursor;
    t           RECORD;
    i           INT := 0;
    v_alerts    INT;
    v_cancelled INT;
BEGIN
    -- האצווה של המרשם הראשון שנופק ב-main1.
    SELECT mw.batchnumber INTO STRICT v_batch
    FROM dispense_log l
    JOIN prescription pr ON pr.prescriptioncode = l.prescriptioncode
    JOIN drawn_from df   ON df.dispenseid = pr.dispenseid
    JOIN medwarehouse mw ON mw.inventoryid = df.inventoryid
    WHERE l.outcome = 'Dispensed'
    ORDER BY l.logid LIMIT 1;

    RAISE NOTICE '--- Trace of batch % (top 5) ---', v_batch;
    v_trace := fn_trace_batch(v_batch);
    LOOP
        FETCH v_trace INTO t;
        EXIT WHEN NOT FOUND OR i = 5;
        i := i + 1;
        RAISE NOTICE '%. % | ward % | prescription % | risk %',
            i, t.patient_name, t.wardid, t.prescriptioncode, t.risk_level;
    END LOOP;
    CLOSE v_trace;

    CALL pr_recall_batch(v_batch, 'Contamination found by the manufacturer', v_alerts, v_cancelled);
    RAISE NOTICE 'Doctor alerts: %, prescriptions cancelled: %', v_alerts, v_cancelled;
END $$;

-- חלק 2 - האצווה שעברה ריקול (יש להריץ כל שאילתה בנפרד).
SELECT inventoryid, batchnumber, quantityinstock, is_recalled, recall_reason
FROM medwarehouse WHERE is_recalled;

SELECT * FROM recall_alert ORDER BY alertid LIMIT 10;

-- חלק 3 - עדכון ידני של אצווה שעברה ריקול (השגיאה צפויה).
UPDATE medwarehouse SET quantityinstock = quantityinstock - 1 WHERE is_recalled;

-- חלק 4 - בונוס: מעקב הביקורת (audit trail).
SELECT auditid, tablename, changedby, changedat,
       oldrow->>'status' AS old_status, newrow->>'status' AS new_status,
       oldrow->>'is_recalled' AS old_recalled, newrow->>'is_recalled' AS new_recalled
FROM audit_log ORDER BY auditid DESC LIMIT 10;
```

</details>

**פלט התוכנית הראשית.** מטופל אחד קיבל את האצווה, עם סיכון `HIGH` בגלל התראת מעבדה קריטית. נשלחה התראה אחת ו-15 מרשמים ממתינים בוטלו:

<img width="1297" height="837" alt="16-set2-main-output" src="https://github.com/user-attachments/assets/9f2ef3b5-b2c1-49c3-a0f6-774c3f85bd10" />

*main2.sql - הודעות*

**האצווה עברה ריקול:**

<img width="1295" height="867" alt="17-set2-recalled-batch" src="https://github.com/user-attachments/assets/bc75ccc6-11d7-4025-9ed4-d015fa953ce2" />


*medwarehouse: is_recalled = true*

**הרופא קיבל התראה:**

<img width="1487" height="851" alt="18-set2-recall-alert" src="https://github.com/user-attachments/assets/58b63f1d-c81c-4b21-9114-a534c2d59cfd" />

*recall_alert*

**חריגה.** עדכון ידני של האצווה שעברה ריקול נחסם על ידי הטריגר:


<img width="1495" height="872" alt="19-set2-blocked-error" src="https://github.com/user-attachments/assets/2906f536-9ddb-4752-ad52-89ced117a0c5" />

*שגיאה שהועלתה על ידי trg_block_recalled*

**מעקב ביקורת** - המרשמים השתנו מ-`Pending` ל-`Cancelled`:

<img width="1506" height="842" alt="20-set2-audit-trail" src="https://github.com/user-attachments/assets/432d3144-ebb6-4312-a8f1-a93b81a474a6" />

*audit_log*

## 10. בונוס: בדיקות אוטומטיות - `tests.sql`

**תיאור.** שש בדיקות באמצעות `ASSERT`: מלאי נמוך פותח בקשת הזמנה מחדש, חידוש מלאי סוגר אותה, ריקול חוסם את האצווה, לא ניתן לנפק מלאי שעבר ריקול, השינוי מתועד ביומן הביקורת, ואצווה לא מוכרת מעלה חריגה. הקובץ מסתיים ב-`ROLLBACK`, כך שבסיס הנתונים לא משתנה.


<details>
<summary>קוד: <code>tests.sql</code></summary>

```sql
-- ==================================================================
-- בונוס: tests.sql - בדיקות אוטומטיות. יש להריץ את כל הקובץ.
-- [סט 2 - ריקול] בדיקות נוספות (בונוס)
-- כל בדיקה משתמשת ב-ASSERT; ה-ROLLBACK בסוף מבטל את כל השינויים.
-- ==================================================================
BEGIN;
DO $$
DECLARE
    v_item     medwarehouse%ROWTYPE;
    v_alerts   INT;
    v_canceled INT;
    v_blocked  BOOLEAN;
BEGIN
    SELECT * INTO STRICT v_item FROM medwarehouse
    WHERE NOT is_recalled AND quantityinstock > minimumthreshold
    ORDER BY inventoryid LIMIT 1;

    UPDATE medwarehouse SET quantityinstock = 0 WHERE inventoryid = v_item.inventoryid;
    ASSERT EXISTS (SELECT 1 FROM reorder_request
                   WHERE inventoryid = v_item.inventoryid AND status = 'Open'),
           'trg_reorder did not open a request';
    RAISE NOTICE 'PASSED 1: low stock opens a reorder request';

    UPDATE medwarehouse SET quantityinstock = v_item.quantityinstock WHERE inventoryid = v_item.inventoryid;
    ASSERT NOT EXISTS (SELECT 1 FROM reorder_request
                       WHERE inventoryid = v_item.inventoryid AND status = 'Open'),
           'trg_reorder did not close the request';
    RAISE NOTICE 'PASSED 2: restock closes the request';

    CALL pr_recall_batch(v_item.batchnumber, 'Test recall', v_alerts, v_canceled);
    ASSERT (SELECT is_recalled FROM medwarehouse WHERE inventoryid = v_item.inventoryid),
           'batch was not marked as recalled';
    RAISE NOTICE 'PASSED 3: recall blocks the batch';

    v_blocked := FALSE;
    BEGIN
        UPDATE medwarehouse SET quantityinstock = quantityinstock - 1
        WHERE inventoryid = v_item.inventoryid;
    EXCEPTION WHEN raise_exception THEN
        v_blocked := TRUE;
    END;
    ASSERT v_blocked, 'stock left a recalled batch';
    RAISE NOTICE 'PASSED 4: recalled stock cannot be dispensed';

    ASSERT EXISTS (SELECT 1 FROM audit_log WHERE tablename = 'medwarehouse'
                   AND (newrow->>'inventoryid')::int = v_item.inventoryid),
           'no audit row';
    RAISE NOTICE 'PASSED 5: the change was audited';

    v_blocked := FALSE;
    BEGIN
        PERFORM fn_trace_batch('NO-SUCH-BATCH');
    EXCEPTION WHEN no_data_found THEN
        v_blocked := TRUE;
    END;
    ASSERT v_blocked, 'unknown batch was accepted';
    RAISE NOTICE 'PASSED 6: unknown batch raises an exception';
END $$;
ROLLBACK;
```

</details>

<img width="1287" height="852" alt="15-set2-tests" src="https://github.com/user-attachments/assets/412e41ae-1b19-44f5-8faf-3a25d9f6e44c" />

*כל שש הבדיקות עברו בהצלחה*






