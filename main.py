"""Shortest Path Blitz solver.

Reads one case from /input/<id>.in, writes one answer per query to
/output/<id>.out. Directed graph, non-negative integer weights, exact
integer answers (some exceed 2**53, so no floats anywhere).

Method: Dijkstra with a binary heap (heapq), run once per distinct
query source, stopping as soon as every target asked from that source
has been settled. Distances live in a dict so a source with a small
reach costs nothing like O(N) to start; repeated (source, target)
pairs are answered from the same run.
"""

import os
from heapq import heappop, heappush


def solve(in_path, out_path):
    with open(in_path, "rb") as fh:
        nums = list(map(int, fh.read().split()))
    n, m, q = nums[0], nums[1], nums[2]
    p = 3

    adj = [[] for _ in range(n)]
    append = list.append
    for _ in range(m):
        u = nums[p]
        v = nums[p + 1]
        w = nums[p + 2]
        p += 3
        append(adj[u], (v, w))

    # Group query indices by source so each source is searched once.
    by_source = {}
    for qi in range(q):
        s = nums[p]
        t = nums[p + 1]
        p += 2
        group = by_source.get(s)
        if group is None:
            by_source[s] = [(qi, t)]
        else:
            group.append((qi, t))

    answers = [""] * q
    heappush_local = heappush
    heappop_local = heappop

    for s, queries in by_source.items():
        # Distinct targets still unanswered for this source.
        pending = {}
        for qi, t in queries:
            if t == s:
                answers[qi] = "0"
            elif t in pending:
                pending[t].append(qi)
            else:
                pending[t] = [qi]
        if not pending:
            continue

        dist = {s: 0}
        heap = [(0, s)]
        get = dist.get
        remaining = len(pending)
        while heap and remaining:
            d, u = heappop_local(heap)
            if get(u) != d:
                continue
            hit = pending.pop(u, None)
            if hit is not None:
                text = str(d)
                for qi in hit:
                    answers[qi] = text
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                old = get(v)
                if old is None or nd < old:
                    dist[v] = nd
                    heappush_local(heap, (nd, v))
        for t, qis in pending.items():
            for qi in qis:
                answers[qi] = "-1"

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="ascii") as fh:
        fh.write("\n".join(answers))
        fh.write("\n")


def main():
    in_dir = "/input"
    out_dir = "/output"
    name = os.listdir(in_dir)[0]
    stem = name[:-3] if name.endswith(".in") else name
    solve(os.path.join(in_dir, name), os.path.join(out_dir, stem + ".out"))


if __name__ == "__main__":
    main()
