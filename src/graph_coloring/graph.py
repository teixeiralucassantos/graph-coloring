"""An undirected simple graph (no self-loops) backed by an adjacency
set per vertex."""

from __future__ import annotations

__all__ = ["Graph", "GraphError"]


class GraphError(ValueError):
    pass


class Graph:
    def __init__(self) -> None:
        self._adjacency: dict[str, set[str]] = {}

    def add_vertex(self, vertex: str) -> None:
        self._adjacency.setdefault(vertex, set())

    def add_edge(self, a: str, b: str) -> None:
        if a == b:
            raise GraphError(f"self-loops are not allowed: {a!r} to itself")
        self.add_vertex(a)
        self.add_vertex(b)
        self._adjacency[a].add(b)
        self._adjacency[b].add(a)

    def vertices(self) -> list[str]:
        return list(self._adjacency.keys())

    def neighbors(self, vertex: str) -> set[str]:
        return self._adjacency[vertex]

    def degree(self, vertex: str) -> int:
        return len(self._adjacency[vertex])

    def __len__(self) -> int:
        return len(self._adjacency)

    @classmethod
    def from_edges(cls, edges: list[tuple[str, str]], vertices: list[str] | None = None) -> "Graph":
        graph = cls()
        for vertex in vertices or []:
            graph.add_vertex(vertex)
        for a, b in edges:
            graph.add_edge(a, b)
        return graph
