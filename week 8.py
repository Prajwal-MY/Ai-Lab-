# ---------------- FOL-FC-ASK ----------------
def fmt(atom):
    return f"{atom[0]}({', '.join(atom[1:])})"

def fol_fc_ask(rules, facts, query, verbose=False):
    kb, round_no = set(facts), 0
    while True:
        round_no += 1
        new = {}
        for idx, rule in enumerate(rules, start=1):
            premises, conclusion = standardize_variables(rule)
            for theta in find_substitutions(premises, kb, {}):
                q = subst(theta, conclusion)
                if q not in kb and q not in new:
                    new[q] = idx
                    phi = unify(q, query, {})
                    if phi is not None:
                        if verbose:
                            print(f"Round {round_no}: " + ", ".join(f"{fmt(a)} (R{i})" for a, i in new.items()))
                        return phi
        if not new:
            return None
        if verbose:
            print(f"Round {round_no}: " + ", ".join(f"{fmt(a)} (R{i})" for a, i in new.items()))
        kb |= set(new)

# ---------------- knowledge base: Colonel West problem ----------------
rules = [
    ([('American', 'x'), ('Weapon', 'y'), ('Sells', 'x', 'y', 'z'), ('Hostile', 'z')], ('Criminal', 'x')),
    ([('Missile', 'x'), ('Owns', 'Nono', 'x')], ('Sells', 'West', 'x', 'Nono')),
    ([('Missile', 'x')], ('Weapon', 'x')),
    ([('Enemy', 'x', 'America')], ('Hostile', 'x')),
]
facts = [('Owns', 'Nono', 'M1'), ('Missile', 'M1'), ('American', 'West'), ('Enemy', 'Nono', 'America')]

if __name__ == "__main__":
    print("KB:", ", ".join(map(fmt, facts)))
    for q in [('Criminal', 'West'), ('Criminal', 'who'), ('Criminal', 'Nono')]:
        phi = fol_fc_ask(rules, facts, q, verbose=(q == ('Criminal', 'West')))
        print(f"{fmt(q)}: " + (f"PROVED {phi}" if phi is not None else "NOT entailed"))
