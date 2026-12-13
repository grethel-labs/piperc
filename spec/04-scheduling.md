# 04 · Resource planning and optimization

The scheduler chooses among semantically equivalent graphs and feasible
placements. Optimization can change when a job runs, where it runs and how
tests are partitioned. It cannot alter the required outcomes.

## Model

Let each expanded instance i have start sᵢ ≥ 0, duration dᵢₚ on a compatible
pool p, and completion cᵢ = sᵢ + dᵢₚ. Use integer milliseconds internally.
The example format uses whole seconds. A planned interval is half-open [sᵢ,cᵢ).
Core plans assume non-preemptive tasks.

- Assign every instance exactly once to a compatible pool. Respect architecture,
  OS, labels, toolchain, trust, residency, services and placement affinity.
- For each dependency i → j require sⱼ ≥ cᵢ + transfer(i,j). Keep runtime
  success and completion predicates intact. Nominal timings assume predecessors pass.
- At every instant, active jobs consume one slot each. Also sum CPU, memory, GPU,
  licenses and service capacity independently within each pool. Apply stricter
  run and stage caps in addition to those limits.
- Two attempts sharing an exclusive lock cannot overlap, even on different pools.
  A cross-run lock needs a real shared authority.
- Reserve worker threads inside jobs. Four browser shards using eight processes
  each require a model of 32 processes, even if they occupy only four CI slots.
- Enforce any declared deadline and cost cap against the selected planning
  assumptions. Missing price data makes a hard cost constraint unverifiable.
  A modeled budget is a prediction. A guaranteed cap additionally needs runtime
  admission and provider support.

Each estimate SHOULD distinguish queue, provisioning, checkout, setup, useful
work and transfer. Include cache miss probability and per-job minimum billing.
Count each overhead exactly once. Record sample size, observation window and
fallbacks for unknown workloads. Avoid mixing results across tool or runner versions.

## Objectives

Let T be the final completion, C the predicted billed cost and H the feedback
horizon. Let U(t) be the total weight of distinct actionable root causes
reported by t. Severity weights are nonnegative and policy-owned. Repeated
symptoms of one cause contribute once. Keep raw reports available for review.

For feedback, maximize F = E[∫₀ᴴ U(t) dt] / H. A cause of weight w first reported
at t contributes w × max(0, H − t) / H. Also publish the expected count at the
horizon and time to first useful diagnosis. Estimate the expectation over
historical traces or declared probability scenarios. Track correlations between
checks. If no history exists, use a documented prior and report uncertainty.
Actual future failures MUST NOT leak into planning or benchmark training.

| Goal | Lexicographic preference, leftmost first |
| --- | --- |
| `fastest` | Minimize T, minimize C, maximize F |
| `cheapest` | Minimize C, minimize T, maximize F |
| `feedback` | Maximize F, minimize T, minimize C |
| `balanced` | Minimize a profile-defined weighted sum of normalized T, C and lost feedback, then minimize T |

For `balanced` the profile MUST define positive denominators, nonnegative weights
summing to one and a reference maximum feedback. Reject a missing reference.
Use a canonical ordering of placement tuples to resolve remaining ties.
A feedback-first plan still owes every required check. The horizon never cancels work.

## Worked example with two slots

The [fixture](fixtures/schedules.json) contains four jobs with fixed durations.
Browser needs build. Lint and types each produce a distinct finding in the
illustrative trace. Assume equal positive prior weight for these two checks,
no additional setup, no missing dependencies, one pool and `collect`.

| Plan | Slot 1 | Slot 2 | Finish | Diagnoses by 60 s |
| --- | --- | --- | ---: | ---: |
| Latency | Build 0–60, browser 60–150 | Lint 0–30, types 30–75 | 150 | 1 |
| Feedback | Lint 0–30, build 30–90, browser 90–180 | Types 0–45 | 180 | 2 |

The build and browser chain gives a 150 s lower bound. The first schedule
attains it. The earliest possible lint and types completion times are 30 and
45 s. Starting both at zero attains both bounds and maximizes F. This leaves
the first build slot free at 30 s, so 180 s is the minimum finish under that
objective. Both plans consume 225 slot-seconds. These proofs apply only to
the stated deterministic model. The observed failure labels serve evaluation.

## Search and reporting

1. Construct a feasible baseline by ordering ready instances by remaining
   critical path or marginal feedback per occupied second.
2. Enumerate permitted shard counts and eligible assignments. Estimate the
   cost of splitting shared fixtures, downloading outputs and cold starts.
3. Improve placement by local search or a constraint solver. Retain the best
   verified incumbent. Bound search by deterministic work units in reproducible mode.
4. Revalidate every predicate and capacity interval before lowering. Rescore
   the actual lowered graph, including provider-imposed waits and emulation.

For a fixed homogeneous graph with S slots, a makespan lower bound is the larger
of the longest dependency chain and total work divided by S. Round up to the
time unit. A bound for one shard count cannot prove optimality across other
counts. Include all alternatives in an optimality claim.

| Status | Evidence |
| --- | --- |
| `optimal` | Feasible plan with a proven matching bound for each claimed objective |
| `feasible` | Checked incumbent. Report best known bound or unknown |
| `infeasible` | Proof of conflicting constraints with the smallest available explanation |
| `unknown` | Search ended without a feasible incumbent or proof |

For a nonnegative minimization value V and valid lower bound L, report
(V − L) / max(V, 1) in the declared units. Report a separate bound for each
lexicographic level. An unknown bound has no numeric gap. A provider may delay
or reorder ready jobs. A timing estimate MUST identify provider-controlled
decisions. A mathematical guarantee cannot extend beyond the model.

## Capacity changes

A static export describes ordering and concurrency the target can enforce.
An optional coordinator can assign ready jobs online, request additional
instances within quotas and reschedule unstarted work. Freeze completed work,
approval identity and shard coverage across replans. If an elastic pool has
zero live capacity, include provisioning time or report an unavailable pool.
A plan must state whether a concurrency value is enforced or merely estimated.
A hard bound cannot be downgraded silently.

[Next · adapters](05-adapters.md)
