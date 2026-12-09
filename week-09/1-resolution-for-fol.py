# FOL resolution refutation: prove likes(John, Peanuts)
# Literal = (negated?, pred, args...). Variables lowercase, constants Capitalized.
import re
from itertools import count, product

def parse(s):
    return frozenset((l.strip().startswith("~"), *re.findall(r"\w+", l)) for l in s.split("|"))

KB = [parse(s) for s in [
    "~food(x) | likes(John,x)", "food(Apple)", "food(Vegetables)",
    "~eats(y,z) | killed(y) | food(z)", "eats(Anil,Peanuts)", "alive(Anil)",
    "~eats(Anil,w) | eats(Harry,w)", "killed(g) | alive(g)", "~alive(k) | ~killed(k)",
    "~likes(John,Peanuts)"]]            # last clause = negated query

n = count()
def walk(t, th):
    while t in th: t = th[t]
    return t

def unify(a, b, th):
    for x, y in zip(a, b):
        x, y = walk(x, th), walk(y, th)
        if x != y:
            if x[0].islower(): th[x] = y
            elif y[0].islower(): th[y] = x
            else: return None
    return th

def rename(c):
    k = next(n)
    return frozenset((l[0], l[1], *[a + str(k) if a[0].islower() else a for a in l[2:]]) for l in c)

def canon(c):  # clause up to variable renaming
    m = {}
    return frozenset((l[0], l[1], *[m.setdefault(a, f"v{len(m)}") if a[0].islower() else a for a in l[2:]])
                     for l in sorted(c, key=str))

seen, clauses = {canon(c) for c in KB}, list(KB)
for _ in range(10):
    new = []
    for c1, c2 in product(clauses, clauses):
        c2 = rename(c2)
        for l1, l2 in product(c1, c2):
            if l1[0] != l2[0] and l1[1] == l2[1] and len(l1) == len(l2):
                th = unify(l1[2:], l2[2:], {})
                if th is not None:
                    r = frozenset((l[0], l[1], *[walk(a, th) for a in l[2:]]) for l in (c1 | c2) - {l1, l2})
                    if not r:
                        print("Empty clause derived -> PROVED: likes(John, Peanuts)")
                        raise SystemExit
                    if canon(r) not in seen:
                        seen.add(canon(r)); new.append(r)
    if not new:
        break
    clauses += new
print("Not provable")