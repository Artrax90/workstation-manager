import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
import sys
import os
import uuid

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app.main import app
from app.db.init_db import init_db

@pytest_asyncio.fixture(scope="module", autouse=True)
async def setup_db():
    await init_db()

@pytest.mark.asyncio
async def test_auth_login():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # Test valid login
        resp = await client.post("/api/v1/auth/login", data={"username": "admin", "password": "admin123"})
        assert resp.status_code == 200
        data = resp.json()
        assert "access_token" in data
        assert data["user"]["username"] == "admin"
        assert data["user"]["is_superadmin"] is True

        # Test invalid password
        bad_resp = await client.post("/api/v1/auth/login", data={"username": "admin", "password": "wrong"})
        assert bad_resp.status_code == 401

@pytest.mark.asyncio
async def test_agent_enrollment_and_heartbeat():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login = await client.post("/api/v1/auth/login", data={"username": "admin", "password": "admin123"})
        token = login.json()["access_token"]

        # 1. Generate temporary enrollment token
        tok_resp = await client.post("/api/v1/agents/tokens", json={"expires_in_hours": 12}, headers={"Authorization": f"Bearer {token}"})
        assert tok_resp.status_code == 200
        enroll_tok = tok_resp.json()["token"]

        # 2. Enroll simulated workstation
        enroll_payload = {
            "token": enroll_tok,
            "hostname": "PROD-WS-01",
            "mac": "52:54:00:AA:BB:CC",
            "ip": "192.168.1.101",
            "os_name": "Windows",
            "os_version": "Windows 11 Pro 23H2",
            "agent_version": "1.0.0",
            "hardware_snapshot": {
                "cpu": {"model": "AMD Ryzen 7 5700G", "cores": 8, "threads": 16, "clock_ghz": 3.8},
                "ram": {"total_gb": 32.0, "modules": [{"slot": "DIMM_1", "size_gb": 16, "manufacturer": "Corsair", "part_number": "CMK32GX4M2B3200C16", "serial": "112233", "speed_mhz": 3200}]},
                "disks": [{"model": "Crucial P3 1TB", "serial": "CT1000P3SSD8", "size_gb": 1000, "type": "NVMe"}]
            }
        }
        resp = await client.post("/api/v1/agents/enroll", json=enroll_payload)
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "MANAGED"
        assert "device_id" in data
        assert "auth_token" in data
        device_id = data["device_id"]
        auth_tok = data["auth_token"]

        # 3. Stream heartbeat
        hb_payload = {
            "device_id": device_id,
            "auth_token": auth_tok,
            "agent_version": "1.0.0",
            "cpu_usage": 14.5,
            "ram_usage": 42.0,
            "disk_usage": 35.0,
            "network_rx_mb": 12.4,
            "network_tx_mb": 5.2,
            "uptime": "2d 4h",
            "current_user": "seremin"
        }
        hb_resp = await client.post("/api/v1/agents/heartbeat", json=hb_payload)
        assert hb_resp.status_code == 200

        # 4. Verify in device list
        devs_resp = await client.get("/api/v1/devices", headers={"Authorization": f"Bearer {token}"})
        assert devs_resp.status_code == 200
        devs = devs_resp.json()
        assert any(d["id"] == device_id for d in devs)

