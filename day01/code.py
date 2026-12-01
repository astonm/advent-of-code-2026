from util import *
import aoc

submit = aoc.for_day(1)


@click.group()
def cli():
    pass


def process_line(line):
    return int(line)


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    data = [process_line(l) for l in read_file(input)]
    mc = Counter(data).most_common()
    return submit.part(1, prod([x[0] for x in mc[:3]]))


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    data = [process_line(l) for l in read_file(input)]
    mc = Counter(data).most_common()[::-1]
    return submit.part(2, prod([x[0] for x in mc[:3]]))


if __name__ == "__main__":
    cli()
