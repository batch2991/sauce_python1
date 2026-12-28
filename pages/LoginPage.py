from pages.BasePage import BasePage
from typing import Final

class LoginPage(BasePage):

    __USERNAME:Final[str]="Username"
    __PASSWORD:Final[str]="Password"
    __LOGINBTN:Final[str]="input#login-button"

    __ERROR_MSG:Final[str]="h3[data-test='error']"

    def login(self,userid:str, passwd:str):
        self.page.get_by_placeholder(self.__USERNAME).fill(userid)
        self.page.get_by_placeholder(self.__PASSWORD).fill(passwd)
        self.page.locator(self.__LOGINBTN).click()

    def get_errormsg(self)->str:
        errmsg=self.page.locator(self.__ERROR_MSG).text_content()
        return errmsg or ""


