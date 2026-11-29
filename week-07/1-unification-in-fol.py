"""
Unification in First-Order Logic -- Week 7 lab.  Follows the slide algorithm Unify(Ψ1, Ψ2).

Representation
    variable  : string starting with a lowercase letter      'x', 'y'
    constant  : string starting with an uppercase letter     'Riya', 'Apple'
    compound  : tuple (symbol, arg1, ..., argn)              ('Eats', 'x', 'Apple'), ('f', 'A')
                (predicates and functions are both compound terms)

Result: a substitution as a list of (term, variable) pairs written  term/variable,
        [] for NIL (already identical), or the string 'FAILURE'.
"""

FAILURE = "FAILURE"


def is_var(t):
    return isinstance(t, str) and t[0].islower()


def occurs(var, t):
    """Occur check: does var appear inside t?"""
    if t == var:
        return True
    return isinstance(t, tuple) and any(occurs(var, a) for a in t[1:])


def apply_sub(sub, t):
    """Apply a substitution (list of (term, var)) to a term, one pair at a time."""
    for new, var in sub:
        t = replace(t, var, new)
    return t


def replace(t, var, new):
    if t == var:
        return new
    if isinstance(t, tuple):
        return (t[0],) + tuple(replace(a, var, new) for a in t[1:])
    return t


def unify(p1, p2):
    # Step 1: either is a variable or constant
    if not isinstance(p1, tuple) or not isinstance(p2, tuple):
        if p1 == p2:  # a) identical -> NIL
            return []
        if is_var(p1):  # b) Ψ1 is a variable
            return FAILURE if occurs(p1, p2) else [(p2, p1)]
        if is_var(p2):  # c) Ψ2 is a variable
            return FAILURE if occurs(p2, p1) else [(p1, p2)]
        return FAILURE  # d) otherwise

    # Step 2: predicate / function symbols must match
    if p1[0] != p2[0]:
        return FAILURE
    # Step 3: same number of arguments
    if len(p1) != len(p2):
        return FAILURE

    # Step 4: SUBST = NIL
    subst = []
    a1, a2 = list(p1[1:]), list(p2[1:])
    # Step 5: unify argument by argument
    for i in range(len(a1)):
        s = unify(a1[i], a2[i])  # a)
        if s == FAILURE:  # b)
            return FAILURE
        if s:  # c) S != NIL
            a1 = [apply_sub(s, t) for t in a1]  #    apply S to the remainder
            a2 = [apply_sub(s, t) for t in a2]
            subst = subst + s  #    SUBST = APPEND(S, SUBST)
    return subst  # Step 6


# ---------------------------------------------------------------- display + tests
def fmt(t):
    if isinstance(t, str):
        return t
    return f"{t[0]}({', '.join(fmt(a) for a in t[1:])})"


def fmt_sub(s):
    if s == FAILURE:
        return "FAILURE"
    return "{" + ", ".join(f"{fmt(new)}/{v}" for new, v in s) + "}" if s else "NIL"


def run(title, e1, e2):
    s = unify(e1, e2)
    print(f"{title}\n  Unify({fmt(e1)},  {fmt(e2)})")
    print(f"  substitution = {fmt_sub(s)}")
    if s != FAILURE:
        print(f"  unified expression = {fmt(apply_sub(s, e1))}")
    print()


if __name__ == "__main__":
    # slide 3 worked example
    run(
        "Slide 3: Eats(x, Apple) with Eats(Riya, y)",
        ("Eats", "x", "Apple"),
        ("Eats", "Riya", "y"),
    )
    # slide 2 failure examples
    run(
        "Slide 2: different function symbols h and f",
        ("P", "x", ("h", "y")),
        ("P", "A", ("f", "z")),
    )
    run(
        "Slide 2: p(f(a), g(y)) with p(x, x)  (f and g differ)",
        ("p", ("f", "A"), ("g", "y")),
        ("p", "x", "x"),
    )
    run(
        "Slide 2: Knows(John, x) with Knows(x, Elisabeth)  (x cannot be both)",
        ("Knows", "John", "x"),
        ("Knows", "x", "Elisabeth"),
    )
    # extra cases
    run("Different predicate symbols", ("P", "x"), ("Q", "x"))
    run("Different number of arguments", ("P", "x", "y"), ("P", "A"))
    run("Occur check: x inside f(x)", ("P", "x"), ("P", ("f", "x")))
    run("Variable bound through a chain", ("Q", "x", "y"), ("Q", "y", "A"))
    run("Nested functions", ("Knows", "John", "x"), ("Knows", "y", ("Mother", "y")))
    run("Identical expressions", ("Eats", "Riya", "Apple"), ("Eats", "Riya", "Apple"))
