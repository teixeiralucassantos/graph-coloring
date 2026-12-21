import pytest

from graph_coloring.graph import Graph, GraphError


class TestGraph:
    def test_add_edge_creates_both_vertices(self):
        g = Graph()
        g.add_edge("a", "b")
        assert set(g.vertices()) == {"a", "b"}

    def test_edges_are_undirected(self):
        g = Graph()
        g.add_edge("a", "b")
        assert "b" in g.neighbors("a")
        assert "a" in g.neighbors("b")

    def test_self_loop_raises(self):
        g = Graph()
        with pytest.raises(GraphError):
            g.add_edge("a", "a")

    def test_isolated_vertex_can_be_added(self):
        g = Graph()
        g.add_vertex("x")
        assert g.vertices() == ["x"]
        assert g.degree("x") == 0

    def test_degree(self):
        g = Graph.from_edges([("a", "b"), ("a", "c")])
        assert g.degree("a") == 2
        assert g.degree("b") == 1

    def test_from_edges_with_extra_isolated_vertices(self):
        g = Graph.from_edges([("a", "b")], vertices=["c", "d"])
        assert set(g.vertices()) == {"a", "b", "c", "d"}

    def test_len_counts_vertices(self):
        g = Graph.from_edges([("a", "b"), ("b", "c")])
        assert len(g) == 3
