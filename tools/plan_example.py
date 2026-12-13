"""Executable specification for a small, synthetic impact graph and test inventory."""

import argparse
import json
from collections import deque
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[1] / "spec/fixtures/test-plan.json"


def request(scope="full", depth=None, granularity=None):
    if scope not in ("full", "changed", "affected"):
        raise ValueError("invalid scope")
    if depth is not None and scope != "affected":
        raise ValueError("depth requires affected scope")
    if scope == "full" and granularity is not None:
        raise ValueError("granularity requires a selective scope")
    if granularity not in (None, "file", "component"):
        raise ValueError("expected file or component")
    if depth not in (None, "transitive") and (type(depth) is not int or not 1 <= depth <= 9007199254740991):
        raise ValueError("depth must be positive or transitive")
    return scope, 0 if scope == "changed" else depth, granularity or "component"


def select(data, scope="full", depth=None, granularity=None):
    scope, limit, level = request(scope, depth, granularity)
    units = data["units"]
    groups = data["groups"]
    if scope == "full":
        return {g["id"]: "full" for g in groups}
    endpoints = {x for edge in data["edges"] for x in edge}
    endpoints.update(g.get("unit") for g in groups if not g.get("always"))
    if (data.get("changed") is None or data.get("incomplete")
            or not (endpoints | set(data["changed"])) <= units.keys()):
        return {g["id"]: "fallback: full" for g in groups}

    def node(x):
        return units[x] if level == "component" else x

    outgoing = {node(x): set() for x in units}
    for source, target in data["edges"]:
        outgoing[node(source)].add(node(target))
    seeds = sorted({node(x) for x in data["changed"]})
    paths = {v: [v] for v in seeds}
    queue = deque(seeds)
    while queue:
        v = queue.popleft()
        if limit not in (None, "transitive") and len(paths[v]) - 1 >= limit:
            continue
        for consumer in sorted(outgoing[v]):
            if consumer not in paths:
                paths[consumer] = [*paths[v], consumer]
                queue.append(consumer)

    selected = {}
    for group in groups:
        if group.get("always"):
            selected[group["id"]] = "mandatory"
        elif node(group["unit"]) in paths:
            selected[group["id"]] = paths[node(group["unit"])]
    return selected


def compile_groups(data, selected, mode):
    """Recognize only the fixture's table pattern with declared independence."""
    if mode not in ("native", "partition", "verified"):
        raise ValueError("unknown test plan")
    groups = []
    for group in data["groups"]:
        if group["id"] not in selected:
            continue
        cases = [(group["id"] + "/" + key, seconds) for key, seconds in group["cases"]]
        if (mode == "verified" and group["pattern"] == "table"
                and group.get("evidence") == "independent_rows"):
            groups.extend([[case] for case in cases])
        else:
            groups.append(cases)
    if mode == "native":
        return [[case for group in groups for case in group]]
    return groups


def schedule(groups, slots, startup):
    """Enumerate all set partitions of these independent blocks up to slot symmetry."""
    if type(slots) is not int or not 1 <= slots <= 4 or not 1 <= len(groups) <= 9:
        raise ValueError("example supports 1–4 slots and 1–9 blocks")
    loads = [0] * slots
    assignment = [[] for _ in loads]
    best = None

    def visit(index, used):
        nonlocal best
        if index == len(groups):
            score = max(loads), sum(loads)
            if best is None or score < best[0]:
                best = score, [list(row) for row in assignment[:used]]
            return
        cost = sum(t for _, t in groups[index])
        for slot in range(min(used + 1, slots)):
            delta = cost + (startup if slot == used else 0)
            assignment[slot].append(index)
            loads[slot] += delta
            visit(index + 1, max(used, slot + 1))
            loads[slot] -= delta
            assignment[slot].pop()

    visit(0, 0)
    (finish, work), picked = best
    manifest = [[key for i in row for key, _ in groups[i]] for row in picked]
    return {"finish_s": finish, "slot_seconds": work, "shards": manifest}


def plan(data, scope="full", depth=None, granularity=None, mode="native", slots=2):
    selected = select(data, scope, depth, granularity)
    omitted = [g["id"] for g in data["groups"] if g["id"] not in selected]
    groups = compile_groups(data, selected, mode)
    result = schedule(groups, slots, data["startup_s"])
    return {"selected": selected, "omitted": omitted, "test_plan": mode, **result}


class Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        flag = "_seen_" + self.dest
        if getattr(namespace, flag, False):
            parser.error(f"repeated option {option_string}")
        setattr(namespace, flag, True)
        setattr(namespace, self.dest, values)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--scope", action=Once, choices=["full", "changed", "affected"], default="full")
    parser.add_argument("--granularity", action=Once, choices=["file", "component"])
    parser.add_argument("--depth", action=Once, help="positive integer or transitive")
    parser.add_argument("--test-plan", action=Once, choices=["native", "partition", "verified"], default="native")
    parser.add_argument("--slots", action=Once, type=int, choices=range(1, 5), default=2)
    args = parser.parse_args()
    depth = args.depth
    try:
        if depth not in (None, "transitive"):
            if not depth.isascii() or not depth.isdecimal() or depth.startswith("0"):
                raise ValueError("depth must be a positive decimal integer or transitive")
            depth = int(depth)
        result = plan(json.loads(FIXTURE.read_text()), args.scope, depth, args.granularity,
                      args.test_plan, args.slots)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
