from enum import Enum
import json
import time
import tkinter as tk
import random as rd
import threading as th
from tkinter import ttk
from tkinter import messagebox as mb
from collections.abc import Callable
from typing import Literal

from Desktop.description import Description
from Desktop.stylesheet import setup_styles, FONT_TUPLE
from Desktop.utils import NAMEFrame
from Desktop.utils import FrameManager
from Desktop.utils import Observable
from Desktop.utils import validate_code, validate_phone, validate_float, read_from_text

from MaxBot.MaxBot import MaxBot
from MaxBot.exceptions import MaxCodeWrong

_cur_status = "Текущий статус: "

class BotStatuses(Enum):
    # default values
    off = _cur_status + "Выключен."
    starting = _cur_status + "Запускается..."
    code_wait = _cur_status + "Ожидание кода..."
    code_check = _cur_status + "Проверка кода..."
    chat_choice = _cur_status + "Ожидание выбора чата."
    ready = _cur_status + "Готов к отправке."
    working = _cur_status + "Отправляет сообщения..."
    # errors
    code_wrong = _cur_status + "Неправильный код."
    no_chat = _cur_status + "Такого чата не существует."


class MainFrame(ttk.Frame):
    def __init__(self, master: tk.Tk, *args, **kwargs) -> None:
        super().__init__(master, *args, **kwargs)
        # setup
        setup_styles()
        m = FrameManager()
        self.__master = master
        self.__APP_VERSION = '1.0.2'
        self.__AUTHOR = 'LazyAvali'
        self.__MAX_BOT: MaxBot
        self.__MAX_THREAD = th.Thread()
        self.__MAX_STATUS: Observable[BotStatuses] = Observable(BotStatuses.off)
        self.__master.minsize(900, 750)
        master.title(f'MAX Бот {self.__APP_VERSION}')
        self.rowconfigure(0, weight=0)
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)
        # -setup

        # title
        self.title_frame = NAMEFrame(self)
        m.switch_frame(self.title_frame)

        ## title_setup
        self.title_frame.rowconfigure(0, weight=1)
        self.title_frame.rowconfigure(1, weight=0)
        self.title_frame.rowconfigure(2, weight=0)
        self.title_frame.columnconfigure(0, weight=1)
        ## -title_setup

        self.title_lbl = ttk.Label(m.fc(), text='"Бот" автоответчик в MAX\'е ', style='Title.TLabel', anchor='center')
        self.description = ttk.Button(m.fc(), text='Справка', command=self.__show_info)

        self.title_lbl.grid(padx=3, pady=3, row=m.rn(), column=0, sticky='nsew')
        self.description.grid(padx=3, pady=3, row=m.rn(), column=0, sticky='e')

        self.title_frame.grid(row=0, column=0, sticky='nsew')
        # -title

        # body
        self.main_frame = NAMEFrame(self)
        m.switch_frame(self.main_frame)

        # body_setup
        self.main_frame.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(0, weight=0)
        self.main_frame.columnconfigure(1, weight=1)
        # -body_setup

        # settings
        self.startup_frame = NAMEFrame(self.main_frame)
        m.switch_frame(self.startup_frame)
        self.startup_frame.columnconfigure(1, weight=1)

        self.setting_label = ttk.Label(m.fc(), text='Настройки подключений', anchor='center')
        self.setting_label.grid(padx=3, pady=3, row=m.rn(), column=0, columnspan=2, sticky='nsew')

        self.settings_load = ttk.Button(m.fc(), text= 'Загрузить настройки', command=self.__load_settings)
        self.settings_load.grid(padx=3, pady=3, row=m.rn(), column=0, sticky='nsew')

        self.settings_load = ttk.Button(m.fc(), text= 'Сохранить настройки', command=self.__save_settings)
        self.settings_load.grid(padx=3, pady=3, row=m.rc(), column=1, sticky='nsew')

        self.start_phone_label = ttk.Label(m.fc(), text='Номер телефона')
        self.start_phone_label.grid(padx=3, pady=3, row=m.rn(), column=0, sticky='nsew')

        self.phone_frame = ttk.Frame(m.fc())
        self.phone_frame.rowconfigure(0, weight=1)
        self.phone_frame.columnconfigure(1, weight=1)

        self.country_code = ttk.Combobox(self.phone_frame, values=['+7'], width=5, font=FONT_TUPLE, state='readonly')
        self.country_code.current(0)
        self.country_code.grid(row=0, column=0, sticky='nsew')

        vcmd_phone = self.register(validate_phone)
        self.start_phone_entry = ttk.Entry(self.phone_frame, validate='all', width=10, validatecommand=(vcmd_phone, '%P'), font=FONT_TUPLE)
        self.start_phone_entry.grid(row=0, column=1, sticky='nsew')

        self.phone_frame.grid(padx=3, pady=3, row=m.rc(), column=1, sticky='nsew')

        self.message_send_amount = ttk.Label(m.fc(), text='Количество сообщений:')
        self.message_send_amount.grid(padx=3, pady=3, row=m.rn(), column=0, sticky='nsew')

        self.message_send_amount_entry = ttk.Entry(m.fc(), font=FONT_TUPLE)
        self.message_send_amount_entry.grid(padx=3, pady=3, row=m.rc(), column=1, sticky='nsew')

        self.im_var = tk.BooleanVar(self, False)
        self.infinite_message_checkbox = ttk.Checkbutton(m.fc(), text='Отправлять до отмены', variable=self.im_var, command=self.__message_amount_disable)
        self.infinite_message_checkbox.grid(row=m.rn(), column=0, columnspan=2, sticky='nsew')

        self.message_interval_label = ttk.Label(m.fc(), text='Интервал (с)')
        self.message_interval_label.grid(row=m.rn(), column=0, sticky='nsew')

        vcmd_float = self.register(validate_float)
        self.message_interval_entry = ttk.Entry(m.fc(), validate='all', validatecommand=(vcmd_float, '%P'), font=FONT_TUPLE)
        self.message_interval_entry.grid(row=m.rc(), column=1, sticky='nsew')

        self.adv_is_visible = False
        self.show_adv_setting_button = ttk.Button(m.fc(), text='Продвинутые настройки', command=self.__show_adv_settings)
        self.show_adv_setting_button.grid(row=m.rn(), column=0, columnspan=2, sticky='nsew') 

        self.adv_frame = NAMEFrame(self.startup_frame)
        m.switch_frame(self.adv_frame)

        self.adv_driver_type_label = ttk.Label(m.fc(), text='Тип драйвера')
        self.adv_driver_type_label.grid(row=m.rn(), column=0, sticky='nsew')

        self.adv_driver_type = tk.IntVar(value=0)
        self.adv_driver_type_google = ttk.Radiobutton(m.fc(), text='Google', value=0, variable=self.adv_driver_type)
        self.adv_driver_type_google.grid(row=m.rn(), column=0, columnspan=2, sticky='nsew')

        self.adv_driver_type_firefox = ttk.Radiobutton(m.fc(), text='Firefox', value=1, variable=self.adv_driver_type)
        self.adv_driver_type_firefox.grid(row=m.rc(), column=1, sticky='nsew')

        self.adv_dev_mode = tk.BooleanVar(value=False)
        self.adv_dev_mode_check = ttk.Checkbutton(m.fc(), text='Режим разработчика', variable=self.adv_dev_mode)
        self.adv_dev_mode_check.grid(row=m.rn(), column=0, columnspan=2, sticky='nsew')

        self.startup_frame.grid(row=0, column=0, sticky='nsew')
        # -settings
        # start
        self.start_frame = NAMEFrame(self.main_frame)
        m.switch_frame(self.start_frame)
        self.start_frame.columnconfigure(1, weight=1)
        
        self.start_title_label = ttk.Label(m.fc(), text='Вход в MAX', anchor='center')
        self.start_title_label.grid(padx=3, pady=3, row=m.rn(), column=0, columnspan=2, sticky='nsew')
        
        self.get_code_button = ttk.Button(m.fc(), text='Получить код', command=self.start_bot)
        self.get_code_button.grid(padx=3, pady=3, row=m.rn(), column=0, columnspan=2, sticky='nsew')

        self.start_code_label = ttk.Label(m.fc(), text='Код')
        self.start_code_label.grid(padx=3, pady=3, row=m.rn(), column=0, sticky='nsew')

        vcmd_code = self.register(validate_code)
        self.start_code_entry = ttk.Entry(m.fc(), validate='all', validatecommand=(vcmd_code, '%P'), font=FONT_TUPLE)
        self.start_code_entry.grid(padx=3, pady=3, row=m.rc(), column=1, sticky='nsew')

        self.enter_code_button = ttk.Button(m.fc(), text='Отправить код', command=self.enter_code)
        self.enter_code_button.grid(padx=3, pady=3, row=m.rn(), column=0, columnspan=2, sticky='nsew')

        self.chat_by_name_label = ttk.Label(m.fc(), text='Название чата')
        self.chat_by_name_label.grid(padx=3, pady=3, row=m.rn(), column=0, sticky='nsew')

        self.chat_by_name_entry = ttk.Entry(m.fc(), font=FONT_TUPLE)
        self.chat_by_name_entry.grid(padx=3, pady=3, row=m.rc(), column=1, sticky='nsew')

        self.change_chat_button = ttk.Button(m.fc(), text='Выбрать чат', command=self.change_chat)
        self.change_chat_button.grid(padx=3, pady=3, row=m.rn(), column=0, columnspan=2, sticky='nsew')

        self.start_spam_button = ttk.Button(m.fc(), text='Начать отправлять сообщения', command=self.start_send)
        self.start_spam_button.grid(padx=3, pady=3, row=m.rn(), column=0, columnspan=2, sticky='nsew')

        self.force_end_button = ttk.Button(m.fc(), text='Остановить работу бота', command=self.__force_bot_end)
        self.force_end_button.grid(padx=3, pady=3, row=m.rn(), column=0, columnspan=2, sticky='nsew')

        self.bot_status_label = ttk.Label(m.fc(), anchor='center')
        self.bot_status_label.grid(padx=3, pady=3, row=m.rn(), column=0, columnspan=2, sticky='nsew')
        self.__MAX_STATUS.register_callback(self.__change_bot_status_label)
        self.__MAX_STATUS.register_callback(self.__code_part_disable)
        self.__MAX_STATUS.register_callback(self.__force_bot_disable)
        self.__MAX_STATUS.register_callback(self.__choose_chat_disable)
        self.__MAX_STATUS.register_callback(self.__start_messages_disable)
        self.__MAX_STATUS.change(BotStatuses.off)

        self.start_frame.grid(row=1, column=0, sticky='nsew')
        # -start
        # messages
        self.message_frame = NAMEFrame(self.main_frame)
        m.switch_frame(self.message_frame)
        self.message_frame.rowconfigure(3, weight=1)
        self.message_frame.columnconfigure(2, weight=1)

        self.message_type = tk.IntVar(value=0)
        
        self.message_label = ttk.Label(m.fc(), text="Сообщения")
        self.message_label.grid(padx=3, pady=3, row=m.rn(), column=0, columnspan=3, sticky='nsew')

        self.message_settings_sequentially = ttk.Radiobutton(m.fc(), text='Последовательные сообщения', variable=self.message_type, value=0)
        self.message_settings_sequentially.grid(padx=3, pady=3, row=m.rn(), column=0, sticky='nsew')
        self.message_settings_random = ttk.Radiobutton(m.fc(), text='Случайные сообщения', variable=self.message_type, value=1)
        self.message_settings_random.grid(padx=3, pady=3, row=m.rc(), column=1, sticky='nsew')
        self.template_bool = tk.BooleanVar(value=False)
        # self.message_settings_template = ttk.Checkbutton(m.fc(), text='Использовать шаблоны', variable=self.template_bool, command=self.__switch_template_text)
        # self.message_settings_template.grid(padx=3, pady=3, row=m.rn(), column=2, sticky='nsew')

        self.message_text = tk.Text(m.fc(), font=FONT_TUPLE)
        self.message_text.grid(padx=3, pady=3, row=m.rn(), column=0, columnspan=3, sticky='nsew')

        self.template_label = ttk.Label(m.fc(), text='Шаблоны:', anchor='center')
        self.template_text = tk.Text(m.fc())

        self.message_frame.grid(row=0, column=1, rowspan=2, sticky='nsew')
        # -messages
        self.main_frame.grid(row=1, column=0, sticky='nsew')
        # -body

        self.__load_settings(True)

    # decorators
    @staticmethod
    def __using_max(f: Callable[..., None]) -> Callable[..., None]:
        def w(self, *a, **kw) -> None:
            assert isinstance(self.__MAX_THREAD, th.Thread)
            if self.__MAX_THREAD.is_alive():
                return
            self.__MAX_THREAD = th.Thread(target=f, args=(self, *a), kwargs=kw)
            self.__MAX_THREAD.start()
        return w

    # UI control
    def __switch_template_text(self) -> None:
        h = self.__master.winfo_height()
        w = self.__master.winfo_width()
        if self.template_bool.get():
            self.message_frame.rowconfigure(4, weight=1)
            self.template_label.grid(padx=3, pady=3, row=3, column=0, columnspan=3, sticky='nsew')
            self.template_text.grid(padx=3, pady=3, row=4, column=0, columnspan=3, sticky='nsew')
        else:
            self.message_frame.rowconfigure(4, weight=0)
            self.template_label.grid_forget()
            self.template_text.grid_forget()
        self.__master.geometry(f'{w}x{h}')

    def __show_info(self) -> None:
        top = Description(self.__APP_VERSION, self.__AUTHOR)
        top.mainloop()

    def __show_adv_settings(self) -> None:
        self.adv_is_visible = not self.adv_is_visible
        if self.adv_is_visible:
            self.adv_frame.grid(row=99, column=0, columnspan=2, sticky='nsew')
        else:
            self.adv_frame.grid_forget()
    
    def __change_bot_status_label(self, _, new_status: BotStatuses = BotStatuses.off) -> None:
        self.bot_status_label.configure(text=new_status.value)

    def __code_part_disable(self, _, new_status: BotStatuses = BotStatuses.off) -> None:
        conf = 'normal' if new_status in (BotStatuses.code_wait, BotStatuses.code_wrong) else 'disabled'
        self.start_code_entry.configure(state=conf)
        self.enter_code_button.configure(state=conf)

    def __force_bot_disable(self, _, new_status: BotStatuses = BotStatuses.off) -> None:
        conf = 'normal' if new_status == BotStatuses.working else 'disabled'
        self.force_end_button.configure(state=conf)

    def __choose_chat_disable(self, _, new_status: BotStatuses = BotStatuses.off) -> None:
        conf = 'normal' if new_status in (BotStatuses.chat_choice, BotStatuses.ready, BotStatuses.no_chat) else 'disabled'
        self.change_chat_button.configure(state=conf)

    def __start_messages_disable(self, _, new_status: BotStatuses = BotStatuses.off) -> None:
        conf = 'normal' if new_status == BotStatuses.ready else 'disabled'
        self.start_spam_button.configure(state=conf)

    def __message_amount_disable(self) -> None:
        conf = 'disabled' if self.im_var.get() else 'normal'
        self.message_send_amount_entry.delete(0, 'end')
        self.message_send_amount_entry.configure(state=conf)

    def __force_bot_end(self) -> None:
        if self.__MAX_STATUS.get() == BotStatuses.working:
            self.__MAX_STATUS.change(BotStatuses.ready)

    # save/load settings
    def __save_settings(self) -> None:
        # Номер телефона
        phone = self.start_phone_entry.get()
        # Сообщения
        messages = read_from_text(self.message_text)
        # Вид сообщений
        message_type = self.message_type.get()
        # Количество сообщений (-1 == отправлять до отмены)
        if self.im_var.get():
            message_amount = -1
        else:
            base = self.message_send_amount_entry.get()
            if base != '':
                message_amount = int(base)
            else:
                message_amount = 0
        # интервал между сообщениями
        try:
            timeout = float(self.message_interval_entry.get().replace(',', '.'))
        except:
            timeout = 0
        # Продвинутые настройки
        match self.adv_driver_type.get():
            case 0:
                driver_type = 'chrome'
            case 1:
                driver_type = 'firefox'
            case _:
                driver_type = 'chrome'
        debug = self.adv_dev_mode.get()
        # Последний выбранный чат
        last_chat = self.chat_by_name_entry.get()

        settings = {
            'phone': phone,
            'messages': messages,
            'message_type': message_type,
            'message_amount': message_amount,
            'timeout': timeout,
            'driver_type': driver_type,
            'debug': debug,
            'last_chat': last_chat
        }
        with open('./settings.json', 'w') as save_file:
            json.dump(settings, save_file)
        mb.showinfo('Успех', 'Настройки успешно сохранены')

    def __load_settings(self, supress: bool = False) -> None:
        try:
            with open('./settings.json', 'r') as load_file:
                settings: dict = json.load(load_file)
                # Номер телефона
                self.start_phone_entry.delete(0, 'end')
                self.start_phone_entry.insert(0, settings.get('phone', ''))
                # Сообщения
                formated_text = '\n'.join(i for i in settings.get('messages', ['']))
                self.message_text.delete(1.0, 'end')
                self.message_text.insert(1.0, formated_text)
                # Вид сообщений
                self.message_type.set(int(settings.get('message_type', '0')))
                # Количество сообщений (-1 == отправлять до отмены)
                message_amount = int(settings.get('message_amount', 0))
                if message_amount == -1:
                    self.im_var.set(True)
                    self.message_send_amount_entry.configure(state='disabled')
                else:
                    self.im_var.set(False)
                    self.message_send_amount_entry.delete(0, 'end')
                    self.message_send_amount_entry.insert(0, str(message_amount))
                # Интервал между сообщениями
                self.message_interval_entry.delete(0, 'end')
                self.message_interval_entry.insert(0, settings.get('timeout', '0'))
                # Продвинутые настройки
                match settings.get('driver_type', 'chrome'):
                    case 'chrome':
                        driver_type = 0
                    case 'firefox':
                        driver_type = 1
                    case _:
                        driver_type = 0
                self.adv_driver_type.set(driver_type)
                self.adv_dev_mode.set(bool(settings.get('debug', False)))
                # Последний выбранный чат
                self.chat_by_name_entry.delete(0, 'end')
                self.chat_by_name_entry.insert(0, settings.get('last_chat', ''))
        except:
            if supress: return
            mb.showerror('Ошибка', 'Файл с настройками не найден или он поверждён')

    # Everything that uses MAX bot
    def __create_bot(self) -> None:
        driver_type: Literal['firefox', 'chrome'] = 'chrome' if self.adv_driver_type.get() == 0 else 'firefox'
        debug_mode = self.adv_dev_mode.get()
        self.__MAX_BOT = MaxBot(driver_type=driver_type, debug=debug_mode)

    @__using_max
    def start_bot(self) -> None:
        self.__MAX_STATUS.change(BotStatuses.starting)
        self.__create_bot()
        self.__MAX_BOT.max_base_login_page()
        self.__MAX_BOT.max_enter_phone(self.start_phone_entry.get())
        self.__MAX_STATUS.change(BotStatuses.code_wait)
        self.start_code_entry.focus_set()

    @__using_max
    def enter_code(self) -> None:
        self.__MAX_STATUS.change(BotStatuses.code_check)
        try:
            self.__MAX_BOT.max_enter_code(self.start_code_entry.get())
        except MaxCodeWrong:
            self.__MAX_STATUS.change(BotStatuses.code_wrong)
            return
        self.__MAX_STATUS.change(BotStatuses.chat_choice)
        self.chat_by_name_entry.focus_set()
    
    @__using_max
    def change_chat(self) -> None:
        chat_name = self.chat_by_name_entry.get()
        if chat_name != '':
            try:
                self.__MAX_BOT.max_switch_chat_by_name(chat_name)
                self.__MAX_STATUS.change(BotStatuses.ready)
                self.start_spam_button.focus_set()
            except:
                self.__MAX_STATUS.change(BotStatuses.no_chat)

    @__using_max
    def start_send(self) -> None:
        timeout = float(self.message_interval_entry.get().replace(',', '.'))
        messages_string = self.message_text.get(1.0, 'end')
        messages_list = [line.strip(' \n\t\r') for line in messages_string.split('\n') if line.strip(' \n\t\r') != '']
        if len(messages_list) == 0:
            mb.showerror('Ошибка', 'Нет сообщений для отправки')
            return
        try:
            amount = int(self.message_send_amount_entry.get())
        except:
            if not self.im_var.get(): 
                mb.showerror('Ошибка','Количество сообщений должно являться ЦЕЛЫМ ЧИСЛОМ')
                return
            amount = 0
        current_type = self.message_type.get()

        func: Callable[[list[str], int], str]
        if current_type == 0:
            func = lambda x, y: x[y % len(x)]
        elif current_type == 1:
            func = lambda x, _: rd.choice(x)
        
        self.__MAX_STATUS.change(BotStatuses.working)
        current_number = 0
        while True:
            time.sleep(timeout)
            if (current_number < amount or self.im_var.get()) and self.__MAX_STATUS.get() == BotStatuses.working:
                self.__MAX_BOT.max_send_message(func(messages_list, current_number))
                current_number += 1
            else:
                break
        self.__MAX_STATUS.change(BotStatuses.ready)
    
