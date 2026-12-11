# CLAUDE.md

Guidance for AI assistants working in this repo. See also `README.md` and `overview_architecture.md`.

## What this is

Selenium 4 + pytest + Page Object Model end-to-end suite for https://www.demoblaze.com, run in parallel (pytest-xdist) inside a Docker image with Google Chrome, reported with Allure.

## Commands

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest                        # serial, headless; raw Allure results in allure-results/
pytest -n auto                # parallel
HEADLESS=0 pytest             # watch the browser
allure serve allure-results   # needs Allure CLI + Java
docker compose up --build     # same suite in the pinned-Chrome image
```

## Layout

- `pages/`: `BasePage` plus home, product, cart page objects; Allure `@allure.step` on actions
- `tests/`: `test_product_browsing`, `test_cart`, `test_contact`, `test_purchase_flow`; classes tagged `@allure.feature`
- `conftest.py`: function-scoped `driver` fixture (opens the base URL), xdist worker thread naming
- `utils/screenshot.py`: failure hook (Allure attachment + `screenshots/<test>.png`); `utils/logger.py`: logger factory
- `Dockerfile`, `docker-compose.yml`, `.github/workflows/test.yml`: containerised run and CI

## Conventions

- Fresh browser per test; never share driver state across tests (xdist safety)
- Explicit waits through `BasePage`; no `time.sleep()`. Wait on a concrete condition (staleness, row count, visible class), as the existing page methods do
- Locators are class constants or small static builders in `pages/`; tests contain assertions only
- Add `@allure.title` to tests and `@allure.step` to page actions so reports read well
- Demoblaze quirks are documented in code comments (category race, SweetAlert `.visible`, `#tbodyid` tag differs by page); keep them
- Update `Changelog.md` for notable changes. Do not claim results from runs you did not make
