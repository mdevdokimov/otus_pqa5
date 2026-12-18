import allure
from selenium.webdriver.common.by import By
from pages.base_page import BasePage


class HeaderPage(BasePage):

    CURRENCY_BUTTON = (By.XPATH, "//*[contains(@id, '_desktop_currency_selector')]//button")
    SIGN_IN_LINK = (By.CSS_SELECTOR, "#_desktop_user_info .user-info a:not(.logout)")
    SIGN_OUT_LINK = (By.CSS_SELECTOR, "#_desktop_user_info a.logout")
    USER_NAME_LINK = (By.CSS_SELECTOR, "#_desktop_user_info a.account span")

    @allure.step("Переключить валюту на '{target_currency}'")
    def set_currency(self, target_currency):
        self.logger.info(f"Переключение валюты на '{target_currency}'")
        self.click(self.CURRENCY_BUTTON)

        TARGET_CURRENCY = (
            By.XPATH, 
            f"//*[contains(@id, '_desktop_currency_selector')]//ul[contains(@class, 'dropdown-menu')]//a[contains(text(), '{target_currency}')]"
        )

        self.click(TARGET_CURRENCY)

    def get_currency_name(self):
        curr = self.find(self.CURRENCY_BUTTON).text.strip()
        return "USD" if "USD" in curr else "EUR"
    
    def get_currency_symbol(self):
        curr_name = self.get_currency_name()
        return "€" if curr_name == "EUR" else "$"

    def get_logged_user_name(self) -> str:
        name = self.find(self.USER_NAME_LINK).text.strip()
        self.logger.info(f"Текущий пользователь в шапке: '{name}'")
        return name

    @allure.step("Проверить, что пользователь '{expected_full_name}' авторизован")
    def is_user_logged_in(self, expected_full_name: str) -> bool:
        self.logger.info(f"Проверка авторизации пользователя '{expected_full_name}'")
        has_sign_out = self.is_visible(self.SIGN_OUT_LINK)
        actual_name = self.get_logged_user_name()
        return has_sign_out and (expected_full_name in actual_name)

    @allure.step("Выйти из аккаунта покупателя")
    def logout(self):
        self.logger.info("Выход из аккаунта пользователя")
        self.click(self.SIGN_OUT_LINK)
    
