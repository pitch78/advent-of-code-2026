import heapq

Position = tuple[int, int]


class Labyrinth:
    ROBOT = "@"
    SHELTER = "S"
    WALL = "#"
    FREE_COST = 1
    TRACE = "+"
    TRACE_STYLE = "\033[97;41m"  # white on red
    STYLE_RESET = "\033[0m"
    NEIGHBOR_OFFSETS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    def __init__(self, grid: list[str]) -> None:
        self.grid: list[list[str]] = [list(line) for line in grid]
        self.robots: list[Position] = self._find(self.ROBOT)
        self.shelters: list[Position] = self._find(self.SHELTER)
        self.paths: list[list[Position]] = [[] for _ in self.robots]

    def _find(self, symbol: str) -> list[Position]:
        return [(row, column) for row, line in enumerate(self.grid) for column, cell in enumerate(line) if cell == symbol]

    def display(self) -> None:
        print(f"Robots: {self.robots}")
        print(f"Shelters: {self.shelters}")
        print(f"Steps: {self._steps_labels()}")
        traces = self._solved_traces()
        for row, line in enumerate(self.grid):
            print("".join(self._render_cell(row, column, cell, traces) for column, cell in enumerate(line)))

    def _steps_labels(self) -> list[int | str]:
        return [len(path) if self.is_solved(path_index) else "?" for path_index, path in enumerate(self.paths)]

    def get_total_instructions(self) -> int:
        return sum(len(path) - 1 for path in self.paths)

    def is_solved(self, path_index: int) -> bool:
        return len(self.paths[path_index]) > 0

    def _solved_traces(self) -> set[Position]:
        """Cells crossed by solved paths, start and end included."""
        traces: set[Position] = set()
        for path_index in range(len(self.robots)):
            if self.is_solved(path_index):
                traces.update(self.paths[path_index])
        return traces

    def _render_cell(self, row: int, column: int, cell: str, traces: set[Position]) -> str:
        if (row, column) in traces:
            symbol = cell if cell in (self.ROBOT, self.SHELTER) else self.TRACE
            return f"{self.TRACE_STYLE}{symbol}{self.STYLE_RESET}"
        return cell

    def find_path_with_dijkstra(self, path_index: int) -> None:
        """Stores in paths the shortest path from robots[path_index] to shelters[path_index]; walls are impassable, every other cell costs 1."""
        start = self.robots[path_index]
        destination = self.shelters[path_index]
        _, previous_positions = self._compute_costs_from(start, destination)
        path = self._rebuild_path(previous_positions, start, destination)
        self.paths[path_index] = path

    def _compute_costs_from(self, start: Position, destination: Position) -> tuple[dict[Position, int], dict[Position, Position]]:
        costs: dict[Position, int] = {start: 0}
        previous_positions: dict[Position, Position] = {}
        to_visit: list[tuple[int, Position]] = [(0, start)]
        while to_visit:
            current_cost, current = heapq.heappop(to_visit)
            if current == destination:
                break
            if current_cost > costs[current]:
                continue  # outdated entry, a cheaper way to this cell was already found
            for neighbor in self._neighbors(current):
                new_cost = current_cost + self.FREE_COST
                if new_cost < costs.get(neighbor, float("inf")):
                    costs[neighbor] = new_cost
                    previous_positions[neighbor] = current
                    heapq.heappush(to_visit, (new_cost, neighbor))
        return costs, previous_positions

    def _neighbors(self, position: Position) -> list[Position]:
        row, column = position
        candidates = [(row + row_offset, column + column_offset) for row_offset, column_offset in self.NEIGHBOR_OFFSETS]
        return [candidate for candidate in candidates if self._is_inside_grid(candidate) and not self._is_wall(candidate)]

    def _is_inside_grid(self, position: Position) -> bool:
        row, column = position
        return 0 <= row < len(self.grid) and 0 <= column < len(self.grid[row])

    def _is_wall(self, position: Position) -> bool:
        row, column = position
        return self.grid[row][column] == self.WALL

    @staticmethod
    def _rebuild_path(previous_positions: dict[Position, Position], start: Position, destination: Position) -> list[Position]:
        if destination != start and destination not in previous_positions:
            return []
        path = [destination]
        while path[-1] != start:
            path.append(previous_positions[path[-1]])
        path.reverse()
        return path
