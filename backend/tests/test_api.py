import pytest
from httpx import AsyncClient, ASGITransport
from main import app
import uuid

@pytest.fixture(scope="session")
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

def unique_inv():
    return f"TEST-{uuid.uuid4().hex[:6].upper()}"

@pytest.fixture(scope="session")
async def auth_headers(client):
    response = await client.post("/api/v1/auth/login", json={"username": "head1", "password": "password123"})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}

@pytest.fixture(scope="session")
async def lab_headers(client):
    response = await client.post("/api/v1/auth/login", json={"username": "lab1", "password": "password123"})
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}

@pytest.mark.asyncio
async def test_login_success(client):
    response = await client.post("/api/v1/auth/login", json={"username": "head1", "password": "password123"})
    assert response.status_code == 200
    assert "access_token" in response.json()

@pytest.mark.asyncio
async def test_get_equipment_list(client, auth_headers):
    response = await client.get("/api/v1/equipment", headers=auth_headers)
    assert response.status_code == 200
    assert "items" in response.json()
    assert "total" in response.json()

@pytest.mark.asyncio
async def test_create_equipment(client, auth_headers):
    payload = {
        "inventory_number": unique_inv(), 
        "name": "Тестовый прибор",
        "laboratory_id": 1,
        "commissioning_date": "2025-01-01",
        "status": "in_use"
    }
    response = await client.post("/api/v1/equipment", json=payload, headers=auth_headers)
    assert response.status_code == 201
    assert response.json()["name"] == "Тестовый прибор"

@pytest.mark.asyncio
async def test_unauthorized_access(client):
    response = await client.get("/api/v1/equipment")
    assert response.status_code == 401
    assert response.headers["content-type"] == "application/problem+json"

@pytest.mark.asyncio
async def test_forbidden_for_lab_assistant(client, lab_headers):
    payload = {
        "inventory_number": unique_inv(),
        "name": "Запрещенный прибор",
        "laboratory_id": 1,
        "commissioning_date": "2025-01-01"
    }
    response = await client.post("/api/v1/equipment", json=payload, headers=lab_headers)
    assert response.status_code == 403

@pytest.mark.asyncio
async def test_equipment_not_found(client, auth_headers):
    response = await client.get("/api/v1/equipment/99999", headers=auth_headers)
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_create_equipment_invalid_data(client, auth_headers):
    payload = {"inventory_number": "TEST-777", "name": ""}
    response = await client.post("/api/v1/equipment", json=payload, headers=auth_headers)
    assert response.status_code == 422
    assert response.headers["content-type"] == "application/problem+json"

@pytest.mark.asyncio
async def test_write_off_equipment(client, auth_headers):
    inv_num = unique_inv()
    create_payload = {
        "inventory_number": inv_num,
        "name": "Для списания",
        "laboratory_id": 1,
        "commissioning_date": "2025-01-01"
    }
    create_resp = await client.post("/api/v1/equipment", json=create_payload, headers=auth_headers)
    assert create_resp.status_code == 201, f"Ошибка создания: {create_resp.text}"
    eq_id = create_resp.json()["id"]
    
    response = await client.patch(f"/api/v1/equipment/{eq_id}/status?status=written_off", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["status"] == "written_off"

@pytest.mark.asyncio
async def test_get_analytics(client, auth_headers):
    response = await client.get("/api/v1/analytics/summary?date_from=2025-01-01&date_to=2025-12-31", headers=auth_headers)
    assert response.status_code == 200
    assert "metrics" in response.json()
    assert "charts" in response.json()

@pytest.mark.asyncio
async def test_get_materials(client, lab_headers):
    response = await client.get("/api/v1/materials", headers=lab_headers)
    assert response.status_code == 200
    assert "items" in response.json()

@pytest.mark.asyncio
async def test_create_request(client, lab_headers):
    payload = {
        "equipment_id": 1,
        "start_datetime": "2025-06-01T10:00:00",
        "end_datetime": "2025-06-01T12:00:00",
        "purpose": "Тестовая заявка"
    }
    response = await client.post("/api/v1/requests", json=payload, headers=lab_headers)
    assert response.status_code == 201
    assert response.json()["status"] == "pending"
