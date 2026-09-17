from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

from utils.logger import get_logger

log = get_logger("pages")


class BasePage:
    def __init__(self, driver, timeout=15):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def find(self, locator):
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        self.wait.until(EC.presence_of_element_located(locator))
        return self.driver.find_elements(*locator)

    def click(self, locator):
        log.info("click %s", locator)
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text):
        log.info("type %r into %s", text, locator)
        el = self.find(locator)
        el.clear()
        el.send_keys(text)

    def text_of(self, locator):
        return self.find(locator).text

    def alert_text(self, accept=True):
        alert = self.wait.until(EC.alert_is_present())
        text = alert.text
        log.info("alert: %s", text)
        if accept:
            alert.accept()
        return text
