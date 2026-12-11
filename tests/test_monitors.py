from datetime import UTC, datetime, timedelta, timezone

import pytest
import requests_mock

from ohdear import NotFoundException, OhDear

ohdear = OhDear("abcdefghijklmnopqrstuvwxyz123457890")

MONITOR = {
    "id": 99,
    "team_id": 1,
    "type": "http",
    "url": "https://example.com",
    "uses_https": True,
    "sort_url": "example.com",
    "label": "example.com",
    "group_name": "",
    "tags": [],
    "description": None,
    "notes": None,
    "latest_run_date": "2019-09-16 07:29:02",
    "summarized_check_result": "succeeded",
    "checks": [
        {
            "id": 100,
            "type": "uptime",
            "label": "Uptime",
            "enabled": True,
            "latest_run_ended_at": "2019-09-16 07:29:02",
            "latest_run_result": "succeeded",
            "summary": "Up",
            "settings": {"location": "paris"},
            "active_snooze": None,
        }
    ],
    "marked_for_deletion_at": None,
    "created_at": "2019-09-16 07:25:00",
    "updated_at": "2019-09-16 07:25:00",
}


def _page(page: int, last_page: int, monitor_id: int) -> dict:
    return {
        "data": [{**MONITOR, "id": monitor_id}],
        "links": {},
        "meta": {"current_page": page, "last_page": last_page},
    }


def test_monitors_all_fetches_every_page():
    with requests_mock.Mocker() as m:
        m.get(
            "https://ohdear.app/api/monitors?page=1",
            complete_qs=True,
            json=_page(1, 2, 1),
        )
        m.get(
            "https://ohdear.app/api/monitors?page=2",
            complete_qs=True,
            json=_page(2, 2, 2),
        )
        monitors = ohdear.monitors.all()

        assert [monitor["id"] for monitor in monitors] == [1, 2]
        assert m.call_count == 2


def test_monitors_all_without_pagination_meta():
    with requests_mock.Mocker() as m:
        m.get("https://ohdear.app/api/monitors", json={"data": [MONITOR]})
        monitors = ohdear.monitors.all()

        assert [monitor["id"] for monitor in monitors] == [99]
        assert m.call_count == 1


def test_monitors_all_for_a_team():
    with requests_mock.Mocker() as m:
        m.get("https://ohdear.app/api/monitors", json=_page(1, 1, 1))
        ohdear.monitors.all(team_id=5)

        assert m.last_request.qs == {"filter[team_id]": ["5"], "page": ["1"]}


def test_monitors_show():
    with requests_mock.Mocker() as m:
        m.get("https://ohdear.app/api/monitors/99", json=MONITOR)
        monitor = ohdear.monitors.show(99)

        assert monitor["id"] == 99
        assert monitor["checks"][0]["type"] == "uptime"


def test_monitors_show_for_a_non_existent_monitor():
    with requests_mock.Mocker() as m:
        m.get(
            "https://ohdear.app/api/monitors/1",
            status_code=404,
            json={"message": "No query results for model [Monitor]."},
        )
        with pytest.raises(NotFoundException, match="No query results"):
            ohdear.monitors.show(1)


def test_check_summary():
    with requests_mock.Mocker() as m:
        m.get(
            "https://ohdear.app/api/monitors/99/check-summary/uptime",
            json={"result": "succeeded", "summary": "Up"},
        )
        summary = ohdear.monitors.check_summary(99, "uptime")

        assert summary == {"result": "succeeded", "summary": "Up"}


def test_start_maintenance():
    period = {
        "id": 45,
        "monitor_id": 99,
        "name": "Deployment",
        "starts_at": "2026-02-12 14:30:00",
        "ends_at": "2026-02-12 15:00:00",
    }
    with requests_mock.Mocker() as m:
        m.post("https://ohdear.app/api/monitors/99/start-maintenance", json=period)
        result = ohdear.monitors.start_maintenance(
            99, stop_maintenance_after_seconds=1800, name="Deployment"
        )

        assert result == period
        assert m.last_request.json() == {
            "stop_maintenance_after_seconds": 1800,
            "name": "Deployment",
        }


def test_start_maintenance_with_defaults():
    with requests_mock.Mocker() as m:
        m.post("https://ohdear.app/api/monitors/99/start-maintenance", json={})
        ohdear.monitors.start_maintenance(99)

        assert m.last_request.json() == {}


def test_stop_maintenance_with_no_content():
    with requests_mock.Mocker() as m:
        m.post("https://ohdear.app/api/monitors/99/stop-maintenance", status_code=204)

        assert ohdear.monitors.stop_maintenance(99) is None


def test_maintenance_periods():
    with requests_mock.Mocker() as m:
        m.get(
            "https://ohdear.app/api/monitors/99/maintenance-periods",
            json={
                "data": [
                    {
                        "id": 45,
                        "monitor_id": 99,
                        "name": None,
                        "starts_at": "2026-02-12 14:30:00",
                        "ends_at": "2026-02-12 15:00:00",
                    }
                ],
                "meta": {"current_page": 1, "last_page": 1},
            },
        )
        periods = ohdear.monitors.maintenance_periods(
            99, started_at=datetime(2026, 2, 1), ended_at=datetime(2026, 3, 1)
        )

        assert [period["id"] for period in periods] == [45]
        assert m.last_request.qs == {
            "filter[started_at]": ["20260201000000"],
            "filter[ended_at]": ["20260301000000"],
            "page": ["1"],
        }


def test_uptime():
    records = [
        {"datetime": "2018-01-01 00:00:00", "uptime_percentage": 100},
        {"datetime": "2018-01-02 00:00:00", "uptime_percentage": 99.76},
    ]
    with requests_mock.Mocker() as m:
        m.get("https://ohdear.app/api/monitors/99/uptime", json=records)
        uptime = ohdear.monitors.uptime(
            99,
            # Aware datetimes are converted to UTC.
            started_at=datetime(2018, 1, 1, 2, tzinfo=timezone(timedelta(hours=2))),
            ended_at=datetime(2018, 1, 3, tzinfo=UTC),
            split="day",
        )

        assert uptime == records
        assert m.last_request.qs == {
            "filter[started_at]": ["20180101000000"],
            "filter[ended_at]": ["20180103000000"],
            "split": ["day"],
        }


def test_downtime():
    period = {
        "id": 1,
        "started_at": "2018-01-01 15:00:00",
        "ended_at": "2018-01-01 15:07:00",
        "notes_html": None,
        "notes_markdown": None,
    }
    with requests_mock.Mocker() as m:
        m.get("https://ohdear.app/api/monitors/99/downtime", json={"data": [period]})
        downtime = ohdear.monitors.downtime(
            99, started_at=datetime(2018, 1, 1), ended_at=datetime(2018, 1, 2)
        )

        assert downtime == [period]
