"""Smart Path Finder
BFS و Dijkstra و A* على خريطة فيها حواجز (#) وتضاريس بتكلفة مختلفة (1-5).
تشغيل:  python smart_path_finder.py [rows] [cols] [seed]
"""
import heapq
import random
import sys
from collections import deque

WALL = -1


def make_grid(rows, cols, wall_prob=0.25, seed=None):
    rng = random.Random(seed)
    while True:
        grid = [[WALL if rng.random() < wall_prob else rng.randint(1, 5)
                 for _ in range(cols)] for _ in range(rows)]
        start, goal = (0, 0), (rows - 1, cols - 1)
        grid[start[0]][start[1]] = 1
        grid[goal[0]][goal[1]] = 1
        if bfs(grid, start, goal)[0]:  # لازم يكون فيه طريق
            return grid, start, goal


def neighbors(grid, r, c):
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != WALL:
            yield nr, nc


def build_path(came, node):
    path = [node]
    while came[node] is not None:
        node = came[node]
        path.append(node)
    return path[::-1]


def path_cost(grid, path):
    return sum(grid[r][c] for r, c in path[1:])


def bfs(grid, start, goal):
    """أقل عدد خطوات (بتتجاهل التكلفة)."""
    came, queue = {start: None}, deque([start])
    explored = 0
    while queue:
        cur = queue.popleft()
        explored += 1
        if cur == goal:
            return build_path(came, cur), explored
        for nb in neighbors(grid, *cur):
            if nb not in came:
                came[nb] = cur
                queue.append(nb)
    return None, explored


def best_first(grid, start, goal, use_heuristic):
    """Dijkstra لو use_heuristic=False، و A* لو True."""
    def h(p):
        return abs(p[0] - goal[0]) + abs(p[1] - goal[1]) if use_heuristic else 0

    dist, came = {start: 0}, {start: None}
    heap = [(h(start), 0, start)]
    done, explored = set(), 0
    while heap:
        _, d, cur = heapq.heappop(heap)
        if cur in done:
            continue
        done.add(cur)
        explored += 1
        if cur == goal:
            return build_path(came, cur), explored
        for nb in neighbors(grid, *cur):
            nd = d + grid[nb[0]][nb[1]]
            if nd < dist.get(nb, float("inf")):
                dist[nb], came[nb] = nd, cur
                heapq.heappush(heap, (nd + h(nb), nd, nb))
    return None, explored


def dijkstra(grid, start, goal):
    return best_first(grid, start, goal, False)


def astar(grid, start, goal):
    return best_first(grid, start, goal, True)


def render(grid, path, start, goal):
    on_path = set(path or [])
    lines = []
    for r, row in enumerate(grid):
        line = ""
        for c, v in enumerate(row):
            if (r, c) == start:
                line += "S "
            elif (r, c) == goal:
                line += "G "
            elif (r, c) in on_path:
                line += "* "
            elif v == WALL:
                line += "# "
            else:
                line += f"{v} "
        lines.append(line)
    return "\n".join(lines)


def main():
    rows = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    cols = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 7
    grid, start, goal = make_grid(rows, cols, seed=seed)

    print(f"Map {rows}x{cols}  (# = wall, numbers = terrain cost)\n")
    print(f"{'Algorithm':<10}{'Steps':>7}{'Cost':>7}{'Explored':>10}")
    results = {}
    for name, fn in (("BFS", bfs), ("Dijkstra", dijkstra), ("A*", astar)):
        path, explored = fn(grid, start, goal)
        results[name] = path
        print(f"{name:<10}{len(path) - 1:>7}{path_cost(grid, path):>7}{explored:>10}")

    print("\nA* path:\n")
    print(render(grid, results["A*"], start, goal))
    print("\nملاحظة: BFS أقل خطوات بس مش أرخص تكلفة؛ Dijkstra و A* بيدوك الأرخص، و A* بيستكشف خلايا أقل.")


if __name__ == "__main__":
    main()
