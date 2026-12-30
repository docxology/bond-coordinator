# Changelog

All notable changes to `bond-coordinator` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and
[Calendar Versioning](https://calver.org/).

## [Unreleased]

### Fixed

- Include the integration backlog linked from the vendored `bond-api` README.
  The vendor checker verifies `TODO.md` against the same upstream pin (#33).
- Unknown slugs now produce a concise error from `advance_mission.py` without
  creating or changing the ledger.

## [2026.12.29] (planned)

### Changed

- Use calendar versions in the form `YYYY.MM.DD`. Earlier release identifiers remain unchanged.

## [0.1.0] - 2026-12-26

### Added

- Docxology public-repository standard surfaces: `docs/`, `docs/manuscript/`,
  `docs/api/`, `docs/guides/`, verification notes, citation metadata, tests/CI
  baseline, and version alignment.
