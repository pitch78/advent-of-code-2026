from enum import Enum


class TraceType(Enum):
    OBSTRUCTION = ("#", False, False, False, False)
    DAMAGED = (".", True, True, True, True)
    VERTICAL = ("|", False, True, False, True)
    HORIZONTAL = ("-", True, False, True, False)
    TOP_LEFT_CORNER = ("F", False, False, True, True)
    TOP_RIGHT_CORNER = ("7", True, False, False, True)
    BOTTOM_LEFT_CORNER = ("L", False, True, True, False)
    BOTTOM_RIGHT_CORNER = ("J", True, True, False, False)
    UNKNOWN = ("?", False, False, False, False)

    def __new__(cls, char: str, allow_left: bool, allow_top: bool, allow_right: bool, allow_bottom: bool):
        obj = object.__new__(cls)
        obj._value_ = char
        obj.allow_left = allow_left
        obj.allow_top = allow_top
        obj.allow_right = allow_right
        obj.allow_bottom = allow_bottom
        return obj

    def __repr__(self) -> str:
        return str(self)
    def __str__(self) -> str:
        return f"{self.value} (⬅️{"✅" if self.allow_left else "❌"} ⬆️{"✅" if self.allow_top else "❌"} ➡️{"✅" if self.allow_right else "❌"} ⬇️{"✅" if self.allow_bottom else "❌"})"


class Trace:
    def __init__(self, x: int, y: int, trace_type: TraceType) -> None:
        self.x: int = x
        self.y: int = y
        self.type: TraceType = TraceType(trace_type)
        self.item_left: Trace | None = None
        self.item_top: Trace | None = None
        self.item_right: Trace | None = None
        self.item_bottom: Trace | None = None

    def __str__(self) -> str:
        return f"{self.x}, {self.y} => {self.type}"


    def __repr__(self) -> str:
        return self().__str__()
