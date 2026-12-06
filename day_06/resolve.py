from collections import Counter, defaultdict
from enum import Enum

from common.Puzzle import Puzzle


class Direction(Enum):
    Right = 1
    Down = 2
    Left = 3
    Up = 4

    def next(self) -> Direction:
        suivante = (self.value % len(Direction)) + 1
        return Direction(suivante)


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

    def initialize_puzzle(self):
        self.puzzle_grid = [[]]
        self.corner_items = []
        self.current_piece = "?"
        self.current_pos_x = 0
        self.current_pos_y = 0
        self.current_direction = Direction.Right
        self.border_done = False
        self.links = defaultdict(list)

    def solve_step1(self) -> int | str | None:
        self.initialize_puzzle()
        for instruction in self.raw_items:
            main_node, other_nodes = instruction.split("-")
            for node in other_nodes.split(","):
                self.links[main_node].append(node)
                self.links[node].append(main_node)

        for node, neighbors in self.links.items():
            print(f"{node} -> {', '.join(neighbors)}")

        self.corner_items = [node for node, neighbors in self.links.items() if len(neighbors) == 2]
        print(self.corner_items)
        # 1) let's build borders like in real life puzzles
        self.current_piece = self.corner_items[0]
        self.puzzle_grid[self.current_pos_y].append(self.current_piece)
        self.current_pos_x = 1
        while not self.border_done:
            self.find_next_border_piece()
        print(self.puzzle_grid)
        print("Border done")
        # for item in border_items:
        # 2) now we just need to fill up from top left to bottom right
        self.fill_the_inside()
        # 3) then get the middle value
        return int(self.puzzle_grid[len(self.puzzle_grid) // 2][len(self.puzzle_grid[0]) // 2])

    def solve_step2(self) -> int | str | None:
        return None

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
