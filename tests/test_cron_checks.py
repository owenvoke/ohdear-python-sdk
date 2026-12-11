import requests_mock

from ohdear import OhDear

ohdear = OhDear("abcdefghijklmnopqrstuvwxyz123457890")


def test_cron_checks():
    with requests_mock.Mocker() as m:
        m.get(
            url="https://ohdear.app/api/monitors/123/cron-checks",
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
        cron_checks = ohdear.cron_checks.all(123)

        assert type(cron_checks) is list
        assert type(cron_checks[0]) == dict
        assert type(cron_checks[0].get("id")) == int


def test_snoozes_cron_check():
    with requests_mock.Mocker() as m:
        m.post(
            url="https://ohdear.app/api/cron-checks/123/snooze",
            json={"id": 123, "active_snooze": {"id": 1}},
        )
        cron_check = ohdear.cron_checks.snooze(123, 15)

        assert m.last_request.json() == {"minutes": 15}
        assert cron_check["active_snooze"] == {"id": 1}


def test_unsnoozes_cron_check():
    with requests_mock.Mocker() as m:
        m.post(
            url="https://ohdear.app/api/cron-checks/123/unsnooze",
            json={"id": 123, "active_snooze": None},
        )
        cron_check = ohdear.cron_checks.unsnooze(123)

        assert cron_check["active_snooze"] is None
