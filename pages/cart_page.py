import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class CartPage(BasePage):
    ROWS = (By.CSS_SELECTOR, "#tbodyid tr")
    ROW_NAMES = (By.CSS_SELECTOR, "#tbodyid tr td:nth-child(2)")
    ROW_PRICES = (By.CSS_SELECTOR, "#tbodyid tr td:nth-child(3)")
    TOTAL = (By.ID, "totalp")
    PLACE_ORDER = (By.XPATH, "//button[normalize-space()='Place Order']")
    ORDER_MODAL = (By.ID, "orderModal")
    NAME = (By.ID, "name")
    COUNTRY = (By.ID, "country")
    CITY = (By.ID, "city")
    CARD = (By.ID, "card")
    MONTH = (By.ID, "month")
    YEAR = (By.ID, "year")
    PURCHASE = (By.XPATH, "//div[@id='orderModal']//button[normalize-space()='Purchase']")
    SWEET_ALERT = (By.CSS_SELECTOR, ".sweet-alert.showSweetAlert")
    CONFIRMATION_TITLE = (By.CSS_SELECTOR, ".sweet-alert.showSweetAlert h2")
    CONFIRMATION_DETAILS = (By.CSS_SELECTOR, ".sweet-alert.showSweetAlert p.lead")
    # ".visible" is added only after the open animation; clicking OK before that
    # dismisses the dialog without firing the done-callback (no redirect home).
    CONFIRM_OK = (By.CSS_SELECTOR, ".sweet-alert.showSweetAlert.visible button.confirm")

    @staticmethod
    def _delete_link(name):
        # NB: on cart.html #tbodyid is a <tbody> (on index.html it's a <div>)
        return (By.XPATH, f"//*[@id='tbodyid']//tr[td[normalize-space()='{name}']]//a[normalize-space()='Delete']")

    @allure.step("Wait for {count} cart row(s)")
    def wait_for_rows(self, count):
        self.wait.until(lambda d: len(d.find_elements(*self.ROWS)) == count)
        return self

    @allure.step("Read cart item names")
    def item_names(self):
        return [el.text for el in self.find_all(self.ROW_NAMES)]

    @allure.step("Read cart item prices")
    def item_prices(self):
        return [int(el.text) for el in self.find_all(self.ROW_PRICES)]

    @allure.step("Read cart total")
    def total(self):
        self.wait.until(lambda d: d.find_element(*self.TOTAL).text.strip().isdigit())
        return int(self.text_of(self.TOTAL))

    @allure.step("Delete '{name}' from cart")
    def delete_item(self, name):
        before = len(self.find_all(self.ROWS))
        self.click(self._delete_link(name))
        self.wait.until(lambda d: len(d.find_elements(*self.ROWS)) < before)

    @allure.step("Click Place Order")
    def place_order(self):
        self.click(self.PLACE_ORDER)
        self.find(self.ORDER_MODAL)

    def order_modal_visible(self):
        modal = self.driver.find_elements(*self.ORDER_MODAL)
        return bool(modal) and modal[0].is_displayed()

    @allure.step("Fill order form")
    def fill_order_form(self, name="", country="", city="", card="", month="", year=""):
        for locator, value in ((self.NAME, name), (self.COUNTRY, country), (self.CITY, city),
                               (self.CARD, card), (self.MONTH, month), (self.YEAR, year)):
            self.type(locator, value)

    @allure.step("Click Purchase")
    def click_purchase(self):
        self.click(self.PURCHASE)

    @allure.step("Read purchase confirmation title")
    def purchase_confirmation_text(self):
        return self.text_of(self.CONFIRMATION_TITLE)

    @allure.step("Read purchase details")
    def purchase_details_text(self):
        return self.text_of(self.CONFIRMATION_DETAILS)

    @allure.step("Confirm OK on purchase dialog")
    def confirm_ok(self):
        self.click(self.CONFIRM_OK)
        self.wait.until(EC.invisibility_of_element_located(self.SWEET_ALERT))
