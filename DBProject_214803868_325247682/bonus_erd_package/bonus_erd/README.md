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
