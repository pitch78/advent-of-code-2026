from enum import Enum
from typing import Callable


class ActionType(Enum):
    NUMBER = (0, -1, "^")
    RIGHT = (1, 0, ">")
    BOTTOM = (0, 1, "v")
    LEFT = (-1, 0, "<")


class Button:
    def __init__(self, command: str) -> None:
        self.command: str = command
        self.action: Callable[[int], int] = self.noop
        self.parameters: list[int] = []
        self.setup()

    def noop(self, value: int) -> int:
        print("noop")
        return value

    def add_a_new_digit(self, value: int) -> int:
        print(f"enqueue {self.parameters[0]} {value} => {value * 10 + self.parameters[0]}")
        return value * 10 + self.parameters[0]

    def times_number(self, value: int) -> int:
        print(f"*{self.parameters[0]} {value} => {value * self.parameters[0]}")
        return value * self.parameters[0]

    def divided_by_number(self, value: int) -> int:
        print(f"//{self.parameters[0]} {value} => {value // self.parameters[0]}")
        return value // self.parameters[0]

    def replace_number(self, value: int) -> int:
        print(f"{self.parameters[0]}->{self.parameters[1]}  {value} => {int(str(value).replace(str(self.parameters[0]), str(self.parameters[1])))}")
        return int(str(value).replace(str(self.parameters[0]), str(self.parameters[1])))

    def octal_value_of(self, value: int) -> int:
        print(f"oct {value} => {int(oct(value)[2:])}")
        return int(oct(value)[2:])

    def remove_last_digit(self, value: int) -> int:
        print(f"bksp {value} => {value // 10}")
        return value // 10

    def __str__(self) -> str:
        return f"▶️ {self.command}"

    def __repr__(self) -> str:
        return self.__str__()

    def setup(self):
        if self.command.isdigit():
            self.action = self.add_a_new_digit
            self.parameters.append(int(self.command))
            return
        if "*" in self.command:
            self.action = self.times_number
            self.parameters.append(int(self.command[1:]))
            return
        if "/" in self.command:
            self.action = self.divided_by_number
            self.parameters.append(int(self.command[1:]))
            return
        if "->" in self.command:
            self.action = self.replace_number
            self.parameters = [int(x) for x in self.command.split("->")]
            return
        if "oct" in self.command:
            self.action = self.octal_value_of
            return
        if "bksp" in self.command:
            self.action = self.remove_last_digit

