import os
import sys
from itertools import cycle
from threading import Lock, Thread
from time import sleep


class _Stream:
    """Stdout/stderr proxy: prints complete lines above the spinner instead of on it."""

    def __init__(self, loader, real):
        self._loader = loader
        self._real = real
        self._buffer = ""

    def write(self, text):
        self._buffer += text
        head, sep, self._buffer = self._buffer.rpartition("\n")
        if sep:
            self._loader._emit(self._real, head + sep)
        return len(text)

    def flush(self):
        self._real.flush()

    def flush_partial(self):
        # Partial line left in the buffer: print it on its own line
        if self._buffer:
            self._loader._emit(self._real, self._buffer + "\n")
            self._buffer = ""

    def __getattr__(self, name):
        return getattr(self._real, name)


class Loader:
    def __init__(self, run_description: str = "Loading...", end_description: str = "Done."):
        self._done = False
        self._steps = ["⢿", "⣻", "⣽", "⣾", "⣷", "⣯", "⣟", "⡿"]
        # self._steps = ["▁", "▂", "▃", "▄", "▅", "▆", "▇", "█", "▇", "▆", "▅", "▄", "▃", "▁"]
        self._timeout = 0.1
        self._desc = run_description
        self._end = end_description
        self._progress = ""
        self._success = True
        # No animation when output is redirected (file, pipe); the IDE run console handles \r
        self._animated = sys.stdout.isatty() or "PYCHARM_HOSTED" in os.environ
        self._thread = Thread(target=self._animate, daemon=True)
        # Shared by the animation thread and the stdout/stderr proxies
        self._lock = Lock()
        self._frame = ""
        self._width = 0
        self._out = None
        self._err = None
        self._proxies = ()

    def start(self):
        if self._animated and self._out is None:
            # Real streams are saved here, not in __init__
            self._out, self._err = sys.stdout, sys.stderr
            self._proxies = (_Stream(self, self._out), _Stream(self, self._err))
            sys.stdout, sys.stderr = self._proxies
        self._thread.start()
        return self

    def is_alive(self):
        return self._thread.is_alive()

    def _animate(self):
        if not self._animated:
            return
        for c in cycle(self._steps):
            if self._done:
                break
            with self._lock:
                self._frame = f"{c} {self._desc}{self._progress}"
                self._draw()
            sleep(self._timeout)
    # Lock must be held. \r + spaces + \r: ANSI erase is not reliable in the IDE console
    def _draw(self):
        out = self._out or sys.stdout
        self._width = max(self._width, len(self._frame))
        out.write(f"\r{self._frame}")
        out.flush()
    def _clear(self):
        out = self._out or sys.stdout
        out.write("\r" + " " * self._width + "\r")
        out.flush()
        self._width = 0
    def _emit(self, real, text):
        with self._lock:
            self._clear()
            real.write(text)
            real.flush()
            if self._frame:
                self._draw()

    def __enter__(self):
        return self.start()

    def progress(self, value, suffix: str = ""):
        self._progress = f" {value}{suffix}"

    def stop(self, result_description: str = None, success: bool = True):
        # Idempotent: only the first call prints
        if self._done:
            return
        if result_description != None:
            self._end = result_description
        self._success = success
        self._done = True
        # Wait for the last frame so nothing is drawn after the final message
        if self._thread.is_alive():
            self._thread.join()
        if self._animated:
            for proxy in self._proxies:
                proxy.flush_partial()
            with self._lock:
                self._frame = ""
                self._clear()
                if self._out is not None:
                    sys.stdout, sys.stderr = self._out, self._err
                    self._out = self._err = None
        print(f"{'✅' if self._success else '❌'} {self._desc}{self._end}", flush=True)

    def __exit__(self, exc_type, exc_value, tb):
        # Failure on exception (short name), which is not swallowed
        self.stop(None if exc_type is None else exc_type.__name__, exc_type is None)


if __name__ == "__main__":
    # with Loader() as l:
    #     for i in range(10):
    #         l.progress(10 * i)
    #         sleep(0.25)

    loader = Loader().start()
    for i in range(20):
        # loader.progress(5*i)
        sleep(0.1)
    loader.stop()

    loader = Loader().start()
    for i in range(20):
        loader.progress(5 * i)
        sleep(0.1)
    loader.stop(success=False)
