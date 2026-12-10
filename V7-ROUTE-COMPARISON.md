# V7 route comparison — retain v4

Date: 2026-12-10. This record documents local experiments only; it does not claim an official score.

## Decision

Keep `main.py` at the v4 source unchanged. All v7 routes passed the common correctness checks, but all were slower in the full serial comparison. No candidate is integrated.

| Route | Mechanism | CPU geomean speedup vs v4 | Sum-median ratio | Workload wins | Decision |
|---|---|---:|---:|---:|---|
| A | Materialized integer token list and indexed record parsing | 0.973052x | 0.973956x | 2/11 | Reject; slower |
| B | Packed 64-bit arcs in CSR typed arrays | 0.850967x | 0.864451x | 0/11 | Reject; slower |
| C | Target-first tie ordering within equal-distance heap layers | 0.941084x | 0.936992x | 1/11 | Reject; slower |

Speedup is calculated as v4 median CPU divided by candidate median CPU; values below 1.0 indicate a slower candidate.

## Validation evidence

The unified artifact is `../validation-performance/v7-confirm-serial-bench.json`, with harness `../validation-performance/v7-confirm-serial-bench.py` and log `../validation-performance/v7-confirm-serial-bench.log`.

- 4/4 public examples passed byte-exact direct and file-interface checks (two runs each).
- Boundary case passed, including a path cost of 9,009,000,000,000,000 (>2^53), zero-weight cycle, parallel edges, self-loop, repeated query, s=t, and unreachable target.
- 1,000/1,000 seeded differential cases passed against an independent exact-integer grouped-source Dijkstra oracle (20,230 queries; seed 20261211).
- All candidate outputs matched v4 on all 11 workloads and all timed runs.
- Seven rotating paired repetitions, serial, CPython 3.12.3/Linux x86_64; `time.process_time()` around `solve_bytes`, including parse/build/search/format but excluding imports, file reads, startup and byte comparison. This is not official Python 3.13 timing or an official grade.

Recorded source SHA-256 values:

- v4 `main.py`: `25207db39ff022dd88e82326f40a991792a1f9e3f13184590cf598cb06ec30fe`
- v7 A: `a3757b843b44a3a16e41790bccb386b1f9d6ba652b1bd0f2a13dce2c6d43741e`
- v7 B: `25e441fc39a02fd63a3456e06fff11e89aa8c26627ad92f1024b927e1783665f`
- v7 C: `440db2cb9a300d637d159aa2167e5d89190ace18808998df5ae1e8d94cd1e8a8`

Detailed route analyses are in `../routes/v7-A-parse/REPORT.md`, `../routes/v7-B-layout/REPORT.md`, and `../routes/v7-C-search/REPORT.md`; full run record is `../RESULT-v7.md`.

No push or submission was made. The latest leaderboard facts supplied for the run were dated 2026-12-10 09:47 CST: paid top-three 75,700 / 80,700 / 87,600 cpu_us; submitted v4 score 320,000 cpu_us; strict target <87,600; deadline 2026-12-13 07:00 CST. No official v7 score exists.
