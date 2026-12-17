from conftest import MockApi

from ohdear import OhDear


async def test_enables_check(api: MockApi, ohdear: OhDear):
    api.post(
        "/checks/123/enable",
        json={"id": 405, "type": "uptime", "enabled": True},
    )
    check = await ohdear.checks.enable(123)

    assert check["enabled"] is True


async def test_disables_check(api: MockApi, ohdear: OhDear):
    api.post(
        "/checks/123/disable",
        json={"id": 405, "type": "uptime", "enabled": False},
    )
    check = await ohdear.checks.disable(123)

    assert check["enabled"] is False


CHECK = {
    "id": 123,
    "type": "uptime",
    "label": "Uptime",
    "enabled": True,
    "latest_run_ended_at": "2025-04-30 11:30:00",
    "latest_run_result": "succeeded",
    "summary": "Up",
    "active_snooze": None,
}


async def test_requests_check_run(api: MockApi, ohdear: OhDear):
    api.post("/checks/123/request-run", json=CHECK)
    check = await ohdear.checks.request_run(123)

    assert check["id"] == 123


async def test_snoozes_check(api: MockApi, ohdear: OhDear):
    snooze = {
        "id": 1,
        "starts_at": "2025-04-30 11:35:20",
        "ends_at": "2025-04-30 11:40:20",
        "snoozed_by": "Sean White",
        "unsnoozed_by": None,
        "source": "API",
        "created_at": "2025-04-30 11:35:20",
    }
    api.post(
        "/checks/123/snooze",
        json={**CHECK, "active_snooze": snooze},
    )
    check = await ohdear.checks.snooze(123, 5)

    assert api.last_request.json() == {"minutes": 5}
    assert check["active_snooze"] == snooze


async def test_unsnoozes_check(api: MockApi, ohdear: OhDear):
    api.post("/checks/123/unsnooze", json=CHECK)
    check = await ohdear.checks.unsnooze(123)

    assert check["active_snooze"] is None
