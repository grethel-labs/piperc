"""Check the draft's examples and reference data without executing pipeline code."""

from collections import Counter
import json
import re
from graphlib import CycleError, TopologicalSorter
from itertools import permutations, product
from pathlib import Path
from xml.etree import ElementTree

from jsonschema import Draft202012Validator
from lark import Lark, UnexpectedInput

import plan_example as model

ROOT = Path(__file__).resolve().parents[1]
SPEC = ROOT / "spec"
GRAMMAR = Lark((SPEC / "pipeline.lark").read_text(), parser="lalr", maybe_placeholders=False)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def unique_pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, f"Duplicate JSON key {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads((SPEC / path).read_text(), object_pairs_hook=unique_pairs)


def validate_fixture(schema_name, fixture):
    schema = read_json(f"schemas/{schema_name}.schema.json")
    Draft202012Validator.check_schema(schema)
    data = read_json(f"fixtures/{fixture}.json")
    Draft202012Validator(schema).validate(data)
    return data


class Diagnostic(Exception):
    """Sample diagnostics for the limited checks in this repository."""


def unpack(nodes):
    fields, children = {}, {}
    for item in nodes:
        if item.data == "field":
            key, value = item.children
            if key in fields:
                raise Diagnostic("P110")
            fields[key] = value
        else:
            kind, name, *contents = item.children
            if (kind, name) in children:
                raise Diagnostic("P110")
            children[kind, name] = unpack(contents)
    return fields, children


def symbol(fields, key, default=""):
    return str(fields[key].children[0]) if key in fields else default


def references(fields, key):
    if key not in fields:
        return []
    return [json.loads(val.children[0]) for val in fields[key].children]


def check_options(fields, *, scenario):
    names = ("scope", "granularity") if scenario else ("test_plan",)
    if any(fields[k].data != "symbol" for k in names if k in fields):
        raise Diagnostic("P120")
    if scenario:
        depth = None
        if "depth" in fields:
            value = fields["depth"]
            if value.data == "integer":
                depth = int(value.children[0])
                if depth > 9007199254740991:
                    raise Diagnostic("P120")
            elif value.data == "symbol":
                depth = symbol(fields, "depth")
            else:
                raise Diagnostic("P120")
        try:
            model.request(symbol(fields, "scope", "full"), depth, symbol(fields, "granularity", None))
        except ValueError as exc:
            raise Diagnostic("P120") from exc
    elif "test_plan" in fields:
        mode = symbol(fields, "test_plan")
        if "use" not in fields or mode not in ("native", "partition", "verified"):
            raise Diagnostic("P120")
        if mode == "native" and "shards" in fields:
            if fields["shards"].data != "integer" or symbol(fields, "shards") != "1":
                raise Diagnostic("P120")


def check_source(source):
    try:
        tree = GRAMMAR.parse(source)
    except UnexpectedInput:
        return "P100"
    try:
        _, root = unpack(tree.children[1:])
        for (kind, _), (fields, _) in root.items():
            if kind == "scenario":
                check_options(fields, scenario=True)
        trusted = {
            name for (kind, name), (fields, _) in root.items()
            if kind == "scenario" and symbol(fields, "trusted") == "true"
        }
        scenarios = {name for kind, name in root if kind == "scenario"}
        graph = {}
        for (kind, stage), (stage_fields, children) in root.items():
            if kind != "stage":
                continue
            active = {str(v.children[0]) for v in stage_fields["scenarios"].children} \
                if "scenarios" in stage_fields else scenarios
            for (child_kind, job), (fields, _) in children.items():
                if child_kind != "job":
                    continue
                if ("run" in fields) == ("use" in fields):
                    raise Diagnostic("P120")
                check_options(fields, scenario=False)
                if "run" in fields:
                    args = fields["run"]
                    if (args.data != "array" or not args.children
                            or any(arg.data != "string" for arg in args.children)
                            or not json.loads(args.children[0].children[0])):
                        raise Diagnostic("P120")
                selected = {str(v.children[0]) for v in fields["scenarios"].children} \
                    if "scenarios" in fields else active
                if symbol(fields, "effect", "work") != "work" and not selected <= trusted:
                    raise Diagnostic("P400")
                edges = references(fields, "needs") + references(fields, "after")
                edges.extend(ref.split("/")[0] for ref in references(fields, "consumes"))
                graph[f"{stage}.{job}"] = edges
        if any(ref not in graph for edges in graph.values() for ref in edges):
            raise Diagnostic("P200")
        tuple(TopologicalSorter(graph).static_order())
    except CycleError:
        return "P210"
    except Diagnostic as exc:
        return str(exc)
    return "OK"


