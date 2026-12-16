import os
import sys

sys.setrecursionlimit(10000)


def matching_size(left, adj):
    """Maximum bipartite matching (Kuhn) from the left side."""
    match_r = {}

    def try_k(u, seen):
        m = adj[u]
        while m:
            b = m & -m
            m ^= b
            v = b.bit_length() - 1
            if v in seen:
                continue
            seen.add(v)
            if v not in match_r or try_k(match_r[v], seen):
                match_r[v] = u
                return True
        return False

    size = 0
    for u in left:
        if try_k(u, set()):
            size += 1
    return size


def greedy_mis_lb(mask, adj, verts):
    """Multi-seed greedy independent sets: a lower bound for the MIS size."""
    # Lowest-degree-first is the strongest single greedy seed here; the
    # rotated orders are cheap extra seeds that often close the gap.
    asc = sorted(verts, key=lambda v: (adj[v] & mask).bit_count())
    best = 0
    orders = [asc]
    for shift in (1, 2, 3, 4, 5, 6, 7, 9, 11):
        if shift < len(asc):
            orders.append(asc[shift:] + asc[:shift])
    for order in orders:
        m = mask
        cnt = 0
        for v in order:
            if m >> v & 1:
                cnt += 1
                m &= ~((1 << v) | adj[v])
                if not m:
                    break
        if cnt > best:
            best = cnt
    return best


def mis_mcs(mask, adj, verts, best):
    """Exact MIS size = max clique in the complement graph.

    Bitmask colour-sort branch and bound (Tomita MCQ family): the greedy
    colouring of the complement bounds any clique inside the candidate
    set, and candidates are expanded in reverse colour order with
    prefix-mask intersections.
    """
    cadj = {}
    for v in verts:
        cadj[v] = mask & ~adj[v] & ~(1 << v)

    def expand(P, depth):
        nonlocal best
        if depth + P.bit_count() <= best:
            return
        order = []
        colors = []
        uncolored = P
        color = 0
        while uncolored:
            color += 1
            avail = uncolored
            while avail:
                b = avail & -avail
                v = b.bit_length() - 1
                order.append(v)
                colors.append(color)
                uncolored &= ~b
                avail &= ~b
                avail &= ~cadj[v]
        prefix = []
        acc = 0
        for v in order:
            prefix.append(acc)
            acc |= 1 << v
        for i in range(len(order) - 1, -1, -1):
            if depth + colors[i] <= best:
                return
            v = order[i]
            new_p = prefix[i] & cadj[v]
            if new_p:
                expand(new_p, depth + 1)
            elif depth + 1 > best:
                best = depth + 1

    expand(mask, 0)
    return best


def solve_one(n, adj):
    """Exact minimum vertex cover size of one graph (bitmask adjacency)."""
    rest = (1 << n) - 1
    total = 0
    color = [-1] * n
    while rest:
        seed = rest & -rest
        sv = seed.bit_length() - 1
        comp = seed
        frontier = [sv]
        color[sv] = 0
        bip = True
        verts = [sv]
        while frontier:
            nxt = []
            for v in frontier:
                m = adj[v] & rest
                while m:
                    b = m & -m
                    m ^= b
                    u = b.bit_length() - 1
                    if color[u] == -1:
                        color[u] = color[v] ^ 1
                        comp |= b
                        verts.append(u)
                        nxt.append(u)
                    elif color[u] == color[v]:
                        bip = False
            frontier = nxt
        rest &= ~comp
        if len(verts) == 1:
            continue
        if bip:
            # Koenig: min vertex cover = max matching in bipartite graphs.
            total += matching_size([v for v in verts if color[v] == 0], adj)
            continue
        # Leaf/isolated reduction: a leaf belongs to some maximum
        # independent set, so take it and drop it with its neighbour.
        mask = comp
        taken = 0
        while True:
            iso = 0
            leaf = -1
            leaf_nb = 0
            mm = mask
            while mm:
                b = mm & -mm
                mm ^= b
                v = b.bit_length() - 1
                d = (adj[v] & mask).bit_count()
                if d == 0:
                    iso |= b
                elif d == 1:
                    leaf = v
                    leaf_nb = adj[v] & mask
            if iso:
                taken += iso.bit_count()
                mask &= ~iso
                continue
            if leaf >= 0:
                taken += 1
                mask &= ~((1 << leaf) | leaf_nb)
                continue
            break
        if not mask:
            total += len(verts) - taken
            continue
        rverts = []
        mm = mask
        while mm:
            b = mm & -mm
            mm ^= b
            rverts.append(b.bit_length() - 1)
        best = greedy_mis_lb(mask, adj, rverts)
        mis = mis_mcs(mask, adj, rverts, best)
        total += len(verts) - taken - mis
    return total


def main():
    inp = None
    for name in os.listdir('/input'):
        inp = '/input/' + name
        break
    with open(inp, 'rb') as fh:
        nums = map(int, fh.read().split())
    t = next(nums)
    out = []
    for _ in range(t):
        n = next(nums)
        m = next(nums)
        adj = [0] * n
        for _ in range(m):
            u = next(nums)
            v = next(nums)
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        out.append(str(solve_one(n, adj)))
    os.makedirs('/output', exist_ok=True)
    base = os.path.basename(inp)
    if base.endswith('.in'):
        base = base[:-3]
    with open('/output/' + base + '.out', 'w') as fh:
        fh.write('\n'.join(out) + '\n')


if __name__ == '__main__':
    main()
