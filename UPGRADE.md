# Upgrade Guide

## From 0.x to 2.0

Version 1.0.0 was yanked, so this covers upgrading from 0.x.

- `sites` is replaced by `monitors`: `sites.all()` becomes `monitors.all()`, and `sites.show()` becomes `monitors.show()`
- Lists are returned directly instead of in a `{"data": [...]}` dict
- `broken_links.show()` becomes `broken_links.all()`, `mixed_contents.show()` becomes `mixed_content.all()`, and
  `cron_checks.show()` becomes `cron_checks.all()`
- `certificates.show()` becomes `certificate_health.show()`, and `domain_monitoring.domain()` becomes `domains.show()`
- `checks.enable()` and `checks.disable()` return the `Check` dict instead of a `bool`
- Dates in the types are typed as `str`, which is what the API returns, instead of `datetime`
