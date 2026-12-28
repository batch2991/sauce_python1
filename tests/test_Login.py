from playwright.sync_api import Page
import pytest

pytestmark = pytest.mark.browser_context_args(storage_state=None)

def test_validate_valid_login(login_page,authenticated_product_page):    
    login_page.open_url("https://www.saucedemo.com")
    login_page.login("standard_user","secret_sauce")
    assert authenticated_product_page.get_heading()
    authenticated_product_page.logout()

def test_validate_Invalid_login(login_page):    
    login_page.open_url("https://www.saucedemo.com")
    login_page.login("standard_user","1234453")
    errmsg=login_page.get_errormsg()
    assert "Username and password do not match" in errmsg

    
