import time


def format_duration(seconds: float) -> str:
    if seconds < 1e-3:
        return f"{seconds * 1e6:.0f} µs"
    if seconds < 1:
        return f"{seconds * 1e3:.1f} ms"
    return f"{seconds:.2f} s"


class Timer:
    def __init__(self):
        self.start_time = 0.0
        self.end_time = 0.0

    def start(self):
        self.start_time = time.perf_counter()
        return self

    def stop(self):
        self.end_time = time.perf_counter()
        return self

    @property
    def elapsed(self) -> float:
        return self.end_time - self.start_time

    def lap(self) -> float:
        """Seconds since start (or the previous lap), then restart."""
        now = time.perf_counter()
        elapsed, self.start_time = now - self.start_time, now
        return elapsed

    def print(self):
        print(f"Execution time: {format_duration(self.elapsed)}")
        return self


def start_timer():
    return Timer().start()
