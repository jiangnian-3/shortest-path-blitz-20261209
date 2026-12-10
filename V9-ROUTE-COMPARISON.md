# v9 Route Comparison — retain v8

Date: 2026-12-10 CST

## Decision

**Keep the existing v8 `main.py`; integrate no v9 route.** All routes passed the common correctness checks, but none demonstrated a clear, repeatable overall CPU improvement over v8 across the established 11 workloads. Route A's small aggregate edge is not robust and reverses on end-to-end process CPU; B and C lose on the formal overall comparison. The root `main.py` remains byte-identical to the v8 baseline (SHA-256 `c159841c6f4d040f6149e697c3ef5d339b28e90db1dcb10c0a102c2ad4386160`).

## Routes

- **A — C-accelerated parse/raw I/O:** translates ASCII separators and uses CPython's JSON scanner, compact typed forward-star adjacency, raw POSIX reads/writes, then exits after output is flushed.
- **B — shape tiers:** bounded small-weight Dial, gated dense selection, and exact heap fallback with grouped targets.
- **C — startup/trivial paths:** lazy imports and early exits for no-edge/all-trivial cases, then exact grouped-source search.

## Common 11-workload serial CPU comparison

Seven rotated-order repetitions per workload and solver; metric was `time.process_time()` around `solve_bytes(raw)` (parse/build/search/format included). Relative metrics use medians against v8.

| Candidate | CPU geomean speedup | Sum-of-medians ratio | Workload wins | Practice speedup |
|---|---:|---:|---:|---:|
| A | 1.010123x | 1.008905x | 6/11 | 1.193815x |
| B | 0.980452x | 0.982428x | 2/11 | 1.093322x |
| C | 1.072287x | 0.968343x | 3/11 | 0.957354x |

C's geomean is distorted upward by a large relative gain on the tiny no-edge workload; it loses the sum-of-medians comparison and the practice workload. A's roughly 1% aggregate geomean is not a sufficiently clear overall win and includes material losses on several common workloads; its end-to-end startup-inclusive result was also slower than v8 in both recorded runs. No candidate meets the selection bar.

Full seven-sample measurements, exact workload/input/output hashes, process-startup measurements, and Route A diagnostics are in `../validation-performance/v9-confirm-serial-bench.json` (harness: `../validation-performance/v9-confirm-serial-bench.py`).

## Correctness and checks

- Four public examples: byte-exact and deterministic, twice through direct and twice through file interfaces for v8 and each candidate.
- Combined boundary fixture: exact distance `9,009,000,000,000,000` (>2^53), zero-weight cycle, parallel arcs, self-loop, repeated pair, `s=t`, and unreachable target: pass.
- Independent oracle differential: 1,000 generated cases per solver, 20,230 queries total in the common harness; all pass. An additional independent validator pass returned 1,011/1,011 (11 fixed + 1,000 random) for v8 and each candidate. B's Dial, dense, and heap tiers also passed dedicated exact-oracle cases.
- Root kit check: 6 checks passed; the only failure was `transcripts_present` because no transcript bundle was supplied. Fourteen checks were skipped and five submission checks were not locally run. This is not a solver failure; no transcript was fabricated.
- Python 3.13 was unavailable locally; tests used CPython 3.12.3. No official v8 score is known or inferred from these local results.

No route candidate was copied into root. No push or submission was made; the patrol retains submission responsibility.
