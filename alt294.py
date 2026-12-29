#!/usr/bin/env python3
"""Second implementation: HiGHS MILP boundary check for Erdos #294.

Independently re-proves infeasibility at M = M(t)-1 for each t in
results.json, using a MILP relaxation whose constraints are all necessary
conditions for an exact unit-fraction representation with min denominator t
and max denominator <= M:

  * scaled reciprocal sum in a window around 1 (scale 10^12),
  * congruences sum x_n n^{-1} = 1 (mod p) for primes p > M,
  * p-adic congruences for primes p <= M (mod p^(E+2), E = max valuation),
  * valuation cuts: a chosen denominator with v_p >= 1 needs another chosen
    denominator with valuation at least as large.

If the relaxation is infeasible, no exact representation exists.
Candidates returned by the solver are checked with exact Fractions and
excluded by no-good cuts, so a feasible answer is only reported with an
exact witness.  Requires: pip install highspy
"""
import json
import sys
import time
from fractions import Fraction

import highspy


def vp_unit(n, p):
    e = 0
    while n % p == 0:
        n //= p
        e += 1
    return e, n


def primes_upto(n):
    s = [True] * (n + 1)
    r = []
    for i in range(2, n + 1):
        if s[i]:
            r.append(i)
            for j in range(i * i, n + 1, i):
                s[j] = False
    return r


def find(t, M, time_limit=900.0):
    ns = list(range(t, M + 1))
    n = len(ns)
    scale = 10**12
    nogoods = []
    for it in range(500):
        h = highspy.Highs()
        h.silent()
        h.setOptionValue("time_limit", time_limit)
        h.setOptionValue("threads", 4)
        inf = highspy.kHighsInf
        big = [p for p in primes_upto(3000) if p > M][:40]
        small = primes_upto(M)
        naux = len(big) + len(small)
        for _ in range(n + naux):
            h.addVar(0, 1)
        for i in range(n):
            h.changeColIntegrality(i, highspy.HighsVarType.kInteger)
        for j in range(naux):
            h.changeColBounds(n + j, 0, 100000)
            h.changeColIntegrality(n + j, highspy.HighsVarType.kInteger)
        h.changeColBounds(0, 1, 1)
        h.addRow(scale - n, scale + n, n, list(range(n)),
                 [float(round(scale / k)) for k in ns])
        aux = n
        for p in big:
            h.addRow(1, 1, n + 1, list(range(n)) + [aux],
                     [float(pow(k, -1, p)) for k in ns] + [float(-p)])
            aux += 1
        for p in small:
            E, q = 0, 1
            while q * p <= M:
                q *= p
                E += 1
            mod = p ** (E + 2)
            if mod > 10**7:
                mod = p ** (E + 1)
            coeffs = []
            for k in ns:
                e, u = vp_unit(k, p)
                coeffs.append(float((p ** (E - e) * pow(u, -1, mod)) % mod))
            h.addRow(p**E, p**E, n + 1, list(range(n)) + [aux],
                     coeffs + [float(-mod)])
            aux += 1
        for p in small:
            vs = [vp_unit(k, p)[0] for k in ns]
            for i in range(n):
                if vs[i] == 0:
                    continue
                others = [j for j in range(n) if j != i and vs[j] >= vs[i]]
                if not others:
                    h.changeColBounds(i, 0, 0)
                else:
                    h.addRow(-inf, 0, 1 + len(others), [i] + others,
                             [1.0] + [-1.0] * len(others))
        for ng in nogoods:
            h.addRow(-inf, len(ng) - 1, n, list(range(n)),
                     [1.0 if i in ng else -1.0 for i in range(n)])
        h.run()
        st = h.modelStatusToString(h.getModelStatus())
        if st != "Optimal":
            return (False if st == "Infeasible" else None), st, it, None
        sol = h.getSolution().col_value[:n]
        chosen = [ns[i] for i in range(n) if sol[i] > 0.5]
        if sum(Fraction(1, k) for k in chosen) == 1:
            return True, st, it, chosen
        nogoods.append(set(i for i in range(n) if sol[i] > 0.5))
    return None, "nogoods", it, None


def main():
    results = json.load(open("results.json"))
    ok_all = True
    lo=int(sys.argv[1]) if len(sys.argv)>1 else 1
    hi=int(sys.argv[2]) if len(sys.argv)>2 else 10**9
    for row in results["M_table"]:
        t, Mt = row["t"], row["M"]
        if t == 1 or not (lo <= t <= hi):
            continue
        t0 = time.time()
        ok, st, it, sol = find(t, Mt - 1)
        print(f"t={t} M-1={Mt-1} feasible={ok} status={st} nogoods={it} "
              f"sec={time.time()-t0:.2f}", flush=True)
        if ok is not False:
            ok_all = False
            print("  UNEXPECTED", sol, flush=True)
    print("ALT ALL INFEASIBLE AT BOUNDARY" if ok_all else "ALT MISMATCH")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
