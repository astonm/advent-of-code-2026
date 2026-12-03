from util import *
import aoc

submit = aoc.for_day(3)


@click.group()
def cli():
    pass


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    grid = Grid.from_string(input.read())

    def gen_squares(x, y):
        for size in range(1, grid.width):
            corners = [
                (x + 0, y + 0),
                (x + size, y + 0),
                (x + 0, y + size),
                (x + size, y + size),
            ]

            if all(grid.get(p, ".") == "#" for p in corners):
                yield corners

    c = 0
    for x, y in grid.walk_coords():
        for square in gen_squares(x, y):
            c += 1

    return submit.part(1, c)


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    grid = Grid.from_string(input.read())

    def gen_squares(x, y):
        for size in range(1, grid.width):
            for dy in range(-size, size):  # rotations
                dx = size - abs(dy)

                p = (x, y)
                corners = [p]
                for _ in range(3):
                    p = p[0] + dx, p[1] + dy
                    corners.append(p)
                    dx, dy = -dy, dx

                if all(grid.get(p, ".") == "#" for p in corners):
                    yield frozenset(corners)

    out = set()
    starts = [p for p, c in grid.walk() if c == "#"]
    for x, y in tqdm(starts):
        for square in gen_squares(x, y):
            out.add(square)

    return submit.part(2, len(out))


if __name__ == "__main__":
    cli()
