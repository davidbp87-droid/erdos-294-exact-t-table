# Submission — Erdős Problem #294 (partial: exact t(N) for N ≤ 90, M(t) for t ≤ 17)

**Claim.** For Erdős Problem #294 (t(N) = least t with no solution to
1 = Σ 1/n_i, t = n_1 < … < n_k ≤ N; asymptotic settled by Liu–Sawhney,
arXiv:2404.07113 Thm 1.6, recorded Proved, no prize recorded in sources
checked), let M(t) be the least possible largest denominator of a
representation of 1 by distinct unit fractions with least denominator
exactly t, so t(N) = least t with M(t) > N. Exactly:

M(1..17) = 1, 6, 15, 20, 24, 28, 33, 40, 48, 52, 65, 65, 75, 76, 85, 88, 91,

hence t(N) exact for N ≤ 90 (N=1..5:2, 6..14:3, 15..19:4, 20..23:5,
24..27:6, 28..32:7, 33..39:8, 40..47:9, 48..51:10, 52..64:11,
65..74:13, 75:14, 76..84:15, 85..87:16, 88..90:17; t(N) never equals 12 since
M(11) = M(12) = 65). Witnesses in `results.json`. Finite partial
result only; not a solution of the asymptotic problem, no prize claim.

**Method.** Binary search in M with a CP-SAT relaxation whose
constraints are necessary conditions (scaled reciprocal sum; modular
congruences for p > M; p-adic congruences mod p^{E+2} for p ≤ M;
p-adic valuation cuts). INFEASIBLE proves no representation;
candidates accepted only after exact Fraction verification (no
no-good cuts were needed). Checkpointed decisions in
`decisions.jsonl`.

**Verification.** Second implementation (HiGHS MILP, `alt294.py`)
re-proves infeasibility at M(t) − 1 for t ≤ 14, and a second-seed
CP-SAT run re-proves the boundary for t = 14..17 (`alt2.log`);
`verify294.py`
checks all witnesses and the t(N) derivation exactly, with negative
controls; clean-copy test passed before publication (verify in full; alt boundary t=2..12; solver from empty checkpoint t=2..11). Infeasibility is solver-trusted (two solvers), no
DRAT certificate — declared.

**Prior record / December disclosure.** Liu–Sawhney asymptotics;
Formal Conjectures research-solved; Palomar Lean upper-bound variant
2026-12-13/14. OEIS: no t(N)/M(t) sequence located by definition or
terms (A192881 is a different function; A390395 is #302). Erdős
Problem a Day: Proved, no #294 reader submission located.
Zenodo/DataCite/December-2026 searches 2026-12-29 found no exact
table. Dated search, not a priority proof; problem solved in
substance asymptotically, not untouched.

**Repository.** https://github.com/davidbp87-droid/erdos-294-exact-t-table
(code, results, logs, `./run.sh`).

**Authorship / AI disclosure.** Signed David Balsa
<davidbp87@gmail.com>. Publication consent: yes. The work was carried
out by an AI agent (Muse (Meta) Spark 1.3) at David Balsa's
direction; he authorised it and its publication but has not
personally checked the mathematics. Not human peer reviewed.
