import allure
import pytest

from pages.home_page import HomePage
from pages.product_page import ProductPage


@allure.feature("Product browsing")
class TestProductBrowsing:

    @allure.title("Home page lists products")
    def test_home_lists_products(self, driver):
        names = HomePage(driver).wait_for_products().product_names()
        assert len(names) > 0
        assert "Samsung galaxy s6" in names

    @allure.title("Category '{category}' filters products")
    @pytest.mark.parametrize("category,expected", [
        ("Phones", "Samsung galaxy s6"),
        ("Laptops", "Sony vaio i5"),
        ("Monitors", "Apple monitor 24"),
    ])
    def test_category_filters_products(self, driver, category, expected):
        names = HomePage(driver).select_category(category).product_names()
        assert expected in names

    @allure.title("Product page shows correct name and price")
    def test_product_page_shows_name_and_price(self, driver):
        HomePage(driver).wait_for_products().open_product("Samsung galaxy s6")
        product = ProductPage(driver)
        assert product.name() == "Samsung galaxy s6"
        assert product.price() == 360
