# Shortest Path Blitz v10 route comparison

Date: 2026-12-10 CST  
Repository: `/home/hatch/workspace/shortest-path-blitz/repo`  
Baseline: v8 `main.py`, commit `210ce07d60737e22cf6c1e1d5cbced4100b05e79`, SHA-256 `c159841c6f4d040f6149e697c3ef5d339b28e90db1dcb10c0a102c2ad4386160`

## Decision

**Integrate Route A, the two-tier lazy entry.** Its 21 alternating paired, startup-inclusive practice-process confirmation measured a 1.040679x geometric-mean paired speedup versus v8 (1.036598x median paired speedup; Route A faster in 16/21 pairs; bootstrap 95% percentile interval 1.018348–1.063351x). It also improves the tiny one-node process by 1.178492x. Route A's 11-workload CPU aggregate is slower than v8: geomean 0.958733x and ratio of summed medians 0.952365x, with 3/11 workload wins. That is a measured regression, not hidden; across the 11 workload medians the additional CPU is 0.036131 seconds total. The largest absolute individual increases are 9.991 ms on `small_edge_cases` and 16.461 ms on `ties_zero_cycles`; every measured case remains far below the stated 0.6–1.65 second case caps. This was judged non-catastrophic under the brief's explicit combined criterion: practice process must improve and the 11-workload regression must not be catastrophic.

A's first seven-run process screen was inconclusive (0.996560x); a second seven-run screen favored A (1.043402x), followed by the more robust 21-pair confirmation above. The decision uses the retained serial paired confirmation, not the single favorable screen. Route A's formal direct `solve_bytes` practice median is roughly tied/slightly slower (0.997090x), so the confirmed process-level gain is important and no direct solver-only win is claimed.

Routes B and C were not integrated. Root `main.py` is now byte-identical to the tested Route A source. No official score, rank, or prize eligibility is inferred; v8 remains officially untimed/unranked in the supplied snapshot. No push or submission was made.

## Route artifacts and source hashes

| Route | Candidate | SHA-256 | Report |
|---|---|---|---|
| A — two-tier lazy entry, integrated | `../routes/v10-A-twotier/main.py` and root `main.py` | `0396ada0d44e63f0c15ab2bc0b98df59a0d193329feba69d82dfcad87dea8913` | `../routes/v10-A-twotier/REPORT.md` |
| B — shared multi-source | `../routes/v10-B-multisource/main.py` | `24b7ebeb8580ace046fc79112b2bb25bf2539504f46fcb69aeb4155f9a5691c1` | `../routes/v10-B-multisource/REPORT.md` |
| C — packed/bucket hybrid, measured best mode | `../routes/v10-C-packed/main.py` | `9a578e172f629b33e3298e6ed88d267d9c1aa9dfecbb2c60c103408e7b2635f5` | `../routes/v10-C-packed/REPORT.md` |

The Route C ablation JSON was captured before its primary entry was simplified to the best ablation mode; the final C source was then retested in the final common timing run below. Route C ablation harness: `../routes/v10-C-packed/experiments/ablation_bench.py`, SHA-256 `dc0602e7e88fce9adf315cd6b96fc5ea8974cb1e84cca4dcfa221778492ebdcf`. Ablation JSON: `../routes/v10-C-packed/experiments/ablation-results.json`, SHA-256 `8b88c293bf1408abfb46aa3a4db566f32cd52ef6796c18a4b1463fe4df1a5f22`.

## Formal timing method

Common harness: `../validation-performance/v10-confirm-serial-bench.py`, SHA-256 `f0f26cc5f0d5eef7c2dfd807bf38d3dde823ce751aa7fd0806ec30619d6ed080`.  
Final evidence JSON after the C refinement: `../validation-performance/v10-confirm-serial-bench.json`, SHA-256 `241bdd2a85b8ae9a77f51311e0b6d840817dcc1ae7af64e27cd3cbbcfedae0a0`.  
Run log: `../validation-performance/v10-confirm-serial-bench.log`, SHA-256 `0bb179c24ebc3e1800125f024a96b7694a1ea5b86f8de7af66b242af75f73b8b`.

