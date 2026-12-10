# makefun-mst-blitz

[![make.fun · Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/skwanz001/makefun-mst-blitz/rank.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/skwanz001/makefun-mst-blitz/reward.svg)](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for [Minimum Spanning Tree Blitz: Fastest Solver Wins](https://make.fun/c/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
on make.fun.

`main.py` (Python 3.13, standard library only) reads the graph from the only
file in `/input` and writes the minimum spanning tree's total weight — or
`-1` when the graph is disconnected — to `/output/<id>.out`.

How it stays fast:

- **One C-scanner parse.** The input format is fixed (decimal integers,
  single spaces, LF line endings), so replacing spaces and newlines with
  commas turns the file into a JSON array that the `_json` C scanner — the
  same scanner `json.loads` uses, without importing the `json` package —
  parses in a single pass.
- **Packed edges.** Each edge becomes one int: weight in the high bits,
  endpoints in 16 bits each (at most 50,000 vertices). Sorting packed ints
  beats sorting tuples, and loops are dropped while packing.
- **Bucket pass for tiny weights.** When the file averages under 16 bytes
  per edge, weights are necessarily short numbers; if the maximum weight is
  at most 4096, edges are bucketed by weight instead of comparison-sorted.
- **Kruskal with union-find**: path halving, union by size, an immediate
  same-parent shortcut, and an early exit once the tree is complete.
  Weights stay exact Python ints throughout, so totals past 2^63 print in
  full.
