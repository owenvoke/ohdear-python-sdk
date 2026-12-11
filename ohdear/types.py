from datetime import datetime
from typing import Any, NotRequired, TypedDict


class Team(TypedDict):
    id: int
    name: str


class UserInfo(TypedDict):
    id: int
    name: str
    email: str
    photo_url: str
    teams: list[Team]


class Snooze(TypedDict):
    id: int
    starts_at: str
    ends_at: str
    snoozed_by: str | None
    unsnoozed_by: str | None
    source: str
    created_at: str


class Check(TypedDict):
    id: int
    type: str
    label: str
    enabled: bool
    latest_run_ended_at: datetime
    latest_run_result: str
    summary: str
    settings: NotRequired[dict[str, Any] | None]
    active_snooze: NotRequired[Snooze | None]
    # Only on performance checks: the average over the past 15 minutes.
    average_response_time_in_ms: NotRequired[int | None]


class Site(TypedDict):
    id: int
    url: str
    sort_url: str
    friendly_name: str | None
    label: str
    team_id: int
    latest_run_date: datetime | None
    summarized_check_result: str
    uses_https: bool | None
    checks: list[Check]
    broken_links_check_include_external_links: bool | None
    broken_links_whitelisted_urls: list[str] | None
    created_at: datetime | None
    update_at: datetime | None


class SitesCollection(TypedDict):
    data: list[Site]


class Monitor(TypedDict):
    id: int
    team_id: int
    type: str
    url: str
    uses_https: bool | None
    sort_url: str
    label: str
    group_name: str | None
    tags: list[str]
    description: str | None
    notes: str | None
    latest_run_date: str | None
    summarized_check_result: str | None
    checks: list[Check]
    marked_for_deletion_at: str | None
    created_at: str | None
    updated_at: str | None


class MonitorsCollection(TypedDict):
    data: list[Monitor]


class CheckSummary(TypedDict):
    result: str | None
    summary: str


class MaintenancePeriod(TypedDict):
    id: int
    monitor_id: int
    name: str | None
    starts_at: str
    ends_at: str | None


class MaintenancePeriodsCollection(TypedDict):
    data: list[MaintenancePeriod]


class UptimeRecord(TypedDict):
    datetime: str
    uptime_percentage: float


class DowntimePeriod(TypedDict):
    id: int
    started_at: str
    ended_at: str | None
    notes_html: str | None
    notes_markdown: str | None


class DowntimePeriodsCollection(TypedDict):
    data: list[DowntimePeriod]


class CronCheck(TypedDict):
    id: int
    uuid: str
    name: str
    type: str
    description: str
    frequency_in_minutes: str
    grace_time_in_minutes: str
    cron_expression: str | None
    server_timezone: str
    ping_url: str
    created_at: datetime
    latest_result: str
    latest_ping_at: datetime | None


class CronChecksCollection(TypedDict):
    data: list[CronCheck]


class BrokenLink(TypedDict):
    crawled_url: str
    status_code: int
    found_on_url: str


class BrokenLinksCollection(TypedDict):
    data: list[BrokenLink]


class CertificateDetails(TypedDict):
    issuer: str
    valid_from: datetime
    valid_until: datetime


class CertificateCheck(TypedDict):
    type: str
    label: str
    passed: bool


class CertificateHealth(TypedDict):
    certificate_details: CertificateDetails
    certificate_checks: list[CertificateCheck]
    certificate_chain_issuers: list[str]


class Domain(TypedDict):
    expires_at: datetime
    registered_at: datetime
    last_changed_at: datetime
    last_updated_in_rdap_db_at: datetime
    domain_statuses: dict[str, bool]
    rdap_domain_response: dict
    created_at: datetime


class MixedContent(TypedDict):
    element_name: str
    mixed_content_url: str
    found_on_url: str


class MixedContentsCollection(TypedDict):
    data: list[MixedContent]
