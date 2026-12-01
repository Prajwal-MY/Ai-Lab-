"""Week 9: First Order Logic - proof by Resolution.

Clause syntax (CNF):  ~ is NOT, | is OR
Names starting with a lowercase letter are variables (x, y).
Names starting with a capital letter are constants / predicates.
"""
import re


# ---------- Parsing and printing ----------
def parse_term(tokens):
    name = tokens.pop(0)
    if tokens and tokens[0] == "(":
        tokens.pop(0)
        args = [parse_term(tokens)]
        while tokens.pop(0) == ",":
            args.append(parse_term(tokens))
        return (name, *args)
    return name


def parse_clause(text):
    """'~Food(x) | Likes(John,x)' -> frozenset of (is_positive, atom)."""
    literals = []
    for part in text.split("|"):
        part = part.strip()
        positive = not part.startswith("~")
        tokens = re.findall(r"\w+|[(),]", part)
        literals.append((positive, parse_term(tokens)))
    return frozenset(literals)


def term_str(t):
    if isinstance(t, tuple):
        return f"{t[0]}({','.join(term_str(a) for a in t[1:])})"
    return t


def clause_str(clause):
    if not clause:
        return "{} (empty clause)"
    return " | ".join(sorted(("" if p else "~") + term_str(a) for p, a in clause))


# ---------- Unification ----------
def is_variable(t):
    return isinstance(t, str) and t[0].islower()


def substitute(t, s):
    if isinstance(t, tuple):
        return (t[0], *(substitute(a, s) for a in t[1:]))
    if t in s:
        return substitute(s[t], s)
    return t


def occurs(var, t):
    if var == t:
        return True
    return isinstance(t, tuple) and any(occurs(var, a) for a in t[1:])


def unify(a, b, s):
    """Return the most general unifier extending s, or None."""
    a, b = substitute(a, s), substitute(b, s)
    if a == b:
        return s
    if is_variable(a):
        return None if occurs(a, b) else {**s, a: b}
    if is_variable(b):
        return unify(b, a, s)
    if (isinstance(a, tuple) and isinstance(b, tuple)
            and a[0] == b[0] and len(a) == len(b)):
        for x, y in zip(a[1:], b[1:]):
            s = unify(x, y, s)
            if s is None:
                return None
        return s
    return None


# ---------- Resolution ----------
def apply(literals, s):
    return frozenset((p, substitute(a, s)) for p, a in literals)


def rename(clause, mapping_fn):
    """Rename every variable in a clause using mapping_fn."""
    def walk(t):
        if isinstance(t, tuple):
            return (t[0], *(walk(a) for a in t[1:]))
        return mapping_fn(t) if is_variable(t) else t
    return frozenset((p, walk(a)) for p, a in clause)


def canonical(clause):
    """Give variables standard names so duplicate clauses can be detected."""
    names = {}
    # order literals by their shape, ignoring variable names
    def shape(lit):
        return (lit[0], re.sub(r"\b[a-z]\w*", "_", term_str(lit[1])), term_str(lit[1]))

    def new_name(v):
        if v not in names:
            n = len(names)
            names[v] = "xyzuvw"[n] if n < 6 else f"v{n}"
        return names[v]

    result = set()
    for lit in sorted(clause, key=shape):
        result |= rename(frozenset([lit]), new_name)
    return frozenset(result)


def resolvents(c1, c2):
    """All clauses obtained by resolving c1 with c2."""
    c1 = rename(c1, lambda v: v + "_1")   # standardize variables apart
    c2 = rename(c2, lambda v: v + "_2")
    for l1 in c1:
        for l2 in c2:
            if l1[0] != l2[0]:            # complementary signs
                s = unify(l1[1], l2[1], {})
                if s is not None:
                    new = apply(c1 - {l1}, s) | apply(c2 - {l2}, s)
                    yield new, s


def factors(clause):
    """Merge two literals of the same clause that can be unified."""
    lits = list(clause)
    for i in range(len(lits)):
        for j in range(i + 1, len(lits)):
            if lits[i][0] == lits[j][0]:
                s = unify(lits[i][1], lits[j][1], {})
                if s is not None:
                    yield apply(clause, s), s


def is_tautology(clause):
    return any((not p, a) in clause for p, a in clause)


def resolution(kb, query, limit=2000):
    clauses = []            # list of (clause, parent_ids, substitution)
    seen = set()

    def add(clause, parents=(), s=None):
        clause = canonical(clause)
        if clause in seen or is_tautology(clause):
            return None
        seen.add(clause)
        clauses.append((clause, parents, s or {}))
        return len(clauses) - 1

    usable = [add(parse_clause(c)) for c in kb]
    usable = [i for i in usable if i is not None]

    # negate the query (a single literal) and put it in the set of support
    (positive, atom), = parse_clause(query)
    goal = add(frozenset([(not positive, atom)]), s="[negated query]")
    if goal is None:
        return clauses, None
    support = [goal]

    steps = 0
    while support and steps < limit:
        steps += 1
        given = min(support, key=lambda i: (len(clauses[i][0]), i))  # shortest first
        support.remove(given)
        usable.append(given)

        new_ones = [(c, (given,), s) for c, s in factors(clauses[given][0])]
        for other in usable:
            for c, s in resolvents(clauses[given][0], clauses[other][0]):
                new_ones.append((c, (given, other), s))

        for c, parents, s in new_ones:
            idx = add(c, parents, s)
            if idx is not None:
                if not c:
                    return clauses, idx          # contradiction found
                support.append(idx)
    return clauses, None


def print_proof_tree(clauses, idx, prefix="", last=True, root=True):
    clause, parents, s = clauses[idx]
    branch = "" if root else ("└── " if last else "├── ")
    note = ""
    if not parents:
        note = "   " + (s or "[given]")
    elif s:
        pairs = ", ".join(f"{re.sub(r'_[12]$', '', v)}/{re.sub(r'_[12]$', '', term_str(substitute(v, s)))}"
                          for v in s)
        note = f"   {{{pairs}}}"
    print(prefix + branch + clause_str(clause) + note)
    child_prefix = prefix if root else prefix + ("    " if last else "│   ")
    for n, parent in enumerate(parents):
        print_proof_tree(clauses, parent, child_prefix, n == len(parents) - 1, False)


# ---------- Case study ----------
if __name__ == "__main__":
    knowledge_base = [
        "~Food(x) | Likes(John,x)",              # John likes all kinds of food
        "~Eats(Anil,x) | Food(x)",               # Whatever Anil eats is food
        "Eats(Anil,Peanuts)",                    # Anil eats peanuts
    ]
    query = "Likes(John,Peanuts)"

    print("Knowledge Base (CNF):")
    for n, c in enumerate(knowledge_base, 1):
        print(f"  {n}. {c}")
    print(f"\nQuery: {query}")

    clauses, empty = resolution(knowledge_base, query)
    if empty is None:
        print("\nResult: the query could NOT be proved.")
    else:
        print("\nProof tree (root = empty clause, children = clauses resolved):\n")
        print_proof_tree(clauses, empty)
        print(f"\nResult: {query} is PROVED.")
