from tkinter import Tk
from Desktop.desktop import MainFrame


if __name__ == "__main__":
    root = Tk()
    root.rowconfigure(0, weight=1)
    root.columnconfigure(0, weight=1)
    obj = MainFrame(root)
    obj.grid(padx=15, pady=15, row=0, column=0, sticky='nsew')
    root.mainloop()
    