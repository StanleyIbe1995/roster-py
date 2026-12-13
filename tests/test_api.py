from decimal import Decimal


def test_create_then_get(client, payload):
    created = client.post("/api/employees", json=payload())
    assert created.status_code == 201
    body = created.json()
    assert created.headers["location"] == f"/api/employees/{body['id']}"

    fetched = client.get(f"/api/employees/{body['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Ada Lovelace"


def test_email_is_normalized_to_lowercase(client, payload):
    body = client.post("/api/employees", json=payload(email="ADA@Example.com")).json()
    assert body["email"] == "ada@example.com"


def test_duplicate_email_is_rejected_ignoring_case(client, payload):
    client.post("/api/employees", json=payload())
    again = client.post("/api/employees", json=payload(email="ADA@EXAMPLE.COM"))
    assert again.status_code == 409


def test_invalid_input_returns_422(client, payload):
    assert client.post("/api/employees", json=payload(salary="-5")).status_code == 422
    assert client.post("/api/employees", json=payload(email="not-an-email")).status_code == 422
    assert client.post("/api/employees", json=payload(name="   ")).status_code == 422


def test_update_can_keep_own_email(client, payload):
    emp_id = client.post("/api/employees", json=payload()).json()["id"]
    res = client.put(f"/api/employees/{emp_id}", json=payload(title="Senior Engineer"))
    assert res.status_code == 200
    assert res.json()["title"] == "Senior Engineer"


def test_update_cannot_take_another_employees_email(client, payload):
    client.post("/api/employees", json=payload())
    other = client.post("/api/employees", json=payload(name="Grace", email="grace@example.com")).json()
    res = client.put(f"/api/employees/{other['id']}", json=payload(name="Grace", email="ada@example.com"))
    assert res.status_code == 409


def test_unknown_id_returns_404(client, payload):
    assert client.get("/api/employees/999").status_code == 404
    assert client.put("/api/employees/999", json=payload()).status_code == 404
    assert client.delete("/api/employees/999").status_code == 404


def test_delete(client, payload):
    emp_id = client.post("/api/employees", json=payload()).json()["id"]
    assert client.delete(f"/api/employees/{emp_id}").status_code == 204
    assert client.get(f"/api/employees/{emp_id}").status_code == 404


def test_search_and_department_filter(client, payload):
    client.post("/api/employees", json=payload())
    client.post("/api/employees", json=payload(name="Grace Hopper", email="grace@example.com", department="Finance"))

    assert len(client.get("/api/employees").json()) == 2
    assert [e["name"] for e in client.get("/api/employees", params={"q": "HOPPER"}).json()] == ["Grace Hopper"]
    assert [e["name"] for e in client.get("/api/employees", params={"department": "Engineering"}).json()] == ["Ada Lovelace"]
    assert client.get("/api/employees", params={"q": "zzz"}).json() == []


def test_department_summary_excludes_offboarded(client, payload):
    client.post("/api/employees", json=payload(salary="100000"))
    client.post("/api/employees", json=payload(name="B", email="b@example.com", salary="200000"))
    client.post("/api/employees", json=payload(name="C", email="c@example.com", salary="900000", status="OFFBOARDED"))

    rows = client.get("/api/reports/department-summary").json()
    assert len(rows) == 1
    assert rows[0]["department"] == "Engineering"
    assert rows[0]["headcount"] == 2
    assert Decimal(rows[0]["total_salary"]) == Decimal("300000")
    assert Decimal(rows[0]["avg_salary"]) == Decimal("150000")
