from collections import Counter, defaultdict
from enum import Enum

from common.Mode import Mode
from common.Puzzle import Puzzle
from common.Step import Step


class Direction(Enum):
    Right = 1
    Down = 2
    Left = 3
    Up = 4


class TodaysPuzzle(Puzzle):
    def __init__(self) -> None:
        super().__init__()
        self.puzzle_grid: list[list[str]] = [[]]
        self.corner_items: list[str] = []
        self.current_piece: str = "?"
        self.current_pos_x: int = 0
        self.current_pos_y: int = 0
        self.current_direction: Direction = Direction.Right
        self.border_done: bool = False
        self.links: dict[str, list[str]] = defaultdict(list)
        self.offset_x: int = 0
        self.offset_y: int = 0

    def initialize_puzzle(self):
        self.puzzle_grid = [[]]
        self.corner_items = []
        self.current_piece = "?"
        self.current_pos_x = 0
        self.current_pos_y = 0
        self.current_direction = Direction.Right
        self.border_done = False
        self.links = defaultdict(list)
        self.offset_x = 0
        self.offset_y = 0

    def solve_step1(self) -> int | str | None:
        self.initialize_puzzle()
        self.register_links()
        self.corner_items = [node for node, neighbors in self.links.items() if len(neighbors) == 2]

        # 1) let's build borders like in real life puzzles
        self.build_the_perimeter(0)
        # 2) now we just need to fill up from top left to bottom right
        self.fill_the_inside()
        # 3) get the central value
        return self.get_the_central_value()

    def get_the_central_value(self) -> int:
        return int(self.puzzle_grid[len(self.puzzle_grid) // 2][len(self.puzzle_grid[0]) // 2])

    def build_the_perimeter(self, corner_index: int = 0):
        self.current_piece = self.corner_items[corner_index]
        self.puzzle_grid[self.current_pos_y].append(self.current_piece)
        self.current_pos_x = 1
        while not self.border_done:
            self.find_next_border_piece()

    def register_links(self):
        for instruction in self.raw_items:
            main_node, other_nodes = instruction.split("-")
            for node in other_nodes.split(","):
                self.links[main_node].append(node)
                self.links[node].append(main_node)

    def solve_step2(self) -> int | str | None:
        self.build_puzzle(0)
        # print("#" * 75, "")
        for corner_index in range(4):
            # print(corner_index)
            # print("#" * 50)
            # self.display_dummy_puzzle()
            # self.display_puzzle_corners()
            # 3) if position OK => get the central value
            if self.is_orientation_valid():
                return self.get_poi_coordinates()
            self.flip_grid_horizontally()
            # 3) if position OK => get the central value
            if self.is_orientation_valid():
                return self.get_poi_coordinates()
            self.flip_grid_vertically()
            # 3) if position OK => get the central value
            if self.is_orientation_valid():
                return self.get_poi_coordinates()
            self.flip_grid_horizontally()
            # 3) if position OK => get the central value
            if self.is_orientation_valid():
                return self.get_poi_coordinates()
            # back to initial position, before rotation
            self.flip_grid_vertically()
            # self.display_puzzle_corners()
            # print("#" * 50)
            # print()
            self.rotate_90()
        return None

    def build_puzzle(self, corner_index: int):
        self.initialize_puzzle()
        self.register_links()
        self.corner_items = [node for node, neighbors in self.links.items() if len(neighbors) == 2]

        # 1) let's build borders like in real life puzzles
        self.build_the_perimeter(corner_index)
        # 2) now we just need to fill up from top left to bottom right
        self.fill_the_inside()

    def step_2_flip_test(self):
        self.puzzle_grid = [
            ["HG", "HG", "H", "HD", "HD"],
            ["HG", "HG", "H", "HD", "HD"],
            ["G", "G", "C", "D", "D"],
            ["BG", "BG", "B", "BD", "BD"],
            ["BG", "BG", "B", "BD", "BD"]
        ]
        self.display_dummy_puzzle()

        print("#" * 25, "")

        self.flip_grid_horizontally()
        self.display_dummy_puzzle()
        print("#" * 25, "")

        self.flip_grid_vertically()
        self.display_dummy_puzzle()
        print("#" * 25, "")

        self.flip_grid_horizontally()
        self.display_dummy_puzzle()

    def display_dummy_puzzle(self):
        for row in self.puzzle_grid:
            print(" ".join(f"{node:<4}" for node in row))

    def display_puzzle_corners(self):
        top_left = self.puzzle_grid[0][0]
        top_right = self.puzzle_grid[0][-1]
        bottom_left = self.puzzle_grid[-1][0]
        bottom_right = self.puzzle_grid[-1][-1]
        width = 4
        print(f"{top_left:<{width}} {top_right}\n{bottom_left:<{width}} {bottom_right}\n")

    def find_next_border_piece(self):
        for next_node in self.links[self.current_piece]:
            if next_node == self.current_piece:
                continue
            if len(self.links[next_node]) == 4:
                continue
            if any(next_node in row for row in self.puzzle_grid):
                continue
            self.current_piece = next_node
            break
        self.add_piece_to_puzzle_border()

    def add_piece_to_puzzle_border(self):
        match self.current_direction:
            case Direction.Right:
                self.puzzle_grid[self.current_pos_y].append(self.current_piece)
                if self.current_piece in self.corner_items:
                    self.current_direction = Direction.Down
                    self.current_pos_y += 1
                else:
                    self.current_pos_x += 1
            case Direction.Down:
                self.puzzle_grid.append([""] * (self.current_pos_x + 1))
                self.puzzle_grid[self.current_pos_y][self.current_pos_x] = self.current_piece
                if self.current_piece in self.corner_items:
                    self.current_direction = Direction.Left
                    self.current_pos_x -= 1
                else:
                    self.current_pos_y += 1
            case Direction.Left:
                self.puzzle_grid[self.current_pos_y][self.current_pos_x] = self.current_piece
                if self.current_piece in self.corner_items:
                    self.current_direction = Direction.Up
                    self.current_pos_y -= 1
                else:
                    self.current_pos_x -= 1
            case Direction.Up:
                self.puzzle_grid[self.current_pos_y][self.current_pos_x] = self.current_piece
                if self.current_piece in self.corner_items:
                    self.current_direction = Direction.Right
                    self.current_pos_x += 1
                else:
                    self.current_pos_y -= 1

        self.border_done = self.current_pos_x == 0 and self.current_pos_y == 0

    def fill_the_inside(self):
        for y in range(1, len(self.puzzle_grid) - 1):
            for x in range(1, len(self.puzzle_grid[0]) - 1):
                # looking for top left match
                top_neighbor = self.links[self.puzzle_grid[y - 1][x]]
                left_neighbor = self.links[self.puzzle_grid[y][x - 1]]
                next = list(set(top_neighbor) & set(left_neighbor))
                next.remove(self.puzzle_grid[y - 1][x - 1])
                self.puzzle_grid[y][x] = next[0]

    def find_pos_of(self, value) -> tuple[int, int] | None:
        for y, row in enumerate(self.puzzle_grid):
            for x, node in enumerate(row):
                if node == value:
                    return x, y
        return None

    def is_orientation_valid(self) -> bool:
        pos1 = self.find_pos_of("1")
        pos2 = self.find_pos_of("2")
        pos3 = self.find_pos_of("3")

        target1 = (47, 30) if self.mode == Mode.PROD else (11, 20)
        target2 = (29, 59) if self.mode == Mode.PROD else (10, 22)
        target3 = (56, 35) if self.mode == Mode.PROD else (12, 20)

        self.offset_x = target1[0] - pos1[0]
        self.offset_y = target1[1] - pos1[1]
        # print(f"↗ {self.offset_x},{self.offset_y}")
        pos1 = pos1[0] + self.offset_x, pos1[1] + self.offset_y
        pos2 = pos2[0] + self.offset_x, pos2[1] + self.offset_y
        pos3 = pos3[0] + self.offset_x, pos3[1] + self.offset_y

        # print(f"#1 {pos1} <==> {target1}\n#2 {pos2} <==> {target2}\n#3 {pos3} <==> {target3}\n")
        return pos1 == target1 and pos2 == target2 and pos3 == target3

    def transpose_grid(self):
        grid_size = len(self.puzzle_grid)
        for y in range(grid_size):
            for x in range(y + 1, grid_size):
                self.puzzle_grid[y][x], self.puzzle_grid[x][y] = self.puzzle_grid[x][y], self.puzzle_grid[y][x]

    def flip_grid_horizontally(self):
        grid_size = len(self.puzzle_grid)
        for y in range(len(self.puzzle_grid)):
            for x in range(len(self.puzzle_grid[0]) // 2):
                self.puzzle_grid[y][x], self.puzzle_grid[y][grid_size - x - 1] = self.puzzle_grid[y][grid_size - x - 1], self.puzzle_grid[y][x]

    def flip_grid_vertically(self):
        grid_size = len(self.puzzle_grid)
        for y in range(grid_size // 2):
            for x in range(grid_size):
                self.puzzle_grid[y][x], self.puzzle_grid[grid_size - y - 1][x] = self.puzzle_grid[grid_size - y - 1][x], self.puzzle_grid[y][x]

    def rotate_90(self):
        self.transpose_grid()
        self.flip_grid_horizontally()

    def get_poi_coordinates(self):
        pos = self.find_pos_of("2026" if self.mode == Mode.PROD else "7")
        # print(f"{pos[0]},{pos[1]} => {pos[0] + self.offset_x},{pos[1] + self.offset_y}")
        return f"{pos[0] + self.offset_x},{pos[1] + self.offset_y}"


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
