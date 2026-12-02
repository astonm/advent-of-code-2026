from util import *
import aoc

submit = aoc.for_day(2)


@click.group()
def cli():
    pass


def process_line(line):
    return line


RAINBOW = "roygbv"


def robo_dist(inst):
    i = 0
    for j, c in enumerate(cycle(RAINBOW)):
        if j == 0:  # start matching after first waypoint
            continue
        if c == inst[i]:
            i += 1
            if i == len(inst):
                return j


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    data = input.read().strip()
    return submit.part(1, robo_dist(data))


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    data = input.read().strip().splitlines()

    dist = defaultdict(dict)
    for x, y in product(RAINBOW, repeat=2):
        xi = RAINBOW.index(x)
        yi = RAINBOW.index(y)
        if yi <= xi:
            yi += len(RAINBOW)
        dist[x][y] = yi - xi

    for inst in data:
        counts = Counter(inst)

        wp = "r"
        out = ""
        while counts:
            nwp = max([c for c in RAINBOW if counts[c]], key=lambda x: dist[wp][x])
            n = counts.pop(nwp)
            out += n * nwp

        distance = robo_dist(out)
        print(out, distance)

    return submit.part(2, distance)


if __name__ == "__main__":
    cli()
