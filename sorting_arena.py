"""Sorting Algorithm Arena
بتقارن 6 خوارزميات ترتيب على أنواع بيانات مختلفة (وقت + عدد المقارنات).
تشغيل:  python sorting_arena.py
"""
import random
import sys
import time

sys.setrecursionlimit(10000)


class Stats:
    def __init__(self):
        self.comparisons = 0


def bubble_sort(a, s):
    a = a[:]
    n = len(a)
    for i in range(n):
        swapped = False
        for j in range(n - i - 1):
            s.comparisons += 1
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a


def selection_sort(a, s):
    a = a[:]
    n = len(a)
    for i in range(n):
        m = i
        for j in range(i + 1, n):
            s.comparisons += 1
            if a[j] < a[m]:
                m = j
        a[i], a[m] = a[m], a[i]
    return a


def insertion_sort(a, s):
    a = a[:]
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0:
            s.comparisons += 1
            if a[j] > key:
                a[j + 1] = a[j]
                j -= 1
            else:
                break
        a[j + 1] = key
    return a


def merge_sort(a, s):
    if len(a) <= 1:
        return a[:]
    mid = len(a) // 2
    left, right = merge_sort(a[:mid], s), merge_sort(a[mid:], s)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        s.comparisons += 1
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def quick_sort(a, s):
    a = a[:]

    def sort(lo, hi):
        while lo < hi:
            p = random.randint(lo, hi)
            a[p], a[hi] = a[hi], a[p]
            pivot, i = a[hi], lo
            for j in range(lo, hi):
                s.comparisons += 1
                if a[j] < pivot:
                    a[i], a[j] = a[j], a[i]
                    i += 1
            a[i], a[hi] = a[hi], a[i]
            # recurse on smaller side, loop on bigger side
            if i - lo < hi - i:
                sort(lo, i - 1)
                lo = i + 1
            else:
                sort(i + 1, hi)
                hi = i - 1

    sort(0, len(a) - 1)
    return a


def heap_sort(a, s):
    a = a[:]
    n = len(a)

    def sift(i, size):
        while True:
            l, r, big = 2 * i + 1, 2 * i + 2, i
            if l < size:
                s.comparisons += 1
                if a[l] > a[big]:
                    big = l
            if r < size:
                s.comparisons += 1
                if a[r] > a[big]:
                    big = r
            if big == i:
                return
            a[i], a[big] = a[big], a[i]
            i = big

    for i in range(n // 2 - 1, -1, -1):
        sift(i, n)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        sift(0, end)
    return a


ALGORITHMS = {
    "Bubble": bubble_sort,
    "Selection": selection_sort,
    "Insertion": insertion_sort,
    "Merge": merge_sort,
    "Quick": quick_sort,
    "Heap": heap_sort,
}


def make_data(kind, n):
    if kind == "random":
        return [random.randint(0, n * 10) for _ in range(n)]
    if kind == "sorted":
        return list(range(n))
    if kind == "reversed":
        return list(range(n, 0, -1))
    if kind == "few unique":
        return [random.randint(0, 5) for _ in range(n)]
    raise ValueError(kind)


def run_scenario(kind, n):
    data = make_data(kind, n)
    expected = sorted(data)
    results = []
    for name, fn in ALGORITHMS.items():
        s = Stats()
        t0 = time.perf_counter()
        out = fn(data, s)
        elapsed = (time.perf_counter() - t0) * 1000
        assert out == expected, f"{name} فشل!"
        results.append((name, elapsed, s.comparisons))
    results.sort(key=lambda r: r[1])
    print(f"\n=== {kind} | n={n} ===")
    print(f"{'#':<3}{'Algorithm':<12}{'Time (ms)':>12}{'Comparisons':>14}")
    for rank, (name, ms, comps) in enumerate(results, 1):
        crown = "  <-- winner" if rank == 1 else ""
        print(f"{rank:<3}{name:<12}{ms:>12.2f}{comps:>14,}{crown}")
    return results[0][0]


def main():
    n = 1500
    wins = {}
    for kind in ["random", "sorted", "reversed", "few unique"]:
        w = run_scenario(kind, n)
        wins[w] = wins.get(w, 0) + 1
    print("\n=== Leaderboard ===")
    for name, count in sorted(wins.items(), key=lambda x: -x[1]):
        print(f"{name}: {count} win(s)")


if __name__ == "__main__":
    main()
