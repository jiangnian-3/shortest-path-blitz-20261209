"""Exact grouped-source shortest paths using typed forward-star adjacency."""

from array import array
from collections import deque
from heapq import heappop, heappush
from itertools import islice
import os


_NODE_BITS = 15  # 2**15 > every legal node ID (N <= 25,000).
_NODE_MASK = (1 << _NODE_BITS) - 1
_DIAL_DISTANCE_LIMIT = 10_000
_NO_EDGE = 0xFFFF  # M <= 60,000, so this cannot be a valid edge index.


def solve_bytes(raw: bytes) -> bytes:
    """Return newline-delimited exact answers for one ASCII test case."""
    values = iter(map(int, raw.split()))
    n = next(values)
    m = next(values)
    q = next(values)

    # Each edge occupies typed storage rather than a Python tuple in a list.
    # Edges are prepended in O(1); traversal order is therefore reverse input
    # order, which does not change Dijkstra's exact distance results.
    head = array("H", [_NO_EDGE]) * n
    edge_next = array("H")
    edge_to = array("H")
    edge_weight = array("Q")
    max_weight = 0
    for u, v, weight in islice(zip(values, values, values), m):
        edge_index = len(edge_to)
        edge_next.append(head[u])
        edge_to.append(v)
        edge_weight.append(weight)
        head[u] = edge_index
        if weight > max_weight:
            max_weight = weight

    # Retain output positions to answer repeated pairs with one settled target.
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

    del values
    use_dial = max_weight <= 64
    distances = [0] * n
    generations = [0] * n
    generation = 0
    no_edge = _NO_EDGE

    for source, targets in targets_by_source.items():
        if head[source] == no_edge:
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
                    # All labels below current_distance are already settled.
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

                edge_index = head[node]
                while edge_index != no_edge:
                    neighbor = edge_to[edge_index]
                    candidate = current_distance + edge_weight[edge_index]
                    if (generations[neighbor] != generation
                            or candidate < distances[neighbor]):
                        generations[neighbor] = generation
                        distances[neighbor] = candidate
                        buckets[candidate % bucket_count].append(neighbor)
                        queued += 1
                    edge_index = edge_next[edge_index]
        else:
            queue = [source]  # packed (distance, node) key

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

                edge_index = head[node]
                while edge_index != no_edge:
                    neighbor = edge_to[edge_index]
                    candidate = current_distance + edge_weight[edge_index]
                    if (generations[neighbor] != generation
                            or candidate < distances[neighbor]):
                        generations[neighbor] = generation
                        distances[neighbor] = candidate
                        heappush(queue, (candidate << _NODE_BITS) | neighbor)
                    edge_index = edge_next[edge_index]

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
