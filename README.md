# REST API Contract & SQL Database Validation Suite

**Role:** Application Test Engineer (QA) | **Stack:** Python `pytest`, REST API Status/Schema Testing, SQLite / MySQL Integrity Checks

![API and SQL Validation Summary](./charts/qa_api_sql_validation.png)

## Coverage Summary
- **REST API Tests (`test_api_contracts.py`):** Verifies `200 OK`, `201 Created`, `400 Bad Input` (missing fields, negative qty, invalid PIN, stockouts), `404 Not Found`, and `409 Conflict` idempotency replays.
- **SQL Integrity Checks (`test_sql_integrity.py` & `db_validation_checks.sql`):** Audits 55,000 raw records to catch `800` duplicate IDs, `120` null customers, and `93` invalid quantities, then validates `0` duplicates, `0` nulls, and `0` orphan foreign keys in cleaned Star Schema tables.

## Run Locally
```bash
pytest -v
```
