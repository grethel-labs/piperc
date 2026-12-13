# 12 · Test compiler

[Try the small model](../tools/plan_example.py) · [Inventory](fixtures/test-plan.json) · [Impact analysis](11-impact.md)

A test compiler can expose work hidden inside a framework invocation. A table
of independent inputs might occupy one runner for most of a build. A sequence
that creates an account, changes it and then reads it may look similar in a
report. Splitting the second sequence could change its result. Recognition
proposes a transformation. A checked contract determines whether it is legal.

## Opt-in language profile

The job field `test_plan` selects the permitted transformations for a test
adapter. An explicit field requires `use` resolving to a test adapter. Reject
it on `run` or a non-test capability. Omission preserves existing adapter
behavior, including previously declared native sharding.

| Mode | Allowed execution units |
| --- | --- |
| `native` | One original invocation per matrix cell. Requires `shards = 1` or omission |
| `partition` | Reassign whole independent units already exposed by the framework |
| `verified` | Also split recognized patterns with checked decomposition evidence |

The mode sets an upper bound on permissible rewrites. A planner may keep
a cheaper unsplit alternative. `shards = auto` with `max_shards` bounds the
search. A requested fixed count needs that many legal nonempty partitions.
If this is impossible, report `P310`. Unknown evidence preserves the original
unit. A missing required adapter or reporting contract yields `P300`.

Compile separately for each selected matrix cell. Bind the execution manifest
to the plan digest. A new selection, adapter, environment or partition requires
a new manifest even when a native provider job name remains unchanged.

## Front ends and portable records

Framework-specific front ends discover tests, selectors and lifecycle rules.
A common intermediate representation lets the optimizer operate without
understanding each source language. Discovery that imports project code is
itself an isolated, unprivileged operation. A report of previous test names
does not guarantee that the current runner can invoke those names separately.

| Record | Required semantics |
| --- | --- |
| Suite | Revision, adapter digest, discovery inputs, framework version, filters, ordering and seed |
| Case | Stable logical ID, parameter identity, source origin, selection evidence, runner selector, expected outcome |
| Fixture | Owner, setup, teardown, lifetime, reset guarantee, sharing policy and cost |
| Access | Conservative read/write sets, external resources, exclusive locks and unknown effects |
| Group | Ordered or indivisible membership, affinity, lifecycle and failure propagation |
| Candidate | Original region, replacement blocks, mapping back to cases, proof conditions and assumptions |
| Manifest | Cell, shard, assigned case IDs in order, fixture events, invocation and report mapping |

Distinguish logical case identity from runner-specific selector syntax. A case
key includes suite, declaration identity, parameter key, repetition and matrix
cell. Preserve intentional duplicates by distinct keys. Keep seeds and input
digests in evidence. A dynamic generator with unstable IDs stays a single unit
unless it can replay a frozen inventory without altering discovery behavior.

## Pattern library

| Recognized pattern | Permitted optimization | Blocking counterexample |
| --- | --- | --- |
| Parameterized cases with independent selectors | Balance the existing cases across shards | Mutable parameter objects shared across invocations |
| Table-driven loop with a finite immutable table | Extract one executable row per iteration with a reversible source map | First failed assertion aborts the loop and suppresses later observations |
| Pure common setup | Share a content-addressed immutable result where lifecycle permits | Setup creates a unique identity, consumes entropy or opens a transaction |
| Expensive isolated fixtures | Group tests to amortize setup while honoring reset boundaries | Process-wide singleton or teardown that must execute exactly once |
| Stateful scenario | Keep a contiguous ordered block and balance other blocks around it | A consumer relies on state left by a previous step |
| Property-based tests | Partition a fixed replayable corpus with stable case IDs | Adaptive generation or shrinking depends on failure order |
| Opaque external runner | Schedule the entire invocation with declared resources | A log happens to contain regular-looking test names |

