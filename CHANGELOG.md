# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-04-17

### Added
- Initial public release of Dehkhoda Dictionary for macOS.
- Python converter (`generate_xml.py`) that turns the SQLite source database
  into Apple Dictionary XML, grouping duplicate headwords and splitting `||`
  senses.
- Full RTL stylesheet with light and dark mode support.
- Front matter with the abbreviation table (Persian + English).
- Makefile targets: `xml`, `build`, `install`, `clean`.
- Pre-built `.dictionary` bundle distributed as a `.dmg` via GitHub Releases.
- `database.db` distributed as a GitHub release asset under MIT.
