from Desktop.utils.tkinter_utils.upd_frame import NAMEFrame

class FrameManager:
    def __init__(self) -> None:
        self.__current_frame: NAMEFrame | None
    
    def switch_frame(self, frame: NAMEFrame) -> None:
        self.__current_frame = frame
        self.__current_frame.row_again()
        self.__current_frame.col_again()
    
    def fc(self) -> NAMEFrame:
        if self.__current_frame is None: return NAMEFrame()
        return self.__current_frame

    def rn(self) -> int:
        if self.__current_frame is None: return 0
        return self.__current_frame.row_next()
    
    def rc(self) -> int:
        if self.__current_frame is None: return 0
        return self.__current_frame.row_cur()

    def config_row_col(self, cfg: tuple[dict[int, int], dict[int, int]]) -> None:
        if self.__current_frame is None: return
        for i, w in cfg[0].items():
            self.__current_frame.rowconfigure(index=i, weight=w)
        for i, w in cfg[1].items():
            self.__current_frame.columnconfigure(index=i, weight=w)
        