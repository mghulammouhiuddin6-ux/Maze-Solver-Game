"""Maze generation and the five search algorithms."""
import heapq
import random
import time
from collections import deque

ALGORITHMS = ["BFS", "DFS", "UCS", "Greedy Best-First", "A*"]


def generate(n):
    """Recursive backtracker on even cells, plus a few extra openings."""
    walls = {(r, c) for r in range(n) for c in range(n)}
    walls.discard((0, 0))
    stack = [(0, 0)]
    while stack:
        r, c = stack[-1]
        options = [(r + a, c + b) for a, b in ((2, 0), (-2, 0), (0, 2), (0, -2))
                   if 0 <= r + a < n and 0 <= c + b < n and (r + a, c + b) in walls]
        if not options:
            stack.pop()
            continue
        nr, nc = random.choice(options)
        walls -= {((r + nr) // 2, (c + nc) // 2), (nr, nc)}
        stack.append((nr, nc))
    for cell in sorted(walls):
        if sum(cell) % 2 and random.random() < 0.1:
            walls.discard(cell)
    return walls


def search(name, n, walls, start, goal):
    """Return (explored cells in order, path from start to goal or [])."""
    def h(cell):  # Manhattan distance
        return abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])

    def priority(cell, g):
        return {"UCS": g, "Greedy Best-First": h(cell), "A*": g + h(cell)}.get(name, 0)

    use_heap = name not in ("BFS", "DFS")
    frontier = deque([(0, 0, start, None, 0)])  # priority, order, cell, parent, g
    if use_heap:
        frontier = list(frontier)
    parent, explored, count = {}, [], 0
    seen = {start}  # used by BFS only

    while frontier:
        if use_heap:
            item = heapq.heappop(frontier)
        elif name == "BFS":
            item = frontier.popleft()
        else:
            item = frontier.pop()
        _, _, cell, prev, g = item
        if cell in parent:
            continue
        parent[cell] = prev
        explored.append(cell)
        if cell == goal:
            path = []
            while cell is not None:
                path.append(cell)
                cell = parent[cell]
            return explored, path[::-1]
        r, c = cell
        for nxt in ((r - 1, c), (r, c + 1), (r + 1, c), (r, c - 1)):
            if not (0 <= nxt[0] < n and 0 <= nxt[1] < n) or nxt in walls or nxt in parent:
                continue
            if name == "BFS":
                if nxt in seen:
                    continue
                seen.add(nxt)
            count += 1
            new = (priority(nxt, g + 1), count, nxt, cell, g + 1)
            if use_heap:
                heapq.heappush(frontier, new)
            else:
                frontier.append(new)
    return explored, []


def measure(name, n, walls, start, goal, runs=10):
    t0 = time.perf_counter()
    for _ in range(runs):
        explored, path = search(name, n, walls, start, goal)
    ms = (time.perf_counter() - t0) * 1000 / runs
    return explored, path, ms
