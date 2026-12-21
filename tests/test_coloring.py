import itertools
import random

import pytest

from graph_coloring.coloring import chromatic_number, greedy_coloring, is_valid_coloring
from graph_coloring.graph import Graph


def complete_graph(n: int) -> Graph:
    vertices = [f"v{i}" for i in range(n)]
    edges = list(itertools.combinations(vertices, 2))
    return Graph.from_edges(edges, vertices=vertices)


def cycle_graph(n: int) -> Graph:
    vertices = [f"v{i}" for i in range(n)]
    edges = [(vertices[i], vertices[(i + 1) % n]) for i in range(n)]
    return Graph.from_edges(edges, vertices=vertices)


class TestIsValidColoring:
    def test_valid_coloring_passes(self):
        g = Graph.from_edges([("a", "b")])
        assert is_valid_coloring(g, {"a": 0, "b": 1})

    def test_adjacent_same_color_fails(self):
        g = Graph.from_edges([("a", "b")])
        assert not is_valid_coloring(g, {"a": 0, "b": 0})

    def test_missing_vertex_in_coloring_fails(self):
        g = Graph.from_edges([("a", "b")])
        assert not is_valid_coloring(g, {"a": 0})


class TestGreedyColoring:
    def test_greedy_always_produces_a_valid_coloring(self):
        """Greedy coloring may not be minimal, but it must never be
        invalid - checked across several structurally different
        graphs, not just one."""
        graphs = [
            complete_graph(5),
            cycle_graph(7),
            Graph.from_edges([("a", "b"), ("b", "c"), ("c", "d"), ("d", "a"), ("a", "c")]),
        ]
        for g in graphs:
            coloring = greedy_coloring(g)
            assert is_valid_coloring(g, coloring)

    def test_greedy_colors_every_vertex(self):
        g = Graph.from_edges([("a", "b")], vertices=["c"])
        coloring = greedy_coloring(g)
        assert set(coloring.keys()) == {"a", "b", "c"}

    def test_isolated_vertices_all_get_the_same_color(self):
        g = Graph.from_edges([], vertices=["a", "b", "c"])
        coloring = greedy_coloring(g)
        assert len(set(coloring.values())) == 1

    def test_random_graphs_greedy_coloring_is_always_valid(self):
        rng = random.Random(99)
        for _ in range(30):
            n = rng.randint(2, 10)
            vertices = [f"v{i}" for i in range(n)]
            edges = [
                (a, b)
                for a, b in itertools.combinations(vertices, 2)
                if rng.random() < 0.4
            ]
            g = Graph.from_edges(edges, vertices=vertices)
            coloring = greedy_coloring(g)
            assert is_valid_coloring(g, coloring)


class TestChromaticNumber:
    """The exact solver is checked against graphs whose true
    chromatic number is mathematically known, not just internally
    self-consistent."""

    def test_empty_graph_needs_zero_colors(self):
        assert chromatic_number(Graph())[0] == 0

    def test_graph_with_no_edges_needs_one_color(self):
        g = Graph.from_edges([], vertices=["a", "b", "c"])
        assert chromatic_number(g)[0] == 1

    def test_single_edge_needs_two_colors(self):
        g = Graph.from_edges([("a", "b")])
        assert chromatic_number(g)[0] == 2

    def test_triangle_needs_three_colors(self):
        g = Graph.from_edges([("a", "b"), ("b", "c"), ("c", "a")])
        assert chromatic_number(g)[0] == 3

    @pytest.mark.parametrize("n", [2, 3, 4, 5])
    def test_complete_graph_kn_needs_exactly_n_colors(self, n):
        assert chromatic_number(complete_graph(n))[0] == n

    def test_even_cycle_is_bipartite_and_needs_two_colors(self):
        assert chromatic_number(cycle_graph(6))[0] == 2

    def test_odd_cycle_needs_three_colors(self):
        """An odd cycle is the classic example of a graph that looks
        bipartite-ish but genuinely is not - distinguishing it from
        the even-cycle case is the real test of correctness here."""
        assert chromatic_number(cycle_graph(5))[0] == 3

    def test_the_returned_coloring_is_actually_valid_and_uses_k_colors(self):
        g = complete_graph(4)
        k, coloring = chromatic_number(g)
        assert is_valid_coloring(g, coloring)
        assert len(set(coloring.values())) == k

    def test_disconnected_components_do_not_inflate_the_chromatic_number(self):
        """Two separate triangles, with no edges between them, still
        only need 3 colors overall - a bug that colored each
        component independently without reusing color indices across
        components would wrongly report 6."""
        g = Graph.from_edges(
            [("a", "b"), ("b", "c"), ("c", "a"), ("x", "y"), ("y", "z"), ("z", "x")]
        )
        assert chromatic_number(g)[0] == 3
