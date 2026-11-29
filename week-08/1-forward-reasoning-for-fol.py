"""
First-Order Logic Forward Chaining (FOL-FC-Ask, AIMA) -- Week 8 lab.

Case study: "It is a crime for an American to sell weapons to hostile nations.
Country A, an enemy of America, has some missiles, and all the missiles were
sold to it by Robert, who is an American citizen."   Prove: Criminal(Robert).

Conventions: atoms are tuples ('Pred', arg1, ...). Variables start with a
lowercase letter (p, q, r, x); constants start with an uppercase letter or digit.
"""

from itertools import count


# ---------------------------------------------------------------- terms
def is_var(t):
    return isinstance(t, str) and t[0].islower()


def fmt(atom):
    return f"{atom[0]}({', '.join(atom[1:])})"


def subst(theta, atom):
    return (atom[0],) + tuple(walk(a, theta) for a in atom[1:])


def walk(t, theta):
    while is_var(t) and t in theta:
        t = theta[t]
    return t


def unify(x, y, theta):
    """Unify two atoms (or terms) under theta; return new theta or None."""
    if theta is None:
        return None
    if isinstance(x, tuple) and isinstance(y, tuple):
        if len(x) != len(y) or x[0] != y[0]:
            return None
        for a, b in zip(x[1:], y[1:]):
            theta = unify(a, b, theta)
            if theta is None:
                return None
        return theta
    x, y = walk(x, theta), walk(y, theta)
    if x == y:
        return theta
    if is_var(x):
        return {**theta, x: y}
    if is_var(y):
        return {**theta, y: x}
    return None


# ---------------------------------------------------------------- rules
_fresh = count(1)


def standardize_variables(rule):
    """Rename every variable in the rule to a fresh one (p -> p_1, ...)."""
    premises, conclusion = rule
    n = next(_fresh)
    ren = lambda a: (a[0],) + tuple(f"{t}_{n}" if is_var(t) else t for t in a[1:])
    return [ren(p) for p in premises], ren(conclusion)


def match_premises(premises, facts, theta):
    """Yield every theta that makes ALL premises equal to some known fact."""
    if not premises:
        yield theta
        return
    first, rest = premises[0], premises[1:]
    for fact in facts:
        t2 = unify(subst(theta, first), fact, theta)
        if t2 is not None:
            yield from match_premises(rest, facts, t2)


# ---------------------------------------------------------------- FOL-FC-Ask
def fol_fc_ask(rules, facts, alpha, verbose=True):
    kb = list(facts)
    # how each fact was derived: fact -> (rule number, [premise facts])
    proof = {f: ("given", []) for f in kb}
    iteration = 0
    while True:
        iteration += 1
        new, new_proof = [], {}
        for number, rule in enumerate(rules, 1):
            premises, conclusion = standardize_variables(rule)
            for theta in match_premises(premises, kb, {}):
                q = subst(theta, conclusion)
                if q not in kb and q not in new:
                    new.append(q)
                    new_proof[q] = (f"R{number}", [subst(theta, p) for p in premises])
                    if verbose:
                        print(
                            f"  iteration {iteration}: R{number} fires, "
                            f"{ ' ∧ '.join(fmt(subst(theta, p)) for p in premises)}"
                            f"  ⇒  {fmt(q)}"
                        )
                    if unify(q, alpha, {}) is not None:
                        proof.update(new_proof)
                        return unify(q, alpha, {}), proof
        if not new:
            return False, proof
        kb += new
        proof.update(new_proof)


# ---------------------------------------------------------------- proof tree
def print_tree(fact, proof, indent="", last=True, top=True):
    rule, parents = proof[fact]
    label = fmt(fact) + ("   [given]" if rule == "given" else f"   [{rule}]")
    print(label if top else indent + ("└── " if last else "├── ") + label)
    child_indent = "" if top else indent + ("    " if last else "│   ")
    for i, p in enumerate(parents):
        print_tree(p, proof, child_indent, i == len(parents) - 1, top=False)


# ---------------------------------------------------------------- the case study
if __name__ == "__main__":
    RULES = [
        # R1: American(p) ∧ Weapon(q) ∧ Sells(p,q,r) ∧ Hostile(r) ⇒ Criminal(p)
        (
            [
                ("American", "p"),
                ("Weapon", "q"),
                ("Sells", "p", "q", "r"),
                ("Hostile", "r"),
            ],
            ("Criminal", "p"),
        ),
        # R2: Missile(x) ∧ Owns(A,x) ⇒ Sells(Robert,x,A)
        ([("Missile", "x"), ("Owns", "A", "x")], ("Sells", "Robert", "x", "A")),
        # R3: Missile(x) ⇒ Weapon(x)
        ([("Missile", "x")], ("Weapon", "x")),
        # R4: Enemy(x,America) ⇒ Hostile(x)
        ([("Enemy", "x", "America")], ("Hostile", "x")),
    ]
    FACTS = [
        ("Owns", "A", "T1"),  # from  ∃x Owns(A,x) ∧ Missile(x)  (Existential
        ("Missile", "T1"),  #   Instantiation with new constant T1)
        ("American", "Robert"),
        ("Enemy", "A", "America"),
    ]
    QUERY = ("Criminal", "Robert")

    print("Knowledge base")
    for i, (prem, concl) in enumerate(RULES, 1):
        print(f"  R{i}: {' ∧ '.join(fmt(p) for p in prem)}  ⇒  {fmt(concl)}")
    for f in FACTS:
        print(f"  Fact: {fmt(f)}")
    print(f"\nQuery: {fmt(QUERY)}\n\nForward chaining:")

    answer, proof = fol_fc_ask(RULES, FACTS, QUERY)
    print(
        f"\nResult: {'PROVED, substitution = ' + str(answer) if answer is not False else 'cannot be proved'}"
    )
    if answer is not False:
        print("\nProof tree (conclusion at the top, given facts at the leaves):")
        print_tree(QUERY, proof)
