"""Alpha-Beta pruning (Week 10). Tree = nested lists; leaves are numbers."""

import math

log = []


def max_value(node, a, b, name):
    if isinstance(node, (int, float)):
        return node
    v = -math.inf
    for i, child in enumerate(node):
        cname = f"{name}{i + 1}"
        v = max(v, min_value(child, a, b, cname))
        if v >= b:
            log.append(
                f"{name} (MAX): v={v} >= beta={b} -> prune remaining {len(node) - i - 1} child(ren)"
            )
            return v
        a = max(a, v)
        log.append(f"{name} (MAX): v={v}, alpha={a}, beta={b}")
    return v


def min_value(node, a, b, name):
    if isinstance(node, (int, float)):
        return node
    v = math.inf
    for i, child in enumerate(node):
        cname = f"{name}{i + 1}"
        v = min(v, max_value(child, a, b, cname))
        if v <= a:
            log.append(
                f"{name} (MIN): v={v} <= alpha={a} -> prune remaining {len(node) - i - 1} child(ren)"
            )
            return v
        b = min(b, v)
        log.append(f"{name} (MIN): v={v}, alpha={a}, beta={b}")
    return v


if __name__ == "__main__":
    # MAX root -> 2 MIN nodes -> 2 MAX nodes each -> leaves (slide 4)
    tree = [[[10, 9], [14, 18]], [[5, 4], [50, 3]]]
    print("Root value:", max_value(tree, -math.inf, math.inf, "N"))
    print()
    for line in log:
        print(line)
