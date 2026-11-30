from selenium.webdriver.common.by import By
from pages.base_page import BasePage

class MainPage(BasePage):

    FIRST_PRODUCT_PRICE = (By.XPATH, "//article[contains(@data-id-product, '1')]//span[normalize-space(@aria-label)='Price']")

    def get_currency(self):
        return self.find(self.FIRST_PRODUCT_PRICE).text.strip()

    def is_product_in_new_products(self, product_name: str) -> bool:
        product_in_new_block = (
            By.XPATH,
            f"//section[.//h2[contains(normalize-space(.), 'New products')] or .//a[contains(@href, 'new-products')]]"
            f"//h3[contains(@class, 'product-title')]//a[contains(normalize-space(.), '{product_name}')]"
        )
        return self.is_visible(product_in_new_block)
