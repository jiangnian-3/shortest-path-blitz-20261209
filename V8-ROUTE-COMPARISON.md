# V8 route comparison — integrate forward-star route B

Date: 2026-12-10 CST. This records local experiments, not an official score.

## Decision

Integrate Route B (typed forward-star adjacency) in `main.py`. Its common full-suite serial CPU geomean speedup is **1.017434x**, summed-median ratio **1.041916x**, with **9/11 workload wins**. Routes A and C are slower overall and are not integrated. Route B's official paid-line score is unknown; local ratios must not be translated into an official score.

| Route | Method | CPU geomean vs v4 | Sum-median ratio | Wins | Decision |
|---|---|---:|---:|---:|---|
| A | Direct ASCII bytes scanner; v4 graph/search retained | 0.790441x | 0.793434x | 0/11 | Reject; slower |
| B | Typed-array forward-star (`head`/`next`/destination/weight); v4 search retained | 1.017434x | 1.041916x | 9/11 | Integrate |
| C | Gated bidirectional Dijkstra for singleton nontrivial target groups | 0.983675x | 0.992207x | 3/11 | Reject; slower |

Speedup is v4 median CPU divided by candidate median CPU; values above 1 favor the candidate. B lost on `small_edge_cases` and `ties_zero_cycles`; A and C did not beat v4 overall.

## Validation and benchmark

Evidence: `../validation-performance/v8-confirm-serial-bench.json`, harness `../validation-performance/v8-confirm-serial-bench.py`, and log `../validation-performance/v8-confirm-serial-bench.log`.

- 4/4 public examples passed byte-exact direct and file-interface checks, two runs per interface.
- Boundary fixture passed, including exact path distance `9,009,000,000,000,000` (>2^53), zero-weight cycle, parallel arcs, self-loop, duplicate query, `s=t`, and unreachable target.
- 1,000/1,000 deterministic differential cases passed against an independent exact-integer grouped-source Dijkstra oracle (20,230 queries, seed 20261211).
- All 11 workload outputs matched v4 before timing and on every timed call.
- Seven rotating paired repetitions per workload, strictly serial; CPython 3.12.3 on Linux x86_64. `time.process_time()` covered `solve_bytes` (parse/build/search/format) and excluded imports, file reads, process startup and output comparison. This is not the Python 3.13 grader and not an official grade.

## Source hashes

- Baseline v4: `25207db39ff022dd88e82326f40a991792a1f9e3f13184590cf598cb06ec30fe`
- Route A: `41fdd974355b029aa5f7ad4c8108b32821773d00009e0a02b33f262a0b305449`
- Selected Route B and integrated `main.py`: `c159841c6f4d040f6149e697c3ef5d339b28e90db1dcb10c0a102c2ad4386160`
- Route C: `3b05ef0f04e36db07905752cb2d38fa786726f91fb1461fd4757a8f73c36b2ec`

Route A and B builder reports are in their respective `../routes/v8-*/REPORT.md`. Route C's builder session ended before it returned a report; `../routes/v8-C-single-target/REPORT.md` is a coordinator-authored validation record, clearly marked as such.

Latest leaderboard context is user-supplied as of 2026-12-10 12:35 CST: paid top three 78,900 / 80,700 / 87,600 cpu_us; submitted v4 320,000 cpu_us, total rank 959, paid rank 953. Strict target remains <87,600 because a later tie ranks behind; deadline 2026-12-13 07:00 CST. No v8 official score/rank is claimed. No push or submission was performed.
