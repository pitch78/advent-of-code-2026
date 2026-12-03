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
        self.area = self.get_data_as_array()
        grid_width, grid_height = len(self.area[0]), len(self.area)
        squares_found = 0
        for y in range(grid_height - 1):
            for x in range(grid_width - 1):
                # corner_1 (x, y)
                if self.area[y][x] == "#":
                    for next_corner_pos_y in range(y, grid_height):
                        for next_corner_pos_x in range(x + 1, grid_width):
                            if self.area[next_corner_pos_y][next_corner_pos_x] == "#":
                                square_offset_x = next_corner_pos_x - x
                                square_offset_y = next_corner_pos_y - y
                                # corner_2 (x+square_offset_x, y+square_offset_y) => (next_corner_pos_x, next_corner_pos_y)
                                # corner_3 (x-square_offset_y, y+square_offset_x)
                                corner_3_x = x - square_offset_y
                                corner_3_y = y + square_offset_x
                                # corner_4 (x+square_offset_x+square_offset_y, y+square_offset_y+square_offset_x) => (next_corner_pos_x+square_offset_y, next_corner_pos_ysquare_offset_x)
                                corner_4_x = corner_3_x + square_offset_x
                                corner_4_y = corner_3_y + square_offset_y
                                if (0 <= corner_3_x < grid_width and 0 <= corner_3_y < grid_height
                                        and 0 <= corner_4_x < grid_width and 0 <= corner_4_y < grid_height
                                        and self.area[corner_3_y][corner_3_x] == "#" and self.area[corner_4_y][corner_4_x] == "#"):
                                    squares_found += 1
        return squares_found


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
