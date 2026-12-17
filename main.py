import os
import sys
from sys import setrecursionlimit

setrecursionlimit(10000)

PEERS = {}


def peers_for(n):
    p = PEERS.get(n)
    if p is None:
        p = []
        for r in range(n):
            for c in range(n):
                s = [r * n + cc for cc in range(n) if cc != c]
                s += [rr * n + c for rr in range(n) if rr != r]
                p.append(s)
        PEERS[n] = p
    return p


def solve(n, grid, cons):
    nn = n * n
    full = (1 << n) - 1
    peers = peers_for(n)
    less = [[] for _ in range(nn)]   # less[i]: cells that must be > i
    greater = [[] for _ in range(nn)]  # greater[i]: cells that must be < i
    for a, b in cons:
        less[a].append(b)
        greater[b].append(a)

    # Longest inequality chains bound each cell's value range.
    lo = [0] * nn
    hi = [0] * nn

    def chain_lo(i):
        v = lo[i]
        if v:
            return v
        lo[i] = 1
        best = 1
        for j in greater[i]:
            t = chain_lo(j) + 1
            if t > best:
                best = t
        lo[i] = best
        return best

    def chain_hi(i):
        v = hi[i]
        if v:
            return v
        hi[i] = 1
        best = 1
        for j in less[i]:
            t = chain_hi(j) + 1
            if t > best:
                best = t
        hi[i] = best
        return best

    dom = [0] * nn
    for i in range(nn):
        g = grid[i]
        if g:
            dom[i] = 1 << (g - 1)
        else:
            a = chain_lo(i)
            b = n - chain_hi(i) + 1
            dom[i] = full & (((1 << b) - 1) ^ ((1 << (a - 1)) - 1))

    # below[v]: bits for values < v ; above[v]: bits for values > v
    below = [0] * (n + 2)
    above = [0] * (n + 2)
    for v in range(1, n + 1):
        below[v] = (1 << (v - 1)) - 1
        above[v] = full ^ ((1 << v) - 1)

    def propagate(dom, stack):
        while stack:
            i = stack.pop()
            d = dom[i]
            if not d:
                return False
            if d & (d - 1) == 0:
                nd_bit = ~d
                for j in peers[i]:
                    dj = dom[j]
                    if dj & d:
                        dj &= nd_bit
                        if not dj:
                            return False
                        dom[j] = dj
                        stack.append(j)
            mn = (d & -d).bit_length()
            keep = above[mn]
            for j in less[i]:
                dj = dom[j]
                nj = dj & keep
                if nj != dj:
                    if not nj:
                        return False
                    dom[j] = nj
                    stack.append(j)
            mx = d.bit_length()
            keep = below[mx]
            for j in greater[i]:
                dj = dom[j]
                nj = dj & keep
                if nj != dj:
                    if not nj:
                        return False
                    dom[j] = nj
                    stack.append(j)
        return True

    units = []
    for r in range(n):
        units.append([r * n + c for c in range(n)])
    for c in range(n):
        units.append([r * n + c for r in range(n)])

    def hidden_singles(dom):
        changed = True
        while changed:
            changed = False
            for unit in units:
                once = 0
                twice = 0
                for i in unit:
                    d = dom[i]
                    twice |= once & d
                    once |= d
                if once != full:
                    return False
                singles = once & ~twice
                while singles:
                    bit = singles & -singles
                    singles ^= bit
                    for i in unit:
                        if dom[i] & bit:
                            if dom[i] != bit:
                                dom[i] = bit
                                if not propagate(dom, [i]):
                                    return False
                                changed = True
                            break
        return True

    def search(dom):
        if not hidden_singles(dom):
            return None
        # MRV branch
        bi = -1
        bc = 99
        for i in range(nn):
            d = dom[i]
            if d & (d - 1):
                c = d.bit_count()
                if c < bc:
                    bc = c
                    bi = i
                    if c == 2:
                        break
        if bi < 0:
            return dom
        d = dom[bi]
        while d:
            bit = d & -d
            d ^= bit
            nd = dom[:]
            nd[bi] = bit
            if propagate(nd, [bi]):
                r = search(nd)
                if r is not None:
                    return r
        return None

    if not propagate(dom, list(range(nn))):
        return grid
    sol = search(dom)
    if sol is None:
        return grid
    return [d.bit_length() for d in sol]


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 1
    out = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        cons = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos], nums[pos + 1], nums[pos + 2], nums[pos + 3]
            pos += 4
            cons.append((r1 * n + c1, r2 * n + c2))
        sol = solve(n, grid, cons)
        for r in range(n):
            out.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out) + "\n"


def main():
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as f:
            f.write(run(data))
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
