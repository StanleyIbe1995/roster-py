
CREATE TABLE employees (
    id          SERIAL PRIMARY KEY,
    name        VARCHAR(120)  NOT NULL,
    title       VARCHAR(120)  NOT NULL,
    department  VARCHAR(60)   NOT NULL,
    email       VARCHAR(160)  NOT NULL UNIQUE,
    salary      NUMERIC(12,2) NOT NULL CHECK (salary >= 0),
    start_date  DATE          NOT NULL,
    status      VARCHAR(20)   NOT NULL DEFAULT 'ACTIVE'
                CHECK (status IN ('ACTIVE', 'ON_LEAVE', 'OFFBOARDED'))
);
CREATE INDEX ix_employees_department ON employees (department);


CREATE TABLE employee_audit (
    id          BIGSERIAL PRIMARY KEY,
    employee_id INTEGER     NOT NULL,
    action      VARCHAR(10) NOT NULL,
    changed_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    old_row     JSONB,
    new_row     JSONB
);

CREATE OR REPLACE FUNCTION audit_employee_change() RETURNS trigger AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO employee_audit (employee_id, action, new_row) VALUES (NEW.id, 'INSERT', to_jsonb(NEW));
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO employee_audit (employee_id, action, old_row, new_row)
        VALUES (NEW.id, 'UPDATE', to_jsonb(OLD), to_jsonb(NEW));
        RETURN NEW;
    ELSE
        INSERT INTO employee_audit (employee_id, action, old_row) VALUES (OLD.id, 'DELETE', to_jsonb(OLD));
        RETURN OLD;
    END IF;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_employee_audit
AFTER INSERT OR UPDATE OR DELETE ON employees
FOR EACH ROW EXECUTE FUNCTION audit_employee_change();


CREATE OR REPLACE FUNCTION department_summary()
RETURNS TABLE (department VARCHAR, headcount BIGINT, total_salary NUMERIC, avg_salary NUMERIC) AS $$
    SELECT e.department, COUNT(*), SUM(e.salary), ROUND(AVG(e.salary), 2)
    FROM employees e
    WHERE e.status <> 'OFFBOARDED'
    GROUP BY e.department
    ORDER BY e.department
$$ LANGUAGE sql STABLE;

INSERT INTO employees (name, title, department, email, salary, start_date, status) VALUES
 ('Maya Okafor',   'VP Engineering',    'Engineering', 'maya.okafor@example.com',   212000, '2019-03-11', 'ACTIVE'),
 ('Daniel Reyes',  'Staff Engineer',    'Engineering', 'daniel.reyes@example.com',  184000, '2020-07-06', 'ACTIVE'),
 ('Priya Nair',    'Software Engineer', 'Engineering', 'priya.nair@example.com',    138000, '2022-01-17', 'ACTIVE'),
 ('Elena Petrova', 'Controller',        'Finance',     'elena.petrova@example.com', 156000, '2017-06-12', 'ACTIVE'),
 ('Samir Haddad',  'Financial Analyst', 'Finance',     'samir.haddad@example.com',   96000, '2024-04-08', 'ACTIVE'),
 ('Hannah Brooks', 'HR Partner',        'People Ops',  'hannah.brooks@example.com', 112000, '2020-10-19', 'ON_LEAVE');
