# V5 route comparison (local evidence; not an official grade)

Date: 2026-12-10
Project rules: `../rules.txt`
Final serial benchmark artifact: `../validation-performance/v5-confirm-serial-bench.json`
Benchmark command: `PYTHONDONTWRITEBYTECODE=1 python3 -B ../validation-performance/v5-confirm-serial-bench.py`

## Selection

Keep the existing v4 `main.py` as the strongest measured entry. Do **not** integrate routes A, B, or C: all three are slower than v4 on aggregate in the same local serial run. This is a local engineering choice only; no v5 official score/rank was obtained, and local timings cannot be converted into `cpu_us`.

The v4 entry was not modified. Its SHA-256 remains `25207db39ff022dd88e82326f40a991792a1f9e3f13184590cf598cb06ec30fe`.

## Procedure and correctness

- Environment: CPython 3.12.3, Linux x86_64. The task requires Python 3.13; that interpreter was unavailable locally.
- Compared v4 and three isolated candidates on all 11 saved workloads. Seven serial paired repetitions per workload, rotating candidate order; 308 timed solver calls total. Primary metric is process CPU time for `solve_bytes(raw)`, including parse, graph construction, query grouping, search, and output formatting; excluding imports, input file reads, process startup, and byte comparison.
- Before timing, all solvers were checked for exact output equality. Every timed output was also compared byte-for-byte with v4.
- Public kit examples: **4/4 exact reference-byte matches for v4 and every candidate**. Each was run twice through `solve_bytes` and twice through `run_files`; all were deterministic and the file renders matched the references.
- Independent differential: **1,000/1,000** seeded cases (`20261210`) for v4 and all candidates against a separate grouped-source heapq Dijkstra oracle; repeated calls were byte-identical. The cases included zero and large weights, repeated pairs, directed edges, and self-pairs.
- Explicit boundary fixture passed for all solvers: 9,009-edge path distance `9,009,000,000,000,000` (>2^53), zero-weight cycle, parallel arcs, self-loop, duplicate pair, `s=t`, and unreachable query.
- Route C's independent `validate.py` also passed: four public examples, three boundary families (including a greedy query-cover case), and 1,000 random cases.
- Route reports record their own checks and static reviews: `../routes/v5-A-target-aware/REPORT.md`, `../routes/v5-B-monotone-queue/REPORT.md`, `../routes/v5-C-graph-batching/REPORT.md`.

## Candidate routes

- **A — target-aware endpoint orientation:** weak-component filtering and per-component forward/reverse grouping, with a reverse-scan budget. Candidate SHA-256: `9430ca715b467b50d5ccfb2a769b26ed67af677a998892202d5e184f07b7194a`.
- **B — monotone integer queue:** lazy radix heap, with Dial buckets for small weights and heap fallback after the distance cutoff. Candidate SHA-256: `99ffc7be92058acb063eb90f57b92f1f883dc3e4ab0023a28d4902442ac8b6fd`.
- **C — graph batching:** greedy vertex cover over the bipartite query-pair graph, allowing searches from either source or reversed target. Candidate SHA-256: `f4b07c336ab9dc1b1427847be50ae62ddcf7575058413557d14f3c09fe73f98a`.

## Serial CPU medians

Values below are local process-CPU microseconds per `solve_bytes` call, medians of seven serial runs. Speedup is v4 median divided by candidate median; below 1 means the candidate is slower.

| Workload | v4 | A | B | C |
|---|---:|---:|---:|---:|
| practice | 120,112 | 167,430 | 265,898 | 142,387 |
| small_edge_cases | 6,611 | 7,594 | 7,221 | 7,184 |
| no_edges | 691 | 372 | 709 | 846 |
| sparse_two_sources | 102,248 | 149,503 | 191,229 | 119,479 |
| long_chain_huge_weights | 80,759 | 105,016 | 263,517 | 86,073 |
| wide_fanout_fanin | 128,090 | 163,198 | 249,760 | 137,653 |
| ties_zero_cycles | 70,693 | 107,985 | 70,444 | 81,007 |
| road_grid_long_shortcuts | 117,008 | 148,569 | 170,204 | 131,988 |
| repeated_pairs | 90,507 | 133,350 | 193,157 | 88,205 |
| many_small_components_sources | 66,316 | 92,724 | 128,447 | 64,782 |
| mixed_weight_ranges | 62,233 | 95,119 | 115,134 | 70,595 |

| Candidate | CPU geomean speedup vs v4 | Ratio of summed medians vs v4 | Workloads faster than v4 | Practice speedup |
|---|---:|---:|---:|---:|
| A | 0.793385x | 0.721922x | 1/11 | 0.717388x |
| B | 0.590692x | 0.510515x | 1/11 | 0.451724x |
| C | 0.906407x | 0.908696x | 2/11 | 0.843561x |

Route C was the best of the three new candidates, but its summed-median ratio of 0.908696x means its aggregate CPU was about 10.1% higher than v4; it was faster only on `repeated_pairs` and `many_small_components_sources`. A and B regressed more substantially. Therefore v4 remains selected.

## Official standing and limits

Latest timed leaderboard facts supplied by the user during this run (2026-12-10 02:32 CST): v4 **320,000 cpu_us**, overall rank **641**, paid rank **637**; paid top three **80,700 / 92,900 / 111,800 cpu_us**, so the strict target is **below 111,800 cpu_us**. An earlier prompt snapshot gave a 124,000 line; the later 02:32 snapshot is stricter. No official score was produced for any v5 route. None of these local timings proves the paid-line target.

No push or submission was performed. This commit records the comparison and preserves the already-committed v4 entry; it does not claim a new algorithmic win.
