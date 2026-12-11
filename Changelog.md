# Changelog

Format loosely follows [Keep a Changelog](https://keepachangelog.com/). The repo has a `v1.0.0` release; entries below `[Unreleased]` summarise the README rather than a commit-by-commit history.

## [Unreleased]

### Added
- MIT `LICENSE` (copyright LSaiko, 2026)
- `CLAUDE.md`, `Changelog.md` and `overview_architecture.md` (high / medium / low level documentation)
- README badges (license, Python) and a Documentation section

## [1.0.0]

- Page Object suite for demoblaze.com: product browsing, cart, contact form, purchase flow
- Function-scoped Chrome `driver` fixture; parallel runs with pytest-xdist
- Allure reporting with failure screenshots and URL attachments
- Docker image with pinned Chrome, `docker-compose.yml` with `shm_size: 2gb` and mounted result folders
- GitHub Actions: build image, run tests in Docker, generate and upload the Allure report
