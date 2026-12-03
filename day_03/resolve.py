from common.Puzzle import Puzzle


class TodaysPuzzle(Puzzle):
    def __init__(self) -> None:
        super().__init__()

    def solve_step1(self) -> int | str | None:
        self.area = self.get_data_as_array()
        grid_width, grid_height = len(self.area[0]), len(self.area)
        squares_found = 0
        for y in range(grid_height - 1):
            for x in range(grid_width - 1):
                if self.area[y][x] == "#":
                    for next_corner_pos in range(x + 1, grid_width):
                        if self.area[y][next_corner_pos] == "#":
                            square_width = next_corner_pos - x
                            if y + square_width < grid_height and self.area[y + square_width][x] == "#" and self.area[y + square_width][next_corner_pos] == "#":
                                squares_found += 1
        return squares_found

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
