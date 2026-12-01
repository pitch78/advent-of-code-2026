import math

from common.Puzzle import Puzzle


class TodaysPuzzle(Puzzle):

    def __init__(self) -> None:
        super().__init__()
        self._id_counters: dict[str, int] = {}

    def solve_step1(self) -> int | str | None:
        self._load_items()
        return self._get_solution(True)


    def solve_step2(self) -> int | str | None:
        self._load_items()
        return self._get_solution(False)

    def _load_items(self):
        self._id_counters = {}
        for line in self.raw_items:
            self._add_id(int(line))

    def _add_id(self, key):
        self._id_counters[key] = self._id_counters.get(key, 0) + 1

    def _get_solution(self, reverse_items_order: bool = True) -> int:
        # expected, simple sort, based on rules
        # sorted_dict = dict(sorted(self._id_counters.items(), key=lambda counter_item: counter_item[1], reverse=reverse_items_order))

        # extra sort not expected to match solutions...
        sorted_dict = dict(sorted(self._id_counters.items(), key=lambda counter_item: ((-1 if reverse_items_order else 1) * counter_item[1], counter_item[0])))
        key_list = [int(k) for k in list(sorted_dict.keys())[:3]]
        return math.prod(key_list)


if __name__ == "__main__":
    # starting step_1, test_mode
    today_s_puzzle = TodaysPuzzle()
    today_s_puzzle.resolve(186276)

    # then step_1, prod_mode
    today_s_puzzle.prod_mode()
    today_s_puzzle.resolve()

    # Part 2
    print()
    # then step_2, test_mode
    today_s_puzzle.step2()
    today_s_puzzle.resolve(193050)

    # then step_2, prod_mode
    today_s_puzzle.prod_mode()
    today_s_puzzle.resolve()
