"""Describe the finish of a fan-in CI workflow from local GitHub job exports."""

import argparse
import json
from datetime import datetime
from pathlib import Path
from statistics import median


def timestamp(record, key):
    value = datetime.fromisoformat(record[key])
    if value.tzinfo is None:
        raise ValueError(f"{key} must have a time zone")
    return value


def seconds(start, end):
    if end < start:
        raise ValueError("negative interval")
    return (end - start).total_seconds()


def read_jobs(payload):
    pages = payload if isinstance(payload, list) else [payload]
    jobs = [job for page in pages for job in page["jobs"]]
    if not jobs or any(page["total_count"] != len(jobs) for page in pages):
        raise ValueError("missing jobs, use --paginate --slurp for one complete attempt")
    if len({j["id"] for j in jobs}) != len(jobs):
        raise ValueError("duplicate job")
    if len({(j["run_id"], j["run_attempt"]) for j in jobs}) != 1:
        raise ValueError("mixed runs or attempts")
    if any(j["status"] != "completed" for j in jobs):
        raise ValueError("attempt still running")
    return jobs


def measure(payload, gate_name, group_prefix=None, exclude=()):
    jobs = read_jobs(payload)
    gates = [job for job in jobs if job["name"] == gate_name]
    if len(gates) != 1:
        raise ValueError("expected exactly one matching gate")
    gate = gates[0]
    workers = [j for j in jobs if j != gate and j["name"] not in exclude
               and j["conclusion"] != "skipped"]
    if not workers:
        raise ValueError("no participating jobs")

    def end(job):
        return timestamp(job, "completed_at")

    def start(job):
        return timestamp(job, "started_at")

    def created(job):
        return timestamp(job, "created_at")

    last = max(map(end, workers))
    if last > start(gate):
        raise ValueError("a job overlaps or follows the gate, check the fan-in and exclusions")
    finishers = [j for j in workers if end(j) == last]
    longest = None
    if len(finishers) == 1:
        steps = [s for s in finishers[0].get("steps", []) if s["conclusion"] != "skipped"
                 and s.get("started_at") and s.get("completed_at")]
        durations = [(seconds(start(step), end(step)), step["name"]) for step in steps]
        if durations:
            duration, name = max(durations)
            longest = {"name": name, "seconds": duration}
    row = {
        "run": gate["run_id"],
        "attempt": gate["run_attempt"],
        "gate_result": gate["conclusion"],
        "last_jobs": sorted(j["name"] for j in finishers),
        "longest_step_in_last_job": longest,
        "elapsed_s": seconds(min(map(created, workers)), end(gate)),
        "job_seconds": sum(seconds(start(j), end(j)) for j in [*workers, gate]),
        "after_workers_s": seconds(last, start(gate)),
        "gate_dispatch_s": seconds(created(gate), start(gate)),
        "gate_execution_s": seconds(start(gate), end(gate)),
    }
    if group_prefix:
        group = [j for j in workers if j["name"].startswith(group_prefix)]
        others = [j for j in workers if j not in group]
        if not group or not others:
            raise ValueError("prefix must match some but not all participating jobs")
        row["group_tail_s"] = max(0, (last - max(map(end, others))).total_seconds())
    return row


def summarize(rows):
    if not rows or len({(r["run"], r["attempt"]) for r in rows}) != len(rows):
        raise ValueError("expected distinct attempts")
    if len({r["gate_result"] for r in rows}) != 1:
        raise ValueError("separate attempts by gate result before comparing")
    times = [k for k in rows[0] if k.endswith("_s") or k == "job_seconds"]
    return {
        "attempts": len(rows),
        "medians": {key: median(r[key] for r in rows) for key in times},
        "max_gate_dispatch_s": max(r["gate_dispatch_s"] for r in rows),
        "runs": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gate", required=True, help="exact final job name")
    parser.add_argument("--exclude", action="append", default=[], help="unrelated job name")
    parser.add_argument("--group-prefix", help="job name prefix for a group to compare")
    parser.add_argument("exports", type=Path, nargs="+", help="one JSON file per attempt")
    args = parser.parse_args()
    rows = []
    try:
        for path in args.exports:
            payload = json.loads(path.read_text(encoding="utf-8"))
            rows.append(measure(payload, args.gate, args.group_prefix, args.exclude))
        result = summarize(rows)
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
