import os

import allure
import pytest

from utils.logger import get_logger

log = get_logger(__name__)
SCREENSHOT_DIR = "screenshots"


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """On test-body failure, attach a screenshot + current URL to Allure and save the PNG to disk."""
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return
    drv = getattr(item, "_driver", None)
    if drv is None:
        return
    try:
        png = drv.get_screenshot_as_png()
        allure.attach(png, name=f"{item.name}-failure", attachment_type=allure.attachment_type.PNG)
        allure.attach(drv.current_url, name=f"{item.name}-url", attachment_type=allure.attachment_type.TEXT)
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        path = os.path.join(SCREENSHOT_DIR, f"{item.name}.png")
        with open(path, "wb") as f:
            f.write(png)
        log.info("Failure screenshot saved to %s", path)
    except Exception as exc:  # a dead driver must never mask the real test failure
        log.warning("Could not capture failure screenshot for %s: %s", item.name, exc)
