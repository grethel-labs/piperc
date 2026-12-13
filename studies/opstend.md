# What delayed the final OpsTend check?

**First experiment to run** · Balance the browser tests by duration. Keep the
same cases, projects and browser matrix. Separately investigate occasional
delays starting the final status job.

## Observations

This snapshot covers twelve consecutive completed CI attempts observed on
13 December 2026 in [OpsTend](https://github.com/grethel-labs/opstend).
There were six pull requests and six merge queue runs, all successful on
attempt one. Each listed 28 jobs. A browser job finished last before the
gate in all twelve. The longest timed step in each of those jobs ran the
end-to-end tests against the demo.

| Median across attempts, seconds | Pull request | Merge queue |
| --- | ---: | ---: |
| Earliest participating job creation to gate completion | 581.5 | 502 |
| Browser group time beyond the last other check | 183.5 | 154 |
| Longest reported step in the last job | 496 | 438.5 |
| Gate creation to start | 2 | 2.5 |
| Gate execution | 3.5 | 3.5 |
| Sum of participating job execution times | 3,248 | 3,199.5 |

These measures overlap. Do not sum them. The elapsed time includes waiting.
Job-seconds measure aggregate execution time across runners, without provider
billing rules. The browser group tail measures the distance between observed
finishes. It is not a forecast of savings. Other work can become the bottleneck.

In [one PR](https://github.com/grethel-labs/opstend/actions/runs/49098369612),
the last worker finished at 10:37:24 UTC. The final job was created at that
instant and started at 10:42:03 UTC. It then ran for three seconds. Investigate
those 279 seconds separately. Timestamps alone cannot identify the cause.

## Reproduce the sample

Run at the piperc repository root with GitHub CLI access to the public repository.
The input is job metadata. No logs, source checkouts or workflow execution are
needed. Keep raw metadata local, since names can contain project-specific data.

```sh
set -eu
sample=$(mktemp -d)
for id in 49098369612 49096410235 49094382767 49092629692 49090513848 49088478941 \
          49097277193 49095407620 49093422419 49091463508 49089406674 49087288041
do
  gh api --paginate --slurp "repos/grethel-labs/opstend/actions/runs/$id/attempts/1/jobs?per_page=100" > "$sample/$id.json"
done
report_group() {
  python3 tools/ci_timing.py --gate 'CI passed' --group-prefix 'Web app' \
    --exclude 'Dependency review' "$@"
}
report_group "$sample/49098369612.json" "$sample/49096410235.json" "$sample/49094382767.json" \
             "$sample/49092629692.json" "$sample/49090513848.json" "$sample/49088478941.json"
report_group "$sample/49097277193.json" "$sample/49095407620.json" "$sample/49093422419.json" \
             "$sample/49091463508.json" "$sample/49089406674.json" "$sample/49087288041.json"
```

The [workflow at the first sampled revision](https://github.com/grethel-labs/opstend/blob/d9858985257ef54a7b8acc316d2fd71eb019eb49/.github/workflows/ci.yml)
defines the final job. Dependency review is outside that job's dependency list.
Excluding it here changes only the timing analysis. The report skips skipped
jobs and accepts one complete attempt per file. Use separate invocations for
different workflow shapes, runner classes, events and outcomes. Compare the
per-run longest step names and durations before taking their median.

## Limits of this measurement

The tool assumes the participating jobs lead to a single final job. Confirm
that relationship in the workflow. It cannot infer dependencies from timestamps,
distinguish provider scheduling from runner scarcity, or infer cache hits. A
group prefix must select some but not all participating workers. The group tail
is zero when a different group finishes last. Tied last jobs are listed together
without selecting a single longest step. Incomplete exports and overlapping
gate execution are rejected.

This is a small observational sample of successful runs on different revisions.
It gives no estimate of retry rates, rare delays, failure feedback or performance
on unrelated projects. GitHub may eventually remove historical run data.

## Next comparison

An [earlier partitioned run](https://github.com/grethel-labs/opstend/actions/runs/49086919479)
used a different workflow with 37 jobs. Treat it as a candidate design and keep
it out of the baseline. For matched trials, freeze the revision, checks, runner
class and concurrency budget. Alternate baseline and candidate order. Stratify
warm and cold caches and include failed runs. Verify identical case IDs and
browser coverage, then compare paired elapsed times, runner-seconds and first
useful diagnoses. Retain the baseline if evidence is lost or the improvement
does not survive setup cost and variation.
