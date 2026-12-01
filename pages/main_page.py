import allure
from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class MainPage(BasePage):

    FIRST_PRODUCT_PRICE = (By.XPATH, "//article[contains(@data-id-product, '1')]//span[normalize-space(@aria-label)='Price']")

    @allure.step("Получить отображаемую цену первого товара на главной странице")
    def get_currency(self):
        price_text = self.find(self.FIRST_PRODUCT_PRICE).text.strip()
        self.logger.info(f"Цена первого товара на главной: '{price_text}'")
        return price_text

    @allure.step("Проверить наличие товара '{product_name}' в блоке New products")
    def is_product_in_new_products(self, product_name: str) -> bool:
        self.logger.info(f"Проверка наличия товара '{product_name}' в блоке New products")
        product_in_new_block = (
            By.XPATH,
            f"//section[.//h2[contains(normalize-space(.), 'New products')] or .//a[contains(@href, 'new-products')]]"
            f"//h3[contains(@class, 'product-title')]//a[contains(normalize-space(.), '{product_name}')]"
        )
        result = self.is_visible(product_in_new_block)
        self.logger.info(f"Товар '{product_name}' в New products: {result}")
        return result
