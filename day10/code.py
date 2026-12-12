from util import *
import aoc

submit = aoc.for_day(10)


@click.group()
def cli():
    pass


def process_grid(s):
    return Grid.from_string(s)


def all_points_shortest_shelter_path(grid):
    State = fancytuple("pos steps home")

    shelters = [p for p, c in grid.walk() if c == "S"]

    out = defaultdict(lambda: defaultdict(lambda: inf))

    seen = set()
    q = [State(s, 0, s) for s in shelters]
    while q:
        curr = q.pop(0)
        if curr.pos in seen:
            continue
        seen.add(curr.pos)

        out[curr.home][curr.pos] = curr.steps

        for next_pos in grid.neighbors(curr.pos):
            if grid.get(next_pos) == "#" or next_pos in seen:
                continue
            q.append(
                State(
                    pos=next_pos,
                    steps=curr.steps + 1,
                    home=curr.home,
                )
            )

    return out


def solo_bot_steps(grid):
    State = fancytuple("i pos steps")

    bots = [p for p, c in grid.walk() if c == "@"]
    shelters = [p for p, c in grid.walk() if c == "S"]

    apsp = all_points_shortest_shelter_path(grid)

    return [apsp[s][b] for b, s in zip(bots, shelters)]


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    grids = [process_grid(s) for s in read_file(input, delim="\n\n")]
    return submit.part(1, prod(sum(solo_bot_steps(g)) for g in grids))


def group_bot_steps(grid):
    @dataclass(order=True)
    class State:
        h: int = None
        steps: int = 0
        path: str = ""
        bots: tuple = ()

    bots = tuple(p for p, c in grid.walk() if c == "@")
    shelters = [p for p, c in grid.walk() if c == "S"]

    apsp = all_points_shortest_shelter_path(grid)

    def dist(curr_bots):
        return max(apsp[s][b] for b, s in zip(curr_bots, shelters))

    DIR = {
        "U": (0, -1),
        "D": (0, +1),
        "L": (-1, 0),
        "R": (+1, 0),
    }

    seen = set()
    q = PriorityQueue()
    q.put(State(bots=bots, h=dist(bots)))
    while not q.empty():
        curr = q.get()
        if set(curr.bots) == set(shelters):
            return curr.steps

        for dir, (dx, dy) in DIR.items():
            next_steps = curr.steps + 1
            next_path = curr.path + dir
            next_bots = tuple()
            for bot in curr.bots:
                p = (bot[0] + dx, bot[1] + dy)
                next_bot = p if grid.get(p) != "#" else bot
                next_bots += (next_bot,)

            next_state = State(
                bots=next_bots,
                steps=next_steps,
                path=next_path,
                h=next_steps + dist(next_bots),
            )
            if next_state.bots not in seen:
                seen.add(next_state.bots)
                q.put(next_state)


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    grids = [process_grid(g) for g in read_file(input, delim="\n\n")]
    return submit.part(2, prod(group_bot_steps(g) for g in tqdm(grids)))


if __name__ == "__main__":
    cli()
