import os

os.environ["DATABASE_URL"] = "sqlite://"  

import pytest
from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


@pytest.fixture()
def client():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    with TestClient(app) as c:
        yield c


@pytest.fixture()
def payload():
    def make(**overrides):
        body = {
            "name": "Ada Lovelace",
            "title": "Engineer",
            "department": "Engineering",
            "email": "ada@example.com",
            "salary": "120000.00",
            "start_date": "2024-01-15",
            "status": "ACTIVE",
        }
        body.update(overrides)
        return body

    return make
