from tkinter import ttk

class NAMEFrame(ttk.Frame):
    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.__current_row = -1
        self.__current_column = -1
    
    def row_next(self) -> int:
        self.__current_row += 1
        return self.__current_row
    
    def col_next(self) -> int:
        self.__current_column += 1
        return self.__current_column
    
    def row_cur(self) -> int:
        return self.__current_row

    def col_cur(self) -> int:
        return self.__current_column

    def row_again(self) -> None:
        self.__current_row = 0
    
    def col_again(self) -> None:
        self.__current_column = 0