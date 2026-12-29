#!/usr/bin/env python3
"""Primary solver for Erdos #294 exact finite table (CP-SAT).

For fixed t, M, decide whether 1 = sum_{n in S} 1/n has a solution with
S subset of [t, M] and t in S.  The CP-SAT model is a relaxation: every
constraint is a necessary condition for an exact representation, namely

  * scaled reciprocal sum: sum round(10^15/n) x_n within n of 10^15
    (rounding error per term <= 1/2, so an exact solution satisfies it);
  * for primes p > M: sum x_n n^{-1} = 1 (mod p);
  * for primes p <= M, with E = max v_p on [t, M]:
        sum x_n p^(E-v_p(n)) (n/p^v_p(n))^{-1} = p^E  (mod p^(E+2)),
    the p-adic form of sum x_n/n = 1 multiplied by p^E;
  * valuation cuts: if x_n = 1 and v_p(n) >= 1, some other chosen
    denominator has v_p at least v_p(n) (a unique maximum valuation
    would give the sum negative p-adic valuation, not 0).

Hence INFEASIBLE proves no exact representation exists.  A feasible
candidate is accepted only after exact Fraction verification; false
candidates are excluded by no-good cuts and the solve repeats.

M(t) is then found by binary search in M (feasibility is monotone in M),
checkpointing every decision to decisions.jsonl (resume: existing
decisions are reused).  Requires: pip install ortools
Usage: solver294.py T_START T_END
"""
import json
import os
import sys
import time
from fractions import Fraction

from ortools.sat.python import cp_model

CHECKPOINT = "decisions.jsonl"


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


def find(t, M, time_limit=900.0, workers=2, seed=12345):
    ns = list(range(t, M + 1))
    n = len(ns)
    scale = 10**15
    nogoods = []
    for it in range(500):
        m = cp_model.CpModel()
        x = [m.NewBoolVar(f"x{k}") for k in ns]
        m.Add(x[0] == 1)
        s = sum(round(scale / k) * x[i] for i, k in enumerate(ns))
        m.Add(s >= scale - n)
        m.Add(s <= scale + n)
        for p in [p for p in primes_upto(3000) if p > M][:40]:
            y = m.NewIntVar(0, 10000, f"y{p}")
            m.Add(sum(pow(k, -1, p) * x[i] for i, k in enumerate(ns))
                  - p * y == 1)
        for p in primes_upto(M):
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
                coeffs.append((p ** (E - e) * pow(u, -1, mod)) % mod)
            y = m.NewIntVar(0, 100000, f"yp{p}")
            m.Add(sum(c * x[i] for i, c in enumerate(coeffs))
                  - mod * y == p**E)
            vs = [vp_unit(k, p)[0] for k in ns]
            for i in range(n):
                if vs[i] == 0:
                    continue
                others = [j for j in range(n) if j != i and vs[j] >= vs[i]]
                if not others:
                    m.Add(x[i] == 0)
                else:
                    m.Add(x[i] <= sum(x[j] for j in others))
        for ng in nogoods:
            m.Add(sum(x[i] for i in ng)
                  - sum(x[i] for i in range(n) if i not in ng)
                  <= len(ng) - 1)
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = time_limit
        solver.parameters.num_search_workers = workers
        solver.parameters.random_seed = seed
        status = solver.Solve(m)
        st = solver.StatusName(status)
        if st not in ("OPTIMAL", "FEASIBLE"):
            return (False if st == "INFEASIBLE" else None), st, it, None
        chosen = [ns[i] for i in range(n) if solver.Value(x[i])]
        if sum(Fraction(1, k) for k in chosen) == 1:
            return True, st, it, chosen
        nogoods.append(set(i for i in range(n) if solver.Value(x[i])))
    return None, "nogoods", it, None


def load_checkpoint():
    done = {}
    if os.path.exists(CHECKPOINT):
        for line in open(CHECKPOINT):
            if line.strip():
                r = json.loads(line)
                if r["ok"] is not None:
                    done[(r["t"], r["M"])] = r
    return done


def main():
    t_start, t_end = int(sys.argv[1]), int(sys.argv[2])
    done = load_checkpoint()
    out = open(CHECKPOINT, "a")

    def decide(t, M):
        if (t, M) in done:
            r = done[(t, M)]
            print("cached", r, flush=True)
            return r["ok"], r["sol"]
        t0 = time.time()
        ok, st, it, sol = find(t, M)
        rec = {"t": t, "M": M, "ok": ok, "status": st, "nogoods": it,
               "sec": round(time.time() - t0, 2), "sol": sol}
        print(rec, flush=True)
        out.write(json.dumps(rec) + "\n")
        out.flush()
        os.fsync(out.fileno())
        if ok is None:
            raise SystemExit(f"UNKNOWN t={t} M={M}")
        return ok, sol

    for t in range(t_start, t_end + 1):
        if t == 1:
            print("EXACT 1 1 [1]", flush=True)
            continue
        lo, hi = 4 * t, 6 * t + 5
        ok, _ = decide(t, lo)
        while ok:
            hi = lo
            lo = int(lo * 0.85)
            ok, _ = decide(t, lo)
        ok, sol = decide(t, hi)
        while not ok:
            lo = hi
            hi = int(hi * 1.2) + 5
            ok, sol = decide(t, hi)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            ok, sol2 = decide(t, mid)
            if ok:
                hi, sol = mid, sol2
            else:
                lo = mid
        print("EXACT", t, hi, sol, flush=True)


if __name__ == "__main__":
    main()
