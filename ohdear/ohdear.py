from datetime import UTC, datetime
from typing import Any, Literal, cast

import requests

from ohdear.types import (
    BrokenLinksCollection,
    CertificateHealth,
    Check,
    CheckSummary,
    CronChecksCollection,
    Domain,
    DowntimePeriod,
    MaintenancePeriod,
    MixedContentsCollection,
    Monitor,
    Site,
    SitesCollection,
    UptimeRecord,
    UserInfo,
)

# Seconds to wait for a connection, and between bytes of the response
TIMEOUT = 10
API_BASE_URI = "https://ohdear.app/api"


class OhDearException(RuntimeError):
    """Unknown error"""


class UnauthorizedException(OhDearException):
    """Unauthorized"""


class NotFoundException(OhDearException):
    """Not Found"""


class RateLimitException(OhDearException):
    """Too Many Requests"""

    def __init__(self, message: str, retry_after: int | None = None) -> None:
        super().__init__(message)
        # Seconds to wait before retrying, from the `Retry-After` header
        self.retry_after = retry_after


def _format_date(value: datetime) -> str:
    """Format a date as the API's `YmdHis` filters expect, in UTC.

    A naive datetime is taken to be in UTC already.
    """
    if value.tzinfo is not None:
        value = value.astimezone(UTC)
    return value.strftime("%Y%m%d%H%M%S")


class OhDear:
    def __init__(
        self, api_token: str, base_uri: str = API_BASE_URI, timeout: float = TIMEOUT
    ) -> None:
        self.api_token: str = api_token
        self.base_uri: str = base_uri
        self.timeout: float = timeout
        self.headers: dict = {"Authorization": f"Bearer {self.api_token}"}

        self.broken_links: BrokenLinks = BrokenLinks(self)
        self.certificates: Certificates = Certificates(self)
        self.checks: Checks = Checks(self)
        self.cron_checks: CronChecks = CronChecks(self)
        self.domain_monitoring: DomainMonitoring = DomainMonitoring(self)
        self.mixed_contents: MixedContents = MixedContents(self)
        self.monitors: Monitors = Monitors(self)
        self.sites: Sites = Sites(self)

    def authenticated(self) -> bool:
        try:
            return self.me().get("id") is not None
        except UnauthorizedException:
            return False

    def me(self) -> UserInfo:
        return cast(UserInfo, self.get("/me"))

    def get(self, url: str, params: dict | None = None):
        return self.__request("GET", url, params)

    def post(self, url: str, data: dict | None = None):
        return self.__request("POST", url, data)

    def put(self, url: str, data: dict | None = None):
        return self.__request("PUT", url, data)

    def delete(self, url: str):
        return self.__request("DELETE", url)

    def get_all(self, url: str, params: dict | None = None) -> list:
        """Fetch every page of a paginated endpoint and return their `data` items."""
        params = dict(params or {})
        items: list = []
        page = 1
        while True:
            response = self.get(url, {**params, "page": page})
            items.extend(response.get("data", []))
            meta = response.get("meta") or {}
            last_page = meta.get("last_page")
            if last_page is None or meta.get("current_page", page) >= last_page:
                return items
            page += 1

    def __request(self, method: str, url: str, data: dict | None = None):
        if method not in ("GET", "POST", "PUT", "DELETE"):
            raise RuntimeError("Invalid request method provided")

        response = requests.request(
            method,
            self.base_uri + url,
            params=data if method == "GET" else None,
            json=(data or {}) if method in ("POST", "PUT") else None,
            headers=self.headers,
            timeout=self.timeout,
        )

        if response.status_code >= 400:
            message = self.__error_message(response)
            if response.status_code == 401:
                raise UnauthorizedException(message)
            if response.status_code == 404:
                raise NotFoundException(message)
            if response.status_code == 429:
                retry_after = response.headers.get("Retry-After")
                raise RateLimitException(
                    message,
                    int(retry_after) if retry_after and retry_after.isdigit() else None,
                )
            raise OhDearException(message)

        # Some endpoints, such as stop-maintenance, reply with no content.
        if response.status_code == 204 or not response.content:
            return None
        return response.json()

    @staticmethod
    def __error_message(response: requests.Response) -> str:
        try:
            body = response.json()
        except ValueError:
            body = None
        if isinstance(body, dict):
            message = body.get("message") or body.get("error")
            if message:
                return str(message)
        return response.reason or "Unknown error"


