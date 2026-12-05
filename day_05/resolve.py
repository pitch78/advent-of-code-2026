from common.Puzzle import Puzzle
from Button import *


class TodaysPuzzle(Puzzle):
    def __init__(self) -> None:
        super().__init__()
        self.buttons: list[Button] = []
        self.solutions: set[int] = set()

    def solve_step1_v1(self) -> int | str | None:
        self.load_buttons()
        solutions: set[int] = set()
        for btn_1 in self.buttons:
            for btn_2 in self.buttons:
                for btn_3 in self.buttons:
                    solutions.add(btn_3.action(btn_2.action(btn_1.action(0))))
        print(sorted(solutions))
        return sum(solutions)

    def solve_step1(self) -> int | str | None:
        self.load_buttons()
        self.solutions = {0}
        for btn_counter in range(3):
            self.push_a_new_button()
        return sum(self.solutions)

    def solve_step2(self) -> int | str | None:
        self.load_buttons()
        self.solutions = {0}
        total_solutions = 1
        new_solutions_found = True
        while new_solutions_found:
            self.push_a_new_button()
            new_total_solutions = len(self.solutions)
            new_solutions_found = new_total_solutions > total_solutions
            total_solutions = new_total_solutions
        return sum(self.solutions)

    def load_buttons(self):
        self.buttons = []
        for button_command in self.raw_items[0][1:-1].split("] ["):
            btn = Button(button_command)
            self.buttons.append(btn)

    def push_a_new_button(self):
        for value in self.solutions.copy():
            for btn in self.buttons:
                btn_result = btn.action(value)
                if btn_result < 10000:
                    self.solutions.add(btn_result)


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
