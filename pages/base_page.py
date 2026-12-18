import logging
from abc import ABC, abstractmethod
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait


class BasePage(ABC):
    TIMEOUT = 15

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, self.TIMEOUT)
        self.logger = logging.getLogger(self.__class__.__name__)

    def find(self, locator):
        self.logger.debug(f"Поиск видимого элемента: {locator}")
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        self.logger.debug(f"Поиск списка элементов: {locator}")
        return self.wait.until(EC.presence_of_all_elements_located(locator))

    def click(self, locator):
        self.logger.info(f"Клик по элементу: {locator}")
        element = self.wait.until(EC.element_to_be_clickable(locator))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", element)
        element.click()

    def fill(self, locator, text):
        self.logger.info(f"Ввод текста '{text}' в поле: {locator}")
        field = self.find(locator)
        field.clear()
        field.send_keys(text)

    def is_visible(self, locator, timeout: int = 3) -> bool:
        self.logger.debug(f"Проверка видимости элемента {locator} (таймаут {timeout}с)")
        try:
            WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def __getattr__(self, item):
        return getattr(self.driver, item)
