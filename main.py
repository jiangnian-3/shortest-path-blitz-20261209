"""Exact grouped-source shortest paths for make.fun's file-based runner."""

from collections import deque
from heapq import heappop, heappush
from itertools import islice
import os


_DIAL_DISTANCE_LIMIT = 10_000


def solve_bytes(raw: bytes) -> bytes:
    """Return newline-delimited answers for one ASCII-encoded test case."""
    # Decode once to integer objects; zip advances the list iterator in C,
    # avoiding three Python-level next() calls per edge while preserving rows.
    values = iter(list(map(int, raw.split())))
    n = next(values)
    m = next(values)
    q = next(values)

    graph = [[] for _ in range(n)]
    max_weight = 0
    # Bound the grouped iterator to exactly M edge triples from the input.
    for u, v, weight in islice(zip(values, values, values), m):
        graph[u].append((v, weight))
        if weight > max_weight:
            max_weight = weight

    # Store every output position so repeated pairs need only one search target.
    targets_by_source = {}
    answers = [None] * q
    for position, (source, target) in enumerate(islice(zip(values, values), q)):
        if source == target:
            answers[position] = 0
            continue
        targets = targets_by_source.get(source)
        if targets is None:
            targets = {}
            targets_by_source[source] = targets
        positions = targets.get(target)
        if positions is None:
            targets[target] = [position]
        else:
            positions.append(position)

    # The grouped input is no longer needed during graph search.
    del values

    use_dial = max_weight <= 64
    distances = [0] * n
    generations = [0] * n
    settled_generations = [0] * n
    generation = 0
    for source, targets in targets_by_source.items():
        if not graph[source]:
            for positions in targets.values():
                for position in positions:
                    answers[position] = -1
            continue

        generation += 1
        generations[source] = generation
        distances[source] = 0
        remaining = len(targets)

        queue = None
        if use_dial:
            bucket_count = max_weight + 1
            buckets = [deque() for _ in range(bucket_count)]
            buckets[0].append(source)
            queued = 1
            current_distance = 0

            while queued and remaining:
                if current_distance > _DIAL_DISTANCE_LIMIT:
                    # Bound linear bucket scans, then resume from unsettled labels.
                    queue = []
                    for node in range(n):
                        if (generations[node] == generation
                                and settled_generations[node] != generation):
                            heappush(queue, (distances[node], node))
                    break

                bucket = buckets[current_distance % bucket_count]
                if not bucket:
                    current_distance += 1
                    continue
                node = bucket.popleft()
                queued -= 1
                if (generations[node] != generation
                        or distances[node] != current_distance
                        or settled_generations[node] == generation):
                    continue

                settled_generations[node] = generation
                positions = targets.pop(node, None)
                if positions is not None:
                    for position in positions:
                        answers[position] = current_distance
                    remaining -= 1

                for neighbor, weight in graph[node]:
                    candidate = current_distance + weight
                    if (generations[neighbor] != generation
                            or candidate < distances[neighbor]):
                        generations[neighbor] = generation
                        distances[neighbor] = candidate
                        buckets[candidate % bucket_count].append(neighbor)
                        queued += 1
        else:
            queue = [(0, source)]

        if queue is not None:
            while queue and remaining:
                current_distance, node = heappop(queue)
                if (generations[node] != generation
                        or current_distance != distances[node]
                        or settled_generations[node] == generation):
                    continue

                settled_generations[node] = generation
                positions = targets.pop(node, None)
                if positions is not None:
                    for position in positions:
                        answers[position] = current_distance
                    remaining -= 1

                for neighbor, weight in graph[node]:
                    candidate = current_distance + weight
                    if (generations[neighbor] != generation
                            or candidate < distances[neighbor]):
                        generations[neighbor] = generation
                        distances[neighbor] = candidate
                        heappush(queue, (candidate, neighbor))

        for positions in targets.values():
            for position in positions:
                answers[position] = -1

    return ("\n".join(map(str, answers)) + "\n").encode("ascii")


def run_files(input_dir: str = "/input", output_dir: str = "/output") -> None:
    """Read the sole .in file and write its matching .out file."""
    input_names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    if len(input_names) != 1:
        raise RuntimeError("expected exactly one .in file in the input directory")

    input_name = input_names[0]
    with open(os.path.join(input_dir, input_name), "rb") as input_file:
        result = solve_bytes(input_file.read())

    output_name = input_name[:-3] + ".out"
    with open(os.path.join(output_dir, output_name), "wb") as output_file:
        output_file.write(result)


if __name__ == "__main__":
    run_files()
