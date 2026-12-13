<p align="center"><img src="assets/brand/icon.svg" width="100" alt="piperc"></p>
<h1 align="center">piperc</h1>
<p align="center"><strong>Find what makes CI slow. Get reliable results sooner.</strong></p>

piperc aims to shorten the wait for a trustworthy pull request, merge or release
decision while keeping required checks intact. Start with the workflow you already
run. Measure where the time goes, try one change and compare the results.

**Status** · The [local timing report](tools/ci_timing.py) works on exported
GitHub Actions jobs. The portable language and optimizing compiler are at
[specification draft 0.1](spec/README.md). There is no compiler release yet.

[Priorities](ROADMAP.md) · [First measurements](studies/opstend.md) · [Pipeline example](spec/examples/product.ci) · [Target profiles](spec/07-targets.md)

## What is holding up the last check?

In [twelve OpsTend runs](studies/opstend.md), browser tests finished last every
time. In one run the final status job then took another 279 seconds to start.
Investigate test duration and dispatch delays separately.

For a workflow with a single final job that waits for the other checks, export
one completed attempt and analyze it locally. Supply your own repository, run
ID, attempt number and exact final job name. Python 3.11+ is sufficient.

```sh
gh api --paginate --slurp "repos/$REPO/actions/runs/$RUN_ID/attempts/$ATTEMPT/jobs?per_page=100" > jobs.json
python3 tools/ci_timing.py --gate "$FINAL_JOB" jobs.json
```

The report uses job and step timestamps. It never runs project code. See the
[measurement guide](studies/opstend.md) for grouping, assumptions and limitations.

## Which job gets the next runner?

A team has two runners. The web build takes 60 seconds and unlocks a 90-second browser test.
Two independent checks take 30 and 45 seconds. Both would find a different problem.
Starting the build immediately finishes the suite sooner. Starting both checks first
gives the author both diagnoses before the first minute is up.

| Plan in the [worked example](spec/fixtures/schedules.json) | Distinct findings by 60 s | Finish |
| --- | ---: | ---: |
| Shortest run | 1 | 150 s |
| Early feedback | 2 | 180 s |

These are synthetic schedules with identical required work. A team can choose a
different objective for a pull request, a merge queue and a signed release.

```text
pipeline "library" {
  version = "0.1"
  pool linux { slots = 2 }
  scenario review { event = pull_request goal = feedback }
  stage verify {
    job lint { run = ["ruff", "check", "."] }
    job tests { run = ["pytest"] }
  }
}
```

The runner profile for this example supplies both commands. The longer
[product example](spec/examples/product.ci) also shows artifact dependencies, browser
shards, cleanup and a release gate. The [adapter example](spec/examples/adapters.ci)
separates the required checks from the tools that provide them.

## How much work does a change require?

Choose [changed files, neighboring consumers or the full suite](spec/11-impact.md)
per scenario. A narrow feedback run cannot stand in for a broader required gate.
The [test compiler](spec/12-test-compiler.md) then considers which cases can be
split safely. Try the synthetic example with Python 3.11 or later.

```sh
python3 tools/plan_example.py --scope affected --granularity file --depth 1
python3 tools/plan_example.py --scope full --slots 2 --test-plan verified
```

The small model shows selection paths and enumerates valid assignments of
declared test blocks. It assumes the fixture's independence claims. The full
compiler, source analysis and framework adapters remain design proposals.

## Design

1. **Describe required outcomes.** State dependencies, permissions and the checks that must pass.
2. **Choose a feasible plan.** Account for runner capacity, setup time, cost, cache misses and early diagnoses.
3. **Compile per target.** Lower the plan to native jobs and explain every emulation or unsupported requirement.
4. **Verify the result.** Compare actual execution with the plan. Preserve the verdict of each logical check.

The first target profiles are GitHub Actions, GitLab CI/CD, Jenkins, Forgejo Actions,
Gitea Actions and local execution. Each needs independent conformance evidence.
The [catalog](spec/targets.json) also tracks runner, build and deployment adapters.
[Guard integrations](spec/05-adapters.md) are optional.

## Review this draft

Start with the [reading guide](spec/README.md). Run the [specification checks](spec/10-conformance.md)
before proposing changes. The [roadmap](ROADMAP.md) lists the evidence needed to move from design to a working compiler.
