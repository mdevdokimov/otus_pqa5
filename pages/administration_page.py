import os
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from pages.base_page import BasePage


class AdminPage(BasePage):
    ADM_LOGIN = "admin@example.com"
    ADM_PASS = "Admin123!"

    # Авторизация и шапка
    EMAIL_INPUT = (By.ID, "email")
    PASSWD_INPUT = (By.ID, "passwd")
    SUBMIT_LOGIN_BTN = (By.ID, "submit_login")
    EMPLOYEE_AVATAR = (By.CSS_SELECTOR, "#employee_infos a.employee_name, .employee-dropdown .person")
    LOGOUT_LINK = (By.ID, "header_logout")

    # Навигация и создание товара
    QUICK_ACCESS_BTN = (By.ID, "quick_select")
    QUICK_NEW_PRODUCT_LINK = (By.CSS_SELECTOR, "#header_quick a.new-product-button")
    CATALOG_MENU = (By.CSS_SELECTOR, "#subtab-AdminCatalog > a")
    PRODUCTS_SUBMENU = (By.CSS_SELECTOR, "#subtab-AdminProducts > a")
    CREATE_PRODUCT_IFRAME = (By.CSS_SELECTOR, "iframe[src*='products-v2/create']")
    MODAL_CREATE_PRODUCT_BTN = (By.ID, "create_product_create")

    # Карточка товара
    PRODUCT_NAME_INPUT = (By.ID, "product_header_name_1")
    ONLINE_RADIO = (By.ID, "product_header_active_1")
    SUMMARY_IFRAME = (By.ID, "product_description_description_short_1_ifr")
    DESCRIPTION_IFRAME = (By.ID, "product_description_description_1_ifr")
    TINYMCE_BODY = (By.ID, "tinymce")
    IMAGE_FILE_INPUT = (By.CSS_SELECTOR, "#product-images-dropzone input[type='file'], input.dz-hidden-input[type='file']")
    UPLOADED_IMAGE_PREVIEW = (By.CSS_SELECTOR, "#product-images-dropzone .dz-image-preview.dz-complete, .product-image-preview")
    STOCK_TAB = (By.CSS_SELECTOR, "#product_stock-tab-nav a")
    QUANTITY_INPUT = (By.ID, "product_stock_quantities_delta_quantity_delta")
    PRICING_TAB = (By.CSS_SELECTOR, "#product_pricing-tab-nav a")
    PRICE_EXCL_TAX_INPUT = (By.ID, "product_pricing_retail_price_price_tax_excluded")
    SAVE_PRODUCT_BTN = (By.ID, "product_footer_save")

    # Таблица каталога
    FILTER_NAME_INPUT = (By.CSS_SELECTOR, "input[id*='filter_column_name'], input[name*='[name]']")
    RESET_FILTER_BTN = (By.CSS_SELECTOR, "button[name='product[actions][reset]'], button.js-reset-search")
    PRODUCT_ROW_ACTIONS = (
        By.CSS_SELECTOR,
        "table tbody tr:first-child button[data-toggle='dropdown'], table tbody tr:first-child .dropdown-toggle"
    )
    DELETE_PRODUCT_ACTION = (
        By.XPATH,
        "//div[contains(@class, 'dropdown-menu') and contains(@class, 'show')]"
        "//*[self::a or self::button][contains(normalize-space(), 'Delete')]"
    )
    CONFIRM_DELETE_BTN = (
        By.XPATH,
        "//div[contains(@class, 'modal') and contains(@class, 'show')]"
        "//button[contains(@class, 'btn-danger') or contains(normalize-space(), 'Delete')]"
    )

    def login(self, email: str = ADM_LOGIN, password: str = ADM_PASS):
        self.fill(self.EMAIL_INPUT, email)
        self.fill(self.PASSWD_INPUT, password)
        self.click(self.SUBMIT_LOGIN_BTN)
        self.find(self.EMPLOYEE_AVATAR)

    def logout(self):
        self.driver.switch_to.default_content()
        self.click(self.EMPLOYEE_AVATAR)
        self.click(self.LOGOUT_LINK)
        self.find(self.SUBMIT_LOGIN_BTN)

    def open_products_page(self):
        if not self.is_visible(self.PRODUCTS_SUBMENU):
            catalog_elem = self.find(self.CATALOG_MENU)
            ActionChains(self.driver).move_to_element(catalog_elem).click().perform()
        self.click(self.PRODUCTS_SUBMENU)

    def upload_product_image(self, image_path: str):
        abs_path = os.path.abspath(image_path)
        if not os.path.exists(abs_path):
            raise FileNotFoundError(f"Файл изображения не найден: {abs_path}")

        file_input = self.wait.until(EC.presence_of_element_located(self.IMAGE_FILE_INPUT))
        file_input.send_keys(abs_path)
        self.find(self.UPLOADED_IMAGE_PREVIEW)

    def add_new_product(
        self,
        name: str,
        description: str,
        summary: str,
        price: str,
        stocks: str,
        image_path: str | None = None,
        online: bool = True,
    ):
        self.click(self.QUICK_ACCESS_BTN)
        self.click(self.QUICK_NEW_PRODUCT_LINK)

        self.wait.until(EC.frame_to_be_available_and_switch_to_it(self.CREATE_PRODUCT_IFRAME))
        try:
            self.click(self.MODAL_CREATE_PRODUCT_BTN)
        finally:
            self.driver.switch_to.default_content()

        self._clear_and_type(self.PRODUCT_NAME_INPUT, name)
        self._fill_tinymce(self.SUMMARY_IFRAME, summary)
        self._fill_tinymce(self.DESCRIPTION_IFRAME, description)

        if image_path:
            self.upload_product_image(image_path)

        self.click(self.STOCK_TAB)
        self._clear_and_type(self.QUANTITY_INPUT, str(stocks))

        self.click(self.PRICING_TAB)
        self._clear_and_type(self.PRICE_EXCL_TAX_INPUT, str(price))

        if online:
            self._enable_online_switch()

        self._trigger_form_change()

        save_btn = self.wait.until(
            lambda d: (btn := d.find_element(*self.SAVE_PRODUCT_BTN))
            and btn.get_attribute("disabled") is None
            and btn
        )
        save_btn.click()
        self._wait_for_success_alert("Successful update")

    def is_product_present(self, name: str):
        self.open_products_page()

        if self.is_visible(self.RESET_FILTER_BTN):
            reset_btn = self.find(self.RESET_FILTER_BTN)
            reset_btn.click()
            self.wait.until(EC.staleness_of(reset_btn))

        search_field = self.find(self.FILTER_NAME_INPUT)
        search_field.clear()
        search_field.send_keys(name, Keys.ENTER)

        product_locator = (By.XPATH, f"//table//td[contains(normalize-space(), '{name}')]")
        return self.is_visible(product_locator)

    def del_new_product(self, name: str):
        if not self.is_product_present(name):
            raise AssertionError(f"Товар '{name}' не найден в списке для удаления")

        self.click(self.PRODUCT_ROW_ACTIONS)
        self.click(self.DELETE_PRODUCT_ACTION)
        self.click(self.CONFIRM_DELETE_BTN)
        self._wait_for_success_alert("Successful deletion")

    def _wait_for_success_alert(self, message: str):
        alert_locator = (
            By.XPATH,
            f"//div[contains(@class, 'alert-success') and not(contains(@class, 'hide')) "
            f"and contains(normalize-space(), '{message}')]"
        )
        self.find(alert_locator)

    def _clear_and_type(self, locator: tuple[str, str], text: str):
        field = self.find(locator)
        field.click()
        field.send_keys(Keys.CONTROL, "a", Keys.BACKSPACE)
        field.send_keys(text, Keys.TAB)

    def _fill_tinymce(self, iframe_locator: tuple[str, str], text: str):
        iframe = self.wait.until(EC.presence_of_element_located(iframe_locator))
        self.driver.switch_to.frame(iframe)
        try:
            body = self.find(self.TINYMCE_BODY)
            body.clear()
            body.send_keys(text)
        finally:
            self.driver.switch_to.default_content()

    def _enable_online_switch(self):
        radio = self.wait.until(EC.presence_of_element_located(self.ONLINE_RADIO))
        if not radio.is_selected():
            self.driver.execute_script("arguments[0].click();", radio)

    def _trigger_form_change(self):
        name_input = self.find(self.PRODUCT_NAME_INPUT)
        self.driver.execute_script(
            "arguments[0].dispatchEvent(new Event('input', { bubbles: true }));"
            "arguments[0].dispatchEvent(new Event('change', { bubbles: true }));",
            name_input,
        )
