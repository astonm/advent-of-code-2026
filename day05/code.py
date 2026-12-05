from util import *
import aoc

submit = aoc.for_day(5)


@click.group()
def cli():
    pass


def process_line(line):
    return [b[1:-1] for b in line.split()]


def eval(button_combo, init_val=0):
    out = str(init_val)
    for b in button_combo:
        if b == "nop":
            continue
        elif b[0] == "*":
            next_out = str(int(out) * int(b[1:]))
        elif b[0] == "/":
            next_out = str(int(out) // int(b[1:]))
        elif "->" in b:
            s, r = b.split("->")
            next_out = out.replace(s, r)
        elif b == "oct":
            next_out = oct(int(out))[2:]
        elif b == "bksp":
            next_out = out[:-1] or "0"
        else:
            next_out = b if out == "0" else out + b

        if len(next_out) <= 4:
            out = next_out

    return int(out)


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    buttons = first(process_line(l) for l in read_file(input))

    possible = set()
    for button_combo in product(buttons + ["nop"], repeat=3):
        possible.add(eval(button_combo))

    return submit.part(1, sum(possible))


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    buttons = first(process_line(l) for l in read_file(input))

    seen = {0}
    q = [0]
    while q:
        curr_val = q.pop(0)
        for button in buttons:
            next_val = eval([button], curr_val)
            if next_val not in seen:
                q.append(next_val)
                seen.add(next_val)

    return submit.part(2, sum(seen))


if __name__ == "__main__":
    cli()
