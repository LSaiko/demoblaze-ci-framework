import allure

from pages.home_page import HomePage


@allure.feature("Contact")
class TestContact:

    @allure.title("Contact form: sending a message shows thanks alert and closes modal")
    def test_send_message(self, driver):
        home = HomePage(driver).wait_for_products().open_contact()
        alert = home.send_message("qa@example.com", "Calvin", "Hello from the test suite")
        assert alert == "Thanks for the message!!"
        assert home.contact_modal_closed()
