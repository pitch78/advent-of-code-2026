from common.Puzzle import Puzzle
from common.Step import Step

class TodaysPuzzle(Puzzle):
    def __init__(self) -> None:
        super().__init__()

    def solve_step1(self) -> int | str | None:
        self.load_config()
        step = 1
        while len(self.seed) < self.password_end:
            self.seed += self.seed[step-1:2*step-1][::-1]
            step += 1
        return self.seed[self.password_start:self.password_end]

    def solve_step2(self) -> int | str | None:
        self.load_config()
        step = 1
        while len(self.seed) < self.password_end:
            self.seed += self.seed[step-1:2*step-1][::-1]
            step += 1
        return self.seed[self.password_start:self.password_end]

    def load_config(self):
        self.seed = self.raw_items[0].split(": ")[1]
        self.password_start = int(self.raw_items[1].split(": ")[1])-1 + 100000000000000 if self.step == Step.STEP_1 else 0
        self.password_length = int(self.raw_items[2].split(": ")[1])
        self.password_end = self.password_start + self.password_length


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
