def create(client, payload, **kw):
    return client.post("/employees", json={**payload, **kw})


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200 and r.json() == {"status": "ok"}


def test_docs(client):
    assert client.get("/docs").status_code == 200
    r = client.get("/openapi.json")
    assert r.status_code == 200
    assert "/employees" in r.json()["paths"]


def test_create(client, payload):
    r = create(client, payload, email="Jane.DOE@example.com")
    assert r.status_code == 201
    body = r.json()
    assert body["id"] == 1
    assert body["email"] == "jane.doe@example.com"
    assert body["first_name"] == "Jane"


def test_create_duplicate_409(client, payload):
    create(client, payload)
    r = create(client, payload, email="JANE.DOE@example.com")
    assert r.status_code == 409
    assert "detail" in r.json()


def test_create_invalid_422(client, payload):
    assert create(client, payload, salary="-1").status_code == 422
    assert create(client, payload, first_name="J4").status_code == 422
    assert create(client, payload, hire_date="2999-01-01").status_code == 422
    assert create(client, payload, bogus=1).status_code == 422
    assert client.post("/employees", json={}).status_code == 422


def test_get(client, payload):
    create(client, payload)
    r = client.get("/employees/1")
    assert r.status_code == 200 and r.json()["email"] == payload["email"]


def test_get_404(client):
    assert client.get("/employees/5").status_code == 404


def test_get_by_email(client, payload):
    create(client, payload)
    r = client.get("/employees/by-email/JANE.DOE@example.com")
    assert r.status_code == 200 and r.json()["id"] == 1


def test_get_by_email_404(client):
    assert client.get("/employees/by-email/nobody@example.com").status_code == 404


def test_id_zero_422(client):
    assert client.get("/employees/0").status_code == 422
    assert client.put("/employees/0", json={"position": "x"}).status_code == 422
    assert client.delete("/employees/0").status_code == 422


def test_id_non_int_422(client):
    assert client.get("/employees/abc").status_code == 422


def test_partial_update(client, payload):
    create(client, payload)
    r = client.put("/employees/1", json={"position": "Lead", "salary": "90000.50"})
    assert r.status_code == 200
    body = r.json()
    assert body["position"] == "Lead"
    assert float(body["salary"]) == 90000.50
    assert body["first_name"] == "Jane"
    assert client.get("/employees/1").json()["position"] == "Lead"


def test_update_own_email_ok(client, payload):
    create(client, payload)
    assert client.put("/employees/1", json={"email": payload["email"].upper()}).status_code == 200


def test_update_conflict_409(client, payload):
    create(client, payload)
    create(client, payload, email="b@example.com")
    assert client.put("/employees/2", json={"email": payload["email"]}).status_code == 409


def test_update_404(client):
    assert client.put("/employees/1", json={"position": "x"}).status_code == 404


def test_update_empty_422(client, payload):
    create(client, payload)
    assert client.put("/employees/1", json={}).status_code == 422


def test_update_invalid_422(client, payload):
    create(client, payload)
    assert client.put("/employees/1", json={"salary": "0"}).status_code == 422
    assert client.put("/employees/1", json={"id": 9}).status_code == 422


def test_update_null_required_field_422(client, payload):
    create(client, payload)
    assert client.put("/employees/1", json={"department": None}).status_code == 422


def test_delete(client, payload):
    create(client, payload)
    r = client.delete("/employees/1")
    assert r.status_code == 204 and r.content == b""
    assert client.get("/employees/1").status_code == 404
    assert client.delete("/employees/1").status_code == 404


def test_list_empty(client):
    r = client.get("/employees")
    assert r.status_code == 200 and r.json() == []


def test_list_filter_and_pagination(client, payload):
    for i in range(5):
        create(client, payload, email=f"u{i}@example.com", department="Sales" if i % 2 else "Engineering")
    assert len(client.get("/employees").json()) == 5
    assert [e["id"] for e in client.get("/employees", params={"department": "sales"}).json()] == [2, 4]
    assert [e["id"] for e in client.get("/employees", params={"skip": 1, "limit": 2}).json()] == [2, 3]
    assert client.get("/employees", params={"skip": 10}).json() == []


def test_list_invalid_params_422(client):
    for p in ({"skip": -1}, {"limit": 0}, {"limit": 101}, {"limit": "x"}):
        assert client.get("/employees", params=p).status_code == 422
    assert client.get("/employees", params={"limit": 100}).status_code == 200
