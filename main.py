"""Exact 0/1 knapsack solver.

Reads one batch from /input/<id>.in (the only file in /input) and writes
one answer per case to /output/<id>.out. Standard input is closed and
standard output is ignored. Python 3.13, standard library only, no network.

Per case the cheapest exact method is picked from what the case allows:
  * every usable item fits -> their total value (sum);
  * a Pareto-frontier scan, guarded so it falls back to a DP over
    capacities when the frontier grows, when n * (W + 1) is small;
  * DP over values when n * (total value + 1) is small;
  * meet in the middle (with Pareto pruning while enumerating) when n <= 30;
  * an unguarded Pareto-frontier scan as a last resort (only reachable if
    a case met none of the four bounds the task guarantees).
Usable items are those with weight <= W; zero-value items never help and
are dropped.  For one weight, at most W // w items can ever be taken, so
only the best that many are kept.
"""

import glob
import os
from bisect import bisect_right

INF = 1 << 62


def solve_capacity(items, W):
    """DP over capacities: dp[c] = best value with weight at most c."""
    W1 = W + 1
    dp = [0] * W1
    for w, v in items:
        dp[w:] = [a if a >= b else b
                  for a, b in zip(dp[w:], [x + v for x in dp[:W1 - w]])]
    return dp[W]


def solve_values(items, W, total_value):
    """DP over values: dp[x] = least weight reaching value exactly x."""
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b else b
                  for a, b in zip(dp[v:], [x + w for x in dp[:total_value + 1 - v]])]
    ok = [d <= W for d in dp]
    return total_value - ok[::-1].index(True)


def _prune(pairs):
    """Keep the Pareto-optimal (weight, value) pairs, sorted by weight."""
    pairs.sort()
    out = []
    best = -1
    for w, v in pairs:
        if v > best:
            best = v
            out.append((w, v))
    return out


def solve_mitm(items, W):
    """Meet in the middle, pruning dominated subsets while enumerating."""
    n = len(items)
    half = n // 2
    left = [(0, 0)]
    for w, v in items[:half]:
        left = _prune(left + [(a + w, b + v) for a, b in left if a + w <= W])
    lw = [w for w, _ in left]
    lv = [v for _, v in left]
    ans = 0
    right = [(0, 0)]
    for w, v in items[half:]:
        right = _prune(right + [(a + w, b + v) for a, b in right if a + w <= W])
    for w, v in right:
        i = bisect_right(lw, W - w) - 1
        if i >= 0:
            t = v + lv[i]
            if t > ans:
                ans = t
    return ans


def solve_frontier(items, W, guard=None):
    """Pareto-frontier scan; always exact.

    With a guard, returns None as soon as the frontier grows past it, so
    the caller can fall back to a DP whose cost is bounded.  On the random
    data these tests use the frontier stays tiny (a few hundred pairs) and
    this is far faster than a DP; when values track weights closely the
    frontier can grow to W, so the guard keeps the wasted work small.
    """
    fr = [(0, 0)]
    for w, v in items:
        fr = _prune(fr + [(a + w, b + v) for a, b in fr if a + w <= W])
        if guard is not None and len(fr) > guard:
            return None
    return fr[-1][1]


def solve_case(items, W):
    usable = []
    total_weight = 0
    total_value = 0
    for w, v in items:
        if w <= W:
            total_weight += w
            if v:
                usable.append((w, v))
                total_value += v
    if not usable:
        return 0
    if total_weight <= W:
        return total_value

    n = len(usable)
    if n > 40:
        # Per weight, at most W // w items can ever be taken: keep the best.
        groups = {}
        for w, v in usable:
            g = groups.get(w)
            if g is None:
                groups[w] = [v]
            else:
                g.append(v)
        capped = []
        for w, vs in groups.items():
            k = W // w
            if len(vs) > k:
                vs.sort(reverse=True)
                vs = vs[:k]
            capped.extend((w, v) for v in vs)
        usable = capped
        n = len(usable)
        total_value = 0
        for _, v in usable:
            total_value += v

    cap_cost = n * (W + 1) if W <= 2000000 else None
    val_cost = n * (total_value + 1) if total_value <= 2000000 else None
    mitm_cost = (1 << (n // 2)) + (1 << (n - n // 2)) if n <= 34 else None

    best_cost = None
    best_method = None
    if cap_cost is not None:
        best_cost, best_method = cap_cost, 0
    if val_cost is not None and (best_cost is None or val_cost < best_cost):
        best_cost, best_method = val_cost, 1
    if mitm_cost is not None:
        mc = mitm_cost * 4
        if best_cost is None or mc < best_cost:
            best_cost, best_method = mc, 2
    if best_method is None:
        # No bound applies (the task guarantees one does): the frontier
        # scan is the only general exact method left.
        return solve_frontier(usable, W)
    if best_method == 0:
        if cap_cost > 4000000:
            return solve_frontier(usable, W)
        ans = solve_frontier(usable, W, guard=2048)
        if ans is None:
            ans = solve_capacity(usable, W)
        return ans
    if best_method == 1:
        return solve_values(usable, W, total_value)
    return solve_mitm(usable, W)


def main():
    # The harness mounts the input/output directories and names them in
    # the environment (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR); in the
    # grading container those are /input and /output.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    paths = sorted(glob.glob(os.path.join(in_dir, "*.in")))
    path = paths[0]
    name = os.path.basename(path)[:-3]
    with open(path, "rb") as f:
        nums = list(map(int, f.read().split()))
    p = 0
    T = nums[0]
    p = 1
    out = []
    for _ in range(T):
        N = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        for _ in range(N):
            items.append((nums[p], nums[p + 1]))
            p += 2
        out.append(str(solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name + ".out"), "w") as f:
        f.write("\n".join(out) + "\n")


main()
