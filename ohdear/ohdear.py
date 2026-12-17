import json
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from types import TracebackType
from typing import Any, Literal, Self, cast

import aiohttp

from ohdear.types import (
    BrokenLink,
    CertificateHealth,
    Check,
    CheckSummary,
    CronCheck,
    Domain,
    DowntimePeriod,
    MaintenancePeriod,
    MixedContent,
    Monitor,
    UptimeRecord,
    UserInfo,
)

# Seconds to wait for a connection, and between bytes of the response
TIMEOUT = 10
API_BASE_URI = "https://ohdear.app/api"

try:
    __version__ = version("ohdear-sdk")
except PackageNotFoundError:  # Running from a source tree that isn't installed
    __version__ = "unknown"

USER_AGENT = f"ohdear-python-sdk/{__version__}"


class OhDearException(Exception):
    """Unknown error"""

    def __init__(self, message: str, *, status: int | None = None) -> None:
        super().__init__(message)
        # The response's HTTP status, or `None` when there was no response,
        # such as on a network error or a timeout
        self.status: int | None = status


class UnauthorizedException(OhDearException):
    """Unauthorized"""

    def __init__(self, message: str, *, status: int | None = 401) -> None:
        super().__init__(message, status=status)


class NotFoundException(OhDearException):
    """Not Found"""

    def __init__(self, message: str, *, status: int | None = 404) -> None:
        super().__init__(message, status=status)


class ValidationException(OhDearException):
    """Unprocessable Content: the request's data was invalid"""

    def __init__(
        self,
        message: str,
        errors: dict[str, list[str]] | None = None,
        *,
        status: int | None = 422,
    ) -> None:
        super().__init__(message, status=status)
        # Each invalid field's messages, such as {"minutes": ["..."]}
        self.errors: dict[str, list[str]] = errors or {}


class RateLimitException(OhDearException):
    """Too Many Requests"""

    def __init__(
        self,
        message: str,
        retry_after: int | None = None,
        *,
        status: int | None = 429,
    ) -> None:
        super().__init__(message, status=status)
        # Seconds to wait before retrying, from the `Retry-After` header
        self.retry_after = retry_after


def _format_date(value: datetime) -> str:
    """Format a date as the API's `YmdHis` filters expect, in UTC.

    A naive datetime is taken to be in UTC already.
    """
    if value.tzinfo is not None:
        value = value.astimezone(UTC)
    return value.strftime("%Y%m%d%H%M%S")


def _date_filters(
    started_at: datetime | None, ended_at: datetime | None
) -> dict[str, str]:
    params = {}
    if started_at is not None:
        params["filter[started_at]"] = _format_date(started_at)
    if ended_at is not None:
        params["filter[ended_at]"] = _format_date(ended_at)
    return params


