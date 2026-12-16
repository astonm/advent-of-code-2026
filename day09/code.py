from util import *
import aoc

submit = aoc.for_day(9)


@click.group()
def cli():
    pass


def process_line(line):
    return line


@dataclass
class Tile:
    u: bool = None
    d: bool = None
    l: bool = None
    r: bool = None
    fixed: bool = False

    PATTERN = {
        "#": dict(u=False, d=False, l=False, r=False),
        "|": dict(u=True, d=True, l=False, r=False),
        "-": dict(u=False, d=False, l=True, r=True),
        "F": dict(u=False, d=True, l=False, r=True),
        "7": dict(u=False, d=True, l=True, r=False),
        "L": dict(u=True, d=False, l=False, r=True),
        "J": dict(u=True, d=False, l=True, r=False),
        ".": dict(),
    }

    def __str__(self):
        for c, pattern in Tile.PATTERN.items():
            if all(getattr(self, k) == v for k, v in pattern.items()):
                return c

    @staticmethod
    def from_c(c, fixed=False):
        return Tile(fixed=fixed, **Tile.PATTERN[c])

    def get(self, dir):
        return self.__dict__[dir]

    def wall(self):
        return self.u == self.d == self.l == self.r == False

    def unknown(self):
        return any(v is None for v in (self.u, self.d, self.l, self.r))

    def free_edges(self):
        return (self.u is None) + (self.d is None) + (self.l is None) + (self.r is None)


class InvalidGrid(ValueError):
    pass


def deduce_traces(grid):
    trace_added = True
    while trace_added:
        trace_added = False
        for p, t in grid.walk():
            if t.unknown():
                open, blocked = get_neighbor_status(grid, p)

                if len(open) > 2:
                    raise InvalidGrid(f"Invalid Grid: Too many open around {p}")

                if len(blocked) > 2:
                    raise InvalidGrid(f"Invalid Grid: Too many blocked around {p}")

                if len(open) == 2:
                    blocked = set("udlr") - open

                if len(blocked) == 2:
                    open = set("udlr") - blocked

                next_tile = Tile()
                for k in "udlr":
                    if k in open:
                        setattr(next_tile, k, True)
                    if k in blocked:
                        setattr(next_tile, k, False)

                grid.set(p, next_tile)

                if not trace_added and not next_tile.unknown():
                    trace_added = True

    return grid


def get_neighbor_status(grid, p):
    neighbors = list(zip(range(4), grid.get_multi(grid.neighbors(p))))
    dir = "lurd"  # weird order from GridN.neighbors...
    rev = "rdlu"

    open = set()
    blocked = set()
    for di, tile in neighbors:
        facing = tile.get(rev[di])
        if facing is True:
            open.add(dir[di])
        if facing is False:
            blocked.add(dir[di])

    return open, blocked


def get_print_time(grid):
    prime_time = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }

    out = 0
    for (dx, dy), tile in grid.walk():
        base = prime_time.get(str(tile), 0)
        out += base * (1 + dy + 1000 * dx)
    return out


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    data = Grid.from_string(input.read())

    grid = GridN(default=Tile.from_c("#"))
    for p in data.walk_coords():
        grid.set(p, Tile.from_c(data.get(p)))

    grid = deduce_traces(grid)
    grid.print()

    return submit.part(1, get_print_time(grid))


def get_tile_options(grid, p):
    open, blocked = get_neighbor_status(grid, p)

    options = []
    for dirs in combinations("udlr", 2):
        not_blocked = all(d not in blocked for d in dirs)
        meets_open = all(d in dirs for d in open)
        if meets_open and not_blocked:
            options.append(Tile(**{k: (k in dirs) for k in "udlr"}))

    return options


def deduce_traces_no_loops(grid):
    num_tiles = num(p for p, t in grid.walk() if not t.wall())

    while True:
        unknown = [(p, t) for p, t in grid.walk() if t.unknown()]
        if not unknown:
            return grid
        print(len(unknown))

        for p, t in unknown:
            valid_grids = []
            for tile in get_tile_options(grid, p):
                try_grid = grid.copy(deep=False)
                try_grid.set(p, tile)

                try:
                    try_grid = deduce_traces(try_grid)
                except InvalidGrid:
                    continue

                loop_len = point_loop_len(try_grid, p)
                if loop_len == num_tiles:
                    return try_grid
                elif loop_len is None:
                    valid_grids.append(try_grid)

            if len(valid_grids) == 1:  # perfectly constrained
                grid = first(valid_grids)
                break


def point_loop_len(grid, p):
    dxdy = {
        "u": (0, -1),
        "d": (0, +1),
        "l": (-1, 0),
        "r": (+1, 0),
    }

    seen = set()
    prev = None
    while p not in seen:
        seen.add(p)
        tile = grid.get(p)

        if tile.unknown():
            return None

        next_p = None
        dirs = [d for d in "udlr" if tile.get(d)]
        for dir in dirs:
            dx, dy = dxdy[dir]
            try_p = p[0] + dx, p[1] + dy
            if try_p != prev:
                next_p = try_p
                break

        prev = p
        p = next_p

    return len(seen)


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    data = Grid.from_string(input.read())

    grid = GridN(default=Tile.from_c("#"))
    for p in data.walk_coords():
        grid.set(p, Tile.from_c(data.get(p), fixed=True))

    grid = deduce_traces_no_loops(grid)
    grid.print()
    return submit.part(2, get_print_time(grid))


if __name__ == "__main__":
    cli()
