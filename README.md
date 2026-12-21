# graph-coloring

Two ways to color an undirected graph's vertices so that no edge
connects two same-colored vertices: a fast greedy heuristic (not
guaranteed minimal) and an exact backtracking search for the true
chromatic number (guaranteed minimal, exponential worst case).

## Decisions worth knowing

- **Both algorithms visit vertices in descending-degree order
  (Welsh-Powell style)**, not insertion order. For the greedy
  heuristic this tends to use noticeably fewer colors in practice.
  For the exact backtracking search it matters even more: coloring
  the most-constrained vertices first makes a doomed branch fail
  (and backtrack) immediately, instead of only after every
  lightly-constrained vertex has already been colored first.
- **The exact solver tries k = 1, 2, 3, ... in order**, running a full
  backtracking search at each k until one succeeds. The first k that
  succeeds is, by construction, the minimum - there's no need to
  separately verify minimality afterward.
- **Self-loops are rejected outright** (`add_edge("a", "a")` raises):
  a vertex adjacent to itself can never be validly colored under the
  standard definition (every neighbor must differ in color, and a
  vertex is trivially its own same color), so allowing it would make
  every such graph unsolvable in a confusing way rather than an
  explicit one.
- **Correctness of the exact solver is checked against graphs whose
  true chromatic number is mathematically known**, not just against
  its own internal consistency: complete graphs `K_n` need exactly
  `n` colors for `n` in 2 through 5, even-length cycles (bipartite)
  need 2, and odd-length cycles need 3 - the odd/even cycle
  distinction is the real test of correctness, since both "look"
  similar but only one is genuinely 2-colorable. Disconnected
  components are also checked explicitly: two separate triangles with
  no edge between them must still need only 3 colors overall, not 6 -
  a bug that colored each component with a fresh, non-overlapping set
  of color indices would wrongly inflate the total.

## Usage

```python
from graph_coloring import Graph, chromatic_number, greedy_coloring

g = Graph.from_edges([("Math", "Physics"), ("Math", "Chemistry"), ("Physics", "Chemistry")])
k, exact_coloring = chromatic_number(g)      # guaranteed minimal, slower
fast_coloring = greedy_coloring(g)            # fast, may use more colors
```

## Tests

`pytest` (26 tests) plus an end-to-end demo: an exam-scheduling
scenario (color = time slot) comparing the exact and greedy
schedules, and a 12-vertex random "map coloring" timed to confirm the
exact solver stays fast on a moderately sized graph.

- `test_complete_graph_kn_needs_exactly_n_colors` (parametrized over
  n = 2..5), `test_even_cycle_is_bipartite_and_needs_two_colors`, and
  `test_odd_cycle_needs_three_colors` are the direct regression
  coverage against mathematically known chromatic numbers.
- `test_disconnected_components_do_not_inflate_the_chromatic_number`
  is the direct regression coverage for the cross-component color
  reuse decision.
- `test_random_graphs_greedy_coloring_is_always_valid` fuzzes 30
  random graphs of varying size and density, checking only that
  greedy's output is always a *valid* coloring (it makes no claim
  about optimality, which greedy never guarantees).

## Known limitations

- The exact solver is exponential in the worst case (as chromatic
  number computation inherently is - it's NP-hard in general); it is
  fine for graphs up to a few dozen vertices but not intended for
  very large or very densely connected ones.
- No support for directed graphs or edge weights - every edge is a
  plain, unweighted, undirected adjacency.