def check_examples():
    sources = sorted((SPEC / "examples").glob("*.ci"))
    examples = [path.read_text() for path in sources]
    examples += re.findall(r"```text\n(pipeline .*?)```", (ROOT / "README.md").read_text(), re.S)
    require(len(examples) >= 5, "Missing source examples")
    for source in examples:
        require(check_source(source) == "OK", f"Unexpected example failure: {source}")
    invalid = read_json("fixtures/invalid.json")
    for case in invalid:
        observed = check_source(case["source"])
        require(observed == case["expected"], f"{case} yielded {observed}")
    print(f"Sources: {len(examples)} positive and {len(invalid)} negative examples")


def check_schedules(data):
    jobs = data["jobs"]
    horizon = data["horizon_s"]
    slots = data["slots"]
    require(len(jobs) == 4 and slots == 2, "Enumeration is only for the two-slot example")
    require(sum(job["duration_s"] for job in jobs.values()) == 225, "Unexpected work")
    require({p["goal"] for p in data["plans"]} == {"fastest", "feedback"}, "Missing plan")

    def score(ends, goal):
        first = {}
        for key, job in jobs.items():
            if "finding" in job:
                cause = job["finding"]
                first[cause] = min(ends[key], first.get(cause, ends[key]))
        early = sum(max(0, horizon - t) for t in first.values())
        finish = max(ends.values())
        return (finish, -early) if goal == "fastest" else (-early, finish)

    # Every feasible order on these identical slots has a left-shifted schedule
    # at least as good for both objectives. Enumerate these small cases only.
    candidates = []
    for order in permutations(jobs):
        for choices in product(range(slots), repeat=len(order)):
            available = [0] * slots
            ends = {}
            for key, slot in zip(order, choices):
                job = jobs[key]
                if not set(job["needs"]) <= ends.keys():
                    break
                ready = max([available[slot]] + [ends[dep] for dep in job["needs"]])
                ends[key] = available[slot] = ready + job["duration_s"]
            else:
                candidates.append(ends)

    for plan in data["plans"]:
        goal = plan["goal"]
        placed = plan["placements"]
        require(placed.keys() == jobs.keys(), "Missing or unexpected job")
        ends = {k: v["start_s"] + jobs[k]["duration_s"] for k, v in placed.items()}
        busy = [0] * slots
        findings = set()
        for key, entry in sorted(placed.items(), key=lambda p: p[1]["start_s"]):
            start, slot = entry["start_s"], entry["slot"] - 1
            require(0 <= slot < slots and busy[slot] <= start, f"Slot conflict for {key}")
            busy[slot] = ends[key]
            require(all(ends[dep] <= start for dep in jobs[key]["needs"]), f"Early job {key}")
            if "finding" in jobs[key] and ends[key] <= horizon:
                findings.add(jobs[key]["finding"])
        require(plan["finish_s"] == max(ends.values()), "Wrong makespan")
        require(plan["findings_by_horizon"] == len(findings), "Wrong finding count")
        require(score(ends, goal) == min(score(c, goal) for c in candidates), "Objective mismatch")
        print(f"{goal}: {max(ends.values())} seconds, {len(findings)} early findings")


def valid_manifest(data, shards):
    expected = Counter(
        group["id"] + "/" + key for group in data["groups"] for key, _ in group["cases"]
    )
    if any(not shard for shard in shards) or Counter(x for s in shards for x in s) != expected:
        return False
    for group in data["groups"]:
        if group["pattern"] == "ordered":
            ordered = [group["id"] + "/" + key for key, _ in group["cases"]]
            if not any(row[i:i + len(ordered)] == ordered for row in shards for i in range(len(row))):
                return False
    return True


