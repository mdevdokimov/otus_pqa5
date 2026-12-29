from datetime import datetime
from pathlib import Path
import logging
import os
import pytest
import allure
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions


def pytest_addoption(parser):
    parser.addoption(
        "--browser",
        default="chrome",
        help="Browser to run tests (chrome or firefox)",
    )
    parser.addoption(
        "--url",
        default="http://prestashop",
        help="Base URL of the PrestaShop store",
    )
    parser.addoption(
        "--selenoid",
        default="http://nginx/wd/hub",
        help="Selenoid/GGR hub URL or 'local' for local browser execution",
    )


@pytest.fixture(scope="session")
def base_url(request) -> str:
    return request.config.getoption("url").rstrip("/")


@pytest.fixture
def browser(request):
    browser_name = request.config.getoption("browser")
    selenoid_url = request.config.getoption("selenoid")
    is_local = selenoid_url.lower() == "local"

    if browser_name == "chrome":
        options = ChromeOptions()
        if is_local:
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--window-size=1920,1080")
            b_driver = webdriver.Chrome(options=options)
        else:
            options.browser_version = "128.0"
            options.add_argument("--window-size=1920,1080")

    elif browser_name == "firefox":
        options = FirefoxOptions()
        if is_local:
            options.add_argument("--headless")
            options.add_argument("--width=1920")
            options.add_argument("--height=1080")
            snap_firefox = "/snap/firefox/current/usr/lib/firefox/firefox"
            if os.path.exists(snap_firefox):
                options.binary_location = snap_firefox
            b_driver = webdriver.Firefox(options=options)
        else:
            options.browser_version = "125.0"
            options.add_argument("--width=1920")
            options.add_argument("--height=1080")

    else:
        raise ValueError(f"Unsupported browser: {browser_name}. Use 'chrome' or 'firefox'.")

    if not is_local:
        options.set_capability(
            "selenoid:options",
            {
                "name": request.node.name,
                "enableVNC": True,
                "enableVideo": False,
            },
        )
        b_driver = webdriver.Remote(
            command_executor=selenoid_url,
            options=options,
        )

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
