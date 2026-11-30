import pytest
from pages.header_page import HeaderPage
from pages.main_page import MainPage

URL = "http://10.212.41.182:8081"

@pytest.mark.parametrize(
    ("cur_name", "cur_symbol"),
    [
        pytest.param("EUR", "€"),
        pytest.param("USD", "$")
    ]
)
def test_change_currency(browser, cur_name, cur_symbol):
    browser.get(URL)
    header_page = HeaderPage(browser)
    main_page = MainPage(browser)

    header_page.set_currency(cur_name)

    assert cur_symbol in main_page.get_currency(), (
        f"Валюта не сменилась на {cur_name}"
    )
