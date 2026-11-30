from pathlib import Path
import time
import pytest
from pages.administration_page import AdminPage
from pages.main_page import MainPage

SHOP_URL = "http://10.212.41.182:8081"
ADMIN_URL = f"{SHOP_URL}/administration"

@pytest.fixture
def logged_admin(browser, base_url):
    admin_url = f"{base_url}/administration"
    browser.get(admin_url)
    admin_page = AdminPage(browser)
    admin_page.login()
    yield admin_page
    if "/administration" not in browser.current_url:
        browser.get(admin_url)
    admin_page.logout()


@pytest.fixture(scope="module")
def product_data():
    unique_id = int(time.time())
    image_path = Path(__file__).parent / "test.webp"

    return {
        # Короткое название (до 25 символов), чтобы оно не обрезалось многоточием на карточке витрины
        "name": f"Test Mug {unique_id}",
        "summary": "Short summary for automated test product.",
        "description": "Full detailed description for automated test product in PrestaShop 8.2.",
        "price": "25.50",
        "stocks": "10",
        "image_path": str(image_path.resolve()),
    }

@pytest.fixture
def logged_admin(browser):
    browser.get(ADMIN_URL)
    admin_page = AdminPage(browser)
    admin_page.login()
    yield admin_page
    # Перед выходом возвращаемся в админку на случай, если тест открывал витрину магазина
    if "/administration" not in browser.current_url:
        browser.get(ADMIN_URL)
    admin_page.logout()


def test_add_new_product(browser, base_url, logged_admin, product_data):
    logged_admin.add_new_product(
        name=product_data["name"],
        description=product_data["description"],
        summary=product_data["summary"],
        price=product_data["price"],
        stocks=product_data["stocks"],
        image_path=product_data["image_path"],
    )

    assert logged_admin.is_product_present(product_data["name"]), (
        f"Товар '{product_data['name']}' не отображается в каталоге админки"
    )

    # Переходим на главную страницу магазина и проверяем блок New products
    browser.get(base_url)
    main_page = MainPage(browser)

    assert main_page.is_product_in_new_products(product_data["name"]), (
        f"Товар '{product_data['name']}' не появился в блоке New products на главной странице"
    )

def test_del_product(browser, base_url, logged_admin, product_data):
    logged_admin.del_new_product(product_data["name"])

    assert not logged_admin.is_product_present(product_data["name"]), (
        f"Товар '{product_data['name']}' остался в списке админки после удаления"
    )

    browser.get(base_url)
    main_page = MainPage(browser)

    assert not main_page.is_product_in_new_products(product_data["name"]), (
        f"Удаленный товар '{product_data['name']}' все еще отображается в блоке New products на главной странице"
    )