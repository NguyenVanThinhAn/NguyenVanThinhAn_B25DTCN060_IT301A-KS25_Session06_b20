"""Đo thời gian (timeit) và bộ nhớ đỉnh (tracemalloc) giữa summary_slow và summary_fast."""
import platform
import sys
import timeit
import tracemalloc

from bao_cao_ca import summary_fast, summary_slow


def make_trips(n):
    """Tạo n cuốc mẫu giống kịch bản chạy thử."""
    return [(f"BK{k}", "CANCELLED" if k % 7 == 0 else "DONE", 20000 + k % 5 * 1000) for k in range(n)]


def measure_peak_memory(func, trips, top):
    """Đo bộ nhớ đỉnh (bytes) của func(trips, top) bằng tracemalloc."""
    tracemalloc.start()
    func(trips, top)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak


if __name__ == "__main__":
    print(f"Python: {sys.version.split()[0]} | Máy: {platform.machine()} {platform.system()}")
    for n in (2000, 4000, 8000):
        trips = make_trips(n)
        t_slow = timeit.timeit(lambda: summary_slow(trips, 3), number=1)
        t_fast = timeit.timeit(lambda: summary_fast(trips, 3), number=10) / 10
        mem_slow = measure_peak_memory(summary_slow, trips, 3)
        mem_fast = measure_peak_memory(summary_fast, trips, 3)
        print(f"n={n}: slow_t={t_slow:.6f}s, fast_t={t_fast:.6f}s, slow_peak={mem_slow}B, fast_peak={mem_fast}B")
