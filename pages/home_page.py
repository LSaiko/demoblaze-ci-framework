import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class HomePage(BasePage):
    PRODUCT_LINKS = (By.CSS_SELECTOR, "#tbodyid .card-title a")
    CART_LINK = (By.ID, "cartur")

    @staticmethod
    def _category(name):
        return (By.XPATH, f"//a[@id='itemc' and normalize-space()='{name}']")

    @staticmethod
    def _product(name):
        return (By.XPATH, f"//div[@id='tbodyid']//a[normalize-space()='{name}']")

    @allure.step("Wait for product grid to load")
    def wait_for_products(self):
        self.wait.until(EC.presence_of_element_located(self.PRODUCT_LINKS))
        return self

    @allure.step("Select category '{name}'")
    def select_category(self, name):
        # Let the initial "all products" XHR finish first, otherwise it can
        # overwrite the category result (demoblaze race).
        first = self.wait_for_products().find_all(self.PRODUCT_LINKS)[0]
        self.click(self._category(name))
        self.wait.until(EC.staleness_of(first))
        return self.wait_for_products()

    @allure.step("Read listed product names")
    def product_names(self):
        return [el.text for el in self.find_all(self.PRODUCT_LINKS)]

    @allure.step("Open product '{name}'")
    def open_product(self, name):
        self.click(self._product(name))
        self.wait.until(EC.url_contains("prod.html"))

    @allure.step("Go to cart")
    def go_to_cart(self):
        self.click(self.CART_LINK)
        self.wait.until(EC.url_contains("cart.html"))
