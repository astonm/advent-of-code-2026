from util import *
import aoc

submit = aoc.for_day(4)


@click.group()
def cli():
    pass


def process_line(line):
    return line


def find_barcode_pattern(barcode):
    def refine_pattern(pattern, chunk):
        next_pattern = ""
        for p, c in zip(pattern, chunk):
            if p == c:
                next_pattern += p
            elif p == "?":
                next_pattern += c
            elif c == "?":
                next_pattern += p
            else:
                next_pattern = None
                break
        return next_pattern

    for pattern_len in range(1, len(barcode) + 1):
        if len(barcode) % pattern_len:
            padding_len = pattern_len - len(barcode) % pattern_len
            barcode += "?" * padding_len

        pattern = "?" * pattern_len
        for chunk in batched(barcode, pattern_len):
            pattern = refine_pattern(pattern, chunk)
            if not pattern:
                break

        if pattern is not None:
            return pattern


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    data = [l for l in read_file(input)]

    out = 0
    for barcode in data:
        out += len(find_barcode_pattern(barcode))

    return submit.part(1, out)


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    barcode = "".join(read_file(input))
    return submit.part(2, len(find_barcode_pattern(barcode)))


if __name__ == "__main__":
    cli()
