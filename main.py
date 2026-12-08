#!/usr/bin/env python3
"""0/1 Knapsack Blitz -- exact solver, Python 3.13, standard library only.

Reads one batch of knapsack instances and writes one optimal value per
case.  The grader mounts the batch at /input/<id>.in and expects the
answers at /output/<id>.out; when /input holds no .in file the program
falls back to reading stdin and writing stdout, which is handy for
local testing.

Input format
------------
    T
    N W          (per case)
    w v          (N lines per case)
    ...

Output: one line per case, the maximum total value of a subset of items
whose total weight is at most W.  Every answer is exact -- no
approximation, no heuristic.

How a case is solved
--------------------
Let n be the number of *usable* items (weight at most W, value above 0;
an item heavier than W can never be taken, an item of value 0 never
helps).  Every case in this bounty meets at least one of four bounds,
and the solver picks the cheapest exact method for the case at hand:

1. All items fit (total usable weight <= W): the answer is the sum of
   the values.  O(n).
2. DP over capacities (n * W small): one list of length W + 1, updated
   per item with a list comprehension that reads only the previous
   state, so each item is used at most once.  O(n * W) cells.
3. DP over values (n * total value small): one list holding, for every
   achievable value, the lightest weight that reaches it; the answer is
   the largest value whose weight fits in W.  O(n * total value) cells.
4. Meet in the middle (n <= 30): enumerate both halves, drop every
   subset pair a lighter-or-equal pair beats, then binary-search the
   best partner for each left subset.  About 2 ** (n / 2) subsets.
5. Pareto frontier (safety net): keep only the (weight, value) pairs no
   other pair beats, merged item by item.  Exact, and fast whenever the
   frontier stays short; it only runs if a case somehow meets none of
   the four bounds above.

The method is chosen per case by comparing the estimated cell counts,
so a batch mixing tiny and huge cases still answers each one with its
fastest exact method.
"""

import bisect
import os
import sys

# A weight no real subset can reach; used as "unreachable" in the
# value DP.  Larger than any possible total weight (20,000 * 10**12).
INF = 1 << 62


# ----------------------------------------------------------------------
# Exact methods
# ----------------------------------------------------------------------

def dp_by_weight(items, capacity):
    """Classic 0/1 DP over capacities.

    dp[c] is the best value achievable with capacity exactly c (or less,
    since unused capacity never hurts).  For each item the slice
    assignment rebuilds dp[w:] from the *old* dp only: the right-hand
    list comprehension is fully evaluated before the assignment lands,
    so an item can never be counted twice.
    """
    dp = [0] * (capacity + 1)
    for w, v in items:
        dp[w:] = [a if a >= b + v else b + v for a, b in zip(dp[w:], dp)]
    return dp[capacity]


def dp_by_value(items, total_value, capacity):
    """DP over values: dp[x] is the lightest weight reaching value x.

    Same slice trick as dp_by_weight, but the table is indexed by value
    instead of capacity, which wins when values are small and the
    capacity is astronomical.  The answer is the largest value whose
    lightest weight still fits.
    """
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for w, v in items:
        dp[v:] = [a if a <= b + w else b + w for a, b in zip(dp[v:], dp)]
    best = 0
    for value, weight in enumerate(dp):
        if weight <= capacity:
            best = value
    return best


def _subsets(items, capacity):
    """All (weight, value) pairs of subsets of `items` within capacity.

    Built by doubling: start from the empty subset and, per item, add
    the item to every subset built so far (skipping the ones that would
    overflow the capacity).  The result is unsorted and may hold
    dominated pairs; callers prune it.
    """
    subsets = [(0, 0)]
    for w, v in items:
        subsets += [(sw + w, sv + v) for sw, sv in subsets if sw + w <= capacity]
    return subsets


def meet_in_the_middle(items, capacity):
    """Exact meet-in-the-middle for at most ~30 items.

    Split the items in two halves, enumerate every subset of each half,
    then prune the right half to its Pareto frontier (sorted by weight,
    strictly increasing value).  For each left subset, binary-search the
    heaviest right subset that still fits and take the best combination.
    """
    half = len(items) // 2
    left = _subsets(items[:half], capacity)
    right = _subsets(items[half:], capacity)

    right.sort()
    right_w = []
    right_v = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            right_w.append(w)
            right_v.append(v)

    answer = 0
    for w, v in left:
        i = bisect.bisect_right(right_w, capacity - w) - 1
        if i >= 0:
            total = v + right_v[i]
            if total > answer:
                answer = total
    return answer


