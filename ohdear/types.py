"""Shapes of the Oh Dear API's responses.

Dates are the strings the API returns, such as "2019-09-16 07:29:02". Fields
the API may leave out are marked `NotRequired`.
"""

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
    latest_run_ended_at: str | None
    latest_run_result: str | None
    summary: str | None
    settings: NotRequired[dict[str, Any] | None]
    active_snooze: NotRequired[Snooze | None]
    # Only on performance checks: the average over the past 15 minutes.
    average_response_time_in_ms: NotRequired[float | None]


class Monitor(TypedDict):
    id: int
    team_id: int | None
    type: str
    url: str
    sort_url: str
    label: str
    summarized_check_result: str | None
    latest_run_date: str | None
    checks: list[Check]
    uses_https: NotRequired[bool]
    group_name: NotRequired[str | None]
    tags: NotRequired[list[str]]
    description: NotRequired[str | None]
    notes: NotRequired[str | None]
    marked_for_deletion_at: NotRequired[str | None]
    created_at: NotRequired[str | None]
    updated_at: NotRequired[str | None]


class CheckSummary(TypedDict):
    result: str | None
    summary: str | None


class MaintenancePeriod(TypedDict):
    id: int
    monitor_id: int
    name: str | None
    starts_at: str
    ends_at: str | None


class UptimeRecord(TypedDict):
    datetime: str
    uptime_percentage: float


class DowntimePeriod(TypedDict):
    id: int
    started_at: str
    ended_at: str | None
    notes_html: NotRequired[str | None]
    notes_markdown: NotRequired[str | None]


class CronCheck(TypedDict):
    id: int
    uuid: str
    name: str
    type: str
    description: str | None
    frequency_in_minutes: int | None
    grace_time_in_minutes: int | None
    cron_expression: str | None
    server_timezone: str | None
    ping_url: str
    created_at: str
    latest_result: str | None
    latest_ping_at: str | None
    active_snooze: NotRequired[Snooze | None]


class BrokenLink(TypedDict):
    crawled_url: str
    status_code: int | None
    found_on_url: str
    relative_crawled_url: NotRequired[str]
    relative_found_on_url: NotRequired[str]
    link_text: NotRequired[str]
    internal: NotRequired[bool]


class MixedContent(TypedDict):
    element_name: str
    mixed_content_url: str
    found_on_url: str


class CertificateDetails(TypedDict):
    issuer: str
    valid_from: str
    valid_until: str


class CertificateCheck(TypedDict):
    type: str
    label: str
    passed: bool


class CertificateHealth(TypedDict):
    certificate_details: CertificateDetails
    certificate_checks: list[CertificateCheck]
    certificate_chain_issuers: list[str]


class Domain(TypedDict):
    expires_at: str | None
    registered_at: str | None
    last_changed_at: str | None
    last_updated_in_rdap_db_at: str | None
    domain_statuses: dict[str, bool]
    rdap_domain_response: dict[str, Any]
    created_at: str | None