class OhDear:
    def __init__(
        self,
        api_token: str,
        *,
        base_uri: str = API_BASE_URI,
        timeout: float = TIMEOUT,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        self.api_token: str = api_token
        self.base_uri: str = base_uri
        self.timeout: float = timeout
        self.headers: dict = {
            "Authorization": f"Bearer {self.api_token}",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        }
        self._session: aiohttp.ClientSession | None = session
        self._close_session: bool = False

        self.broken_links: BrokenLinks = BrokenLinks(self)
        self.certificate_health: CertificateHealthChecks = CertificateHealthChecks(self)
        self.checks: Checks = Checks(self)
        self.cron_checks: CronChecks = CronChecks(self)
        self.domains: Domains = Domains(self)
        self.mixed_content: MixedContents = MixedContents(self)
        self.monitors: Monitors = Monitors(self)

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self.close()

    async def close(self) -> None:
        """Close the session, if this client created it."""
        if self._session is not None and self._close_session:
            await self._session.close()
            self._session = None
            self._close_session = False

    async def authenticated(self) -> bool:
        try:
            return (await self.me()).get("id") is not None
        except UnauthorizedException:
            return False

    async def me(self) -> UserInfo:
        return cast(UserInfo, await self.get("/me"))

    async def get(self, url: str, params: dict | None = None) -> Any:
        return await self.__request("GET", url, params)

    async def post(self, url: str, data: dict | None = None) -> Any:
        return await self.__request("POST", url, data)

    async def put(self, url: str, data: dict | None = None) -> Any:
        return await self.__request("PUT", url, data)

    async def delete(self, url: str) -> Any:
        return await self.__request("DELETE", url)

    async def get_all(self, url: str, params: dict | None = None) -> list:
        """Fetch every page of a paginated endpoint and return their `data` items."""
        params = dict(params or {})
        items: list = []
        page = 1
        while True:
            response = await self.get(url, {**params, "page": page})
            items.extend(response.get("data", []))
            meta = response.get("meta") or {}
            last_page = meta.get("last_page")
            if last_page is None or meta.get("current_page", page) >= last_page:
                return items
            page += 1

    def __get_session(self) -> aiohttp.ClientSession:
        if self._session is None:
            self._session = aiohttp.ClientSession()
            self._close_session = True
        return self._session

    async def __request(self, method: str, url: str, data: dict | None = None) -> Any:
        if method not in ("GET", "POST", "PUT", "DELETE"):
            raise RuntimeError("Invalid request method provided")

        timeout = aiohttp.ClientTimeout(
            sock_connect=self.timeout, sock_read=self.timeout
        )

        try:
            async with self.__get_session().request(
                method,
                self.base_uri + url,
                # aiohttp only takes str, int and float query values
                params=(
                    {key: str(value) for key, value in data.items()}
                    if method == "GET" and data
                    else None
                ),
                json=(data or {}) if method in ("POST", "PUT") else None,
                headers=self.headers,
                timeout=timeout,
            ) as response:
                body = await response.read()
        except (aiohttp.ClientError, TimeoutError) as error:
            raise OhDearException(str(error) or "Unknown error") from error

        if response.status >= 400:
            raise self.__error(response, body)

        # Some endpoints, such as stop-maintenance, reply with no content.
        if response.status == 204 or not body:
            return None
        try:
            return json.loads(body)
        except ValueError as error:
            # A non-JSON body, such as an HTML page from a proxy
            raise OhDearException(
                f"Invalid JSON response (HTTP {response.status})",
                status=response.status,
            ) from error

    @staticmethod
    def __error(response: aiohttp.ClientResponse, content: bytes) -> OhDearException:
        try:
            body = json.loads(content)
        except ValueError:
            body = None
        if not isinstance(body, dict):
            body = {}
        message = str(
            body.get("message")
            or body.get("error")
            or response.reason
            or "Unknown error"
        )

        if response.status == 401:
            return UnauthorizedException(message)
        if response.status == 404:
            return NotFoundException(message)
        if response.status == 422:
            return ValidationException(message, body.get("errors"))
        if response.status == 429:
            retry_after = response.headers.get("Retry-After")
            return RateLimitException(
                message,
                int(retry_after) if retry_after and retry_after.isdigit() else None,
            )
        return OhDearException(message, status=response.status)


class Monitors:
    def __init__(self, client: OhDear):
        self.client = client

    async def all(self, *, team_id: int | None = None) -> list[Monitor]:
        params = {"filter[team_id]": team_id} if team_id is not None else None
        return cast(list[Monitor], await self.client.get_all("/monitors", params))

    async def show(self, monitor_id: int) -> Monitor:
        return cast(Monitor, await self.client.get(f"/monitors/{monitor_id}"))

    async def check_summary(self, monitor_id: int, check_type: str) -> CheckSummary:
        return cast(
            CheckSummary,
            await self.client.get(f"/monitors/{monitor_id}/check-summary/{check_type}"),
        )

    async def start_maintenance(
        self,
        monitor_id: int,
        *,
        stop_maintenance_after_seconds: int | None = None,
        name: str | None = None,
    ) -> MaintenancePeriod:
        data: dict[str, Any] = {}
        if stop_maintenance_after_seconds is not None:
            data["stop_maintenance_after_seconds"] = stop_maintenance_after_seconds
        if name is not None:
            data["name"] = name
        return cast(
            MaintenancePeriod,
            await self.client.post(f"/monitors/{monitor_id}/start-maintenance", data),
        )

    async def stop_maintenance(self, monitor_id: int) -> None:
        await self.client.post(f"/monitors/{monitor_id}/stop-maintenance")

    async def maintenance_periods(
        self,
        monitor_id: int,
        *,
        started_at: datetime | None = None,
        ended_at: datetime | None = None,
    ) -> list[MaintenancePeriod]:
        return cast(
            list[MaintenancePeriod],
            await self.client.get_all(
                f"/monitors/{monitor_id}/maintenance-periods",
                _date_filters(started_at, ended_at),
            ),
        )

    async def uptime(
        self,
        monitor_id: int,
        started_at: datetime,
        ended_at: datetime,
        *,
        split: Literal["hour", "day", "month"] = "hour",
    ) -> list[UptimeRecord]:
        return cast(
            list[UptimeRecord],
            await self.client.get(
                f"/monitors/{monitor_id}/uptime",
                {**_date_filters(started_at, ended_at), "split": split},
            ),
        )

    async def downtime(
        self, monitor_id: int, started_at: datetime, ended_at: datetime
    ) -> list[DowntimePeriod]:
        response = await self.client.get(
            f"/monitors/{monitor_id}/downtime", _date_filters(started_at, ended_at)
        )
        return cast(list[DowntimePeriod], response["data"])


class Checks:
    def __init__(self, client: OhDear):
        self.client = client

    async def enable(self, check_id: int) -> Check:
        return cast(Check, await self.client.post(f"/checks/{check_id}/enable"))

    async def disable(self, check_id: int) -> Check:
        return cast(Check, await self.client.post(f"/checks/{check_id}/disable"))

    async def request_run(self, check_id: int) -> Check:
        return cast(Check, await self.client.post(f"/checks/{check_id}/request-run"))

    async def snooze(self, check_id: int, minutes: int) -> Check:
        return cast(
            Check,
            await self.client.post(f"/checks/{check_id}/snooze", {"minutes": minutes}),
        )

    async def unsnooze(self, check_id: int) -> Check:
        return cast(Check, await self.client.post(f"/checks/{check_id}/unsnooze"))


class CronChecks:
    def __init__(self, client: OhDear):
        self.client = client

    async def all(self, monitor_id: int) -> list[CronCheck]:
        return cast(
            list[CronCheck],
            await self.client.get_all(f"/monitors/{monitor_id}/cron-checks"),
        )

    async def snooze(self, cron_check_id: int, minutes: int) -> CronCheck:
        return cast(
            CronCheck,
            await self.client.post(
                f"/cron-checks/{cron_check_id}/snooze", {"minutes": minutes}
            ),
        )

    async def unsnooze(self, cron_check_id: int) -> CronCheck:
        return cast(
            CronCheck, await self.client.post(f"/cron-checks/{cron_check_id}/unsnooze")
        )


class BrokenLinks:
    def __init__(self, client: OhDear):
        self.client = client

    async def all(self, monitor_id: int) -> list[BrokenLink]:
        return cast(
            list[BrokenLink], await self.client.get_all(f"/broken-links/{monitor_id}")
        )


class MixedContents:
    def __init__(self, client: OhDear):
        self.client = client

    async def all(self, monitor_id: int) -> list[MixedContent]:
        response = await self.client.get(f"/mixed-content/{monitor_id}")
        return cast(list[MixedContent], response["data"])


class CertificateHealthChecks:
    def __init__(self, client: OhDear):
        self.client = client

    async def show(self, monitor_id: int) -> CertificateHealth:
        return cast(
            CertificateHealth,
            await self.client.get(f"/certificate-health/{monitor_id}"),
        )


class Domains:
    def __init__(self, client: OhDear):
        self.client = client

    async def show(self, monitor_id: int) -> Domain:
        return cast(Domain, await self.client.get(f"/monitors/{monitor_id}/domain"))