def pareto_frontier(items, capacity):
    """Exact solver over the Pareto frontier of (weight, value) pairs.

    The frontier holds, sorted by weight, every pair no other pair
    beats (a pair is beaten when another is at most as heavy and at
    least as valuable).  Each item shifts the frontier by its own
    (weight, value), the two sorted lists are merged, and dominated
    pairs are dropped.  The best value is the last pair's value.
    Only used as a safety net, when a case meets none of the four
    bounds the other methods rely on.
    """
    frontier = [(0, 0)]
    for w, v in items:
        shifted = [(fw + w, fv + v) for fw, fv in frontier if fw + w <= capacity]
        merged = []
        i = j = 0
        a, b = frontier, shifted
        len_a, len_b = len(a), len(b)
        while i < len_a and j < len_b:
            if a[i][0] <= b[j][0]:
                merged.append(a[i])
                i += 1
            else:
                merged.append(b[j])
                j += 1
        if i < len_a:
            merged.extend(a[i:])
        if j < len_b:
            merged.extend(b[j:])
        pruned = []
        best = -1
        k = 0
        n = len(merged)
        while k < n:
            weight = merged[k][0]
            value = merged[k][1]
            k += 1
            while k < n and merged[k][0] == weight:
                if merged[k][1] > value:
                    value = merged[k][1]
                k += 1
            if value > best:
                best = value
                pruned.append((weight, value))
        frontier = pruned
    return frontier[-1][1] if frontier else 0


# ----------------------------------------------------------------------
# Per-case dispatch
# ----------------------------------------------------------------------

def solve_case(items, capacity):
    """Exact optimum for one case.

    `items` holds (weight, value) pairs already filtered to usable ones
    (weight <= capacity, value > 0).  Returns the maximum total value.
    """
    if not items or capacity <= 0:
        return 0

    total_weight = 0
    total_value = 0
    for w, v in items:
        total_weight += w
        total_value += v

    # Bound (4): every usable item fits, so take them all.
    if total_weight <= capacity:
        return total_value

    n = len(items)
    cost_weight = n * capacity
    cost_value = n * total_value

    # Meet in the middle wins when its subset count is far below either
    # DP table: roughly 2 ** (n / 2) subsets against n * W cells.
    if n <= 30:
        cost_mitm = 1 << (n // 2 + 3)
        if cost_mitm < cost_weight and cost_mitm < cost_value:
            return meet_in_the_middle(items, capacity)

    # Bound (1): DP over capacities.
    if cost_weight <= cost_value and cost_weight <= 2_000_000:
        return dp_by_weight(items, capacity)

    # Bound (2): DP over values.
    if cost_value <= 2_000_000:
        return dp_by_value(items, total_value, capacity)

    # One of the bounds above holds for every case in this bounty; the
    # remaining branch only covers a case that meets none of them.
    if cost_weight <= cost_value:
        return dp_by_weight(items, capacity)
    return pareto_frontier(items, capacity)


# ----------------------------------------------------------------------
# Input / output
# ----------------------------------------------------------------------

def locate_io():
    """Find the grader's input file and where its output goes.

    Returns (in_path, out_path), or (None, None) when /input holds no
    .in file, in which case main() uses stdin/stdout instead.
    """
    in_dir = os.environ.get("KNAPSACK_INPUT_DIR", "/input")
    out_dir = os.environ.get("KNAPSACK_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
        if names:
            name = names[0]
            return (os.path.join(in_dir, name),
                    os.path.join(out_dir, name[:-3] + ".out"))
    return None, None


def solve_all(numbers):
    """Solve every case encoded in the flat list of input integers.

    Layout: T, then per case N, W, then N pairs (weight, value).
    Returns the answers as a list of ints, in input order.
    """
    if not numbers:
        return []
    pos = 0
    t = numbers[pos]
    pos += 1
    if t < 0:
        raise ValueError("case count T must not be negative")
    answers = []
    for _ in range(t):
        if pos + 1 >= len(numbers):
            raise ValueError("truncated input: case header missing")
        n = numbers[pos]
        capacity = numbers[pos + 1]
        pos += 2
        if n < 0 or capacity < 0:
            raise ValueError("N and W must not be negative")
        if pos + 2 * n > len(numbers):
            raise ValueError("truncated input: item lines missing")
        usable = []
        for _ in range(n):
            w = numbers[pos]
            v = numbers[pos + 1]
            pos += 2
            if w <= capacity and v > 0:
                usable.append((w, v))
        answers.append(solve_case(usable, capacity))
    return answers


def main():
    in_path, out_path = locate_io()
    if in_path is not None:
        with open(in_path, "rb") as f:
            data = f.read()
    else:
        data = sys.stdin.buffer.read()

    numbers = list(map(int, data.split()))
    answers = solve_all(numbers)
    out = "".join(f"{a}\n" for a in answers)

    if out_path is not None:
        # /output is a mount point: only create it and overwrite the
        # file inside, never remove the directory itself.
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        with open(out_path, "w") as f:
            f.write(out)
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
