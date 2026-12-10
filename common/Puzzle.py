import os
import re
from time import time, sleep
from typing import Callable, TypeVar

from common import AocClient
from common.AocExample import part1_example, part2_example, part2_expected
from common.Loader import Loader
from common.Mode import Mode
from common.Step import Step

T = TypeVar("T")


class Puzzle:
    def __init__(self, mode: Mode = Mode.TEST, step: Step = Step.STEP_1, split_by: str = "\n") -> None:
        self.mode = mode
        self.step: Step = step
        self.split_by: str = split_by
        self.raw_items: list[str] = []
        self.step_loader: Loader | None = None
        self.load_data()

    def _input_path(self) -> str:
        base = f"./input{'' if self.mode == Mode.PROD else '_test'}"
        # Step 2 uses its own file only if it exists and is not empty
        if self.step == Step.STEP_2 and os.path.isfile(f"{base}_2") and os.path.getsize(f"{base}_2") > 0:
            return f"{base}_2"
        return base

    # TEST only: expected_test (step 1) / expected_test_2 (step 2, no fallback). Missing or empty -> None
    def _expected_from_file(self) -> int | str | None:
        if self.mode != Mode.TEST:
            return None
        path = "./expected_test_2" if self.step == Step.STEP_2 else "./expected_test"
        if not os.path.isfile(path):
            return None
        with open(path, "r") as expected_file:
            raw = expected_file.read().strip()
        if not raw:
            return None
        return int(raw) if re.fullmatch(r"-?\d+", raw) else raw
    def load_data(self) -> None:
        with open(self._input_path(), "r") as input_file:
            self.raw_items = [item for item in input_file.read().split(self.split_by)]

            # remove trailing blank lines
            while len(self.raw_items[-1].strip()) == 0:
                del self.raw_items[-1]

    # Debug helper, not supposed to be used in regular usage
    def display_raw_data(self):
        for item in self.raw_items:
            print(item)

    def display_area(self):
        for item in self.area:
            print("".join(item))

    def get_data_as_array(self, transform: Callable[[int, int, str], T] = None) -> list[list[str | T]]:
        return [list(line) if transform is None else [transform(column_index, line_index, item) for column_index, item in enumerate(line)] for line_index, line in enumerate(self.raw_items)]

    # Wrapper around, current day solvers. Handle execution timing and response display
    def resolve(self, expected_result: int | str | None = None) -> None:
        # A manual value has priority over the expected_test file
        if expected_result is None:
            expected_result = self._expected_from_file()
        self.step_loader = Loader(f"Part#{self.step.value} {self.mode.value}").start()
        start = time()
        try:
            if self.step == Step.STEP_1:
                solution = self.solve_step1()
            else:
                solution = self.solve_step2()
        except BaseException as e:
            # Never leave the spinner running (error or Ctrl-C)
            self.step_loader.stop("interrupted" if isinstance(e, KeyboardInterrupt) else type(e).__name__, False)
            raise
        end = time()
        must_exit, sum_up = self.__display_current_solution(expected_result, solution, end - start)
        self.step_loader.stop(sum_up, not must_exit)
        if must_exit:
            exit()

    def progress(self, value: int | str) -> None:
        if self.step_loader is not None:
            self.step_loader.progress(value)

    # No response, no solution found
    def solve_step1(self) -> int | str | None:
        return None

    # No response, no solution found
    def solve_step2(self) -> int | str | None:
        return None

    def step1(self):
        self.__set_step(Step.STEP_1)

    def step2(self):
        self.__ensure_part2_example()
        self.__set_step(Step.STEP_2)

    def prod_mode(self):
        self.__set_mode(Mode.PROD)

    def test_mode(self):
        self.__set_mode(Mode.TEST)

    def dummy(self):
        pass

    # Write input_test_2 from the puzzle page (part 2 is only visible once part 1 is solved). Never raises.
    # .example2_checked: part 2 already analysed, do not fetch again
    def __ensure_part2_example(self) -> None:
        day_match = re.fullmatch(r"day_(\d{2})", os.path.basename(os.getcwd()))
        if not day_match or os.path.isfile("./.example2_checked") \
                or (os.path.isfile("./input_test_2") and os.path.getsize("./input_test_2") > 0):
            return
        with Loader("Looking for the part 2 example...") as loader:
            page = AocClient.fetch_puzzle_page(int(day_match.group(1)), os.environ.get("AOC_SESSION"))
            if page is None:
                loader.stop("page not available", False)
                return
            example, rule = part2_example(page, part1_example(page)[0])
            if rule == "part 2 not unlocked":
                loader.stop(f"none ({rule})")
                return
            open("./.example2_checked", "w").close()
            messages = []
            if example is not None:
                with open("./input_test_2", "w") as input_file:
                    input_file.write(example)
                messages.append("input_test_2 written, please check it.")
            else:
                messages.append(f"no own example ({rule})")
            # Own example: its answer. Same example as part 1: only if input_test comes from the tool (expected_test exists)
            if example is not None or self.__file_not_empty("./expected_test"):
                messages.append(self.__write_expected_2(page, example is not None))
            loader.stop(" ".join(messages))
    @staticmethod
    def __file_not_empty(path: str) -> bool:
        return os.path.isfile(path) and os.path.getsize(path) > 0
    # Returns a short console message. Never overwrites a non-empty expected_test_2
    def __write_expected_2(self, page: str, own_example: bool) -> str:
        if self.__file_not_empty("./expected_test_2"):
            return "expected_test_2 kept."
        answer, how, warning = part2_expected(page, own_example)
        if answer is None:
            return f"expected answer not found ({how})."
        if warning:
            return f"{answer} found but depends on parameters ({warning}), not written."
        with open("./expected_test_2", "w") as expected_file:
            expected_file.write(answer + "\n")
        return f"expected_test_2 written ({answer}, {how}), to check."
    def __set_mode(self, mode: Mode):
        self.mode = mode
        self.load_data()

    def __set_step(self, step: Step, force_test_mode: bool = True):
        self.step = step
        if force_test_mode:
            self.test_mode()

    def __display_current_solution(self, expected_result: int | None, solution: int | str | None, duration: float):
        # TEST: found if equals expected_result. PROD: no expected value, found if a solution is returned
        found = solution is not None and (expected_result is None or expected_result == solution)
        if found:
            duration_str: str = "" if self.mode == Mode.TEST else f" (in {duration:.2f}s)"
            return False, f" {duration_str}: {solution}"
        elif solution is not None and expected_result is not None:
            return True, f" 😩: Got: {solution}, but {expected_result} expected"
        return True, f": ???\nYou can do it 💪🏻"
