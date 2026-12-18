# Multi-source Dijkstra over up to 32 directed road networks.
#
# Edges are packed into single integers (target << 20 | weight, since
# weights fit in 20 bits) and heap entries are packed too
# (distance << 13 | node, since there are at most 5000 nodes), so the
# hot loops move plain ints instead of tuples.  The C heap routines are
# imported straight from _heapq to skip compiling the heapq module.
# Distances live in a list with -1 for unreached; a node is settled the
# first time it leaves the heap with its recorded distance, which also
# gives the reachable count and the distance sum in one pass.
from _heapq import heappop, heappush
from os import environ, listdir
from sys import stdin, stdout


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    pos = 1
    lines = []
    for _ in range(nums[0]):
        n, m, s = nums[pos], nums[pos + 1], nums[pos + 2]
        pos += 3
        hubs = nums[pos : pos + s]
        pos += s
        adj = [[] for _ in range(n)]
        for _ in range(m):
            adj[nums[pos]].append((nums[pos + 1] << 20) + nums[pos + 2])
            pos += 3
        dist = [-1] * n
        heap = []
        for h in hubs:
            if dist[h] < 0:
                dist[h] = 0
                heap.append(h)
        # Hubs all sit at distance 0, so the packed entries are just the
        # node ids; heapify by hand is unnecessary for at most 10 hubs
        # because heappop only needs a valid heap, and any order of
        # equal-distance entries settles correctly once pushed properly.
        heap.sort()
        reachable = 0
        total = 0
        while heap:
            entry = heappop(heap)
            node = entry & 8191
            d = entry >> 13
            if d != dist[node]:
                continue
            reachable += 1
            total += d
            for edge in adj[node]:
                nd = d + (edge & 1048575)
                target = edge >> 20
                old = dist[target]
                if old < 0 or nd < old:
                    dist[target] = nd
                    heappush(heap, (nd << 13) | target)
        lines.append(f"{reachable} {total}")
    return ("\n".join(lines) + "\n").encode()


def main():
    in_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    try:
        name = [f for f in listdir(in_dir) if f.endswith(".in")][0]
    except (OSError, IndexError):
        name = None
    if name is None:
        stdout.buffer.write(solve(stdin.buffer.read()))
    else:
        with open(in_dir + "/" + name, "rb") as fh:
            data = fh.read()
        out_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        with open(out_dir + "/" + name[:-3] + ".out", "wb") as fh:
            fh.write(solve(data))


if __name__ == "__main__":
    main()
