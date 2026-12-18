from datetime import datetime
from pathlib import Path
import logging
import pytest
import allure
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions


def pytest_addoption(parser):
    parser.addoption("--browser", default="chrome", help="Browser to run tests (chrome or firefox)")
    parser.addoption("--url", default="http://10.212.41.182:8081", help="Base URL of the PrestaShop store")


@pytest.fixture(scope="session")
def base_url(request) -> str:
    return request.config.getoption("url").rstrip("/")


@pytest.fixture
def browser(request):
    browser_name = request.config.getoption("browser")

    if browser_name == "chrome":
        options = ChromeOptions()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--window-size=1920,1080")
        b_driver = webdriver.Chrome(options=options)

    elif browser_name == "firefox":
        options = FirefoxOptions()
        options.add_argument("--headless")
        options.add_argument("--width=1920")
        options.add_argument("--height=1080")
        options.binary_location = "/snap/firefox/current/usr/lib/firefox/firefox"
        b_driver = webdriver.Firefox(options=options)

    else:
        raise ValueError(f"Unsupported browser: {browser_name}. Use 'chrome' or 'firefox'.")

    yield b_driver
    b_driver.quit()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()

    if rep.when in ("setup", "call") and rep.failed:
        driver = item.funcargs.get("browser")
        if driver:
            screenshots_dir = Path("screenshots")
            screenshots_dir.mkdir(exist_ok=True)

            timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            safe_test_name = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in item.name)
            file_path = screenshots_dir / f"{safe_test_name}_{timestamp}.png"

            png_bytes = driver.get_screenshot_as_png()
            file_path.write_bytes(png_bytes)

            allure.attach(
                png_bytes,
                name=f"Скриншот при падении ({safe_test_name})",
                attachment_type=allure.attachment_type.PNG,
            )
            logging.getLogger("pytest").error(f"Тест упал. Скриншот сохранен: {file_path}")