- Environment: CPython 3.12.3; Linux x86_64 (`Linux-7.0.0-56-generic`, glibc 2.39), four CPUs visible. Python 3.13 was unavailable; results are local proxy measurements, not grader timings.
- Formal metric: serial `time.process_time()` around `solve_bytes(raw)`, including parse/build/search/format and excluding import, file I/O, child startup and output comparison. Seven rotating paired repetitions were completed on all 11 established workloads. Each candidate output was byte-compared with v8 before timing and on every timed call. No competing solver benchmark ran during the timed phases.
- End-to-end measurements used seven rotating serial child-process repetitions on the 629,383-byte practice input and the one-node public tiny example. Child CPU and wall include interpreter startup, import, file read, solve, output write and process exit. Route A's raw POSIX / `os._exit` function was called with isolated temporary input/output directories; other entries used their file adapter with the same importlib child driver.
- Startup/import diagnostic separately measured `python -c pass` and import-only child CPU. The 21-pair Route A confirmation harness and JSON are `../validation-performance/v10-e2e-confirm.py` (SHA-256 `449217f7d3e4b6ac022ae5bc9f4ccda236b9752d8bed9d38f8c469eac41e79dd`) and `../validation-performance/v10-e2e-confirm.json` (SHA-256 `9e62f64bb7ae31f400e6bb8b7870ac3922221ffbee66b50ceca3645062b0aa0f`). It alternated v8/A order over 21 pairs, byte-checked every result, and reports the paired ratio and bootstrap interval.
- Route C ablation ran separately, after route builders had synchronously completed, with seven serial repetitions per mode/workload.

## Formal CPU results

CPU medians in seconds; speedup is `v8 median / candidate median` (above 1.0 favors the candidate).

| Workload | v8 | A | B | C final |
|---|---:|---:|---:|---:|
| practice | 0.079362187 | 0.079593814 | 0.086788301 | 0.086976915 |
| small edge cases | 0.005945593 | 0.015936094 | 0.005821937 | 0.006515818 |
| no edges | 0.000678549 | 0.000300851 | 0.000643435 | 0.000607131 |
| sparse, two sources | 0.074124836 | 0.080006664 | 0.083119905 | 0.087681580 |
| long chain, huge weights | 0.067673185 | 0.068590722 | 0.077773712 | 0.078596667 |
| wide fan-out/fan-in | 0.120660570 | 0.123998870 | 0.140476989 | 0.134139569 |
| zero-cycle ties | 0.074271105 | 0.090732459 | 0.098469420 | 0.083742209 |
| road grid/shortcuts | 0.105584266 | 0.107897930 | 0.114528569 | 0.118081110 |
| repeated pairs | 0.081335898 | 0.082153114 | 0.085886237 | 0.089287271 |
| many small components/sources | 0.053327267 | 0.052339865 | 0.060912609 | 0.058673319 |
| mixed weight ranges | 0.059390045 | 0.056933679 | 0.066986446 | 0.065460024 |

| Candidate | CPU geomean speedup | Ratio of summed workload medians | Workload wins | Direct practice speedup |
|---|---:|---:|---:|---:|
| A | 0.958733413x | 0.952364772x | 3/11 | 0.997089887x |
| B | 0.905484408x | 0.879409365x | 2/11 | 0.914434159x |
| C final | 0.911981083x | 0.892056982x | 1/11 | 0.912451160x |

## Startup-inclusive process timing and Route A startup share

Child CPU medians in seconds; speedup is relative to v8.

| Input | v8 CPU | A CPU / speedup | B CPU / speedup | C final CPU / speedup |
|---|---:|---:|---:|---:|
| Practice, 629,383 bytes, final 7-run screen | 0.118927 / 1.000000x | 0.113980 / 1.043402x | 0.136405 / 0.871867x | 0.128747 / 0.923726x |
| Tiny one-node example, final 7-run screen | 0.031309 / 1.000000x | 0.026567 / 1.178492x | 0.030369 / 1.030953x | 0.031341 / 0.998979x |

