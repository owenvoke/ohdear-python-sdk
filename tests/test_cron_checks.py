from conftest import MockApi

from ohdear import OhDear


async def test_cron_checks(api: MockApi, ohdear: OhDear):
    api.get(
        "/monitors/123/cron-checks",
        json={
            "data": [
                {
                    "id": 123,
                    "uuid": "0d210b09",
                    "name": "cronjob number one",
                    "type": "simple",
                    "description": "a description goes here",
                    "frequency_in_minutes": 15,
                    "grace_time_in_minutes": 5,
                    "cron_expression": None,
                    "server_timezone": "Europe/Brussels",
                    "ping_url": "https://ping.ohdear.app/0d210b09",
                    "created_at": "2020-07-28 13:27:02",
                    "latest_result": "pingFinished",
                    "latest_ping_at": "2020-11-16 09:19:40",
                }
            ]
        },
    )
    cron_checks = await ohdear.cron_checks.all(123)

    assert type(cron_checks) is list
    assert type(cron_checks[0]) == dict
    assert type(cron_checks[0].get("id")) == int


async def test_snoozes_cron_check(api: MockApi, ohdear: OhDear):
    api.post(
        "/cron-checks/123/snooze",
        json={"id": 123, "active_snooze": {"id": 1}},
    )
    cron_check = await ohdear.cron_checks.snooze(123, 15)

    assert api.last_request.json() == {"minutes": 15}
    assert cron_check["active_snooze"] == {"id": 1}


async def test_unsnoozes_cron_check(api: MockApi, ohdear: OhDear):
    api.post(
        "/cron-checks/123/unsnooze",
        json={"id": 123, "active_snooze": None},
    )
    cron_check = await ohdear.cron_checks.unsnooze(123)

    assert cron_check["active_snooze"] is None
