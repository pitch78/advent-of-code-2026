import re
from enum import Enum
from typing import ClassVar

from common.Puzzle import Puzzle

pattern_absolute = re.compile(r"(?P<name>\w+)\s+is\s+at\s+(?P<x>\d+)\s*,\s*(?P<y>\d+)")
pattern_relative = re.compile(r"(?P<name>\w+)\s+is\s+(?P<dx>[+-]\d+)\s*,\s*(?P<dy>[+-]\d+)\s+from\s+(?P<ref>\w+)")
pattern_between = re.compile(r"(?P<name>\w+)\s+is\s+between\s+(?P<ref1>\w+)\s+and\s+(?P<ref2>\w+)")


class Instruction_Type(Enum):
    ABSOLUTE_POSITION = 1
    RELATIVE_POSITION = 2
    BETWEEN = 3


class Instruction():
    instruction_dict: ClassVar[dict[str, Instruction]] = {}
    cache: ClassVar[dict[str, tuple[int, int]]] = {}

    @classmethod
    def load_instructions(cls, instructions: list[str]):
        cls.instruction_dict = {}
        cls.cache = {}
        for instruction in instructions:
            item = Instruction(instruction)
            cls.instruction_dict[item.name] = item

    def __init__(self: Instruction, instruction: str) -> None:
        if "between" in instruction:
            self.type = Instruction_Type.BETWEEN
            match = pattern_between.search(instruction)
            if match:
                data = match.groupdict()
                self.name = data["name"]
                self.ref1 = data["ref1"]
                self.ref2 = data["ref2"]
            else:
                print("Unknown Between Instruction")
                exit(0)
        elif "+" in instruction or "-" in instruction:
            self.type = Instruction_Type.RELATIVE_POSITION
            match = pattern_relative.search(instruction)
            if match:
                data = match.groupdict()
                self.name = data["name"]
                self.dx = int(data["dx"])
                self.dy = int(data["dy"])
                self.ref = data["ref"]
            else:
                print("Unknown Relative Instruction")
                exit(0)
        elif "," in instruction:
            self.type = Instruction_Type.ABSOLUTE_POSITION
            match = pattern_absolute.search(instruction)
            if match:
                data = match.groupdict()
                self.name = data["name"]
                self.x = int(data["x"])
                self.y = int(data["y"])
            else:
                print("Unknown Absolute Instruction")
                exit(0)
        else:
            print("Unknown Instruction")
            exit(0)

    def resolve(self) -> tuple[int, int]:
        print("Resolving Instruction")
        match self.type:
            case Instruction_Type.ABSOLUTE_POSITION:
                return self.x, self.y
            case Instruction_Type.RELATIVE_POSITION:
                from_pos = self.instruction_dict[self.ref].resolve()
                return from_pos[0] + self.dx, from_pos[1] + self.dy
            case Instruction_Type.BETWEEN:
                ref1_pos = self.instruction_dict[self.ref1].resolve()
                ref2_pos = self.instruction_dict[self.ref2].resolve()
                return (ref1_pos[0] + ref2_pos[0]) // 2, (ref1_pos[1] + ref2_pos[1]) // 2

    def __str__(self) -> str:
        match self.type:
            case Instruction_Type.ABSOLUTE_POSITION:
                return f"{self.name} is at {self.x},{self.y}"

            case Instruction_Type.RELATIVE_POSITION:
                return f"{self.name} is {self.dx:+d},{self.dy:+d} from {self.ref.name}"

            case Instruction_Type.BETWEEN:
                return f"{self.name} is between {self.ref1} and {self.ref2}"

    def __repr__(self) -> str:
        return self.__str__()


class TodaysPuzzle(Puzzle):
    def __init__(self) -> None:
        super().__init__()

    def solve_step1(self) -> int | str | None:
        Instruction.load_instructions(self.raw_items)
        shovel_pos = Instruction.instruction_dict["SHOVEL"].resolve()
        return f"{shovel_pos[0]},{shovel_pos[1]}"

    def solve_step2(self) -> int | str | None:
        Instruction.load_instructions(self.raw_items)
        x_pos = Instruction.instruction_dict["X"].resolve()
        return f"{x_pos[0]},{x_pos[1]}"

    def load_instructions(self):
        pass


if __name__ == "__main__":
    # starting step_1, test_mode
    today_s_puzzle = TodaysPuzzle()
    today_s_puzzle.resolve()

    # then step_1, prod_mode
    today_s_puzzle.prod_mode()
    today_s_puzzle.resolve()

    # Part 2
    print()
    # then step_2, test_mode
    today_s_puzzle.step2()
    # today_s_puzzle.resolve()

    # then step_2, prod_mode
    today_s_puzzle.prod_mode()
    today_s_puzzle.resolve()
