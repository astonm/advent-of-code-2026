from util import *
import bisect
import aoc

submit = aoc.for_day(11)


@click.group()
def cli():
    pass


@dataclass
class AddExpr:
    const: int

    def eval(self, acc):
        return acc + self.const

    def reverse_eval_ranges(self, acc_ranges):
        out = RangeSet()
        for r in acc_ranges:
            out.add((r[0] - self.const, r[1] - self.const))
        return out


@dataclass
class SubExpr:
    const: int

    def eval(self, acc):
        return self.const - acc

    def reverse_eval_ranges(self, acc_ranges):
        out = RangeSet()
        for r in acc_ranges:
            out.add((self.const - (r[1] - 1), self.const - r[0] + 1))
        return out


@dataclass
class Cond:
    sym: str = "<"
    const: int = inf

    def always_true(self):
        return self.sym == "<" and self.const is inf

    def check_ranges(self, acc_ranges):
        cond_t = RangeSet()
        cond_f = RangeSet()

        if self.sym == "<":
            for r in acc_ranges:
                if self.const < r[0]:
                    cond_f.add(r)
                elif r[1] <= self.const:
                    cond_t.add(r)
                else:
                    assert r[0] <= self.const < r[1]
                    cond_t.add((r[0], self.const))
                    cond_f.add((self.const, r[1]))
        elif self.sym == ">":
            for r in acc_ranges:
                if r[0] > self.const:
                    cond_t.add(r)
                elif r[1] - 1 <= self.const:
                    cond_f.add(r)
                else:
                    assert r[0] <= self.const < r[1]
                    cond_f.add((r[0], self.const + 1))
                    cond_t.add((self.const + 1, r[1]))

        return cond_t, cond_f


def process_line(line):
    expr, cond = line, None
    if "if" in line:
        expr, cond = line.split(" if ")

    if m := parse("acc = acc + {:d}", expr):
        expr = AddExpr(m[0])
    elif m := parse("acc = {:d} - acc", expr):
        expr = SubExpr(m[0])
    else:
        assert 0, f"unexpected expr {expr}"

    if not cond:
        cond = Cond()
    elif m := parse("acc {} {:d}", cond):
        cond = Cond(m[0], m[1])
    else:
        assert 0, f"unexpected cond {cond}"

    return expr, cond


def run_program(insts, init_val):
    acc = init_val
    for expr, cond in insts:
        if cond.check(acc):
            acc = expr.eval(acc)
    return acc


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    data = [process_line(l) for l in read_file(input)]
    return submit.part(1, run_program(data, 2026))


class RangeSet:
    def __init__(self, intervals=None):
        self.intervals = intervals[:] if intervals else []

    def __iter__(self):
        return iter(chunked(self.intervals, 2))

    def __len__(self):
        return len(self.intervals) // 2

    def __ior__(self, other):
        for r in other:
            self.add(r)
        return self

    def add(self, r):
        i = bisect.bisect_left(self.intervals, r[0])
        j = bisect.bisect_right(self.intervals, r[1])

        sub = []
        if i % 2 == 0:  # start is outside existing intervals
            sub.append(r[0])
        if j % 2 == 0:  # stop is outside existing intervals
            sub.append(r[1])

        self.intervals[i:j] = sub

    def size(self):
        return sum(r[1] - r[0] for r in self)


def reverse_program_ranges(insts, post_acc):
    post_ranges = RangeSet((post_acc, post_acc + 1))

    for expr, cond in insts[::-1]:
        if cond.always_true():
            post_ranges = expr.reverse_eval_ranges(post_ranges)
        else:
            pre_acc_no_cond = post_ranges
            pre_acc_if_cond = expr.reverse_eval_ranges(post_ranges)

            post_ranges = RangeSet()

            cond_t, _ = cond.check_ranges(pre_acc_if_cond)
            post_ranges |= cond_t

            _, cond_f = cond.check_ranges(pre_acc_no_cond)
            post_ranges |= cond_f
    return post_ranges


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    data = [process_line(l) for l in read_file(input) if l[0] != "#"]
    out = reverse_program_ranges(data, 2026)
    return submit.part(2, out.size())


if __name__ == "__main__":
    cli()
