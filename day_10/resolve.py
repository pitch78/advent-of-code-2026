import math

from common.Puzzle import Puzzle
from Labyrinth import Labyrinth
from day_10.Labyrinth import Labyrinth


class TodaysPuzzle(Puzzle):
    def __init__(self) -> None:
        super().__init__()
        self.labyrinths: list[Labyrinth] = []

    def load_labyrinths(self) -> list[Labyrinth]:
        labyrinths: list[Labyrinth] = []
        current: list[str] = []
        for line in self.raw_items:
            if line.strip():
                current.append(line)
            elif current:
                labyrinths.append(Labyrinth(current))
                current = []
        if current:
            labyrinths.append(Labyrinth(current))
        return labyrinths

    def display_puzzle(self) -> None:
        for labyrinth in self.labyrinths:
            labyrinth.display()
            print()

    def solve_step1(self) -> int | str | None:
        self.load_config()
        self.display_puzzle()
        return math.prod(labyrinth.get_total_instructions() for labyrinth in self.labyrinths)

    def solve_step2(self) -> int | str | None:
        return None

    def load_config(self):
        self.labyrinths = self.load_labyrinths()
        for labyrinth in self.labyrinths:
            for robot_index in range(len(labyrinth.robots)):
                labyrinth.find_path_with_dijkstra(robot_index)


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
