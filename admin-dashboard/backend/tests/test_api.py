from tests.conftest import get_token


def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_auth_login_refresh_and_me(client):
    res = client.post("/api/v1/auth/login", json={"email": "admin@nexora.io", "password": "Admin@1234"})
    assert res.status_code == 200
    data = res.json()
    assert data["user"]["email"] == "admin@nexora.io"
    assert data["user"]["role"] == "Admin"

    me_res = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {data['access_token']}"})
    assert me_res.status_code == 200
    assert me_res.json()["name"] == "John Doe"

    ref_res = client.post("/api/v1/auth/refresh", json={"refresh_token": data["refresh_token"]})
    assert ref_res.status_code == 200
    assert "access_token" in ref_res.json()


def test_dashboard_endpoints(client):
    token = get_token(client, "admin@nexora.io", "Admin@1234")
    headers = {"Authorization": f"Bearer {token}"}

    summary = client.get("/api/v1/dashboard/summary", headers=headers)
    assert summary.status_code == 200
    kpis = summary.json()["kpis"]
    assert len(kpis) == 4
    assert kpis[0]["formatted_value"] == "$128,430.50"

    rev = client.get("/api/v1/dashboard/revenue?range=30d", headers=headers)
    assert rev.status_code == 200
    assert len(rev.json()["points"]) == 30

    status_res = client.get("/api/v1/dashboard/orders-by-status", headers=headers)
    assert status_res.status_code == 200
    assert len(status_res.json()) == 5

    traffic = client.get("/api/v1/dashboard/traffic-by-source", headers=headers)
    assert traffic.status_code == 200
    assert traffic.json()["total_visits"] == 12458


def test_rbac_support_cannot_mutate_orders_or_settings(client):
    support_token = get_token(client, "support@nexora.io", "Support@1234")
    headers = {"Authorization": f"Bearer {support_token}"}

    orders = client.get("/api/v1/orders", headers=headers)
    assert orders.status_code == 200
    order_id = orders.json()["items"][0]["id"]

    patch_res = client.patch(
        f"/api/v1/orders/{order_id}/status",
        json={"status": "Shipped"},
        headers=headers,
    )
    assert patch_res.status_code == 403

    settings_res = client.patch(
        "/api/v1/settings",
        json={"store_name": "Hacked"},
        headers=headers,
    )
    assert settings_res.status_code == 403


def test_orders_products_tasks_schedule_and_export(client):
    token = get_token(client, "admin@nexora.io", "Admin@1234")
    headers = {"Authorization": f"Bearer {token}"}

    # Order status update
    orders = client.get("/api/v1/orders?page=1&page_size=5", headers=headers).json()
    oid = orders["items"][0]["id"]
    upd = client.patch(f"/api/v1/orders/{oid}/status", json={"status": "Shipped"}, headers=headers)
    assert upd.status_code == 200
    assert upd.json()["status"] == "Shipped"

    # Product CRUD
    prod = client.post(
        "/api/v1/products",
        json={"name": "Test Jacket", "price": 199.0, "stock": 10, "status": "Active"},
        headers=headers,
    )
    assert prod.status_code == 201
    pid = prod.json()["id"]
    assert client.patch(f"/api/v1/products/{pid}", json={"stock": 15}, headers=headers).json()["stock"] == 15
    assert client.delete(f"/api/v1/products/{pid}", headers=headers).status_code == 204

    # Tasks & Schedule
    tasks = client.get("/api/v1/tasks", headers=headers).json()
    assert len(tasks) >= 4
    tid = tasks[0]["id"]
    t_upd = client.patch(f"/api/v1/tasks/{tid}", json={"progress": 100}, headers=headers)
    assert t_upd.status_code == 200
    assert t_upd.json()["status"] == "Completed"

    sched = client.get("/api/v1/schedule", headers=headers)
    assert sched.status_code == 200
    assert len(sched.json()) >= 4

    # CSV Export
    csv_res = client.get("/api/v1/reports/export?type=orders&format=csv", headers=headers)
    assert csv_res.status_code == 200
    assert "Order Number" in csv_res.text
