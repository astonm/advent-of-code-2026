from util import *
import aoc
import networkx as nx

submit = aoc.for_day(12)


@click.group()
def cli():
    pass


def process_room(line):
    Room = fancytuple("name mundane recursive")
    room, g1, g2 = line.split("\n\n")
    name = first(parse('Room "{}":', room))
    return Room(name=name, mundane=Grid.from_string(g2), recursive=Grid.from_string(g1))


ROOMS = {}
POS = {}
DXY = {
    "u": (0, -1),
    "d": (0, +1),
    "l": (-1, 0),
    "r": (+1, 0),
}
OPP = {  # yeah, you know me
    "u": "d",
    "d": "u",
    "l": "r",
    "r": "l",
}


def distance_across(room_name, level):
    dists = nested_dijkstra(room_name, level, source=(POS["l"], "l"))
    return dists[(POS["r"], "r")]


def nested_dijkstra(room_name, level, source):
    room = ROOMS[room_name]
    grid = room.recursive if level > 0 else room.mundane

    dists = {source: 0}

    q = PriorityQueue()
    q.put((0, source))

    while q.qsize():
        curr_dist, (curr_pos, curr_enter_dir) = q.get()
        c = grid.get(curr_pos)

        for ndir, ndist in neighbors(c, level, curr_enter_dir):
            nested = (curr_pos, ndir)
            nested_dist = curr_dist + ndist

            if nested not in dists or nested_dist < dists[nested]:
                dists[nested] = nested_dist

                dx, dy = DXY[ndir]
                next_pos = curr_pos[0] + dx, curr_pos[1] + dy
                next_dist = nested_dist + 1
                next = (next_pos, OPP[ndir])

                if next_pos in grid:
                    dists[next] = next_dist
                    q.put((next_dist, next))

    return dists


@cache
def neighbors(c, level, enter_dir):
    if level == 0:
        if c == ".":
            all_neighbors = [("u", 0), ("d", 0), ("l", 0), ("r", 0)]
            return tuple(n for n in all_neighbors if n[0] != enter_dir)
        elif c == "#":
            return ()

    dists = nested_dijkstra(c, level - 1, (POS[enter_dir], enter_dir))
    out = []
    for dir in DXY:
        if dir != enter_dir:
            k = (POS[dir], dir)
            if k in dists:
                out.append((dir, dists[k]))
    return out


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    rooms = [process_room(l) for l in read_file(input, delim="\n\n\n")]
    for room in rooms:
        ROOMS[room.name] = room

    size = first(rooms).mundane.width
    POS.update(
        {
            "u": (size // 2, 0),
            "d": (size // 2, size - 1),
            "l": (0, size // 2),
            "r": (size - 1, size // 2),
        }
    )

    return submit.part(1, distance_across("T", 9))


if __name__ == "__main__":
    cli()
