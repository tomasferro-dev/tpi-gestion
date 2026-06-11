"""Tests del CRUD de clubes (equipos), búsqueda y asignación de liga."""


def test_create_and_get_club(client):
    r = client.post("/api/clubs", json={
        "nombre": "Boca", "presupuesto": 100, "gastos": 40,
        "cantidad_socios": 1000, "cantidad_jugadores": 30,
        "calidad_futbolistica": 80,
    })
    assert r.status_code == 201
    cid = r.json()["id"]

    r2 = client.get(f"/api/clubs/{cid}")
    assert r2.status_code == 200
    assert r2.json()["nombre"] == "Boca"
    assert r2.json()["calidad_futbolistica"] == 80


def test_list_and_search_clubs(client):
    client.post("/api/clubs", json={"nombre": "Boca"})
    client.post("/api/clubs", json={"nombre": "River"})

    assert len(client.get("/api/clubs").json()) == 2

    encontrados = client.get("/api/clubs", params={"q": "boc"}).json()
    assert [c["nombre"] for c in encontrados] == ["Boca"]

    assert client.get("/api/clubs", params={"q": "zzz"}).json() == []


def test_filter_clubs_by_liga(client):
    liga = client.post("/api/ligas", json={"nombre": "LPA", "premio": 100}).json()
    client.post("/api/clubs", json={"nombre": "Boca", "liga_id": liga["id"]})
    client.post("/api/clubs", json={"nombre": "River"})

    en_liga = client.get("/api/clubs", params={"liga_id": liga["id"]}).json()
    assert [c["nombre"] for c in en_liga] == ["Boca"]


def test_update_club(client):
    cid = client.post("/api/clubs", json={"nombre": "Boca", "calidad_futbolistica": 50}).json()["id"]
    r = client.put(f"/api/clubs/{cid}", json={"nombre": "Boca Jrs", "calidad_futbolistica": 90})
    assert r.status_code == 200
    assert r.json()["nombre"] == "Boca Jrs"
    assert r.json()["calidad_futbolistica"] == 90


def test_assign_and_unassign_liga(client):
    liga = client.post("/api/ligas", json={"nombre": "LPA"}).json()
    cid = client.post("/api/clubs", json={"nombre": "Boca"}).json()["id"]

    r = client.patch(f"/api/clubs/{cid}/liga", json={"liga_id": liga["id"]})
    assert r.status_code == 200
    assert r.json()["liga_id"] == liga["id"]

    r = client.patch(f"/api/clubs/{cid}/liga", json={"liga_id": None})
    assert r.json()["liga_id"] is None


def test_delete_club(client):
    cid = client.post("/api/clubs", json={"nombre": "Boca"}).json()["id"]
    assert client.delete(f"/api/clubs/{cid}").status_code == 204
    assert client.get(f"/api/clubs/{cid}").status_code == 404


def test_get_missing_club_returns_404(client):
    assert client.get("/api/clubs/999").status_code == 404


def test_create_club_with_invalid_liga_returns_400(client):
    r = client.post("/api/clubs", json={"nombre": "X", "liga_id": 999})
    assert r.status_code == 400


def test_create_club_with_invalid_calidad_returns_422(client):
    # calidad_futbolistica fuera de 1..100 => error de validación
    assert client.post("/api/clubs", json={"nombre": "X", "calidad_futbolistica": 200}).status_code == 422
