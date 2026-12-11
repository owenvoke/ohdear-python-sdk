import pytest
import requests_mock

from ohdear import (
    OhDear,
    OhDearException,
    RateLimitException,
    ValidationException,
)

ohdear = OhDear("abcdefghijklmnopqrstuvwxyz123457890")


def test_me():
    with requests_mock.Mocker() as m:
        m.get(
            url="https://ohdear.app/api/me",
            json={
                "id": 1,
                "name": "Owen Voke",
                "email": "development@voke.dev",
                "photo_url": "https://example.org/profile-1.jpg",
                "teams": [{"id": 1, "name": "Dream Team"}],
            },
        )
        me = ohdear.me()

        assert type(me) == dict
        assert me.get("id") == 1
        assert me.get("name") == "Owen Voke"
        assert me.get("email") == "development@voke.dev"
        assert me.get("photo_url") == "https://example.org/profile-1.jpg"
        assert me.get("teams")[0].get("id") == 1
        assert me.get("teams")[0].get("name") == "Dream Team"


def test_authenticated():
    with requests_mock.Mocker() as m:
        m.get(
            url="https://ohdear.app/api/me",
            json={
                "id": 1,
                "name": "Owen Voke",
                "email": "development@voke.dev",
                "photo_url": "https://example.org/profile-1.jpg",
                "teams": [{"id": 1, "name": "Dream Team"}],
            },
        )
        me = ohdear.authenticated()

        assert type(me) == bool
        assert me is True


def test_not_authenticated():
    with requests_mock.Mocker() as m:
        m.get(
            url="https://ohdear.app/api/me",
            status_code=401,
            json={"error": "Unauthorized."},
        )
        me = ohdear.authenticated()

        assert type(me) == bool
        assert me is False


def test_requests_time_out():
    with requests_mock.Mocker() as m:
        m.get(url="https://ohdear.app/api/me", json={"id": 1})

        ohdear.me()
        assert m.last_request.timeout == 10

        OhDear("token", timeout=2.5).me()
        assert m.last_request.timeout == 2.5


def test_rate_limited():
    with requests_mock.Mocker() as m:
        m.get(
            url="https://ohdear.app/api/me",
            status_code=429,
            headers={"Retry-After": "30"},
            json={"message": "Too Many Attempts."},
        )
        with pytest.raises(RateLimitException, match="Too Many Attempts") as err:
            ohdear.me()

        assert err.value.retry_after == 30


def test_error_without_a_json_body():
    with requests_mock.Mocker() as m:
        m.get(
            url="https://ohdear.app/api/me",
            status_code=502,
            reason="Bad Gateway",
            text="<html>Bad Gateway</html>",
        )
        with pytest.raises(OhDearException, match="Bad Gateway"):
            ohdear.me()


def test_validation_error():
    with requests_mock.Mocker() as m:
        m.post(
            url="https://ohdear.app/api/checks/1/snooze",
            status_code=422,
            json={
                "message": "The minutes field is required.",
                "errors": {"minutes": ["The minutes field is required."]},
            },
        )
        with pytest.raises(ValidationException, match="minutes field") as err:
            ohdear.post("/checks/1/snooze")

        assert err.value.errors == {"minutes": ["The minutes field is required."]}
