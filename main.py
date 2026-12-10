"""Minimum spanning tree total weight, fastest-solver entry.

Reads the only file in /input, writes the answer to /output/<id>.out.
Strategy: parse every integer in one C-scanner pass, pack each edge into a
single int (weight in the high bits, endpoints in 16 bits each -- the rules
cap vertices at 50,000 < 2**16), sort those ints with the built-in sort,
then run Kruskal with union-find (path halving, union by size).
Weights stay exact Python ints end to end, so totals past 2**63 are fine.
"""

import os
from itertools import chain

try:
    import _json
except ImportError:  # pragma: no cover - CPython always ships it
    _json = None


class _ScannerContext:
    """The attribute bundle _json.make_scanner reads (json.decoder's shape)."""

    object_hook = None
    object_pairs_hook = None
    parse_float = float
    parse_int = int
    parse_constant = int
    strict = True
    memo = {}


def parse_ints(data):
    """All integers in the input, as one flat list [n, m, u, v, w, ...].

    The input format is fixed: decimal integers separated by single spaces,
    one edge per line, LF endings. Turning spaces and newlines into commas
    makes the whole file a JSON array, which the C scanner in _json (the
    same scanner json.loads uses, without importing the json package and
    its dependencies) parses far faster than split()+int() per token.
    """
    if _json is not None:
        scan = _json.make_scanner(_ScannerContext())
        text = data.decode().translate({32: 44, 10: 44})
        return scan("[" + text[:-1] + "]", 0)[0]
    return list(map(int, data.split()))


def kruskal(n, edges):
    """MST total weight over packed edges in ascending weight order, or -1."""
    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1
    for e in edges:
        u = (e >> 16) & 65535
        v = e & 65535
        ru = parent[u]
        rv = parent[v]
        if ru == rv:
            # Same immediate parent (or one is the other's parent): the two
            # endpoints are already in one component, no find needed.
            continue
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += e >> 32
            taken += 1
            if taken == need:
                break
    return total if taken == need else -1


def solve(data):
    a = parse_ints(data)
    n = a[0]
    m = a[1]
    # Short lines mean short weight tokens: when the whole file averages
    # under 16 bytes per edge the weights are tiny numbers (a vertex id
    # alone can take 5 digits, twice per line, plus separators), so a
    # counting/bucket pass beats comparison-sorting tens of thousands of
    # edges whose weights take only a handful of distinct values. The
    # max() check confirms it before committing; if the weights turn out
    # large after all, fall through to the plain sort below.
    if m and len(data) < 16 * m:
        weights = a[4::3]
        top = max(weights)
        if top <= 4096:
            buckets = [[] for _ in range(top + 1)]
            for u, v, w in zip(a[2::3], a[3::3], weights):
                if u != v:  # loops never belong to a spanning tree
                    buckets[w].append((w << 32) | (u << 16) | v)
            return kruskal(n, chain.from_iterable(buckets))
    edges = [
        (w << 32) | (u << 16) | v
        for u, v, w in zip(a[2::3], a[3::3], a[4::3])
        if u != v  # loops never belong to a spanning tree
    ]
    edges.sort()
    return kruskal(n, edges)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    answer = solve(data)
    out_name = name[:-2] + "out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as f:
        f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
