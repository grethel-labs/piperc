"""Check the draft's examples and reference data without executing pipeline code."""

import json
import re
from graphlib import CycleError, TopologicalSorter
from itertools import permutations, product
from pathlib import Path
from xml.etree import ElementTree

from jsonschema import Draft202012Validator
from lark import Lark, UnexpectedInput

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


def check_source(source):
    try:
        tree = GRAMMAR.parse(source)
    except UnexpectedInput:
        return "P100"
    try:
        _, root = unpack(tree.children[1:])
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
    require(len(examples) >= 4, "Missing source examples")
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


def main():
    for path in [*ROOT.glob("*.md"), *SPEC.rglob("*.md")]:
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
