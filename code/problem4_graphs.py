"""
Problem 4 - Dijkstra (and Prim) on Figure 1 and Figure 2 of the brief.

Graphs are stored as adjacency matrices (0 = no edge, the graphs are undirected
so every matrix is symmetric). Dijkstra uses a binary heap; Prim is included
because the brief names it next to Dijkstra.
"""
import heapq

INF = float("inf")


def matrix_from_edges(labels, edges):
    idx = {v: i for i, v in enumerate(labels)}
    m = [[0] * len(labels) for _ in labels]
    for u, v, w in edges:
        m[idx[u]][idx[v]] = m[idx[v]][idx[u]] = w
    return m


FIG1_LABELS = list("ABCDEFGHIJKL")
FIG1_EDGES = [
    ("A", "D", 4), ("B", "D", 8), ("B", "C", 2), ("C", "E", 5), ("C", "J", 10),
    ("D", "F", 6), ("D", "G", 3), ("D", "K", 6), ("D", "H", 9),
    ("F", "G", 1), ("F", "K", 7), ("G", "K", 4), ("H", "K", 6),
    ("H", "E", 4), ("H", "I", 3), ("E", "I", 9), ("E", "J", 2),
    ("I", "J", 7), ("J", "L", 1),
]

FIG2_LABELS = list("ABCDEFGHIJ")
FIG2_EDGES = [
    ("A", "B", 2), ("B", "C", 3), ("A", "D", 15), ("B", "D", 5), ("B", "E", 17),
    ("C", "E", 12), ("C", "F", 18), ("D", "E", 4), ("E", "F", 13), ("A", "I", 9),
    ("D", "G", 6), ("E", "G", 11), ("E", "H", 7), ("F", "H", 14), ("G", "H", 19),
    ("G", "I", 8), ("G", "J", 1), ("H", "J", 16), ("I", "J", 1),
]


def print_matrix(labels, m):
    print("     " + "".join(f"{v:>4}" for v in labels))
    for v, row in zip(labels, m):
        print(f"  {v}  " + "".join(f"{x:>4}" for x in row))


def dijkstra(labels, m, source, verbose=False):
    n = len(labels)
    s = labels.index(source)
    dist = [INF] * n
    prev = [None] * n
    done = [False] * n
    dist[s] = 0
    heap = [(0, s)]
    order = 0
    while heap:
        d, u = heapq.heappop(heap)
        if done[u]:
            continue                       # stale heap entry
        done[u] = True
        order += 1
        if verbose:
            print(f"\nStep {order}: settle {labels[u]} (distance {d})")
        for v in range(n):
            w = m[u][v]
            if w and not done[v] and d + w < dist[v]:
                if verbose:
                    old = "inf" if dist[v] == INF else dist[v]
                    print(f"   relax {labels[u]}->{labels[v]}: {d}+{w}={d + w} < {old}, "
                          f"so dist[{labels[v]}] = {d + w}")
                dist[v] = d + w
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
    return dist, prev


def path_to(labels, prev, target):
    t, path = labels.index(target), []
    while t is not None:
        path.append(labels[t])
        t = prev[t]
    return path[::-1]


def prim(labels, m, start):
    n = len(labels)
    in_tree = [False] * n
    s = labels.index(start)
    in_tree[s] = True
    heap = [(m[s][v], s, v) for v in range(n) if m[s][v]]
    heapq.heapify(heap)
    edges, total = [], 0
    while heap and len(edges) < n - 1:
        w, u, v = heapq.heappop(heap)
        if in_tree[v]:
            continue
        in_tree[v] = True
        edges.append((labels[u], labels[v], w))
        total += w
        for x in range(n):
            if m[v][x] and not in_tree[x]:
                heapq.heappush(heap, (m[v][x], v, x))
    return edges, total


def report(title, labels, edges, target=None):
    print("=" * 64)
    print(title)
    print("=" * 64)
    m = matrix_from_edges(labels, edges)
    print("\nAdjacency matrix:")
    print_matrix(labels, m)

    print("\n--- Dijkstra from A: step by step ---", end="")
    dist, prev = dijkstra(labels, m, "A", verbose=True)

    print("\n--- Dijkstra from A: final result ---")
    print("Vertex  Distance  Path")
    for v in labels[1:]:
        d = dist[labels.index(v)]
        print(f"  {v}      {d:>4}     {' -> '.join(path_to(labels, prev, v))}")
    if target:
        p = path_to(labels, prev, target)
        print(f"\nLowest-cost path A to {target}: {' -> '.join(p)}")
        legs = [m[labels.index(a)][labels.index(b)] for a, b in zip(p, p[1:])]
        print(f"Total cost: {' + '.join(map(str, legs))} = {sum(legs)}")

    print("\n--- Prim's algorithm (start A) ---")
    tree, total = prim(labels, m, "A")
    for i, (u, v, w) in enumerate(tree, 1):
        print(f"  {i:>2}. add {u}-{v} (weight {w})")
    print(f"Minimum spanning tree weight: {total}\n")


if __name__ == "__main__":
    report("FIGURE 1", FIG1_LABELS, FIG1_EDGES, target="L")
    report("FIGURE 2", FIG2_LABELS, FIG2_EDGES)
