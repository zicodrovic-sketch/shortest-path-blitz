#!/usr/bin/env python3
"""Shortest Path Blitz: exact Dijkstra solver (Python 3.13, stdlib only).

Reads the single case file in /input/<id>.in and writes one answer per
query to /output/<id>.out. Answers are exact integers (never floats);
-1 means unreachable, and s == t answers 0.

Strategy: group queries by source, run Dijkstra (heapq) once per
distinct source, stop as soon as every target of that source is
settled, and cache duplicate (s, t) pairs. Distances live in
timestamped arrays so a run with many sources never pays an O(N)
reset per source.
"""

import os
import sys
from heapq import heappop, heappush


def main():
    in_dir = "/input"
    out_dir = "/output"
    names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
    name = names[0]
    case_id = name[:-3]

    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))

    n, m, q = nums[0], nums[1], nums[2]
    pos = 3

    # Adjacency lists, built directly. Parallel edges need no dedup:
    # Dijkstra relaxes them all and the lightest wins on its own, and
    # in the large tests parallel edges are rare, so collapsing them
    # up front would cost a 60k-entry dict pass for nothing.
    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = nums[pos]
        v = nums[pos + 1]
        w = nums[pos + 2]
        pos += 3
        adj[u].append((v, w))

    # Group queries by source, then by target (duplicate pairs share one slot).
    by_src = {}
    for i in range(q):
        s = nums[pos]
        t = nums[pos + 1]
        pos += 2
        per_src = by_src.get(s)
        if per_src is None:
            by_src[s] = {t: [i]}
        else:
            lst = per_src.get(t)
            if lst is None:
                per_src[t] = [i]
            else:
                lst.append(i)

    answers = [-1] * q
    dist = [0] * n
    seen = [0] * n
    stamp = 0

    for s, targets in by_src.items():
        stamp += 1
        if s in targets:
            for i in targets[s]:
                answers[i] = 0
            if len(targets) == 1:
                continue
        # No edge out of s: every other target is unreachable (-1 already).
        if not adj[s]:
            continue
        remaining = set(targets)
        remaining.discard(s)
        dist[s] = 0
        seen[s] = stamp
        heap = [(0, s)]
        push = heappush
        pop = heappop
        while heap and remaining:
            d, u = pop(heap)
            if seen[u] != stamp or d != dist[u]:
                continue
            if u in remaining:
                remaining.discard(u)
                for i in targets[u]:
                    answers[i] = d
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if seen[v] != stamp:
                    seen[v] = stamp
                    dist[v] = nd
                    push(heap, (nd, v))
                elif nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "wb") as f:
        f.write("\n".join(map(str, answers)).encode())
        f.write(b"\n")


if __name__ == "__main__":
    main()
