import allure
from selenium.webdriver.common.by import By
from pages.base_page import BasePage
from selenium.webdriver.support import expected_conditions as EC


class RegPage(BasePage):

    SOCIAL_TITLE_MR = (By.CSS_SELECTOR, "input[name='id_gender'][value='1']")
    SOCIAL_TITLE_MRS = (By.CSS_SELECTOR, "input[name='id_gender'][value='2']")
    FIRST_NAME = (By.ID, "field-firstname")
    LAST_NAME = (By.ID, "field-lastname")
    EMAIL = (By.ID, "field-email")
    PASSWD = (By.ID, "field-password")
    BIRTH_DAY = (By.ID, "field-birthday")
    OFFERS = (By.NAME, "optin")
    TERMS = (By.NAME, "psgdpr")
    NEWS_LETTER = (By.NAME, "newsletter")
    PRIVACY = (By.NAME, "customer_privacy")
    SAVE_BUT = (By.CSS_SELECTOR, "#customer-form > footer > button")

    # ted@dd.com
    # dsfkJd @34j
    # 11/11/2011

    def _select_hidden_input(self, locator):
        element = self.wait.until(EC.presence_of_element_located(locator))
        if not element.is_selected():
            self.driver.execute_script("arguments[0].click();", element)

    @allure.step("Зарегистрировать нового покупателя: {first_name} {last_name} ({email})")
    def new_customer(
        self,
        first_name,
        last_name,
        email,
        password,
        birthday: str = "11/11/2000",
        gender: str = "Mr",
        receive_offers: bool = True,
        newsletter: bool = True
    ):
        self.logger.info(f"Регистрация нового покупателя: {first_name} {last_name} ({email})")
        gender_locator = self.SOCIAL_TITLE_MR if gender == "Mr" else self.SOCIAL_TITLE_MRS
        self._select_hidden_input(gender_locator)

        self.fill(self.FIRST_NAME, first_name)
        self.fill(self.LAST_NAME, last_name)
        self.fill(self.EMAIL, email)
        self.fill(self.PASSWD, password)
        self.fill(self.BIRTH_DAY, birthday)

        if receive_offers:
            self._select_hidden_input(self.OFFERS)
        if newsletter:
            self._select_hidden_input(self.NEWS_LETTER)

        self._select_hidden_input(self.TERMS)
        self._select_hidden_input(self.PRIVACY)

        self.click(self.SAVE_BUT)
        self.logger.info("Форма регистрации отправлена")