def check_small_graphs():
    """Compare breadth-first selection to repeated set expansion on three vertices."""
    vertices = ("a", "b", "c")
    edges = [(u, v) for u, v in product(vertices, repeat=2) if u != v]
    inventory = {v: v for v in vertices}
    groups = [{"id": v, "unit": v} for v in vertices]
    count = 0
    for flags in product((False, True), repeat=len(edges)):
        graph = [edge for edge, flag in zip(edges, flags) if flag]
        for mask in product((False, True), repeat=len(vertices)):
            seeds = {v for v, flag in zip(vertices, mask) if flag}
            data = dict(units=inventory, edges=graph, groups=groups, changed=seeds)
            expected = seeds.copy()
            for limit in (0, 1, 2, "transitive"):
                if limit == 0:
                    actual = model.select(data, "changed", granularity="file")
                else:
                    actual = model.select(data, "affected", limit, "file")
                require(actual.keys() == expected, f"Closure mismatch on {graph}, {seeds}, {limit}")
                expected = expected | {v for u, v in graph if u in expected}
                count += 1
    print(f"Small graph selection comparisons: {count}")


def check_test_planning():
    data = read_json("fixtures/test-plan.json")
    direct = {"policy", "order"}
    all_groups = {g["id"] for g in data["groups"]}
    for level in ("file", "component"):
        seeds = direct | ({"address"} if level == "component" else set())
        require(model.select(data, "changed", None, level).keys() == seeds, level)
        expected = seeds | {"sdk"}
        require(model.select(data, "affected", 1, level).keys() == expected, "depth 1")
        for limit in (2, 20, None, "transitive"):
            cycle = dict(data, edges=data["edges"] + [["web/cart", "schema/order"]])
            reached = model.select(cycle, "affected", limit, level)
            require(reached.keys() == expected | {"cart"}, "cycle or depth mismatch")
            require(len(reached["cart"]) == 3, "missing path")
    for patch in ({"changed": None}, {"changed": ["unknown"]}, {"incomplete": True}):
        widened = model.select({**data, **patch}, "changed")
        require(widened.keys() == all_groups, "unsafe fallback")
    require(model.select(dict(data, changed=[]), "affected").keys() == {"policy"}, "empty diff")
    for mode, seconds, work in (("native", 58, 58), ("partition", 38, 60), ("verified", 30, 60)):
        result = model.plan(data, mode=mode)
        require((result["finish_s"], result["slot_seconds"]) == (seconds, work), mode)
        require(valid_manifest(data, result["shards"]), "invalid partition")
        durations = {g["id"] + "/" + k: t for g in data["groups"] for k, t in g["cases"]}
        loads = [data["startup_s"] + sum(durations[k] for k in row) for row in result["shards"]]
        require((max(loads), sum(loads)) == (seconds, work), "manifest timing")
    original = model.plan(data)["shards"][0]
    require(not valid_manifest(data, [[original[1], *original[1:]]]), "duplicate")
    i = original.index("sdk/create")
    require(not valid_manifest(data, [original[:i+1], original[i+1:]]), "split sequence")
    require(not valid_manifest(data, [original[::-1]]), "reversed sequence")
    uncertain = json.loads(model.FIXTURE.read_text())
    for group in uncertain["groups"]:
        group.pop("evidence", None)
    require(model.plan(uncertain, mode="verified")["finish_s"] == 38, "unguarded rewrite")
    print("Impact closure, fallback, ordered cases and partitions: 58 / 38 / 30 seconds")


def main():
    for path in [*ROOT.glob("*.md"), *SPEC.rglob("*.md"), *(ROOT / "studies").glob("*.md")]:
        body = path.read_text()
        for target in re.findall(r"\]\(([^)]+)\)", body):
            if target.startswith("https://"):
                continue
            dest = (path.parent / target.split("#")[0]).resolve()
            require(dest.is_relative_to(ROOT) and dest.is_file(), f"{path}: bad link {target}")
        for snippet in re.findall(r"```json\n(.*?)```", body, re.S):
            json.loads(snippet, object_pairs_hook=unique_pairs)
    ElementTree.parse(ROOT / "assets/brand/icon.svg")
    check_examples()
    check_test_planning()
    check_small_graphs()
    validate_fixture("adapter", "adapter")
    check_schedules(validate_fixture("schedule", "schedules"))
    targets = read_json("targets.json")
    require(len(targets) == len({t["name"] for t in targets}) == 94, "Catalog mismatch")
    primary = {t["name"] for t in targets if t["category"] == "primary"}
    require(primary == {"GitHub Actions", "GitLab CI/CD", "Jenkins", "Forgejo Actions",
                        "Gitea Actions"}, "Missing primary profile")
    require(all(t["status"] == "proposed" for t in targets), "Unexpected support claim")
    print(f"OK: links, SVG, schemas and {len(targets)} proposed integrations")


if __name__ == "__main__":
    main()
