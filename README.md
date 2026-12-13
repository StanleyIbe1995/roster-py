# Roster API (Python)

Employee management REST API. Python 3.12, FastAPI, SQLAlchemy 2, Pydantic v2, PostgreSQL.

## Design
- **Layers:** routers (HTTP) -> services (business rules) -> SQLAlchemy models -> PostgreSQL.
- **Validation:** Pydantic models reject bad emails, negative salaries and blank text with a 422.
- **Rules in `services.py`:** emails are unique (case-insensitive) and stored lowercase; an update may keep its own email.
  A unique constraint backs the check, so two simultaneous requests cannot both win.
- **Database logic (`db/init.sql`):** a PL/pgSQL trigger records every change in `employee_audit`;
  `department_summary()` serves SQL reporting tools.

## Run
    docker compose up --build
    # API docs: http://localhost:8000/docs

## Test (no database needed; uses in-memory SQLite)
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements-dev.txt
    pytest

## Try it
    curl localhost:8000/api/employees
    curl "localhost:8000/api/employees?q=priya&department=Engineering"
    curl localhost:8000/api/reports/department-summary
    # Audit trail: docker compose exec db psql -U roster -c "SELECT * FROM employee_audit ORDER BY id DESC"
