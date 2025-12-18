
from collections.abc import Callable

class Observable[T]:
    def __init__(self, value: T) -> None:
        self.__value = value
        self.__callbacks: list[Callable[[T,T], None]] = []
    
    def register_callback(self, callback: Callable[[T,T], None]) -> None:
        self.__callbacks.append(callback)

    def get(self) -> T:
        return self.__value

    def change(self, new_value) -> None:
        old_value = self.__value
        self.__value = new_value
        for call in self.__callbacks:
            call(old_value, new_value)

