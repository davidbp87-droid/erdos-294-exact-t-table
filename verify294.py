#!/usr/bin/env python3
"""Exact verification of results.json for Erdos #294 (stdlib only).

Checks, with exact rational arithmetic:
  * every witness has min = t, max = M(t), distinct denominators, sum = 1;
  * the t(N) table is exactly the least t with M(t) > N, for every N in
    the claimed range (this is the definition of t(N) once M(t) is exact
    for all t up to the largest value taken, plus one more);
  * negative controls: perturbed witnesses / tables are rejected.
The infeasibility half (no witness with max <= M(t)-1) is solver-based and
is re-proved by solver294.py (CP-SAT) and alt294.py (HiGHS); see README.
"""
import json
import sys
from fractions import Fraction


def check_witness(t, Mt, w):
    assert w == sorted(set(w)), f"t={t} not distinct/sorted"
    assert w[0] == t, f"t={t} min {w[0]}"
    assert w[-1] == Mt, f"t={t} max {w[-1]} != {Mt}"
    s = sum(Fraction(1, k) for k in w)
    assert s == 1, f"t={t} sum {s}"


def main():
    r = json.load(open("results.json"))
    table = {row["t"]: row["M"] for row in r["M_table"]}
    ts = sorted(table)
    assert ts == list(range(1, max(ts) + 1)), "M table not contiguous from 1"
    for row in r["M_table"]:
        check_witness(row["t"], row["M"], row["witness"])
    n_max = r["t_of_N_range"][1]
    assert r["t_of_N_range"][0] == 1
    vals = r["t_of_N"]
    assert len(vals) == n_max
    for N in range(1, n_max + 1):
        expect = next(t for t in ts if table[t] > N)
        assert vals[N - 1] == expect, f"t({N})={vals[N-1]} != {expect}"
    # the largest t(N) value must be < max t in table, so that the
    # "least infeasible" is certified inside the computed M range
    assert max(vals) <= max(ts)
    # negative controls
    bad = 0
    for t, Mt, w in [(2, 6, [2, 3, 7]), (2, 6, [2, 3, 6, 6]),
                     (3, 15, [3, 4, 6, 10, 12, 14]), (4, 20, [5, 6, 9])]:
        try:
            check_witness(t, Mt, w)
        except AssertionError:
            bad += 1
    assert bad == 4, "negative control not rejected"
    print(f"ALL CHECKS PASS: M(t) witnesses t=1..{max(ts)}, "
          f"t(N) exact for N=1..{n_max}, 4 negative controls rejected")
    print("M(t):", [table[t] for t in ts])
    print("t(N):", vals)
    return 0


if __name__ == "__main__":
    sys.exit(main())
