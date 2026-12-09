"""Exact grouped-source shortest paths for make.fun's file-based runner."""

from collections import deque
from heapq import heappop, heappush
from itertools import islice
import os


_NODE_BITS = 15  # 2**15 > every legal node ID (N <= 25,000).
_NODE_MASK = (1 << _NODE_BITS) - 1
_DIAL_DISTANCE_LIMIT = 10_000


def solve_bytes(raw: bytes) -> bytes:
    """Return newline-delimited answers for one ASCII-encoded test case."""
    # Convert tokens only as the bounded edge/query iterators consume them.
    values = iter(map(int, raw.split()))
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
                    # At this point all settled labels are below current_distance.
                    queue = []
                    for node in range(n):
                        if (generations[node] == generation
                                and distances[node] >= current_distance):
                            heappush(queue, (distances[node] << _NODE_BITS) | node)
                    break

                bucket = buckets[current_distance % bucket_count]
                if not bucket:
                    current_distance += 1
                    continue
                node = bucket.popleft()
                queued -= 1
                if distances[node] != current_distance:
                    continue

                positions = targets.pop(node, None)
                if positions is not None:
                    for position in positions:
                        answers[position] = current_distance
                    remaining -= 1
                    if not remaining:
                        break

                for neighbor, weight in graph[node]:
                    candidate = current_distance + weight
                    if (generations[neighbor] != generation
                            or candidate < distances[neighbor]):
                        generations[neighbor] = generation
                        distances[neighbor] = candidate
                        buckets[candidate % bucket_count].append(neighbor)
                        queued += 1
        else:
            queue = [source]  # (distance << _NODE_BITS) | node; source distance is zero.

        if queue is not None:
            while queue and remaining:
                key = heappop(queue)
                current_distance = key >> _NODE_BITS
                node = key & _NODE_MASK
                if current_distance != distances[node]:
                    continue

                positions = targets.pop(node, None)
                if positions is not None:
                    for position in positions:
                        answers[position] = current_distance
                    remaining -= 1
                    if not remaining:
                        break

                for neighbor, weight in graph[node]:
                    candidate = current_distance + weight
                    if (generations[neighbor] != generation
                            or candidate < distances[neighbor]):
                        generations[neighbor] = generation
                        distances[neighbor] = candidate
                        heappush(queue, (candidate << _NODE_BITS) | neighbor)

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
