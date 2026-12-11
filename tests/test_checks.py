import requests_mock

from ohdear import OhDear

ohdear = OhDear("abcdefghijklmnopqrstuvwxyz123457890")


def test_enables_check():
    with requests_mock.Mocker() as m:
        m.post(
            url="https://ohdear.app/api/checks/123/enable",
            json={"id": 405, "type": "uptime", "enabled": True},
        )
        status = ohdear.checks.enable(123)

        assert type(status) == bool
        assert status is True


def test_disables_check():
    with requests_mock.Mocker() as m:
        m.post(
            url="https://ohdear.app/api/checks/123/disable",
            json={"id": 405, "type": "uptime", "enabled": False},
        )
        status = ohdear.checks.disable(123)

        assert type(status) == bool
        assert status is False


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


def test_requests_check_run():
    with requests_mock.Mocker() as m:
        m.post(url="https://ohdear.app/api/checks/123/request-run", json=CHECK)
        check = ohdear.checks.request_run(123)

        assert check["id"] == 123


def test_snoozes_check():
    snooze = {
        "id": 1,
        "starts_at": "2025-04-30 11:35:20",
        "ends_at": "2025-04-30 11:40:20",
        "snoozed_by": "Sean White",
        "unsnoozed_by": None,
        "source": "API",
        "created_at": "2025-04-30 11:35:20",
    }
    with requests_mock.Mocker() as m:
        m.post(
            url="https://ohdear.app/api/checks/123/snooze",
            json={**CHECK, "active_snooze": snooze},
        )
        check = ohdear.checks.snooze(123, 5)

        assert m.last_request.json() == {"minutes": 5}
        assert check["active_snooze"] == snooze


def test_unsnoozes_check():
    with requests_mock.Mocker() as m:
        m.post(url="https://ohdear.app/api/checks/123/unsnooze", json=CHECK)
        check = ohdear.checks.unsnooze(123)

        assert check["active_snooze"] is None
