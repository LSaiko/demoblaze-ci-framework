# Overview and architecture

Three tiers: **High** (why and what), **Medium** (layout and how to run), **Low** (file and function notes).

---

## HIGH LEVEL

### Purpose

A containerised, parallel UI test framework for the public demo store demoblaze.com, built to show reproducible CI runs (pinned Chrome in Docker) and rich reporting (Allure).

### What is tested

- **Product browsing**: home page lists products, category filters, product page name and price
- **Cart**: single item with price, total equals sum, delete item, same item twice gives two rows
- **Contact**: sending a message shows the thank-you alert and closes the modal
- **Purchase flow**: full form purchase confirmation (amount and name), empty form and partial form validation alerts, OK returns to the home page

### System under test

https://www.demoblaze.com, a public demo shop with a jQuery front end. Behaviour is driven by XHR calls and modals (Bootstrap and SweetAlert), which shapes the wait strategy.

### Fit in a QA strategy

End-to-end regression layer for core shopper journeys. Parallel execution keeps feedback fast; Allure gives triage-friendly output (steps, screenshots, per-feature grouping).

### CI flow

`.github/workflows/test.yml` ("E2E Tests"): push to `main` and manual dispatch.

```
docker compose build
 -> docker compose run --rm tests   (continue-on-error so reporting always runs)
 -> npm i -g allure-commandline; allure generate allure-results -o allure-report --clean
 -> upload allure-results and allure-report artifacts (14 days)
 -> fail the job if the test step failed
```

### Key design decisions

- **Browser per test** so `pytest -n auto` is safe by construction
- **Docker with `google-chrome-stable`** so local and CI use the same Chrome; chromedriver comes from selenium-manager at runtime
- **Allure over a flat HTML report** for steps, attachments, history and categorisation, at the cost of needing the Allure CLI and Java to render
- **Report even on failure**: tests run with `continue-on-error`, the job fails afterwards

---

## MEDIUM LEVEL

### Module map

| Path | Role |
|---|---|
| `pages/base_page.py` | `find`, `find_all`, `click`, `type`, `text_of`, `alert_text`; logs actions |
| `pages/home_page.py` | product grid, categories, contact modal |
| `pages/product_page.py` | product details, add to cart, go to cart |
| `pages/cart_page.py` | cart rows, total, delete, order modal and confirmation |
| `tests/*.py` | four test modules |
| `conftest.py` | `driver` fixture |
| `utils/screenshot.py` | failure screenshot hook |
| `utils/logger.py` | logger factory |
| `pytest.ini` | Allure dir, log format, `-ra` |
| `Dockerfile`, `docker-compose.yml`, `.dockerignore` | containerised run |

### Data and fixture flow

1. `driver` builds Chrome options (headless unless `HEADLESS=0`, 1280x900, `--no-sandbox`, `--disable-dev-shm-usage`), starts Chrome, opens the base URL, registers itself for the screenshot hook, quits at teardown
2. Tests build page objects and drive flows; test data (product names, form values) is inline in the tests
3. The thread is renamed after the xdist worker (`gw0`...) so Allure's Timeline lanes are readable

### Running locally

Python venv, `pip install -r requirements.txt`, Chrome installed (see `CLAUDE.md` for commands). Docker alternative: `docker compose up --build`.

### Running in CI

As described above; the test step runs inside the compose service `tests` (`pytest -n auto`).

### Reporting

- Raw results in `allure-results/` (`--alluredir`, `--clean-alluredir`); render with `allure serve` or `allure generate`
- On failure: screenshot and URL attached to Allure, PNG saved under `screenshots/`
- CI artifacts: `allure-results`, `allure-report`; a sample is in `docs/allure-report.png`

---

## LOW LEVEL

### `conftest.py`

- `BASE_URL = "https://www.demoblaze.com"`
- `driver(request)`: logs START/END with the node id; `request.node._driver` is what the hook reads
- `HEADLESS` env var: any value except `0` is headless

### `utils/screenshot.py`

- `pytest_runtest_makereport` hookwrapper, imported into `conftest.py` to register it
- Acts only on a failed call phase with a driver present; attaches PNG and URL to Allure, writes `screenshots/<item.name>.png`; any exception is logged and swallowed so it never masks the real failure

### `pages/base_page.py`

- `BasePage(driver, timeout=15)` with one `WebDriverWait`
- `click` waits for `element_to_be_clickable`; `alert_text(accept=True)` waits for an alert and returns its text

### Page object notes

- `HomePage.select_category`: waits for the initial product XHR, clicks the category, then waits for the first old element to go stale, to avoid demoblaze's race where the "all products" response overwrites the category result
- `HomePage._category` / `_product`: XPath builders using `normalize-space()`
- `ProductPage.price`: extracts the integer from text like "$360 *includes tax"
- `ProductPage.add_to_cart`: clicks and returns the alert text (accepting it)
- `CartPage.wait_for_rows(count)`, `delete_item` (waits for the row count to drop), `total` (waits for numeric text)
- `CartPage.CONFIRM_OK` requires the `.visible` class: clicking OK before the SweetAlert animation finishes dismisses it without the redirect
- `CartPage._delete_link`: on cart.html `#tbodyid` is a `<tbody>`, on index.html a `<div>`, so the XPath uses `*`

### Waits

Explicit `WebDriverWait` (15 s) everywhere, with custom conditions (staleness, row counts, visibility class). No implicit waits or sleeps. No retries or reruns are configured.

### Environment variables

| Variable | Default | Effect |
|---|---|---|
| `HEADLESS` | `1` | `0` shows the browser |
| `PYTEST_XDIST_WORKER` | set by xdist | used to name the thread for Allure |
| `PYTHONUNBUFFERED` | `1` in Docker | unbuffered logs |

### Extension points

- New page: subclass `BasePage`; decorate actions with `@allure.step`
- New test module: add `@allure.feature` class and titled tests
- Retries or history: add `pytest-rerunfailures` or persist Allure history between runs (not currently set up)
