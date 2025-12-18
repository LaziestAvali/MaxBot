from typing import Literal
from enum import Enum
from time import sleep
import threading as th
from random import randint

from selenium import webdriver
from selenium.webdriver import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from .exceptions import DriverTypeException, MaxCodeWrong

class Pages(Enum):
    PageNone = 'None'
    PageLogin = 'Login'
    PageCode = 'Code'
    PageSelect = 'ChatSelect'
    PageChat = 'Chat'

class MaxBot:
    def __init__(self,
                 driver_type: Literal['firefox', 'chrome'] = 'chrome',
                 base_link: str = 'https://web.max.ru/',
                 *,
                 cookies: list[dict[str, str]] | None = None,
                 debug: bool = False,) -> None:
        self.__driver: WebDriver
        self.__base_link: str = base_link
        self.__current_page: Pages = Pages.PageNone
        match driver_type:
            case 'firefox':
                firefox_options = webdriver.FirefoxOptions()
                firefox_options.set_preference('browser.privatebrowsing.autostart', True)
                if not debug:
                    firefox_options.add_argument('--headless')
                self.__driver = webdriver.Firefox(options=firefox_options)
            case 'chrome':
                chrome_options = webdriver.ChromeOptions()
                chrome_options.add_argument('--incognito')
                if not debug:
                    chrome_options.add_argument('--headless')
                self.__driver = webdriver.Chrome(options=chrome_options)
            case _:
                raise DriverTypeException('Choosen driver type is unsupported')
        if cookies is not None and cookies != [{}]:
            for cookie in cookies:
                self.__driver.add_cookie(cookie)
        self.__driver.implicitly_wait(10)

    @property
    def current_page(self) -> Pages:
        return self.__current_page
    
    def max_base_login_page(self) -> None:
        self.__driver.get(self.__base_link)
        self.__current_page = Pages.PageLogin
    
    def max_chat_by_id(self, chat_id: int = 0) -> None:
        self.__driver.get(self.__base_link + str(chat_id))
        self.__current_page = Pages.PageLogin
    
    def max_switch_chat_by_name(self, chat_name: str) -> None:
        if self.__current_page not in [Pages.PageSelect, Pages.PageChat]:
            raise ValueError('Unable to switch chat from non-chat page')
        chats_els = self.__driver.find_elements(By.XPATH, '//button/h3/span/span')
        for chat_el in chats_els:
            if chat_el.text.startswith(chat_name):
                chat_el.click()
                self.__current_page = Pages.PageChat
                return
        raise RuntimeError('No chats with that name was found')

    def max_enter_phone(self, phone: str) -> None:
        if self.__current_page != Pages.PageLogin:
            raise ValueError('Unable to login on non-login page')
        phone.replace('+', '').replace('(', '').replace(')', '').replace('-', '').replace(' ', '')
        if len(phone) == 11:
            phone = phone[1:]
        phone_el = self.__driver.find_element(By.TAG_NAME, 'input')
        phone_el.send_keys(phone)
        phone_el.send_keys(Keys.ENTER)
        self.__current_page = Pages.PageCode
    
    def max_enter_code(self, code: str) -> None:
        if self.__current_page != Pages.PageCode:
            raise ValueError('Unable to enter passcode on non-code page')
        digits_els = self.__driver.find_elements(By.TAG_NAME, 'input')
        for i, digit_el in enumerate(digits_els):
            digit_el.send_keys(code[i])
        wrong_num_els = self.__driver.find_elements(By.XPATH, '//*[@id="app"]/div[1]/div[1]/form/div[3]/div[2]/p')
        if wrong_num_els:
            raise MaxCodeWrong('Wrong pass-code for MAX')
        if self.__driver.current_url not in [self.__base_link, self.__base_link + '0']:
            self.__current_page = Pages.PageChat
        else:
            self.__current_page = Pages.PageSelect
    
    def max_resend_code(self) -> None:
        if self.__current_page != Pages.PageCode:
            raise ValueError('Unable to resend code from non-code page')
        resend_button_el = self.__driver.find_element(By.XPATH, '/html/body/div/div[1]/div[1]/form/div[3]/button/span/span/span')
        resend_button_el.click()
    
    def max_send_message(self, message: str) -> None:
        if self.__current_page != Pages.PageChat:
            raise ValueError('Unable to send message on non-chat page')
        entry_el = self.__driver.find_element(By.CLASS_NAME, 'contenteditable')
        for char in message:
            entry_el.send_keys(char)
            sleep(randint(1, 10) / 100)
        entry_el.send_keys(Keys.ENTER)
    
    def close(self) -> None:
        self.__driver.close()

    def get_cookies(self) -> list[dict[str, str]]:
        return self.__driver.get_cookies()