@pytest.mark.asyncio
async def test_hardware_baseline_and_drift():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login = await client.post("/api/v1/auth/login", data={"username": "admin", "password": "admin123"})
        token = login.json()["access_token"]

        # 1. Get token & enroll device
        tok_resp = await client.post("/api/v1/agents/tokens", json={"expires_in_hours": 12}, headers={"Authorization": f"Bearer {token}"})
        enroll_tok = tok_resp.json()["token"]

        uid = uuid.uuid4().hex[:4].upper()
        mac = f"52:54:00:11:{uid[:2]}:{uid[2:]}"
        hostname = f"PROD-WS-{uid}"

        enroll_payload = {
            "token": enroll_tok,
            "hostname": hostname,
            "mac": mac,
            "ip": "192.168.1.102",
            "os_name": "Windows",
            "os_version": "Windows 11 Pro",
            "agent_version": "1.0.0",
            "hardware_snapshot": {
                "cpu": {"model": "Intel Core i5-12400", "cores": 6, "threads": 12, "clock_ghz": 2.5},
                "ram": {"total_gb": 16.0, "modules": [{"slot": "DIMM_A1", "size_gb": 8, "manufacturer": "Kingston", "part_number": "KF432C16BB/8", "serial": "9B4A0182", "speed_mhz": 3200}, {"slot": "DIMM_B1", "size_gb": 8, "manufacturer": "Kingston", "part_number": "KF432C16BB/8", "serial": "9B4A0183", "speed_mhz": 3200}]},
                "disks": [{"model": "Samsung SSD 980 500GB", "serial": "S64DNG0W", "size_gb": 500, "type": "NVMe"}]
            }
        }
        resp = await client.post("/api/v1/agents/enroll", json=enroll_payload)
        device_id = resp.json()["device_id"]

        # 2. Check baseline
        base_resp = await client.get(f"/api/v1/hardware/{device_id}/baseline", headers={"Authorization": f"Bearer {token}"})
        assert base_resp.status_code == 200
        baseline = base_resp.json()
        assert baseline["ram_total_gb"] == 16.0

        # 3. Simulate hardware change (1 RAM stick removed)
        drift_tok_resp = await client.post("/api/v1/agents/tokens", json={"expires_in_hours": 12}, headers={"Authorization": f"Bearer {token}"})
        drift_enroll = {
            "token": drift_tok_resp.json()["token"],
            "hostname": hostname,
            "mac": mac,
            "ip": "192.168.1.102",
            "os_name": "Windows",
            "os_version": "Windows 11 Pro",
            "agent_version": "1.0.0",
            "hardware_snapshot": {
                "cpu": {"model": "Intel Core i5-12400", "cores": 6, "threads": 12, "clock_ghz": 2.5},
                "ram": {"total_gb": 8.0, "modules": [{"slot": "DIMM_A1", "size_gb": 8, "manufacturer": "Kingston", "part_number": "KF432C16BB/8", "serial": "9B4A0182", "speed_mhz": 3200}]},
                "disks": [{"model": "Samsung SSD 980 500GB", "serial": "S64DNG0W", "size_gb": 500, "type": "NVMe"}]
            }
        }
        await client.post("/api/v1/agents/enroll", json=drift_enroll)

        # 4. Check hardware history
        hist_resp = await client.get(f"/api/v1/hardware/{device_id}/history", headers={"Authorization": f"Bearer {token}"})
        assert hist_resp.status_code == 200
        changes = hist_resp.json()
        assert len(changes) >= 1
        assert any(c["component_type"] == "RAM" and c["severity"].upper() == "CRITICAL" for c in changes)

        # 5. Accept Baseline
        accept_resp = await client.post(f"/api/v1/hardware/{device_id}/accept-baseline", headers={"Authorization": f"Bearer {token}"})
        assert accept_resp.status_code == 200

@pytest.mark.asyncio
async def test_power_and_bulk_operations():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login = await client.post("/api/v1/auth/login", data={"username": "admin", "password": "admin123"})
        token = login.json()["access_token"]

        devs_resp = await client.get("/api/v1/devices", headers={"Authorization": f"Bearer {token}"})
        devs = devs_resp.json()
        target_ids = [d["id"] for d in devs]

        if target_ids:
            # Bulk Wake
            bulk_resp = await client.post(
                "/api/v1/bulk-operations",
                json={"action": "WAKE", "device_ids": target_ids},
                headers={"Authorization": f"Bearer {token}"}
            )
            assert bulk_resp.status_code == 200
            bulk_data = bulk_resp.json()
            assert bulk_data["total_targets"] == len(target_ids)
            assert bulk_data["status"] in ["COMPLETED", "RUNNING"]

@pytest.mark.asyncio
async def test_user_and_role_management():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        login = await client.post("/api/v1/auth/login", data={"username": "admin", "password": "admin123"})
        token = login.json()["access_token"]

        uid = uuid.uuid4().hex[:6]
        role_name = f"QA Role {uid}"
        username = f"qa.user.{uid}"

        # Create Custom Role
        role_resp = await client.post(
            "/api/v1/roles",
            json={
                "name": role_name,
                "description": "Access to test labs",
                "scope_type": "all",
                "permission_ids": ["devices.view", "devices.wake", "monitoring.view"]
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert role_resp.status_code == 200
        role_id = role_resp.json()["id"]

        # Create User with that role
        user_resp = await client.post(
            "/api/v1/users",
            json={
                "username": username,
                "display_name": f"QA User {uid}",
                "email": f"{username}@workstation.local",
                "password": "qaPassword123!",
                "role_ids": [role_id],
                "enabled": True
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert user_resp.status_code == 200
        assert user_resp.json()["username"] == username

        # Verify login as newly created user
        qa_login = await client.post("/api/v1/auth/login", data={"username": username, "password": "qaPassword123!"})
        assert qa_login.status_code == 200
