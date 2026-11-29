"""
First-Order Logic proof by Resolution (refutation) -- Week 9 lab.

Case study:
  a. John likes all kinds of food.            b. Apple and vegetables are food.
  c. Anything anyone eats and is not killed by is food.
  d. Anil eats peanuts and is still alive.    e. Harry eats everything Anil eats.
  f. Anyone alive is not killed.              g. Anyone not killed is alive.
Prove: John likes peanuts.

Steps: (1) KB in CNF, (2) negate the query, (3) add it, (4) resolve pairs of
clauses (with unification) until the empty clause {} appears.

Literal  = (positive?, predicate, args...)   e.g. (False, 'food', 'x')  is  ¬food(x)
Clause   = frozenset of literals
Variables start with a lowercase letter; constants with an uppercase letter.
"""

from itertools import count


# ---------------------------------------------------------------- terms
def is_var(t):
    return t[0].islower()


def walk(t, th):
    while is_var(t) and t in th:
        t = th[t]
    return t


def unify_args(xs, ys, th):
    for a, b in zip(xs, ys):
        a, b = walk(a, th), walk(b, th)
        if a == b:
            continue
        if is_var(a):
            th = {**th, a: b}
        elif is_var(b):
            th = {**th, b: a}
        else:
            return None
    return th


def unify_lits(l1, l2):
    """Unify two literals' atoms (sign ignored)."""
    if l1[1] != l2[1] or len(l1) != len(l2):
        return None
    return unify_args(l1[2:], l2[2:], {})


def sub_lit(lit, th):
    return (lit[0], lit[1]) + tuple(walk(a, th) for a in lit[2:])


def fmt_lit(l):
    return ("" if l[0] else "¬") + f"{l[1]}({', '.join(l[2:])})"


def fmt_clause(c):
    return " ∨ ".join(sorted(fmt_lit(l) for l in c)) if c else "{ }"


# ---------------------------------------------------------------- clause utils
_n = count(1)


def rename(clause):
    """Standardize apart: give every variable a fresh name."""
    k = next(_n)
    return frozenset(
        (l[0], l[1]) + tuple(f"{a}{k}" if is_var(a) else a for a in l[2:])
        for l in clause
    )


def canon(clause):
    """Canonical form up to variable renaming (used to avoid duplicates)."""
    names, out = {}, []
    for l in sorted(clause, key=lambda l: (l[1], l[0], l[2:])):
        out.append(
            (l[0], l[1])
            + tuple(
                names.setdefault(a, f"v{len(names)}") if is_var(a) else a for a in l[2:]
            )
        )
    return frozenset(out)


def is_tautology(clause):
    return any(a[0] != b[0] and a[1:] == b[1:] for a in clause for b in clause)


def resolvents(c1, c2):
    """All binary resolvents of two clauses (c2 renamed apart first)."""
    c2 = rename(c2)
    for l1 in c1:
        for l2 in c2:
            if l1[0] != l2[0]:
                th = unify_lits(l1, l2)
                if th is not None:
                    rest = [sub_lit(l, th) for l in c1 if l != l1] + [
                        sub_lit(l, th) for l in c2 if l != l2
                    ]
                    yield frozenset(rest), th


def factor(clause):
    """Merge unifiable literals of the same sign inside one clause."""
    lits = list(clause)
    for i in range(len(lits)):
        for j in range(i + 1, len(lits)):
            if lits[i][0] == lits[j][0]:
                th = unify_lits(lits[i], lits[j])
                if th is not None:
                    yield frozenset(sub_lit(l, th) for l in lits)


# ---------------------------------------------------------------- resolution refutation
def resolution(kb, negated_query, max_clauses=2000):
    clauses = []  # list of (clause, origin)   origin = label or (i, j, theta)
    seen = set()

    def add(c, origin):
        k = canon(c)
        if k in seen or is_tautology(c):
            return False
        seen.add(k)
        clauses.append((c, origin))
        return True

    for i, c in enumerate(kb):
        add(c, f"KB{i + 1}")
    sos_start = len(clauses)  # set-of-support: the negated query
    for c in negated_query:
        add(c, "negated query")

    sos = list(range(sos_start, len(clauses)))
    done = set()
    while sos and len(clauses) < max_clauses:
        i = sos.pop(0)
        for j in range(len(clauses)):
            if (i, j) in done or j == i:
                continue
            done.add((i, j))
            for res, th in resolvents(clauses[i][0], clauses[j][0]):
                for cand in [res] + list(factor(res)):
                    if add(cand, (i, j, th)):
                        n = len(clauses) - 1
                        if not cand:
                            return clauses, n
                        sos.append(n)
    return clauses, None


def show_proof(clauses, goal):
    needed, stack = set(), [goal]
    while stack:
        n = stack.pop()
        if n in needed:
            continue
        needed.add(n)
        if isinstance(clauses[n][1], tuple):
            stack += list(clauses[n][1][:2])
    order = sorted(needed)
    label = {n: f"[{k + 1}]" for k, n in enumerate(order)}
    for n in order:
        c, origin = clauses[n]
        if isinstance(origin, tuple):
            i, j, th = origin
            sub = (
                ", ".join(
                    f"{v}/{t}" for v, t in th.items() if not v[-1].isdigit() or True
                )
                or "—"
            )
            how = f"resolve {label[i]} & {label[j]}   θ = {{{sub}}}"
        else:
            how = origin
        print(f"  {label[n]:>5}  {fmt_clause(c):<42} {how}")


# ---------------------------------------------------------------- the case study (CNF from the slides)
def L(sign, pred, *args):
    return (sign, pred, *args)


if __name__ == "__main__":
    KB = [
        frozenset([L(False, "food", "x"), L(True, "likes", "John", "x")]),  # a
        frozenset([L(True, "food", "Apple")]),  # b
        frozenset([L(True, "food", "Vegetables")]),  # b
        frozenset(
            [L(False, "eats", "y", "z"), L(True, "killed", "y"), L(True, "food", "z")]
        ),  # c
        frozenset([L(True, "eats", "Anil", "Peanuts")]),  # d
        frozenset([L(True, "alive", "Anil")]),  # d
        frozenset([L(False, "eats", "Anil", "w"), L(True, "eats", "Harry", "w")]),  # e
        frozenset([L(True, "killed", "g"), L(True, "alive", "g")]),  # f
        frozenset([L(False, "alive", "k"), L(False, "killed", "k")]),  # g
    ]
    QUERY = L(True, "likes", "John", "Peanuts")
    NEG_QUERY = [frozenset([(not QUERY[0],) + QUERY[1:]])]

    print("Knowledge base in clausal form:")
    for k, c in enumerate(KB, 1):
        print(f"  KB{k}: {fmt_clause(c)}")
    print(
        f"\nQuery: {fmt_lit(QUERY)}\nNegated query added: {fmt_clause(NEG_QUERY[0])}\n"
    )

    clauses, goal = resolution(KB, NEG_QUERY)
    if goal is None:
        print("No contradiction found: the query is NOT provable from the KB.")
    else:
        print("Proof by resolution (refutation):")
        show_proof(clauses, goal)
        print(
            "\nEmpty clause derived -> contradiction -> 'John likes peanuts' is PROVED."
        )
