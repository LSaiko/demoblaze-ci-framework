import os
import threading

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from utils.logger import get_logger
from utils.screenshot import pytest_runtest_makereport  # noqa: F401  (registers the failure-screenshot hook)

BASE_URL = "https://www.demoblaze.com"
# Allure's thread label is "<pid>-<thread name>", read once at plugin init; naming the thread
# after the xdist worker (gw0..gwN) makes the report's Timeline lanes readable.
threading.current_thread().name = os.environ.get("PYTEST_XDIST_WORKER", "main")
log = get_logger("conftest")


@pytest.fixture
def driver(request):
    """Function-scoped: every test gets a fresh browser, so xdist workers never share state."""
    opts = Options()
    if os.getenv("HEADLESS", "1") != "0":
        opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1280,900")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    drv = webdriver.Chrome(options=opts)  # selenium-manager resolves chromedriver
    log.info("START %s", request.node.nodeid)
    drv.get(BASE_URL)
    request.node._driver = drv  # for the screenshot hook
    yield drv
    log.info("END %s", request.node.nodeid)
    drv.quit()
