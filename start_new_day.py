import os
import pathlib
import re
import shutil

import numpy as np

from common import AocClient
from common.AocExample import part1_example, part1_expected
from common.Loader import Loader

my_aoc_cookie: str = os.environ["AOC_SESSION"]
current_aoc_year = AocClient.AOC_YEAR


def create_new_puzzle():
    need_to_create_new_puzzle, new_puzzle_day_number = __get_new_puzzle_infos()
    if need_to_create_new_puzzle:
        __create_new_puzzle_folder(new_puzzle_day_number)
    __check_prod_input(new_puzzle_day_number)
    __check_test_input(new_puzzle_day_number)


def __get_new_puzzle_infos() -> (bool, int):
    puzzle_folder_name_regex: str = r"day_\d{2}$"

    # Search for existing day folders
    current_path = pathlib.Path(__file__).parent.resolve()
    available_days_num = [int(f.name[4:]) for f in os.scandir(current_path) if f.is_dir() and re.fullmatch(puzzle_folder_name_regex, f.name)]
    if not available_days_num:
        return True, 1

    last_day = np.max(available_days_num)
    # If all input files are there and not empty, we can assume that the day is ok and we need to jump to the next one
    if __last_day_inputs_ok(last_day):
        return True, last_day + 1
    # Current day not yet completed
    return False, last_day


def __create_new_puzzle_folder(new_puzzle_day_number) -> None:
    if (new_puzzle_day_number > 12 and current_aoc_year > 2024) or (new_puzzle_day_number > 24 and current_aoc_year < 2025):
        print("See you next year 🥳")
        exit()
    with Loader(f"Creating new folder for day {new_puzzle_day_number}...") as folder_loader:
        shutil.copytree('day_skeleton', f"day_{new_puzzle_day_number:02}")
        folder_loader.stop("created.")


def __check_prod_input(new_puzzle_day_number):
    if not __prod_input_ok(new_puzzle_day_number):
        __dl_last_day_input(new_puzzle_day_number)


def __check_test_input(day_number):
    # Never overwrite an existing input_test
    if __test_input_ok(day_number):
        return
    with Loader(f"Looking for the example of day {day_number}...") as loader:
        page = AocClient.fetch_puzzle_page(day_number, my_aoc_cookie)
        example, rule = part1_example(page) if page else (None, "page not available")
        if example is None:
            loader.stop(f"not found ({rule}), fill input_test by hand", False)
            return
        with open(f"day_{day_number:02}/input_test", 'w') as input_file:
            input_file.write(example)
        loader.stop(f"written ({rule}), please check it.")
    __write_expected(page, day_number)

def __write_expected(page, day_number):
    path = f"day_{day_number:02}/expected_test"
    # Never overwrite a non-empty expected_test
    if __input_file_ok(path):
        return
    answer, how, warning = part1_expected(page)
    if answer is None:
        print(f"Expected answer not found ({how}), use resolve(N) by hand.")
    elif warning:
        print(f"{answer} found but depends on parameters ({warning}), not written: use resolve({answer}) if your solver handles them.")
    else:
        with open(path, 'w') as expected_file:
            expected_file.write(answer + "\n")
        print(f"expected_test written ({answer}, {how}), to check. If you switch input_test to another example, edit expected_test too.")

def __dl_last_day_input(last_day):
    with Loader(f"Downloading input for day {last_day}...") as dl_loader:
        aoc_input_response = AocClient.get(f"day/{last_day}/input", my_aoc_cookie)
        if aoc_input_response is None or aoc_input_response.status_code != 200:
            dl_loader.stop(f"Not available", False)
            return
        with open(f"day_{last_day:02}/input", 'w') as input_file:
            input_file.write(aoc_input_response.text)
        dl_loader.stop()

def __last_day_inputs_ok(last_day):
    return __test_input_ok(last_day) and __prod_input_ok(last_day)

def __test_input_ok(day_number):
    input_file_path = f"day_{day_number:02}/input_test"
    return __input_file_ok(input_file_path)

def __prod_input_ok(day_number):
    input_file_path = f"day_{day_number:02}/input"
    return __input_file_ok(input_file_path)

def __input_file_ok(input_file_path):
    return os.path.isfile(input_file_path) and os.path.getsize(input_file_path) > 0

if __name__ == "__main__":
    create_new_puzzle()
