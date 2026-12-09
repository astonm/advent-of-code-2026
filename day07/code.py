from util import *
import sympy
import aoc

submit = aoc.for_day(7)


@click.group()
def cli():
    pass


def process_line(line):
    if r := parse("{} is at {:d},{:d}", line):
        return ("@", r[0], (r[1], r[2]))
    if r := parse("{} is {:d},{:d} from {}", line):
        return ("rel", r[0], r[3], (r[1], r[2]))
    if r := parse("{} is between {} and {}", line):
        return ("mid", r[0], r[1], r[2])


def get_location(data, target):
    for rule in data:
        match rule:
            case "@", name, loc:
                if name == target:
                    return loc
            case "rel", name, other, (dx, dy):
                if name == target:
                    rloc = get_location(data, other)
                    return rloc[0] + dx, rloc[1] + dy
            case "mid", name, a, b:
                if name == target:
                    aloc = get_location(data, a)
                    bloc = get_location(data, b)
                    return (aloc[0] + bloc[0]) // 2, (aloc[1] + bloc[1]) // 2


@cli.command()
@click.argument("input", type=click.File())
def part1(input):
    data = tuple(process_line(l) for l in read_file(input))
    return submit.part(1, get_location(data, "SHOVEL"))


@cli.command()
@click.argument("input", type=click.File())
def part2(input):
    rules = [process_line(l) for l in read_file(input)]
    target = "SHOVEL" if "ex" in input.name else "X"

    all_symbols = set()

    def get_symbol(name):
        s = sympy.Symbol(name)
        all_symbols.add(s)
        return s

    def get_expr(item, dim):
        if type(item) is str:
            return get_symbol(f"{item}{dim}")
        if len(item) == 2:  # tuple
            return item[dim]
        if item[0] == "+":
            a = get_symbol(f"{item[1]}{dim}")
            b = item[2][dim]
            return a + b
        if item[0] == "-":
            a = get_symbol(f"{item[1]}{dim}")
            b = get_symbol(f"{item[2]}{dim}")
            return a - b
        assert 0, f"unhandled {item}"

    def get_equations(lhs, rhs):
        out = []
        for dim in [0, 1]:  # x and y
            out.append(get_expr(lhs, dim) - get_expr(rhs, dim))
        return out

    def solve(equations):
        symbols = sorted(all_symbols, key=lambda s: s.name)
        solution = first(sympy.linsolve(equations, symbols))
        lookup = dict(zip([s.name for s in symbols], solution))

        out = {}
        names = set(s.name[:-1] for s in symbols)
        for name in names:
            out[name] = (lookup[name + "0"], lookup[name + "1"])
        return out

    equations = []
    for rule in rules:
        match rule:
            case "@", name, loc:
                equations.extend(get_equations(name, loc))
            case "rel", name, other, dist:
                equations.extend(get_equations(name, ("+", other, dist)))
            case "mid", name, a, b:
                equations.extend(get_equations(("-", name, a), ("-", b, name)))

    res = solve(equations)
    return submit.part(2, res[target])


if __name__ == "__main__":
    cli()
