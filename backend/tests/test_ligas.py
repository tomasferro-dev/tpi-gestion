"""Tests del CRUD de ligas y de las métricas derivadas de sus clubes."""


def test_create_liga_has_empty_summary(client):
    r = client.post("/api/ligas", json={"nombre": "LPA", "premio": 500000})
    assert r.status_code == 201
    body = r.json()
    assert body["cantidad_clubes_afiliados"] == 0
    assert body["calidad"] == 0
    assert body["presupuesto"] == 0
    assert body["gastos"] == 0


def test_liga_summary_is_derived_from_clubs(client):
    liga = client.post("/api/ligas", json={"nombre": "LPA"}).json()
    client.post("/api/clubs", json={
        "nombre": "Boca", "presupuesto": 100, "gastos": 40,
        "calidad_futbolistica": 80, "liga_id": liga["id"],
    })
    client.post("/api/clubs", json={
        "nombre": "River", "presupuesto": 200, "gastos": 60,
        "calidad_futbolistica": 90, "liga_id": liga["id"],
    })

    lpa = next(l for l in client.get("/api/ligas").json() if l["id"] == liga["id"])
    assert lpa["cantidad_clubes_afiliados"] == 2
    assert lpa["calidad"] == 85          # promedio de 80 y 90
    assert lpa["presupuesto"] == 300     # suma
    assert lpa["gastos"] == 100          # suma


def test_liga_summary_changes_when_assigning_club(client):
    # Triangulación: la misma liga, distinto set de clubes => distinto resumen.
    liga = client.post("/api/ligas", json={"nombre": "LPA"}).json()
    cid = client.post("/api/clubs", json={"nombre": "Racing", "calidad_futbolistica": 70}).json()["id"]

    antes = client.get(f"/api/ligas/{liga['id']}").json()
    assert antes["cantidad_clubes_afiliados"] == 0

    client.patch(f"/api/clubs/{cid}/liga", json={"liga_id": liga["id"]})

    despues = client.get(f"/api/ligas/{liga['id']}").json()
    assert despues["cantidad_clubes_afiliados"] == 1
    assert despues["calidad"] == 70


def test_liga_detail_lists_its_clubs(client):
    liga = client.post("/api/ligas", json={"nombre": "LPA"}).json()
    client.post("/api/clubs", json={"nombre": "Boca", "liga_id": liga["id"]})

    body = client.get(f"/api/ligas/{liga['id']}").json()
    assert body["nombre"] == "LPA"
    assert [c["nombre"] for c in body["clubes"]] == ["Boca"]


def test_update_liga(client):
    lid = client.post("/api/ligas", json={"nombre": "LPA", "premio": 100}).json()["id"]
    r = client.put(f"/api/ligas/{lid}", json={"nombre": "Liga Pro", "premio": 999})
    assert r.status_code == 200
    assert r.json()["nombre"] == "Liga Pro"
    assert r.json()["premio"] == 999


def test_delete_liga_unassigns_its_clubs(client):
    liga = client.post("/api/ligas", json={"nombre": "LPA"}).json()
    cid = client.post("/api/clubs", json={"nombre": "Boca", "liga_id": liga["id"]}).json()["id"]

    assert client.delete(f"/api/ligas/{liga['id']}").status_code == 204
    assert client.get(f"/api/ligas/{liga['id']}").status_code == 404
    # el club sigue existiendo, pero sin liga
    assert client.get(f"/api/clubs/{cid}").json()["liga_id"] is None


def test_search_ligas_by_name(client):
    client.post("/api/ligas", json={"nombre": "Liga Profesional"})
    client.post("/api/ligas", json={"nombre": "Champions"})

    resultados = client.get("/api/ligas", params={"q": "champ"}).json()
    assert [l["nombre"] for l in resultados] == ["Champions"]


def test_get_missing_liga_returns_404(client):
    assert client.get("/api/ligas/999").status_code == 404
