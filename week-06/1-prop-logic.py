"""
Truth-table enumeration algorithm for deciding propositional entailment
(TT-ENTAILS? / TT-CHECK-ALL from AIMA).

Sentences are nested tuples:
    'P'                      -> proposition symbol
    ('not', s)               -> negation
    ('and', s1, s2)          -> conjunction
    ('or', s1, s2)           -> disjunction
    ('implies', s1, s2)      -> implication
    ('iff', s1, s2)          -> biconditional
"""
from itertools import product


# ---------- sentence evaluation (PL-TRUE?) ----------
def pl_true(s, model):
    if isinstance(s, str):
        return model[s]
    op = s[0]
    if op == 'not':
        return not pl_true(s[1], model)
    if op == 'and':
        return pl_true(s[1], model) and pl_true(s[2], model)
    if op == 'or':
        return pl_true(s[1], model) or pl_true(s[2], model)
    if op == 'implies':
        return (not pl_true(s[1], model)) or pl_true(s[2], model)
    if op == 'iff':
        return pl_true(s[1], model) == pl_true(s[2], model)
    raise ValueError(f"Unknown operator: {op}")


def symbols_in(s):
    if isinstance(s, str):
        return {s}
    result = set()
    for part in s[1:]:
        result |= symbols_in(part)
    return result


def to_str(s):
    if isinstance(s, str):
        return s
    op = s[0]
    if op == 'not':
        return f"¬{to_str(s[1])}"
    sym = {'and': '∧', 'or': '∨', 'implies': '→', 'iff': '↔'}[op]
    return f"({to_str(s[1])} {sym} {to_str(s[2])})"


# ---------- KB is a list of sentences; KB is true iff all are true ----------
def kb_true(kb, model):
    return all(pl_true(sentence, model) for sentence in kb)


# ---------- the algorithm from the slide ----------
def tt_entails(kb, alpha):
    symbols = sorted(set().union(*(symbols_in(s) for s in kb)) | symbols_in(alpha))
    return tt_check_all(kb, alpha, symbols, {})


def tt_check_all(kb, alpha, symbols, model):
    if not symbols:
        if kb_true(kb, model):
            return pl_true(alpha, model)
        return True  # when KB is false, always return true
    p, rest = symbols[0], symbols[1:]
    return (tt_check_all(kb, alpha, rest, {**model, p: True}) and
            tt_check_all(kb, alpha, rest, {**model, p: False}))


# ---------- pretty truth table ----------
def print_truth_table(kb, queries=()):
    syms = sorted(set().union(*(symbols_in(s) for s in kb)))
    for q in queries:
        syms = sorted(set(syms) | symbols_in(q))
    cols = syms + [to_str(s) for s in kb] + ['KB'] + [to_str(q) for q in queries]
    widths = [max(len(c), 5) for c in cols]
    line = " | ".join(c.center(w) for c, w in zip(cols, widths))
    print(line)
    print("-" * len(line))
    models = []
    for values in product([False, True], repeat=len(syms)):
        model = dict(zip(syms, values))
        row = [model[s] for s in syms]
        row += [pl_true(s, model) for s in kb]
        kb_val = kb_true(kb, model)
        row.append(kb_val)
        row += [pl_true(q, model) for q in queries]
        print(" | ".join(("T" if v else "F").center(w) for v, w in zip(row, widths)))
        if kb_val:
            models.append(model)
    print("\nModels in which KB is true:")
    for m in models:
        print("  ", {k: ("T" if v else "F") for k, v in m.items()})


if __name__ == "__main__":
    # KB:  Q -> P,   P -> ¬Q,   Q ∨ R
    KB = [
        ('implies', 'Q', 'P'),
        ('implies', 'P', ('not', 'Q')),
        ('or', 'Q', 'R'),
    ]
    queries = {
        "R": 'R',
        "R -> P": ('implies', 'R', 'P'),
        "Q -> R": ('implies', 'Q', 'R'),
    }

    print("KB =", " ∧ ".join(to_str(s) for s in KB), "\n")
    print_truth_table(KB, list(queries.values()))

    print()
    for name, alpha in queries.items():
        print(f"Does KB entail {name}?  ->  {tt_entails(KB, alpha)}")