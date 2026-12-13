from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import services
from ..database import get_db
from ..schemas import DepartmentSummary

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/department-summary", response_model=list[DepartmentSummary])
def department_summary(db: Session = Depends(get_db)):
    return services.department_summary(db)
