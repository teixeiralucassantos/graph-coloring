"""Two ways to color a graph's vertices so no edge connects two
same-colored vertices: a fast greedy heuristic (not guaranteed
minimal) and an exact backtracking search for the true chromatic
number (guaranteed minimal, but exponential in the worst case)."""

from __future__ import annotations

from .graph import Graph

__all__ = ["chromatic_number", "greedy_coloring", "is_valid_coloring"]


def is_valid_coloring(graph: Graph, coloring: dict[str, int]) -> bool:
    for vertex in graph.vertices():
        if vertex not in coloring:
            return False
        for neighbor in graph.neighbors(vertex):
            if coloring.get(neighbor) == coloring[vertex]:
                return False
    return True


def greedy_coloring(graph: Graph) -> dict[str, int]:
    """Welsh-Powell: visit vertices in descending-degree order, and
    assign each the lowest-numbered color not already used by any
    already-colored neighbor. Descending-degree order (rather than
    arbitrary/insertion order) tends to produce noticeably fewer
    colors in practice, though it is still just a heuristic - it is
    not guaranteed to match the true chromatic number."""
    order = sorted(graph.vertices(), key=lambda v: graph.degree(v), reverse=True)
    coloring: dict[str, int] = {}

    for vertex in order:
        used_by_neighbors = {coloring[n] for n in graph.neighbors(vertex) if n in coloring}
        color = 0
        while color in used_by_neighbors:
            color += 1
        coloring[vertex] = color

    return coloring


def _can_color_with_k(graph: Graph, k: int, order: list[str]) -> dict[str, int] | None:
    coloring: dict[str, int] = {}

    def backtrack(index: int) -> bool:
        if index == len(order):
            return True
        vertex = order[index]
        used_by_neighbors = {coloring[n] for n in graph.neighbors(vertex) if n in coloring}
        for color in range(k):
            if color in used_by_neighbors:
                continue
            coloring[vertex] = color
            if backtrack(index + 1):
                return True
            del coloring[vertex]
        return False

    if backtrack(0):
        return dict(coloring)
    return None


def chromatic_number(graph: Graph) -> tuple[int, dict[str, int]]:
    """The smallest number of colors that can validly color the whole
    graph, found by trying k = 1, 2, 3, ... in order and running an
    exact backtracking search at each k until one succeeds - the
    first k that succeeds is, by construction, the minimum.

    An empty graph (no vertices) needs 0 colors; a graph with vertices
    but no edges needs exactly 1 (every vertex can share a single
    color, since nothing forbids it)."""
    if len(graph) == 0:
        return 0, {}

    # Highest-degree-first ordering prunes the backtracking search
    # dramatically faster than an arbitrary order: a heavily
    # constrained vertex failing early (and forcing backtracking)
    # right away is far cheaper than discovering the same failure only
    # after coloring every lightly constrained vertex first.
    order = sorted(graph.vertices(), key=lambda v: graph.degree(v), reverse=True)

    for k in range(1, len(graph) + 1):
        result = _can_color_with_k(graph, k, order)
        if result is not None:
            return k, result

    # Unreachable: a graph can always be colored with (number of
    # vertices) colors, one color per vertex.
    raise AssertionError("no valid coloring found even with one color per vertex")
