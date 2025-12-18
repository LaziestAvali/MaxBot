import tkinter as tk
from tkinter import ttk


from Desktop.stylesheet import FONT_TUPLE

class Description(tk.Toplevel):
    def __init__(self, version: str, author: str, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.minsize(200, 600)
        self.rowconfigure(4, weight=1)
        self.columnconfigure(0, weight=1)
        self.title('Описание бота')
        # Подпись
        ttk.Label(self, anchor='center', text=f'МахБот v{version}', style='SubTitle.TLabel').grid(padx=3, pady=3, row=0, column=0, sticky='nsew')
        # Автор
        ttk.Label(self, anchor='e', text=f'Оригинальный автор: {author}').grid(padx=3, pady=3, row=1, column=0, sticky='nsew')
        # Лицензия
        ttk.Label(self, anchor='e', text='Lisence: MIT').grid(padx=3, pady=3, row=2, column=0, sticky='nsew')
        # Основной текст
        text = tk.Text(self, relief='solid', wrap='word', height=12, font=FONT_TUPLE)
        text.insert(1.0,
                    f'''    Простой "Бот" (не думаю что стоит его так дажу называть) для отправки сообщений.
    Работает используя Python (Изначаьлный разработчик тупой, поэтому пишет на нём) и Selenium webdriver.
    Принцип работы: Бот заходит под вашим номером (и кодом) через соответствующий браузер, находит выбранный вами чат и начинает спамить сообщениями
    Если вы не доверяете ему, то можете в продвинутых настройках выбрать "режим разработчика" и следить за тем как он работает.
    Или если меня вынудят выложить исходники - посмотреть исходный код ЭТОГО''')
        text.configure(state='disabled')
        text.grid(padx=3, pady=3, row=3, column=0, sticky='nsew')
        # Лог изменений
        log_frame = ttk.Frame(self)
        log_frame.rowconfigure(0, weight=1)
        log_frame.columnconfigure(0, weight=1)
        text = tk.Text(log_frame, relief='solid', wrap='word', font=FONT_TUPLE)
        scroll = ttk.Scrollbar(log_frame, orient='vertical', command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        text.insert(1.0,
                    f'''---v 1.0.0---
- Релизная версия.
- Настольное приложение, вход через Selenium и кодам в Max.
- Отправка сообщений в последовательном и случайном порядке''')
        text.grid(row=0, column=0, sticky='nsew')
        scroll.grid(row=0, column=1, sticky='nsew')
        log_frame.grid(padx=3, pady=3, row=4, column=0, sticky='nsew')
        # Кнопка выхода
        ttk.Button(self, text='Выйти', command=lambda: self.destroy()).grid(padx=3, pady=3, row=5, column=0, sticky='nsew')
