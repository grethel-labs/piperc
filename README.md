<p align="center"><img src="assets/brand/icon.svg" width="100" alt="piperc"></p>
<h1 align="center">piperc</h1>
<p align="center"><strong>One CI/CD language. A different execution plan for each platform and workload.</strong></p>

**Specification draft 0.1.** This repository contains a language design, examples,
machine-readable contracts and conformance cases. There is no compiler release yet.

[Read the specification](spec/README.md) · [Explore a pipeline](spec/examples/product.ci) · [Compare schedules](spec/04-scheduling.md) · [Browse targets](spec/07-targets.md)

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
