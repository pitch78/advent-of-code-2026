from common.Puzzle import Puzzle

WILDCARD = "?"


def line_ok(pattern_line: str, original_line: str) -> bool:
    for index in range(len(pattern_line)):
        if original_line[index] != WILDCARD and pattern_line[index] != original_line[index]:
            return False
    return True


def pattern_valid(patterns: list[str], line: str) -> str | None:
    for pattern in patterns:
        nb_pattern = len(line) // len(pattern) + 1
        if line_ok((pattern * nb_pattern)[:len(line)], line):
            return pattern
    return None


def get_patterns_from(initial_patterns: list[str], possible_sub: list[str]) -> list[str]:
    # every substitution is done
    if WILDCARD not in initial_patterns[0]:
        return initial_patterns
    current_substitution_index = initial_patterns[0].index(WILDCARD)
    pattern_list = []
    for pattern in initial_patterns:
        for sub_pattern in possible_sub:
            pattern_list.append(pattern[:current_substitution_index] + sub_pattern + pattern[current_substitution_index + 1:])
    return get_patterns_from(pattern_list, possible_sub)


def solve_known_wildcard(line: str, pattern_size:int) -> str | None:
    raw_pattern = list(line[:pattern_size])
    line = line[pattern_size:]
    while len(line) > 0:
        current_slice = line[:pattern_size]
        line = line[pattern_size:]
        for index, char in enumerate(current_slice):
            if char == WILDCARD:
                continue

            if raw_pattern[index] == WILDCARD:
                raw_pattern[index] = char
                continue

            # conflict, incorrect suit => can't build a raw_pattern
            if char != raw_pattern[index]:
                return None
    return "".join(raw_pattern)


class TodaysPuzzle(Puzzle):
    def __init__(self) -> None:
        super().__init__()

    def solve_step1(self) -> int | str | None:
        total_instructions = 0
        for line in self.raw_items:
            chars_set_in_line = set(line)
            chars_set_in_line.discard(WILDCARD)
            chars_in_line = list(chars_set_in_line)
            min_pattern_size = len(chars_in_line)
            # only one letter and / or "?" => no check to do.
            if min_pattern_size <= 1:
                total_instructions += 1
                continue
            for pattern_size in range(min_pattern_size, len(line) + 1):
                presolved_pattern = solve_known_wildcard(line, pattern_size)
                if presolved_pattern is None:
                    continue
                patterns = get_patterns_from([presolved_pattern], chars_in_line)
                pattern_validated = pattern_valid(patterns, line)
                if pattern_validated is not None:
                    total_instructions += pattern_size
                    break
        return total_instructions

    def solve_step2(self) -> int | str | None:
        line = "".join(self.raw_items)
        chars_set_in_line = set(line)
        chars_set_in_line.discard(WILDCARD)
        chars_in_line = list(chars_set_in_line)
        min_pattern_size = len(chars_in_line)
        for pattern_size in range(min_pattern_size, len(line) + 1):
            presolved_pattern = solve_known_wildcard(line, pattern_size)
            if presolved_pattern is None:
                continue
            patterns = get_patterns_from([presolved_pattern], chars_in_line)
            pattern_validated = pattern_valid(patterns, line)
            if pattern_validated is not None:
                return pattern_size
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
