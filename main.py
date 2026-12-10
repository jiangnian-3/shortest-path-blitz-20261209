"""Two-tier exact grouped-source shortest paths for the make.fun entry."""


_NO_EDGE = 0xFFFF  # M <= 60,000, so this is outside the legal edge-index range.
_NODE_BITS = 15  # 2**15 exceeds the maximum legal node ID.
_NODE_MASK = (1 << _NODE_BITS) - 1
_SMALL_BYTES = 16_384
_SMALL_N = 96
_SMALL_M = 512
_SMALL_Q = 2_048


def _answers_bytes(answers):
    return ("\n".join(map(str, answers)) + "\n").encode("ascii")


def _solve_no_edges(raw, first_line_end, q):
    """Answer the trivial graph without importing solver or OS modules."""
    query_fields = raw[first_line_end + 1 :].split()
    answers = [None] * q
    for i in range(q):
        source = int(query_fields[2 * i])
        target = int(query_fields[2 * i + 1])
        answers[i] = 0 if source == target else -1
    return _answers_bytes(answers)


def _solve_tiny(raw, n, m, q):
    """Small-graph O(N^2+M) Dijkstra; intentionally uses built-ins only."""
    fields = raw.split()
    edge_at = 3
    adjacency = [[] for _ in range(n)]
    for _ in range(m):
        source = int(fields[edge_at])
        target = int(fields[edge_at + 1])
        weight = int(fields[edge_at + 2])
        adjacency[source].append((target, weight))
        edge_at += 3

    by_source = {}
    answers = [None] * q
    for position in range(q):
        source = int(fields[edge_at])
        target = int(fields[edge_at + 1])
        edge_at += 2
        if source == target:
            answers[position] = 0
            continue
        targets = by_source.get(source)
        if targets is None:
            targets = {}
            by_source[source] = targets
        positions = targets.get(target)
        if positions is None:
            targets[target] = [position]
        else:
            positions.append(position)

    for source, targets in by_source.items():
        distances = [None] * n
        settled = bytearray(n)
        distances[source] = 0
        remaining = len(targets)

        while remaining:
            best_node = -1
            best_distance = None
            for node, distance in enumerate(distances):
                if not settled[node] and distance is not None:
                    if best_distance is None or distance < best_distance:
                        best_node = node
                        best_distance = distance
            if best_node < 0:
                break

            settled[best_node] = 1
            positions = targets.pop(best_node, None)
            if positions is not None:
                for position in positions:
                    answers[position] = best_distance
                remaining -= 1
                if not remaining:
                    break

            for neighbor, weight in adjacency[best_node]:
                candidate = best_distance + weight
                old = distances[neighbor]
                if not settled[neighbor] and (old is None or candidate < old):
                    distances[neighbor] = candidate

        for positions in targets.values():
            for position in positions:
                answers[position] = -1

    return _answers_bytes(answers)


def _solve_large(raw, n, m, q):
    """C-backed token/integer parsing and typed forward-star heap Dijkstra."""
    from array import array
    from heapq import heappop, heappush

    values = iter(map(int, raw.split()))
    next(values)  # n, already read by the dispatch gate
    next(values)  # m
    next(values)  # q

    head = array("H", [_NO_EDGE]) * n
    edge_next = array("H")
    edge_to = array("H")
    edge_weight = array("Q")
    for _ in range(m):
        source = next(values)
        target = next(values)
        weight = next(values)
        edge_index = len(edge_to)
        edge_next.append(head[source])
        edge_to.append(target)
        edge_weight.append(weight)
        head[source] = edge_index

    targets_by_source = {}
    answers = [None] * q
    for position in range(q):
        source = next(values)
        target = next(values)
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

    distances = [0] * n
    generations = [0] * n
    generation = 0

    for source, targets in targets_by_source.items():
        if head[source] == _NO_EDGE:
            for positions in targets.values():
                for position in positions:
                    answers[position] = -1
            continue

        generation += 1
        generations[source] = generation
        distances[source] = 0
        remaining = len(targets)
        heap = [source]  # packed (distance, node); source has distance zero

        while heap and remaining:
            key = heappop(heap)
            distance = key >> _NODE_BITS
            node = key & _NODE_MASK
            if generations[node] != generation or distance != distances[node]:
                continue

            positions = targets.pop(node, None)
            if positions is not None:
                for position in positions:
                    answers[position] = distance
                remaining -= 1
                if not remaining:
                    break

            edge_index = head[node]
            while edge_index != _NO_EDGE:
                neighbor = edge_to[edge_index]
                candidate = distance + edge_weight[edge_index]
                if generations[neighbor] != generation or candidate < distances[neighbor]:
                    generations[neighbor] = generation
                    distances[neighbor] = candidate
                    heappush(heap, (candidate << _NODE_BITS) | neighbor)
                edge_index = edge_next[edge_index]

        for positions in targets.values():
            for position in positions:
                answers[position] = -1

    return _answers_bytes(answers)


def solve_bytes(raw: bytes) -> bytes:
    """Return exact answers for one valid ASCII input case."""
    first_line_end = raw.find(b"\n")
    header = raw[:first_line_end].split()
    n = int(header[0])
    m = int(header[1])
    q = int(header[2])

    # This is both the no-edge hidden case and the zero-import trivial tier.
    if m == 0:
        return _solve_no_edges(raw, first_line_end, q)

    if (len(raw) <= _SMALL_BYTES and n <= _SMALL_N
            and m <= _SMALL_M and q <= _SMALL_Q):
        return _solve_tiny(raw, n, m, q)

    return _solve_large(raw, n, m, q)


def run_files(input_dir="/input", output_dir="/output"):
    """Read the only .in file and render its matching .out file."""
    import os

    input_names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    if len(input_names) != 1:
        raise RuntimeError("expected exactly one .in file in the input directory")
    input_name = input_names[0]
    with open(os.path.join(input_dir, input_name), "rb") as input_file:
        result = solve_bytes(input_file.read())
    output_name = input_name[:-3] + ".out"
    with open(os.path.join(output_dir, output_name), "wb") as output_file:
        output_file.write(result)


def _posix_entrypoint(input_dir="/input", output_dir="/output"):
    """Production path: raw POSIX I/O and an explicit non-buffered exit."""
    import os

    input_names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    if len(input_names) != 1:
        raise RuntimeError("expected exactly one .in file in the input directory")

    input_name = input_names[0]
    input_path = os.path.join(input_dir, input_name)
    input_fd = os.open(input_path, os.O_RDONLY)
    try:
        chunks = []
        while True:
            chunk = os.read(input_fd, 1 << 20)
            if not chunk:
                break
            chunks.append(chunk)
    finally:
        os.close(input_fd)
    result = solve_bytes(b"".join(chunks))

    output_path = os.path.join(output_dir, input_name[:-3] + ".out")
    output_fd = os.open(output_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o666)
    try:
        offset = 0
        result_size = len(result)
        while offset < result_size:
            written = os.write(output_fd, result[offset:])
            if written <= 0:
                raise OSError("short write while rendering answer file")
            offset += written
    finally:
        os.close(output_fd)
    os._exit(0)


if __name__ == "__main__":
    _posix_entrypoint()
