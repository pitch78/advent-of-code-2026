from common.Puzzle import Puzzle


class TodaysPuzzle(Puzzle):
    position_values = {"r": 1, "o": 2, "y": 3, "g": 4, "b": 5, "v": 6}

    def __init__(self) -> None:
        self.init_puzzle()
        super().__init__()

    def init_puzzle(self):
        self.current_pos = "r"
        self.distance = 0

    def solve_step1(self) -> int | str | None:
        self.init_puzzle()
        instructions = self.raw_items[0]
        for instruction in instructions:
            self.distance += self.go_to_next_pos_and_get_distance(instruction)
        return self.distance

    def solve_step2(self) -> int | str | None:
        self.init_puzzle()
        instructions = self.rearrange_instructions()
        for instruction in instructions:
            self.distance += self.go_to_next_pos_and_get_distance(instruction)
        return self.distance

    def go_to_next_pos_and_get_distance(self, next_pos: str) -> int:
        current_value = TodaysPuzzle.position_values[self.current_pos]
        next_value = TodaysPuzzle.position_values[next_pos]
        self.current_pos = next_pos
        if current_value == next_value:
            return 6
        if next_value > current_value:
            return next_value - current_value
        return next_value - current_value + 6

    def rearrange_instructions(self):
        return "".join(sorted(self.raw_items[0], key=lambda item: 7 if item == "r" else TodaysPuzzle.position_values[item], reverse=True))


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
    today_s_puzzle.resolve()

    # then step_2, prod_mode
    today_s_puzzle.prod_mode()
    today_s_puzzle.resolve()
