import allure
from selenium.webdriver.support import expected_conditions as EC

from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.product_page import ProductPage


@allure.step("Add '{name}' to cart and open the order modal")
def cart_with_item(driver, name):
    HomePage(driver).wait_for_products().open_product(name)
    product = ProductPage(driver)
    price = product.price()
    product.add_to_cart()
    product.go_to_cart()
    cart = CartPage(driver).wait_for_rows(1)
    cart.place_order()
    assert cart.order_modal_visible()
    return cart, price


@allure.feature("Purchase flow")
class TestPurchaseFlow:

    @allure.title("Happy path: full form purchase shows confirmation with amount and name")
    def test_purchase_happy_path(self, driver):
        cart, price = cart_with_item(driver, "Samsung galaxy s6")
        cart.fill_order_form(name="Calvin", country="USA", city="NYC",
                             card="4111111111111111", month="12", year="2030")
        cart.click_purchase()
        assert cart.purchase_confirmation_text() == "Thank you for your purchase!"
        details = cart.purchase_details_text()
        assert f"Amount: {price} USD" in details
        assert "Name: Calvin" in details
        cart.confirm_ok()

    @allure.title("Empty form: Purchase triggers validation alert")
    def test_empty_form_alert(self, driver):
        cart, _ = cart_with_item(driver, "Samsung galaxy s6")
        cart.click_purchase()
        assert cart.alert_text() == "Please fill out Name and Creditcard."
        assert cart.order_modal_visible()

    @allure.title("Partial form (name only, no card) still alerts")
    def test_partial_form_alert(self, driver):
        cart, _ = cart_with_item(driver, "Samsung galaxy s6")
        cart.fill_order_form(name="Calvin")
        cart.click_purchase()
        assert cart.alert_text() == "Please fill out Name and Creditcard."
        assert cart.order_modal_visible()

    @allure.title("OK on confirmation returns to home page")
    def test_confirm_ok_returns_home(self, driver):
        cart, _ = cart_with_item(driver, "Samsung galaxy s6")
        cart.fill_order_form(name="Calvin", card="4111")
        cart.click_purchase()
        cart.purchase_confirmation_text()
        cart.confirm_ok()
        cart.wait.until(EC.url_matches(r"demoblaze\.com/(index\.html)?$"))
        assert HomePage(driver).wait_for_products().product_names()