Route A 21-pair practice confirmation: v8 CPU median **0.120360 s**, A **0.116022 s**; median paired speedup **1.036598x**, paired geometric mean **1.040679x**, A faster in **16/21** pairs, bootstrap 95% percentile CI **[1.018348, 1.063351]**. The actual paired ratios and CPU/wall samples are preserved in `v10-e2e-confirm.json`.

Import/startup diagnostic: `python -c pass` median **0.025014 s**; import-only child CPU medians v8 **0.030654 s**, A **0.030879 s**, B **0.031158 s**, C **0.031383 s**. Approximate module-import increments over interpreter-only: v8 **0.005640 s**, A **0.005865 s**, B **0.006144 s**, C **0.006369 s**. These import-only values include the shared importlib driver. A's import-only total was slightly higher than v8, so no import-only improvement is claimed; the observed practice-process win was established with the complete process path, including A's raw POSIX I/O and exit.

## Route C mechanism ablation

The eight exact configurations were compared to v8 over the 11 established workloads, seven serial repetitions each. Speedups are `v8 median CPU / mode median CPU`; values below 1.0 are slower. The primary C entry was simplified to `dial_packed_only` after these measurements, dropping batch-push, leaf-skip and settled-skip from its main path. The final primary was then remeasured in the common comparison above and remains slower than v8.

| Mode | Geomean | Sum-of-medians ratio | Wins / 11 | Practice |
|---|---:|---:|---:|---:|
| tuple heap plain | 0.869056x | 0.846277x | 1 | 0.872316x |
| packed heap plain | 0.885359x | 0.876837x | 1 | 0.905706x |
| packed + leaf skip | 0.868426x | 0.859850x | 1 | 0.904296x |
| packed + settled skip | 0.888441x | 0.878234x | 1 | 0.881049x |
| packed + batch push | 0.827986x | 0.820193x | 1 | 0.829587x |
| Dial + packed only | 0.900297x | 0.893420x | 1 | 0.898004x |
| full without Dial | 0.825164x | 0.815870x | 1 | 0.855485x |
| full candidate | 0.844445x | 0.839147x | 1 | 0.876492x |

`dial_packed_only` was Route C's best ablation mode but did not beat v8; C was not integrated.

## Correctness, determinism, and output contract

The final common harness (after Route C refinement) passed before timing:

- Four public examples: direct outputs byte-exact and deterministic; two direct invocations and two isolated file-interface renders per example for v8 and all three route candidates.
- Combined boundary fixture: exact answer above 2^53, zero-weight cycle, parallel arcs, self-loop, duplicate query, `s=t`, and unreachable destination, for all four solvers.
- Common differential: **1,000/1,000** seeded random cases, **20,230 queries**, seed `20261211`, exact and deterministic against an independent exact-integer grouped-source heapq Dijkstra oracle.
- Separate validator runs on v10 candidates: **1,011/1,011** cases (11 fixed plus 1,000 random), seed `20261212` for A/B and the route reports' untimed validation for the final C version.
- All code uses Python standard-library modules and exact Python integers. Route A's actual raw-POSIX process path was exercised by both common end-to-end timing and the 21-pair confirmation; all process outputs matched the v8 reference bytes.

## Integration, validation, and commit

Root `main.py` was copied byte-for-byte from Route A and has SHA-256 `0396ada0d44e63f0c15ab2bc0b98df59a0d193329feba69d82dfcad87dea8913`. The pre-integration backup is `backups/v10-preintegration/main.py`, SHA-256 `c159841c6f4d040f6149e697c3ef5d339b28e90db1dcb10c0a102c2ad4386160`. The previous comparison-note backup is `backups/v10-preintegration/V10-ROUTE-COMPARISON.md`.

The final root entry was independently revalidated after integration; `git diff --check` passed. The local commit hash is recorded in `../RESULT-v10.md`. No push or submission was performed; submission remains the patrol's responsibility.
