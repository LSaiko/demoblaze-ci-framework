# demoblaze-ci-framework

[![E2E Tests](https://github.com/LSaiko/demoblaze-ci-framework/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/LSaiko/demoblaze-ci-framework/actions/workflows/test.yml)

## Overview

End-to-end tests for [demoblaze.com](https://www.demoblaze.com) written in Python with Selenium 4, pytest and the Page Object Model. Tests run in parallel via pytest-xdist, inside a Docker image with a pinned Chrome, and produce an Allure report on every push to `main`.

```
demoblaze-ci-framework/
├── pages/
│   ├── base_page.py
│   ├── home_page.py
│   ├── product_page.py
│   └── cart_page.py
├── tests/
│   ├── test_product_browsing.py
│   ├── test_cart.py
│   └── test_purchase_flow.py
├── utils/
│   ├── logger.py
│   └── screenshot.py
├── conftest.py
├── pytest.ini
├── Dockerfile
├── docker-compose.yml
└── .github/workflows/test.yml
```

## Architecture Decisions

### Why parallel execution

The `driver` fixture in `conftest.py` is function-scoped: every test gets its own Chrome, which it quits at teardown. That means zero shared state across xdist workers, so `pytest -n auto` is safe by construction rather than by careful test ordering. A browser-per-test costs a couple of seconds of startup each, but the suite is small and I/O-bound on demoblaze, so the win from running N tests at once dwarfs it.

### Why Docker

Selenium's `selenium-manager` fetches a chromedriver that matches whatever Chrome it finds. Chrome itself is what drifts: a laptop auto-updates, a CI runner ships a different build. The Dockerfile installs `google-chrome-stable` from Google's apt repo, so local and CI runs use the same Chrome and the same driver. `shm_size: 2gb` in `docker-compose.yml` stops headless Chrome crashing on the default 64 MB `/dev/shm`. `allure-results/` and `screenshots/` are volume-mounted, so results land on the host.

### Why Allure over plain pytest-html

pytest-html gives one flat table per run. Allure gives:

- per-step timelines and durations for each test
- attachments: the `pytest_runtest_makereport` hook in `utils/screenshot.py` saves a screenshot on failure and attaches it to the failing test
- history and retries across runs, plus flaky-test detection
- categorization of failures (product defect vs test defect vs broken environment)

Tradeoff: rendering the report needs Java and the Allure CLI, whereas pytest-html is a single HTML file. `pytest.ini` writes raw results to `allure-results/` (`--alluredir`, cleaned on each run); rendering is a separate step, done locally with `allure serve` and in CI with `allure generate`.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Chrome must be installed. chromedriver is not needed; selenium-manager downloads it on first run.

To view reports locally, install the Allure CLI (`npm i -g allure-commandline`, requires Java 8+).

## Running Locally

```bash
pytest                    # serial, headless
pytest -n auto            # parallel, one worker per CPU core
HEADLESS=0 pytest         # watch the browser (PowerShell: $env:HEADLESS="0"; pytest)
allure serve allure-results
```

Or in Docker, which needs nothing but Docker installed:

```bash
docker compose up --build
allure serve allure-results     # results are volume-mounted back to the host
```

## Running in CI

`.github/workflows/test.yml` runs on every push to `main` and on manual dispatch:

1. `docker compose build`
2. `docker compose run --rm tests` with `continue-on-error: true`, so a red suite still reaches the reporting steps
3. `allure generate allure-results -o allure-report --clean` via the npm-installed CLI
4. Upload `allure-results` and `allure-report` as artifacts (14-day retention)
5. Fail the job if the test step's outcome was `failure`

Download the `allure-report` artifact from the run summary and open `index.html` (serve it over HTTP, e.g. `python -m http.server`, since the report loads JSON via fetch).

## Sample Report

![Allure report](docs/allure-report.png)

To regenerate: run the suite, then `allure generate allure-results -o allure-report --clean`, open the report and screenshot the Overview page to `docs/allure-report.png`.
