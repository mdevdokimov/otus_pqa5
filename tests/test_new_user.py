import time
import allure
import pytest
from pages.header_page import HeaderPage
from pages.registration_page import RegPage


@pytest.fixture
def user_data():
    unique_id = int(time.time())
    return {
        "first_name": "Ivan",
        "last_name": "Petrov",
        "email": f"ivan_{unique_id}@test.com",
        "password": "StrongPassword123!",
        "birthday": "11/11/2011",
        "gender": "Mr"
    }

@allure.feature("Пользователи")
@allure.story("Регистрация и выход")
@allure.title("Регистрация нового покупателя и проверка авторизации")
def test_new_user(browser, base_url, user_data):
    with allure.step("Открыть страницу регистрации"):
        browser.get(f"{base_url}/registration")

    reg_page = RegPage(browser)
    header_page = HeaderPage(browser)

    reg_page.new_customer(
        first_name=user_data["first_name"],
        last_name=user_data["last_name"],
        email=user_data["email"],
        password=user_data["password"],
        birthday=user_data["birthday"],
        gender=user_data["gender"]
    )

    expected_name = f"{user_data['first_name']} {user_data['last_name']}"

    # print(expected_name)
    # print(header_page.get_logged_user_name())
    assert header_page.is_user_logged_in(expected_name), (
        f"Пользователь {expected_name} не авторизован после регистрации"
    )

    header_page.logout()
    assert header_page.is_visible(header_page.SIGN_IN_LINK), (
        "Кнопка Sign In не появилась после выхода из аккаунта"
    )
