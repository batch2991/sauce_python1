from playwright.sync_api import Page
from pages.LoginPage import LoginPage
from pages.ProductPage import ProductPage
from pages.CartPage import CartPage

def test_validate_number_of_products(product_page):
    count = product_page.get_count_products()
    assert count == 6, f"Count did not match: {count}"

def test_validate_prices_sorting(product_page):    
     product_page.select_sort_option()
     prices=product_page.get_all_prices()
     assert prices == sorted(prices), f"Prices are not in ascending order: {prices}"

def test_validate_add_Product_to_cart(product_page,cart_page):    
    names1=product_page.add_product_to_cart()
    product_page.go_to_cartpage()   
    names2=cart_page.get_items_in_cart()
    assert sorted(names1) == sorted(names2), f"Lists do not match: {names1} != {names2}"
