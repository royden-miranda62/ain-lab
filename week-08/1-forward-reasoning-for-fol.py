# Forward chaining in FOL: prove Criminal(Robert)
# Variables are lowercase, constants are capitalized. Atoms are tuples.
rules = [
    ([("American", "p"), ("Weapon", "q"), ("Sells", "p", "q", "r"), ("Hostile", "r")], ("Criminal", "p")),
    ([("Missile", "x"), ("Owns", "A", "x")], ("Sells", "Robert", "x", "A")),
    ([("Missile", "x")], ("Weapon", "x")),
    ([("Enemy", "x", "America")], ("Hostile", "x")),
]
facts = {("Owns", "A", "T1"), ("Missile", "T1"), ("American", "Robert"), ("Enemy", "A", "America")}
query = ("Criminal", "Robert")


def sub(atom, th):
    return (atom[0],) + tuple(th.get(t, t) for t in atom[1:])


def match(prem, th):
    """Yield every substitution that makes all premises known facts."""
    if not prem:
        yield th
        return
    for f in facts:
        a, th2 = sub(prem[0], th), dict(th)
        if a[0] == f[0] and len(a) == len(f) and all(
                x == y or (x[0].islower() and th2.setdefault(x, y) == y) for x, y in zip(a[1:], f[1:])):
            yield from match(prem[1:], th2)


while query not in facts:
    new = {sub(c, th) for p, c in rules for th in match(p, {})} - facts
    if not new:
        print("Cannot prove", query)
        break
    print("Inferred:", *sorted(f"{n[0]}({', '.join(n[1:])})" for n in new))
    facts |= new
else:
    print("Proved: Criminal(Robert)")