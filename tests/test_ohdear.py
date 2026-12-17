import pickle

import aiohttp
import pytest
from conftest import API_TOKEN, MockApi

from ohdear import (
    TIMEOUT,
    OhDear,
    OhDearException,
    RateLimitException,
    ValidationException,
)
from ohdear.ohdear import USER_AGENT


async def test_me(api: MockApi, ohdear: OhDear):
    api.get(
        "/me",
        json={
            "id": 1,
            "name": "Owen Voke",
            "email": "development@voke.dev",
            "photo_url": "https://example.org/profile-1.jpg",
            "teams": [{"id": 1, "name": "Dream Team"}],
        },
    )
    me = await ohdear.me()

    assert type(me) == dict
    assert me.get("id") == 1
    assert me.get("name") == "Owen Voke"
    assert me.get("email") == "development@voke.dev"
    assert me.get("photo_url") == "https://example.org/profile-1.jpg"
    assert me.get("teams")[0].get("id") == 1
    assert me.get("teams")[0].get("name") == "Dream Team"


async def test_authenticated(api: MockApi, ohdear: OhDear):
    api.get(
        "/me",
        json={
            "id": 1,
            "name": "Owen Voke",
            "email": "development@voke.dev",
            "photo_url": "https://example.org/profile-1.jpg",
            "teams": [{"id": 1, "name": "Dream Team"}],
        },
    )
    me = await ohdear.authenticated()

    assert type(me) == bool
    assert me is True


async def test_not_authenticated(api: MockApi, ohdear: OhDear):
    api.get(
        "/me",
        status=401,
        json={"error": "Unauthorized."},
    )
    me = await ohdear.authenticated()

    assert type(me) == bool
    assert me is False


async def test_sends_the_api_token(api: MockApi, ohdear: OhDear):
    api.get("/me", json={"id": 1})
    await ohdear.me()

    assert api.last_request.headers["Authorization"] == f"Bearer {API_TOKEN}"
    assert api.last_request.headers["Accept"] == "application/json"
    assert api.last_request.headers["User-Agent"] == USER_AGENT
    assert USER_AGENT.startswith("ohdear-python-sdk/")


async def test_requests_time_out(api: MockApi):
    assert OhDear("token").timeout == TIMEOUT == 10

    api.get("/me", json={"id": 1}, delay=1)
    async with OhDear("token", base_uri=api.base_uri, timeout=0.1) as ohdear:
        with pytest.raises(OhDearException):
            await ohdear.me()


async def test_connection_error_raises():
    # Nothing listens on port 1, so the connection is refused
    async with OhDear("token", base_uri="http://127.0.0.1:1") as ohdear:
        with pytest.raises(OhDearException) as err:
            await ohdear.me()

    assert err.value.status is None


async def test_invalid_json_body_raises(api: MockApi, ohdear: OhDear):
    api.get("/me", text="<html></html>")
    with pytest.raises(OhDearException, match="Invalid JSON response") as err:
        await ohdear.me()

    assert err.value.status == 200


async def test_injected_session_is_used_and_not_closed(api: MockApi):
    api.get("/me", json={"id": 1})
    async with aiohttp.ClientSession() as session:
        async with OhDear("token", base_uri=api.base_uri, session=session) as ohdear:
            await ohdear.me()
            assert ohdear._session is session

        assert not session.closed


async def test_own_session_is_closed(api: MockApi):
    api.get("/me", json={"id": 1})
    ohdear = OhDear("token", base_uri=api.base_uri)
    await ohdear.me()
    session = ohdear._session
    assert session is not None

    await ohdear.close()
    assert session.closed


async def test_rate_limited(api: MockApi, ohdear: OhDear):
    api.get(
        "/me",
        status=429,
        headers={"Retry-After": "30"},
        json={"message": "Too Many Attempts."},
    )
    with pytest.raises(RateLimitException, match="Too Many Attempts") as err:
        await ohdear.me()

    assert err.value.retry_after == 30
    assert err.value.status == 429


async def test_error_without_a_json_body(api: MockApi, ohdear: OhDear):
    api.get(
        "/me",
        status=502,
        reason="Bad Gateway",
        text="<html>Bad Gateway</html>",
    )
    with pytest.raises(OhDearException, match="Bad Gateway") as err:
        await ohdear.me()

    assert err.value.status == 502


async def test_validation_error(api: MockApi, ohdear: OhDear):
    api.post(
        "/checks/1/snooze",
        status=422,
        json={
            "message": "The minutes field is required.",
            "errors": {"minutes": ["The minutes field is required."]},
        },
    )
    with pytest.raises(ValidationException, match="minutes field") as err:
        await ohdear.post("/checks/1/snooze")

    assert err.value.errors == {"minutes": ["The minutes field is required."]}
    assert err.value.status == 422


def test_options_are_keyword_only():
    with pytest.raises(TypeError):
        OhDear("token", "https://example.com/api")  # type: ignore[misc]


def test_errors_are_not_runtime_errors():
    assert issubclass(OhDearException, Exception)
    assert not issubclass(OhDearException, RuntimeError)


def test_exceptions_keep_their_status_when_pickled():
    error = pickle.loads(pickle.dumps(RateLimitException("Slow down", 30)))

    assert str(error) == "Slow down"
    assert error.status == 429
    assert error.retry_after == 30
