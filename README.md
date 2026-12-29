# Erdős Problem #294 — exact t(N) for N ≤ 90 and M(t) for t ≤ 17

**Outcome class: finite partial result.** Erdős Problem #294: for N ≥ 1,
let t(N) be the least integer t such that there is no solution to
1 = 1/n_1 + … + 1/n_k with t = n_1 < … < n_k ≤ N. Estimate t(N).
The asymptotic question is settled: Liu and Sawhney
(arXiv:2404.07113, Theorem 1.6; Int. Math. Res. Not. 2026) proved
N/((log N)(log log N)^3 (log log log N)^{O(1)}) ≪ t(N) ≪ N/log N,
and the problem is recorded **Proved** in the community database
(teorth/erdosproblems; Erdős Problem a Day board, 2026-12-28), with no
prize recorded in the sources checked. This package does **not** solve
#294 and claims no prize. It determines the exact initial segment.

Define M(t) = the least possible largest denominator in a representation
of 1 as a sum of distinct unit fractions whose least denominator is
exactly t. Then t is infeasible at N iff M(t) > N, so
t(N) = least t with M(t) > N. We compute M(t) exactly for t ≤ 17:

    t:    1  2   3   4   5   6   7   8   9   10  11  12  13  14  15  16  17
    M(t): 1  6  15  20  24  28  33  40  48  52  65  65  75  76  85  88  91

Hence t(N) is exact for N ≤ 90 (`results.json`):

    N=1..5:2, 6..14:3, 15..19:4, 20..23:5, 24..27:6, 28..32:7,
    33..39:8, 40..47:9, 48..51:10, 52..64:11, 65..74:13, 75:14,
    76..84:15, 85..87:16, 88..90:17.

Note t(N) never takes the value 12, because M(11) = M(12) = 65: at
N = 65 both 11 and 12 become feasible and t jumps from 11 to 13.
Explicit witnesses for every M(t) are in `results.json`.

## How exactness is proved

For fixed t, M, feasibility of a representation inside [t, M] with
t included is decided by a relaxation (`solver294.py`, CP-SAT) whose
constraints are all necessary conditions:

- scaled reciprocal sum: Σ round(10^15/n) x_n within n of 10^15;
- for primes p > M: Σ x_n n^{-1} ≡ 1 (mod p);
- for primes p ≤ M, E = max v_p on [t, M]:
  Σ x_n p^{E−v_p(n)} (n/p^{v_p(n)})^{-1} ≡ p^E (mod p^{E+2}),
  the p-adic form of Σ x_n/n = 1 multiplied by p^E;
- valuation cuts: a chosen denominator with v_p ≥ 1 needs another
  chosen denominator of at least the same p-adic valuation (a unique
  maximum valuation would make the sum have negative valuation).

INFEASIBLE therefore proves no exact representation exists. Feasible
candidates are accepted only after exact `Fraction` verification;
false candidates are excluded by no-good cuts (none occurred: every
candidate returned was exact). M(t) is found by binary search in M
(feasibility is monotone), checkpointing every decision
(`decisions.jsonl`, resume reuses cached decisions).

**Solver-trusted caveat.** The infeasibility half rests on the solvers;
no DRAT-style certificate is produced. It is cross-checked by a second,
independent implementation (`alt294.py`, HiGHS MILP with the same
necessary conditions at scale 10^12) re-proving infeasibility at
M = M(t) − 1 for t ≤ 14, by a second CP-SAT run with a different seed
re-proving the boundary for t = 14..17 (`alt2.log`), and by exact
rational verification of
all witnesses (`verify294.py`, stdlib only, with negative controls).

## Prior record and novelty caveat (searches dated 2026-12-29)

- Asymptotics: Liu–Sawhney 2024/2026 (above); Erdős–Graham (1980, p. 35)
  had t(N) ≪ N/log N. Formal Conjectures records the problem as
  research-solved; a Palomar Lean formalisation of the upper-bound
  variant was registered 2026-12-13/14. The problem is not untouched.
- OEIS: no sequence for t(N) or M(t) was located by definition or by
  terms (6, 15, 20, 24, 28, 33, 40, 48, 52, 65, 65, …); A192881 is the
  different minimum-length function. No b-file/Links table for these
  values was found. (A390395, sometimes surfaced near #294, is #302.)
- Erdős Problem a Day: #294 listed Proved, no reader submission on
  #294 located. Zenodo/DataCite and December-2026 claim searches found
  no exact t(N)/M(t) table. Dated search, not a priority proof.

## Reproduce

    pip install ortools highspy
    ./run.sh

`run.sh` (under `nice -n 10`) verifies the witnesses and t(N) table
exactly, re-proves every boundary infeasibility with HiGHS, and
re-runs the CP-SAT binary search for t = 2..17 from an empty
checkpoint. Clean-copy test before publication: verify294.py in full, alt294.py boundary t=2..12, solver294.py from empty checkpoint t=2..11, all passed.

## Authorship / AI disclosure

Signed David Balsa <davidbp87@gmail.com>. Publication consent: yes.
The work was carried out by an AI agent (Muse (Meta) Spark 1.3) at
David Balsa's direction; he authorised it and its publication but has
not personally checked the mathematics. Not human peer reviewed.
