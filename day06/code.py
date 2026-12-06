from util import *
import aoc

submit = aoc.for_day(6)


@click.group()
def cli():
    pass


def process_line(line):
    l, r = line.split("-")
    r = r.split(",")
    return l, r


def shortest_path(graph, start, end):
    if start == end:
        return [end]

    prev = {start: None}
    q = [start]
    while q:
        curr = q.pop(0)

        if curr == end:
            rpath = []
            while curr in prev:
                rpath.append(curr)
                curr = prev[curr]
            return rpath[::-1]

        for next_node in graph[curr]:
            if next_node in prev:
                continue
            prev[next_node] = curr
            q.append(next_node)


def get_graph(data):
    graph = defaultdict(set)
    for n1, neighbors in data:
        for n2 in neighbors:
            graph[n1].add(n2)
            graph[n2].add(n1)
    return graph


def get_graph_corners(graph):
    corners = [p for p, n in graph.items() if len(n) == 2]

    corner_paths = defaultdict(lambda: defaultdict(list))
    for (c1, c2) in product(corners, corners):
        if c1 <= c2:
            path = shortest_path(graph, c1, c2)
            corner_paths[c1][c2] = path
            corner_paths[c2][c1] = path

    path_from_first_corner = corner_paths[corners[0]]
    corners.sort(key=lambda c: len(path_from_first_corner[c]))
    ordered_corners = [corners[1], corners[0], corners[2], corners[3]]

    return ordered_corners


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    data = [process_line(l) for l in read_file(input)]

    graph = get_graph(data)
    corners = get_graph_corners(graph)

    edge_midpoints = []
    for c1, c2 in pairwise(corners + corners[:1]):
        path = shortest_path(graph, c1, c2)
        midpoint = path[len(path) // 2]
        edge_midpoints.append(midpoint)

    center_line1 = set(shortest_path(graph, edge_midpoints[0], edge_midpoints[2]))
    center_line2 = set(shortest_path(graph, edge_midpoints[1], edge_midpoints[3]))
    center = first(center_line1 & center_line2)

    return submit.part(1, center)


def get_coord(graph, axis, p):
    py = inf
    px = None

    for dx, axis_p in enumerate(axis):
        path = shortest_path(graph, axis_p, p)
        dist = len(path) - 1
        if dist < py:
            py = dist
            px = dx

    return (px, py)


def get_alignment(graph, corners, alignment):
    for a, b in pairwise(corners + corners[:1]):
        for start, end in [[a, b], [b, a]]:
            axis = shortest_path(graph, start, end)

            offsets = []
            for p, exp in alignment.items():
                coord = get_coord(graph, axis, p)
                offsets.append((exp[0] - coord[0], exp[1] - coord[1]))

            if len(set(offsets)) == 1:
                return axis, offsets[0]


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    data = [process_line(l) for l in read_file(input)]
    target = "7" if "ex" in input.name else "2026"

    if "ex" in input.name:
        alignment = {
            "1": (11, 20),
            "2": (10, 22),
            "3": (12, 20),
        }
    else:
        alignment = {
            "1": (47, 30),
            "2": (29, 59),
            "3": (56, 35),
        }

    graph = get_graph(data)
    corners = get_graph_corners(graph)
    axis, offset = get_alignment(graph, corners, alignment)

    target_coord = get_coord(graph, axis, target)
    out = target_coord[0] + offset[0], target_coord[1] + offset[1]

    return submit.part(2, f"{out[0]},{out[1]}")


if __name__ == "__main__":
    cli()
