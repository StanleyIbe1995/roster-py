from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from .models import Status


class EmployeeIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=120)
    department: str = Field(min_length=1, max_length=60)
    email: EmailStr
    salary: Decimal = Field(ge=0, max_digits=12, decimal_places=2)
    start_date: date
    status: Status = Status.ACTIVE


class EmployeeOut(EmployeeIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


class DepartmentSummary(BaseModel):
    department: str
    headcount: int
    total_salary: Decimal
    avg_salary: Decimal
