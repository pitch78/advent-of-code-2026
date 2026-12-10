from enum import Enum

from common.Puzzle import Puzzle
from day_09.Trace import Trace, TraceType


class Direction(Enum):
    LEFT = (-1, 0)
    TOP = (0, -1)
    RIGHT = (1, 0)
    BOTTOM = (0, 1)

    @property
    def dx(self):
        return self.value[0]

    @property
    def dy(self):
        return self.value[1]


class TodaysPuzzle(Puzzle):
    def __init__(self) -> None:
        super().__init__()
        self.grid: list[list[Trace]] = []

    def solve_step1(self) -> int | str | None:
        self.grid = self.get_data_as_array(lambda x, y, trace_part: Trace(x, y, trace_part))
        for y, row in enumerate(self.grid):
            for x, item in enumerate(row):
                self.fetch_neighbor_of(item)

        update_done = True
        while update_done:
            update_done = False
            for y, row in enumerate(self.grid):
                for x, item in enumerate(row):
                    if item.type == TraceType.DAMAGED:
                        update_done |= self.try_to_infer(item)
        self.display_grid()
        return self.compute_print_time()

    def solve_step2(self) -> int | str | None:
        return None

    def fetch_neighbor_of(self, item: Trace):
        # LEFT TOP RIGHT BOTTOM
        for direction in Direction:
            neighbor: Trace | None = None
            neighbor_x, neighbor_y = item.x + direction.dx, item.y + direction.dy
            if 0 <= neighbor_y < len(self.grid) and 0 <= neighbor_x < len(self.grid[0]):
                neighbor = self.grid[neighbor_y][neighbor_x]
            else:
                neighbor = Trace(neighbor_x, neighbor_y, TraceType.OBSTRUCTION)
            match direction:
                case Direction.LEFT:
                    item.item_left = neighbor
                case Direction.TOP:
                    item.item_top = neighbor
                case Direction.RIGHT:
                    item.item_right = neighbor
                case Direction.BOTTOM:
                    item.item_bottom = neighbor

    def try_to_infer(self, item: Trace) -> bool:
        if item.item_left is None or item.item_top is None or item.item_right is None or item.item_bottom is None:
            return False

        possible = [t for t in TraceType if t not in (TraceType.UNKNOWN, TraceType.DAMAGED, TraceType.OBSTRUCTION)]

        # one unique solution patterns based on what can
        if (item.item_left.type != TraceType.DAMAGED and item.item_left.type.allow_right and
                item.item_right.type != TraceType.DAMAGED and item.item_right.type.allow_left):
            possible = [TraceType.HORIZONTAL]
        elif (item.item_top.type != TraceType.DAMAGED and item.item_top.type.allow_bottom and
                item.item_bottom.type != TraceType.DAMAGED and item.item_bottom.type.allow_top):
            possible = [TraceType.VERTICAL]
        elif (item.item_right.type != TraceType.DAMAGED and item.item_right.type.allow_left and
                item.item_bottom.type != TraceType.DAMAGED and item.item_bottom.type.allow_top):
            possible = [TraceType.TOP_LEFT_CORNER]
        elif (item.item_left.type != TraceType.DAMAGED and item.item_left.type.allow_right and
                item.item_bottom.type != TraceType.DAMAGED and item.item_bottom.type.allow_top):
            possible = [TraceType.TOP_RIGHT_CORNER]
        elif (item.item_right.type != TraceType.DAMAGED and item.item_right.type.allow_left and
                item.item_top.type != TraceType.DAMAGED and item.item_top.type.allow_bottom):
            possible = [TraceType.BOTTOM_LEFT_CORNER]
        elif (item.item_left.type != TraceType.DAMAGED and item.item_left.type.allow_right and
                item.item_top.type != TraceType.DAMAGED and item.item_top.type.allow_bottom):
            possible = [TraceType.BOTTOM_RIGHT_CORNER]
        # one unique solution patterns based on what can't
        elif not item.item_left.type.allow_right and not item.item_right.type.allow_left:
            possible = [TraceType.VERTICAL]
        elif not item.item_top.type.allow_bottom and not item.item_bottom.type.allow_top:
            possible = [TraceType.HORIZONTAL]
        elif (item.item_left.type == TraceType.OBSTRUCTION and (item.item_right.type.allow_left or item.item_right.type == TraceType.DAMAGED) and
            item.item_top.type == TraceType.OBSTRUCTION and (item.item_bottom.type.allow_top or item.item_bottom.type == TraceType.DAMAGED)):
            possible = [TraceType.TOP_LEFT_CORNER]
        elif (item.item_left.type == TraceType.OBSTRUCTION and (item.item_right.type.allow_left or item.item_right.type == TraceType.DAMAGED) and
            item.item_bottom.type == TraceType.OBSTRUCTION and (item.item_top.type.allow_bottom or item.item_top.type == TraceType.DAMAGED)):
            possible = [TraceType.BOTTOM_LEFT_CORNER]
        elif (item.item_right.type == TraceType.OBSTRUCTION and (item.item_left.type.allow_right or item.item_left.type == TraceType.DAMAGED) and
            item.item_top.type == TraceType.OBSTRUCTION and (item.item_bottom.type.allow_top or item.item_bottom.type == TraceType.DAMAGED)):
            possible = [TraceType.TOP_RIGHT_CORNER]
        elif (item.item_right.type == TraceType.OBSTRUCTION and (item.item_left.type.allow_right or item.item_left.type == TraceType.DAMAGED) and
            item.item_bottom.type == TraceType.OBSTRUCTION and (item.item_top.type.allow_bottom or item.item_top.type == TraceType.DAMAGED)):
            possible = [TraceType.BOTTOM_RIGHT_CORNER]
        else:
            # inferring if possible
            if not item.item_left.type.allow_right:
                possible = [t for t in possible if not t.allow_left]
            if not item.item_right.type.allow_left:
                possible = [t for t in possible if not t.allow_right]
            if not item.item_top.type.allow_bottom:
                possible = [t for t in possible if not t.allow_top]
            if not item.item_bottom.type.allow_top:
                possible = [t for t in possible if not t.allow_bottom]

        # One unique solution, let's update the
        if len(possible) == 1:
            item.type = possible[0]
            return True
        return False

    def display_grid(self) -> None:
        for row in self.grid:
            print("".join(item.type.value for item in row))
        print()

    def compute_print_time(self) -> int:
        total_print_time = 0
        for y, row in enumerate(self.grid):
            for x, item in enumerate(row):
                total_print_time += item.type.print_time * (1 + y + 1000 * x)
        return total_print_time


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
