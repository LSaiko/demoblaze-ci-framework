import re

import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC

from pages.base_page import BasePage


class ProductPage(BasePage):
    NAME = (By.CSS_SELECTOR, "h2.name")
    PRICE = (By.CSS_SELECTOR, "h3.price-container")
    ADD_TO_CART = (By.XPATH, "//a[normalize-space()='Add to cart']")
    CART_LINK = (By.ID, "cartur")

    @allure.step("Read product name")
    def name(self):
        return self.text_of(self.NAME)

    @allure.step("Read product price")
    def price(self):
        # "$360 *includes tax" -> 360
        return int(re.search(r"\d+", self.text_of(self.PRICE)).group())

    @allure.step("Add product to cart")
    def add_to_cart(self):
        self.click(self.ADD_TO_CART)
        return self.alert_text(accept=True)

    @allure.step("Go to cart")
    def go_to_cart(self):
        self.click(self.CART_LINK)
        self.wait.until(EC.url_contains("cart.html"))
