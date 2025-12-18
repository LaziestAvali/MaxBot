import tkinter as tk

def read_from_text(textW: tk.Text) -> list[str]:
    text_string = textW.get(1.0, 'end')
    return [line.strip(' \n\t\r') for line in text_string.split('\n') if line.strip(' \n\t\r') != '']