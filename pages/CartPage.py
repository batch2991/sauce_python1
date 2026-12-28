from pages.BasePage import BasePage
from typing import Final

class CartPage(BasePage):

    __ITEM_NAMES:Final[str]="div.inventory_item_name"


    def get_items_in_cart(self):
        names:list[str]=[]
        names=self.page.locator(self.__ITEM_NAMES).all_text_contents()
        return names
