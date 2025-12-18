from tkinter import ttk

_MAIN_FONT = 'Segoe UI'
_FONT_COLOR = '#000000'
_MAIN_SIZE = 12
FONT_TUPLE = (_MAIN_FONT, _MAIN_SIZE)

def setup_styles() -> None:
    ttk.Style().configure('Title.TLabel',
                          foreground=_FONT_COLOR,
                          font=(_MAIN_FONT, 20),
                          )
    ttk.Style().configure('SubTitle.TLabel',
                          foreground=_FONT_COLOR,
                          font=(_MAIN_FONT, 16),
                          )
    ttk.Style().configure('TLabel',
                          foreground=_FONT_COLOR,
                          font=FONT_TUPLE,
                          )
    ttk.Style().configure('TRadiobutton',
                          foregoround=_FONT_COLOR,
                          font=FONT_TUPLE,
                          )
    ttk.Style().configure('TButton',
                          foregoround=_FONT_COLOR,
                          font=FONT_TUPLE,
                          )
    ttk.Style().configure('TEntry',
                          foregoround=_FONT_COLOR,
                          font=FONT_TUPLE,
                          )
    ttk.Style().configure('TCheckbutton',
                          foregoround=_FONT_COLOR,
                          font=FONT_TUPLE,
                          )
    ttk.Style().configure('TCombobox',
                          foregoround=_FONT_COLOR,
                          font=FONT_TUPLE,
                          )