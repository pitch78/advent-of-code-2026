import re
from collections import Counter

from common.Puzzle import Puzzle


class TodaysPuzzle(Puzzle):
    def __init__(self) -> None:
        super().__init__()

    def solve_step1(self) -> int | str | None:
        digit_counter = Counter()
        links:list[tuple[int, int]] = []
        for instruction in self.raw_items:
            main_node, other_nodes = instruction.split("-")
            for node in other_nodes.split(","):
                digit_counter[main_node] += 1
                digit_counter[node] += 1
                if int(node) > int(main_node):
                    links.append((int(main_node), int(node)))
                else:
                    links.append((int(node), int(main_node)))
        print(digit_counter)
        for a, b in links:
            print(f"{a} -> {b}")
        return 6

    def solve_step2(self) -> int | str | None:
        return None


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
