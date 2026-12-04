# Changelog

All notable changes to this project are documented in this file. The format is
based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Dates are
from the upload to PyPI. Numbers like #5 refer to issues on GitHub.

## [Unreleased]

### Fixed

- The package includes the BSD license text, and the README no longer says the
  license is GPL.

## [0.4.0] - 2026-12-04

### Added

- Trial and event lists can be streamed as newline-delimited JSON: send
  `Accept: application/x-ndjson` or add `format=ndjson` to the query. Other
  requests still get paginated JSON.
- `page_size` query parameter, up to 10000.
- Support for Django 6.0 and 6.1.

### Changed

- Exact-match `data__` filters match JSON booleans, numbers, and `null`
  (e.g. `data__correct=true`, `data__trial=3`). Before, they only matched
  strings.
- Requires Python 3.11+, djangorestframework 3.18+, and django-filter 25.1+.
  Dependencies have upper version bounds.

### Removed

- Support for Python 3.10.

### Fixed

- Migrations on SQLite no longer need psycopg. PostgreSQL databases are
  unaffected.

### Deployment notes

- No new migrations.
- A streaming response keeps a worker busy until it finishes: check the WSGI
  server's timeout (e.g. gunicorn `--timeout`). Behind pgbouncer in transaction
  pooling mode, set `DISABLE_SERVER_SIDE_CURSORS = True`.

## 0.3.11 - 2025-10-24

### Changed

- Requires Django 5.2.

## 0.3.10 - 2024-04-02

### Added

- Trials include their `id`.

## 0.3.9 - 2023-12-01

### Added

- `Link` headers on the API root and on trials and events, for API discovery.
- `merge_subjects` management command.

### Changed

- Trial and event lists are paginated by time, newest first, using cursors.
- Controller and subject lists show only names; details are on each record's
  page.
- Name filters match the whole name, ignoring case, instead of any part of it.
- New database indexes and fewer queries make common requests much faster.
- API version 1.1.

## 0.3.8 - 2023-02-09

### Fixed

- Filters on trial and event lists were ignored (#5).

## 0.3.7 - 2023-01-25

### Changed

- Support for Django 4.0 and later.

## 0.3.6 - 2022-03-01

### Removed

- The `datetime` filter and the `no_page` option. All lists are paginated.

## 0.3.5 - 2022-02-10

### Added

- `date` and `datetime` range filters for trials and events.

## 0.3.4 - 2022-02-09

First release on PyPI.

### Added

- `nocomment` filter for trials (#1) and `no_page` option to skip pagination
  (#2).
- `import_trials` management command, and a count of each subject's trials
  today.

### Changed

- Support for Django 3.2. Python 2 is no longer supported.

[Unreleased]: https://github.com/melizalab/django-decide-host/compare/v0.4.0...HEAD
[0.4.0]: https://github.com/melizalab/django-decide-host/compare/v0.3.11...v0.4.0
