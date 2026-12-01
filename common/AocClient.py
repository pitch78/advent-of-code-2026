import requests

AOC_YEAR = 2026
USER_AGENT = "personal Advent of Code helper script (fr.mesouts)"
TIMEOUT = 15


def get(path: str, session: str | None) -> requests.Response | None:
    """GET adventofcode.com/<year>/<path> with the session cookie; None if no session or network failure."""
    if not session:
        return None
    try:
        return requests.get(f"https://adventofcode.com/{AOC_YEAR}/{path}", cookies={"session": session},
                            headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
    except requests.RequestException:
        return None


def fetch_puzzle_page(day: int, session: str | None) -> str | None:
    response = get(f"day/{day}", session)
    return response.text if response is not None and response.status_code == 200 else None
