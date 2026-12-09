from util import *
import aoc

submit = aoc.for_day(8)


@click.group()
def cli():
    pass


def process_line(line):
    k, v = line.split(": ")
    k = k.lower().split()[-1]
    v = softint(v, v)
    return (k, v)


def iterate_seed(password):
    for step in count(1):
        letters = password[step - 1 : 2 * step - 1]
        password += letters[::-1]
        yield password


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    data = SimpleNamespace(process_line(l) for l in read_file(input))

    for password in iterate_seed(data.seed):
        if len(password) >= data.start + data.length:
            break

    return submit.part(1, password[data.start - 1 : data.start - 1 + data.length])


def get_chunk_offset(seed_len, ind, ranges=[]):
    if not ranges:
        ranges.append(seed_len)

    if ind >= ranges[-1]:
        start = len(ranges)
        for i, range_width in enumerate(count(start), start):
            range_max = ranges[i - 1] + range_width
            ranges.append(range_max)
            if ind < range_max:
                break

    if ind < seed_len:
        return 0, ind

    for i, range_max in enumerate(ranges):
        if ind < range_max:
            return i, ind - (range_max - i)


def get_password_byte(seed, ind):
    while 1:
        chunk, offset = get_chunk_offset(len(seed), ind)
        if chunk == 0:
            return seed[ind]
        ind = (chunk - 1) + (chunk - offset - 1)


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    data = SimpleNamespace(process_line(l) for l in read_file(input))
    pad = 100000000000000

    out = ""
    for i in tqdm(range(data.length)):
        out += get_password_byte(data.seed, data.start - 1 + i + pad)
    return submit.part(2, out)


if __name__ == "__main__":
    cli()
