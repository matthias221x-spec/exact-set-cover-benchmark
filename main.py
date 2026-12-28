"""Exact set cover benchmark entry: smallest cover size per instance.

Input is the single .in file in MAKEFUN_INPUT_DIR (default /input);
the answer file is the same stem with .out in MAKEFUN_OUTPUT_DIR
(default /output), one line per instance, -1 when uncoverable.

Approach: subsets become Python-int bitmasks. Each instance is reduced
(duplicates, empty and dominated subsets dropped; elements always
covered alongside another removed; subsets forced by an element that
only they cover are taken at once). A greedy cover gives an upper
bound, packing and largest-subset counts give a lower bound, and an
iterative-deepening search between the bounds, always
branching on the uncovered element contained in the fewest subsets
and remembering dead ends, settles the exact minimum.
"""

import os
from heapq import nlargest


def _reduce(universe, masks):
    """Return (remaining_universe_mask, masks, forced_count) or None."""
    union = 0
    for m in masks:
        union |= m
    if union != universe:
        return None
    forced = 0
    while True:
        # Keep only maximal subsets.
        ordered = sorted({m for m in masks if m},
                         key=int.bit_count, reverse=True)
        maximal = []
        for m in ordered:
            if not any(m & ~big == 0 for big in maximal):
                maximal.append(m)
        masks = maximal
        if not universe:
            return universe, masks, forced
        # Which subsets contain each element, as a bitmask over subsets.
        holders = {}
        rest = universe
        while rest:
            low = rest & -rest
            holders[low.bit_length() - 1] = 0
            rest ^= low
        for i, m in enumerate(masks):
            rest = m & universe
            while rest:
                low = rest & -rest
                holders[low.bit_length() - 1] |= 1 << i
                rest ^= low
        # An element held by exactly one subset forces that subset.
        forced_mask = None
        for held_by in holders.values():
            if held_by and held_by & (held_by - 1) == 0:
                forced_mask = masks[held_by.bit_length() - 1]
                break
        if forced_mask is not None:
            forced += 1
            universe &= ~forced_mask
            masks = [m & universe for m in masks]
            continue
        # Element a is redundant when some other element b is held
        # only by subsets that also hold a: covering b covers a.
        redundant = 0
        items = list(holders.items())
        for a, held_a in items:
            for b, held_b in items:
                if b != a and held_b & ~held_a == 0 and (
                        held_b != held_a or b < a):
                    redundant |= 1 << a
                    break
        if redundant:
            universe &= ~redundant
            masks = [m & universe for m in masks]
            continue
        return universe, masks, forced


def solve_one(universe_size, masks):
    reduced = _reduce((1 << universe_size) - 1, masks)
    if reduced is None:
        return -1
    universe, masks, forced = reduced
    if not universe:
        return forced
    widest = max(m.bit_count() for m in masks)

    # Greedy upper bound.
    left = universe
    upper = 0
    while left:
        pick = max(masks, key=lambda m: (m & left).bit_count())
        left &= ~pick
        upper += 1

    # Lower bounds: packing of elements pairwise sharing no subset,
    # and universe size over the widest subset.
    neighbours = {}
    for m in masks:
        rest = m
        while rest:
            low = rest & -rest
            e = low.bit_length() - 1
            neighbours[e] = neighbours.get(e, 0) | m
            rest ^= low
    rest = universe
    lower = 0
    while rest:
        # Grow the packing with the element blocking the fewest others.
        best_e, best_cost = None, None
        scan = rest
        while scan:
            low = scan & -scan
            e = low.bit_length() - 1
            cost = (neighbours[e] & rest).bit_count()
            if best_cost is None or cost < best_cost:
                best_e, best_cost = e, cost
            scan ^= low
        lower += 1
        rest &= ~neighbours[best_e]
    lower = max(lower, -(-universe.bit_count() // widest))
    if lower >= upper:
        return forced + upper

    # Subsets containing each element, widest first.
    containing = {}
    for m in masks:
        rest = m
        while rest:
            low = rest & -rest
            containing.setdefault(low.bit_length() - 1, []).append(m)
            rest ^= low
    for lst in containing.values():
        lst.sort(key=int.bit_count, reverse=True)

    dead = set()

    def coverable(uncovered, left_k):
        """Can `left_k` subsets cover `uncovered`?"""
        if not uncovered:
            return True
        left_count = uncovered.bit_count()
        if left_k == 0 or left_count > left_k * widest:
            return False
        state = (uncovered, left_k)
        if state in dead:
            return False
        # The subsets still to choose must reach every element: their
        # largest overlaps with `uncovered` must add up to at least
        # the number of elements left.
        if sum(nlargest(left_k,
                        ((m & uncovered).bit_count() for m in masks))
               ) < left_count:
            dead.add(state)
            return False
        # Branch on the uncovered element in the fewest subsets,
        # trying the candidates that cover the most first and dropping
        # any covering so little that even the widest possible
        # companions could not finish the cover.
        candidates = None
        scan = uncovered
        while scan:
            low = scan & -scan
            lst = containing[low.bit_length() - 1]
            if candidates is None or len(lst) < len(candidates):
                candidates = lst
                if len(lst) <= 2:
                    break
            scan ^= low
        need_cover = left_count - (left_k - 1) * widest
        ordered = sorted(candidates,
                         key=lambda m: (m & uncovered).bit_count(),
                         reverse=True)
        for m in ordered:
            if (m & uncovered).bit_count() < need_cover:
                break
            if coverable(uncovered & ~m, left_k - 1):
                return True
        dead.add(state)
        return False

    for limit in range(lower, upper):
        if coverable(universe, limit):
            return forced + limit
    return forced + upper


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(n for n in os.listdir(in_dir) if n.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as f:
        numbers = list(map(int, f.read().split()))
    pos = 1
    lines = []
    for _ in range(numbers[0]):
        universe_size, count = numbers[pos], numbers[pos + 1]
        pos += 2
        masks = []
        for _ in range(count):
            k = numbers[pos]
            pos += 1
            mask = 0
            for e in numbers[pos:pos + k]:
                mask |= 1 << e
            pos += k
            masks.append(mask)
        lines.append(str(solve_one(universe_size, masks)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
