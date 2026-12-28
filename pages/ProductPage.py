from pages.BasePage import BasePage
from typing import Final
import random

class ProductPage(BasePage):

    __HEADING:Final[str]="Products"
    __OPEN_MENU:Final[str]="Open Menu"
    __LOG_OUT:Final[str]="Logout"

    __PRODUCT_SORT_LIST:Final[str]=".product_sort_container"

    __INVENTORY_ITEMS:Final[str]="div.inventory_item_name"
    __INVENTORY_PRICES:Final[str]="div.inventory_item_price"
    __CART_LINK:Final[str]="a.shopping_cart_link"

    def get_heading(self)->bool:
        self.page.get_by_text(self.__HEADING).wait_for(state="visible",timeout=5000)
        status=self.page.get_by_text(self.__HEADING).is_visible()
        return status

    def logout(self):
        self.page.get_by_text(self.__OPEN_MENU).click()
        self.page.get_by_text(self.__LOG_OUT).click()

    def get_count_products(self)->int:
        return self.page.locator(self.__INVENTORY_ITEMS).count()

    def select_sort_option(self):
        self.page.locator(self.__PRODUCT_SORT_LIST).select_option(value='lohi')

    def get_all_prices(self):
        prices=self.page.locator(self.__INVENTORY_PRICES).all_text_contents()
        return [float(price.replace("$","").strip()) for price in prices]


    def add_product_to_cart(self):
        names:list[str]=[]

        for i in range(1,3):
            index=random.randint(1,6)
            name=self.page.locator(f"(//button[.='Add to cart'])[{index}]/ancestor::div[2]/div[1]/a/div").text_content()
            names.append(name or "")
            self.page.locator(f"(//button[.='Add to cart'])[{index}]").click()
        return names

    def go_to_cartpage(self):
        self.page.locator(self.__CART_LINK).click()

    