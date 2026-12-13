
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import Employee, Status
from .schemas import DepartmentSummary, EmployeeIn


class NotFound(Exception):
    def __init__(self, employee_id: int):
        super().__init__(f"No employee with id {employee_id}")


class DuplicateEmail(Exception):
    def __init__(self, email: str):
        super().__init__(f"Another employee already uses the email {email}")


def _fields(data: EmployeeIn) -> dict:
    fields = data.model_dump()
    fields["email"] = fields["email"].lower()
    return fields


def _email_owner(db: Session, email: str, exclude_id: int | None = None):
    stmt = select(Employee).where(func.lower(Employee.email) == email.lower())
    if exclude_id is not None:
        stmt = stmt.where(Employee.id != exclude_id)
    return db.scalar(stmt)


def list_employees(db: Session, q: str | None = None, department: str | None = None):
    stmt = select(Employee).order_by(Employee.name)
    if q and q.strip():
        like = f"%{q.strip().lower()}%"
        stmt = stmt.where(
            or_(
                func.lower(Employee.name).like(like),
                func.lower(Employee.email).like(like),
                func.lower(Employee.title).like(like),
            )
        )
    if department:
        stmt = stmt.where(Employee.department == department)
    return db.scalars(stmt).all()


def get_employee(db: Session, employee_id: int) -> Employee:
    employee = db.get(Employee, employee_id)
    if employee is None:
        raise NotFound(employee_id)
    return employee


def create_employee(db: Session, data: EmployeeIn) -> Employee:
    fields = _fields(data)
    if _email_owner(db, fields["email"]):
        raise DuplicateEmail(fields["email"])
    employee = Employee(**fields)
    db.add(employee)
    try:
        db.commit()
    except IntegrityError:  # two requests raced past the check above
        db.rollback()
        raise DuplicateEmail(fields["email"])
    db.refresh(employee)
    return employee


def update_employee(db: Session, employee_id: int, data: EmployeeIn) -> Employee:
    employee = get_employee(db, employee_id)
    fields = _fields(data)
    if _email_owner(db, fields["email"], exclude_id=employee_id):
        raise DuplicateEmail(fields["email"])
    for key, value in fields.items():
        setattr(employee, key, value)
    db.commit()
    db.refresh(employee)
    return employee


def delete_employee(db: Session, employee_id: int) -> None:
    db.delete(get_employee(db, employee_id))
    db.commit()


def department_summary(db: Session) -> list[DepartmentSummary]:
    stmt = (
        select(
            Employee.department,
            func.count(Employee.id),
            func.sum(Employee.salary),
            func.round(func.avg(Employee.salary), 2),
        )
        .where(Employee.status != Status.OFFBOARDED)
        .group_by(Employee.department)
        .order_by(Employee.department)
    )
    return [
        DepartmentSummary(department=d, headcount=n, total_salary=total, avg_salary=avg)
        for d, n, total, avg in db.execute(stmt)
    ]
