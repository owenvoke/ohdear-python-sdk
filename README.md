# Oh Dear Python

[![Latest Version on PyPi][ico-version]][link-pypi]
[![Software License][ico-license]](LICENSE.md)
[![Build Status][ico-github-actions]][link-github-actions]
[![Buy us a tree][ico-treeware-gifting]][link-treeware-gifting]

An SDK to easily work with the [Oh Dear API](https://ohdear.app/docs/integrations/the-oh-dear-api)

## Install

Via Pip

```shell
pip install ohdear-sdk
```

## Usage

The client is async and uses [aiohttp](https://docs.aiohttp.org).

```python
import asyncio

from ohdear import OhDear


async def main() -> None:
    async with OhDear(api_token="your-token") as ohdear:
        monitors = await ohdear.monitors.all()


asyncio.run(main())
```

To reuse an existing `aiohttp.ClientSession` (for example Home Assistant's shared session), pass it in. The client will
not close a session it was given.

```python
ohdear = OhDear(api_token="your-token", session=session)
```

| Available Methods                                    | Description                                                                                                     |
|:-----------------------------------------------------|:----------------------------------------------------------------------------------------------------------------|
| `await ohdear.me()`                                  | Retrieve a `UserInfo` dict with details about the currently authenticated user.                                 |
| `await ohdear.authenticated()`                       | Retrieve a `bool` indicating whether the API token is valid.                                                    |
| `await ohdear.monitors.all()`                        | Retrieve a list of `Monitor` dicts, across all pages. Pass `team_id` to filter by team.                         |
| `await ohdear.monitors.show(123)`                    | Retrieve a `Monitor` dict with details about a monitor and its checks.                                          |
| `await ohdear.monitors.check_summary(123, "uptime")` | Retrieve a `CheckSummary` dict with the result and summary of one check type.                                   |
| `await ohdear.monitors.start_maintenance(123)`       | Start maintenance and retrieve the `MaintenancePeriod` dict. Takes `stop_maintenance_after_seconds` and `name`. |
| `await ohdear.monitors.stop_maintenance(123)`        | Stop the current maintenance period.                                                                            |
| `await ohdear.monitors.maintenance_periods(123)`     | Retrieve a list of `MaintenancePeriod` dicts. Takes `started_at` and `ended_at` datetimes.                      |
| `await ohdear.monitors.uptime(123, start, end)`      | Retrieve a list of `UptimeRecord` dicts between two datetimes. Takes `split` (`hour`, `day` or `month`).        |
| `await ohdear.monitors.downtime(123, start, end)`    | Retrieve a list of `DowntimePeriod` dicts between two datetimes.                                                |
| `await ohdear.checks.enable(123)`                    | Enable a check and retrieve the `Check` dict.                                                                   |
| `await ohdear.checks.disable(123)`                   | Disable a check and retrieve the `Check` dict.                                                                  |
| `await ohdear.checks.request_run(123)`               | Request a new run of a check and retrieve the `Check` dict.                                                     |
| `await ohdear.checks.snooze(123, 10)`                | Snooze a check's notifications for a number of minutes and retrieve the `Check` dict.                           |
| `await ohdear.checks.unsnooze(123)`                  | Unsnooze a check and retrieve the `Check` dict.                                                                 |
| `await ohdear.cron_checks.all(123)`                  | Retrieve a list of a monitor's `CronCheck` dicts.                                                               |
| `await ohdear.cron_checks.snooze(456, 10)`           | Snooze a cron check for a number of minutes and retrieve the `CronCheck` dict.                                  |
| `await ohdear.cron_checks.unsnooze(456)`             | Unsnooze a cron check and retrieve the `CronCheck` dict.                                                        |
| `await ohdear.broken_links.all(123)`                 | Retrieve a list of a monitor's `BrokenLink` dicts.                                                              |
| `await ohdear.mixed_content.all(123)`                | Retrieve a list of a monitor's `MixedContent` dicts.                                                            |
| `await ohdear.certificate_health.show(123)`          | Retrieve a `CertificateHealth` dict with details about a monitor's certificate and its health.                  |
| `await ohdear.domains.show(123)`                     | Retrieve a `Domain` dict with details about a monitor's domain.                                                 |
| `await ohdear.close()`                               | Close the session, if the client created it.                                                                    |

Every method that lists items returns a plain list, fetching every page when the API paginates. Dates are the strings
the API returns, such as `"2019-09-16 07:29:02"`. Methods that filter by date take `datetime` objects; naive ones are
taken to be in UTC.

Errors raise `UnauthorizedException` (401), `NotFoundException` (404), `ValidationException` (422, with the invalid
fields in `errors`), `RateLimitException` (429, with `retry_after` in seconds when the API sends it), or
`OhDearException` for anything else, including network errors, timeouts and responses that are not valid JSON. All of
them extend `OhDearException`, and have the response's HTTP status in `status`, which is `None` when there was no
response.

When upgrading between major versions, see [UPGRADE.md](UPGRADE.md).

## Change log

Please see [GitHub Releases](link-github-releases) for more information on what has changed recently.

## Testing

```shell
hatch shell

hatch run test
```

## Security

If you discover any security related issues, please email security@voke.dev instead of using the issue tracker.

## Credits

- [Owen Voke][link-author]
- [All Contributors][link-contributors]

## License

The MIT License (MIT). Please see [License File](LICENSE.md) for more information.

## Treeware

You're free to use this package, but if it makes it to your production environment you are required to buy the world a tree.

It’s now common knowledge that one of the best tools to tackle the climate crisis and keep our temperatures from rising above 1.5C is to plant trees. If you support this package and contribute to the Treeware forest you’ll be creating employment for local families and restoring wildlife habitats.

You can buy trees [here][link-treeware-gifting].

Read more about Treeware at [treeware.earth][link-treeware].

[ico-version]: https://img.shields.io/pypi/v/ohdear-sdk.svg?style=flat-square
[ico-license]: https://img.shields.io/badge/license-MIT-brightgreen.svg?style=flat-square
[ico-github-actions]: https://img.shields.io/github/actions/workflow/status/owenvoke/ohdear-python-sdk/tests.yml?branch=main&style=flat-square
[ico-treeware-gifting]: https://img.shields.io/badge/Treeware-%F0%9F%8C%B3-lightgreen?style=flat-square

[link-pypi]: https://pypi.org/project/ohdear-sdk
[link-github-actions]: https://github.com/owenvoke/ohdear-python-sdk/actions
[link-github-releases]: https://github.com/owenvoke/ohdear-python-sdk/releases
[link-treeware]: https://treeware.earth
[link-treeware-gifting]: https://ecologi.com/owenvoke?gift-trees
[link-author]: https://github.com/owenvoke
[link-contributors]: https://github.com/owenvoke/ohdear-python-sdk/contributors
