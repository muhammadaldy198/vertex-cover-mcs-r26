import itertools
import random

from main import solve_one


def brute(n, edges):
    es = {(min(u, v), max(u, v)) for u, v in edges}
    for k in range(n + 1):
        for comb in itertools.combinations(range(n), k):
            s = set(comb)
            if all(u in s or v in s for u, v in es):
                return k
    return n


def adj_of(n, edges):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def test_sample():
    assert solve_one(5, adj_of(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0)])) == 3
    k4 = [(u, v) for u in range(4) for v in range(u + 1, 4)]
    assert solve_one(4, adj_of(4, k4)) == 3
    assert solve_one(4, adj_of(4, [(0, 1), (1, 2), (2, 3)])) == 2
    assert solve_one(1, [0]) == 0
    assert solve_one(40, [0] * 40) == 0


def test_fuzz_vs_brute():
    rng = random.Random(1234)
    for _ in range(200):
        n = rng.randint(1, 15)
        p = rng.uniform(0, 0.9)
        edges = [(u, v) for u in range(n) for v in range(u + 1, n)
                 if rng.random() < p]
        assert solve_one(n, adj_of(n, edges)) == brute(n, edges)


if __name__ == '__main__':
    test_sample()
    test_fuzz_vs_brute()
    print('OK')