For instance, a Python adapter could use [pytest parameter sets](https://docs.pytest.org/en/stable/how-to/parametrize.html)
and fixture metadata. A Java adapter needs evidence about lifecycle, order
and resource locks such as those in the [JUnit guide](https://junit.org/junit5/docs/current/user-guide/junit-user-guide-5.12.2.pdf).
A Go, Rust or JavaScript adapter can supply the same records via its own
discovery protocol. These are candidate integrations.

Source recognition may use syntax trees and control flow. A test name, regular
expression, language model suggestion or historical green run is insufficient
evidence for a rewrite. A backend may emit a temporary generated harness with
an origin map if its equivalence conditions hold. Never edit user tests in
place. An unsupported pattern remains opaque.

## Conditional equivalence

Define the observations of an execution as its logical case verdicts, assertion
identities, declared outputs, relevant side effects, ordered lifecycle events,
retry and cancellation semantics, and final gate. Timing and independent event
interleavings may differ unless they are contractual. Compare original and
candidate for successful, failing, skipped, cancelled and interrupted paths.

One sufficient independence check for two deterministic cases i and j uses
complete read sets R and write sets W over shared resources. Require both

- Wᵢ ∩ (Rⱼ ∪ Wⱼ) = ∅
- Wⱼ ∩ (Rᵢ ∪ Wᵢ) = ∅

Also require no ordering edge, equivalent isolated initial state, unchanged
fixture cardinality where observable, compatible failure behavior and no
unmodeled interactions. Model global clocks, environment, filesystem aliases,
random generators and database state explicitly or mark effects unknown.

Under these assumptions neither case can alter a value observed by the other.
Swapping neighboring independent cases therefore preserves the defined
observations. Any allowed reordering of the dependency graph can be reached
by such swaps. Concurrent execution requires the same result as a permitted
serial order. Disjoint isolated resources can provide this guarantee. A
lock alone prevents overlap but may still allow the wrong order.

Splitting a loop needs an additional proof. The input sequence must be finite
and stable. For every row, execution under the extracted harness must preserve
the same input, assertion, fixture state and outcome. No loop-carried state,
early return, fail-fast behavior or shared teardown may change. The original
test verdict must be reconstructible from row results, including exceptions.
When these conditions hold, induction over the rows gives the original
aggregate result. Otherwise keep the loop intact. Parallelizing individual
assertions of an arbitrary test is outside this contract.

## Coverage certificate and result checking

For the selected logical manifest M in a cell and nonempty shard lists Sⱼ,
check the multiset equality ⊎ⱼ Sⱼ = M. Require each unique logical ID once.
A matching total count can hide an omitted case and a duplicate. For every
ordered indivisible group, check that its cases form a contiguous subsequence
in the declared order on one shard. Validate dependencies, lifecycle events,
locks, resource budgets and the origin of each equivalence claim separately.

Reconcile actual reports with this certificate before computing the gate.
Distinguish attempt IDs from case IDs. Retries retain their own evidence.
Missing or extra results, duplicate final verdicts, discovery drift and a
runner silently filtering a required case invalidate the evidence. A documented
skip follows its declared acceptance rule. A cancellation never invents a pass.
Aggregate coverage files by stable source coordinates and the same revision.
Matching line coverage alone cannot establish equal behavioral coverage.

A certificate establishes a partition property relative to M. The selection
proof in [chapter 11](11-impact.md) concerns M itself. Neither proves the
absence of bugs or correctness of an arbitrary adapter.

## Exact example

Run the following commands at the repository root with Python 3.11 or later.
The script uses only the standard library and executes no project tests.

```sh
python3 tools/plan_example.py --scope changed --granularity file
python3 tools/plan_example.py --scope affected --granularity file --depth 1 --test-plan verified
python3 tools/plan_example.py --scope affected --depth transitive --test-plan verified
python3 tools/plan_example.py --scope full --slots 2 --test-plan native
python3 tools/plan_example.py --scope full --slots 2 --test-plan partition
python3 tools/plan_example.py --scope full --slots 2 --test-plan verified
```

The fixture represents one synthetic suite of ten cases. In this example a
policy case is unconditional. All top-level groups are independent. The four
order rows are independently executable under the fixture's assumed contract.
The two SDK steps must stay together in their original order. Each occupied
slot starts one shard at a cost of two seconds. Slots are identical with no
other overhead. The model minimizes finish time, then total slot-seconds.

| Full scope | Longest atomic block | Optimal finish | Slot-seconds |
| --- | ---: | ---: | ---: |
| Native invocation | 56 s | 58 s | 58 |
| Partition existing groups | 36 s | 38 s | 60 |
| Verified table split | 12 s | 30 s | 60 |

For m slots, startup h, total useful duration W and longest legal block B,
a lower bound on completion is h + max(B, ⌈W/m⌉) in integer seconds. At least
one occupied slot executes B. At least one executes the average share or more.
Each pays startup. The bound assumes one invocation per occupied slot.

With the intact order table, run its 36 seconds on one slot and the remaining
20 on the other. With independently executed rows, one slot runs policy,
valid, empty and address (4 + 12 + 10 + 2). The second runs tax, currency,
both SDK steps, cart and docs (8 + 6 + 5 + 3 + 4 + 2). Each has 28 seconds
of work. Both schedules meet their respective bounds. A single native invocation
takes 56 + 2. These are mathematical optima for the declared model only.

The [reference program](../tools/plan_example.py) enumerates unordered partitions
of at most nine independent blocks on one to four identical slots. It reads
predeclared patterns and assumed independence evidence. It does not infer
independence from source, execute adapters or measure real speedups.
Production plans must include the [additional scheduling costs](04-scheduling.md).

## Rollout

Start in shadow mode with isolated, replayable suites. Compare original and
candidate per-case outcomes, lifecycle traces, cancellation behavior and
artifacts across passing and deliberately failing inputs. An unexplained
difference revokes the affected rewrite and restores the original unit.
A shadow result is supporting evidence, never a proof of independence.
Revalidate on framework, adapter, fixture or toolchain changes.

[Conformance cases](10-conformance.md) · [Specification index](README.md)
