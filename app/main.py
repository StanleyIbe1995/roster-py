from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from . import services
from .routers import employees, reports

app = FastAPI(title="Roster API", version="0.1.0")
app.include_router(employees.router)
app.include_router(reports.router)


@app.exception_handler(services.NotFound)
def not_found(_: Request, exc: services.NotFound):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(services.DuplicateEmail)
def duplicate_email(_: Request, exc: services.DuplicateEmail):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}
