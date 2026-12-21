"""Graph coloring: greedy heuristic and exact backtracking chromatic
number solver."""

from .coloring import chromatic_number, greedy_coloring, is_valid_coloring
from .graph import Graph, GraphError

__version__ = "0.1.0"

__all__ = [
    "Graph",
    "GraphError",
    "chromatic_number",
    "greedy_coloring",
    "is_valid_coloring",
]