class BrokenLinks:
    def __init__(self, client: OhDear):
        self.client = client

    def show(self, site_id: int) -> BrokenLinksCollection:
        return cast(BrokenLinksCollection, self.client.get(f"/broken-links/{site_id}"))


class Certificates:
    def __init__(self, client: OhDear):
        self.client = client

    def show(self, site_id: int) -> CertificateHealth:
        return cast(
            CertificateHealth, self.client.get(f"/certificate-health/{site_id}")
        )


class Checks:
    def __init__(self, client: OhDear):
        self.client = client

    def enable(self, check_id: int) -> bool:
        return self.client.post(f"/checks/{check_id}/enable").get("enabled")

    def disable(self, check_id: int) -> bool:
        return self.client.post(f"/checks/{check_id}/disable").get("enabled")

    def request_run(self, check_id: int) -> Check:
        return cast(Check, self.client.post(f"/checks/{check_id}/request-run"))

    def snooze(self, check_id: int, minutes: int) -> Check:
        return cast(
            Check, self.client.post(f"/checks/{check_id}/snooze", {"minutes": minutes})
        )

    def unsnooze(self, check_id: int) -> Check:
        return cast(Check, self.client.post(f"/checks/{check_id}/unsnooze"))


class CronChecks:
    def __init__(self, client: OhDear):
        self.client = client

    def show(self, site_id: int) -> CronChecksCollection:
        return cast(
            CronChecksCollection, self.client.get(f"/monitors/{site_id}/cron-checks")
        )


class DomainMonitoring:
    def __init__(self, client: OhDear):
        self.client = client

    def domain(self, site_id: int) -> Domain:
        return cast(Domain, self.client.get(f"/monitors/{site_id}/domain"))


class MixedContents:
    def __init__(self, client: OhDear):
        self.client = client

    def show(self, site_id: int) -> MixedContentsCollection:
        return cast(
            MixedContentsCollection, self.client.get(f"/mixed-content/{site_id}")
        )


class Monitors:
    def __init__(self, client: OhDear):
        self.client = client

    def all(self, team_id: int | None = None) -> list[Monitor]:
        params = {"filter[team_id]": team_id} if team_id is not None else None
        return cast(list[Monitor], self.client.get_all("/monitors", params))

    def show(self, monitor_id: int) -> Monitor:
        return cast(Monitor, self.client.get(f"/monitors/{monitor_id}"))

    def check_summary(self, monitor_id: int, check_type: str) -> CheckSummary:
        return cast(
            CheckSummary,
            self.client.get(f"/monitors/{monitor_id}/check-summary/{check_type}"),
        )

    def start_maintenance(
        self,
        monitor_id: int,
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
            self.client.post(f"/monitors/{monitor_id}/start-maintenance", data),
        )

    def stop_maintenance(self, monitor_id: int) -> None:
        self.client.post(f"/monitors/{monitor_id}/stop-maintenance")

    def maintenance_periods(
        self,
        monitor_id: int,
        started_at: datetime | None = None,
        ended_at: datetime | None = None,
    ) -> list[MaintenancePeriod]:
        params = {}
        if started_at is not None:
            params["filter[started_at]"] = _format_date(started_at)
        if ended_at is not None:
            params["filter[ended_at]"] = _format_date(ended_at)
        return cast(
            list[MaintenancePeriod],
            self.client.get_all(f"/monitors/{monitor_id}/maintenance-periods", params),
        )

    def uptime(
        self,
        monitor_id: int,
        started_at: datetime,
        ended_at: datetime,
        split: Literal["hour", "day", "month"] = "hour",
    ) -> list[UptimeRecord]:
        return cast(
            list[UptimeRecord],
            self.client.get(
                f"/monitors/{monitor_id}/uptime",
                {
                    "filter[started_at]": _format_date(started_at),
                    "filter[ended_at]": _format_date(ended_at),
                    "split": split,
                },
            ),
        )

    def downtime(
        self, monitor_id: int, started_at: datetime, ended_at: datetime
    ) -> list[DowntimePeriod]:
        response = self.client.get(
            f"/monitors/{monitor_id}/downtime",
            {
                "filter[started_at]": _format_date(started_at),
                "filter[ended_at]": _format_date(ended_at),
            },
        )
        return cast(list[DowntimePeriod], response["data"])


class Sites:
    def __init__(self, client: OhDear):
        self.client = client

    def all(self) -> SitesCollection:
        return cast(SitesCollection, self.client.get("/sites"))

    def show(self, site_id: int) -> Site:
        return cast(Site, self.client.get(f"/sites/{site_id}"))
