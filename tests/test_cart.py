import allure

from conftest import BASE_URL
from pages.cart_page import CartPage
from pages.home_page import HomePage
from pages.product_page import ProductPage


@allure.step("Add '{name}' to cart from home page")
def add_from_home(driver, name):
    HomePage(driver).wait_for_products().open_product(name)
    product = ProductPage(driver)
    price = product.price()
    assert product.add_to_cart() == "Product added"
    return price


@allure.feature("Cart")
class TestCart:

    @allure.title("Single item shows in cart with its price")
    def test_add_single_item(self, driver):
        price = add_from_home(driver, "Samsung galaxy s6")
        ProductPage(driver).go_to_cart()
        cart = CartPage(driver).wait_for_rows(1)
        assert cart.item_names() == ["Samsung galaxy s6"]
        assert cart.item_prices() == [price]
        assert cart.total() == price

    @allure.title("Two items: total equals sum of prices")
    def test_two_items_total(self, driver):
        p1 = add_from_home(driver, "Samsung galaxy s6")
        driver.get(BASE_URL)
        p2 = add_from_home(driver, "Nokia lumia 1520")
        ProductPage(driver).go_to_cart()
        cart = CartPage(driver).wait_for_rows(2)
        assert sorted(cart.item_names()) == ["Nokia lumia 1520", "Samsung galaxy s6"]
        assert cart.total() == p1 + p2

    @allure.title("Deleting an item removes it from the cart")
    def test_delete_item(self, driver):
        add_from_home(driver, "Samsung galaxy s6")
        driver.get(BASE_URL)
        p2 = add_from_home(driver, "Nokia lumia 1520")
        ProductPage(driver).go_to_cart()
        cart = CartPage(driver).wait_for_rows(2)
        cart.delete_item("Samsung galaxy s6")
        assert cart.item_names() == ["Nokia lumia 1520"]
        assert cart.total() == p2

    @allure.title("Adding the same item twice creates two rows")
    def test_add_same_item_twice(self, driver):
        price = add_from_home(driver, "Samsung galaxy s6")
        assert ProductPage(driver).add_to_cart() == "Product added"
        ProductPage(driver).go_to_cart()
        cart = CartPage(driver).wait_for_rows(2)
        assert cart.item_names() == ["Samsung galaxy s6"] * 2
        assert cart.total() == 2 * price
