# Upgrade Guide

## From 2.x to 3.0

The client is now async and uses `aiohttp` instead of `requests`.

- Every request method is now a coroutine, so `ohdear.monitors.all()` becomes `await ohdear.monitors.all()`, and the
  same for every other method, including `me()`, `authenticated()`, `get()`, `post()`, `put()`, `delete()` and
  `get_all()`
- Use the client as an async context manager (`async with OhDear(api_token) as ohdear:`), or call `await ohdear.close()`
  when you're done, so the session it creates is closed
- You can pass your own `aiohttp.ClientSession` with `OhDear(api_token, session=session)`. The client never closes a
  session it was given
- Network errors and timeouts are now raised as `OhDearException` instead of `requests` exceptions, and so is a
  successful response that isn't valid JSON
- Synchronous code can call the client with `asyncio.run(...)`
- Optional arguments are now keyword-only: `OhDear(api_token, base_uri=..., timeout=..., session=...)`,
  `monitors.all(team_id=...)`, `monitors.start_maintenance(123, stop_maintenance_after_seconds=..., name=...)`,
  `monitors.maintenance_periods(123, started_at=..., ended_at=...)` and `monitors.uptime(123, start, end, split=...)`
- `OhDearException`, and so every exception the client raises, now extends `Exception` instead of `RuntimeError`, so
  `except RuntimeError` no longer catches it: catch `OhDearException` instead
- `TIMEOUT` and `API_BASE_URI` can now be imported from `ohdear` directly

## From 0.x to 2.0

Version 1.0.0 was yanked, so this covers upgrading from 0.x.

- `sites` is replaced by `monitors`: `sites.all()` becomes `monitors.all()`, and `sites.show()` becomes `monitors.show()`
- Lists are returned directly instead of in a `{"data": [...]}` dict
- `broken_links.show()` becomes `broken_links.all()`, `mixed_contents.show()` becomes `mixed_content.all()`, and
  `cron_checks.show()` becomes `cron_checks.all()`
- `certificates.show()` becomes `certificate_health.show()`, and `domain_monitoring.domain()` becomes `domains.show()`
- `checks.enable()` and `checks.disable()` return the `Check` dict instead of a `bool`
- Dates in the types are typed as `str`, which is what the API returns, instead of `datetime`
