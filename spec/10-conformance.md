# 10 · Conformance and test strategy

The repository includes a draft checker. Run it from the repository root with
Python 3.11 or later in a fresh virtual environment.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/requirements.txt
.venv/bin/python tools/check_spec.py
```

The [checker](../tools/check_spec.py) checks relative Markdown links, parses
the README example and the source fixtures, tests selected negative cases,
validates both JSON schemas and their sample records, checks the catalog and
recomputes the two reference schedules. Its small syntax-tree visitor covers
only duplicate declarations, command shape, selected references, explicit
cycles, scope and test-plan options and one trust condition. The
[reference model](../tools/plan_example.py) also checks synthetic selection
and partition examples with declared assumptions. It does not execute repository jobs, resolve
real plugins, implement the complete type system or certify a platform.

## Test vectors for a compiler

A future implementation must provide machine-readable results for the following
cases. Keep the fixture source, lock, input facts, expected graph, diagnostics
and target-specific evidence together. Match error codes and locations instead
of comparing localized prose.

| ID | Input or injected event | Required observation |
| --- | --- | --- |
| L01 | [Minimal source](examples/minimal.ci) | One manual job with an argument vector and one slot |
| L02 | [Invalid inputs](fixtures/invalid.json) | Expected primary diagnostic, no runnable output |
| L03 | Unknown field or version | Source span and unsupported requirement |
| L04 | Axis product exceeds target bound | Bounded expansion diagnostic before allocation |
| G01 | [Product](examples/product.ci) with a failed type check | Independent tests finish, release blocked |
| G02 | Missing build artifact | Producer error, browser blocked, no signature |
| G03 | Advisory report fails after successful work | Visible warning, mandatory verdict unchanged |
| G04 | Success edge removed in favor of completion edges | Reject unsafe transformation |
| G05 | A strict barrier introduces a cycle | Cycle diagnostic includes the implicit edge |
| G06 | Missing required matrix cell | Failed gate even with provider success |
| G07 | Failed predecessor and completion-only consumer | Consumer remains eligible under collect |
| S01 | [Reference schedules](fixtures/schedules.json) | Every job placed once, 225 slot-seconds, documented finishes |
| S02 | Two pools with one exclusive lock | No overlapping holders across runs |
| S03 | One oversized job | Infeasible under the declared cap |
| S04 | Solver runs out of budget | Verified incumbent or unknown, no false proof |
| S05 | One worker loses its lease | Stale completion ignored, effect reconciled |
| A01 | Two tools cover disjoint required rules | Complete, attributable reports for both subsets |
| A02 | Adapter returns a mismatched input digest | Error and closed gate |
| A03 | Missing change base or unknown owner | Conservatively widened scope |
| A04 | Shadow provider passes, primary fails | Primary failure remains authoritative |
| T01 | Untrusted contribution requests publishing | No privileged dispatch |
| T02 | Approval refers to a different revision | Reapproval required before execution |
| T03 | Release operation times out after publication | Reconcile by destination and digest before retry |
| T04 | Untrusted cache offered to a protected build | Cache rejected |
| P01 | Provider ignores a required concurrency key | Emulate with evidence or reject |
| P02 | A renderer generates identical input twice | Same files, names, source maps and manifest digests |
| P03 | One multi-target export fails | No partial replacement under atomic mode |
| P04 | Dynamic imported Groovy affects delivery | Explicit migration gap, no automatic promotion |

## Selection and test compilation

Use [impact.ci](examples/impact.ci) for syntax and [the inventory](fixtures/test-plan.json)
for the reference model. Additional conformance requirements for real adapters follow.

| ID | Input or injected event | Required observation |
| --- | --- | --- |
| I01 | Changed file versus component | Include the sibling only for component scope |
| I02 | Depth 1, 2 and transitive on a cycle | Shortest distances, monotone selection, termination |
| I03 | Missing base, stale inventory or unmapped input | Widen conservatively and record why |
| I04 | Deleted producer or rename across roots | Consider old and new consumers |
| I05 | Restricted review submitted to a full gate | Widen or refuse. No false success |
| I06 | Override an affected scenario with full | Clear inherited depth and granularity |
| I07 | Consumer selected at the boundary | Keep every execution prerequisite |
| C01 | Full inventory with two slots | Reproduce 58, 38 and 30 s under the three contracts |
| C02 | Table without independence evidence | Keep rows intact |
| C03 | Duplicate a case while dropping another | Reject even with equal counts |
| C04 | Reverse ordered SDK steps or split the sequence | Reject the partition |
| C05 | A failed row aborts the original loop | Preserve original failure semantics or keep it opaque |
| C06 | Discovery and execution manifests differ | No passing verdict until reconciled |
| C07 | Matrix parameter repeated intentionally | Distinct IDs for each repetition and cell |
| C08 | More fixed shards than legal blocks | Report P310 before dispatch |

## Provider acceptance

Use separate disposable projects for each provider, version and trust domain.
Capture the emitted files, native validation result, event payload with secrets
removed, runner versions, attempt trace, evidence digests and final verdict.
Exercise at least a green run, independent failures, missing artifact,
cancellation, exhausted quota, restricted contribution and denied promotion.
Do not publish real packages during conformance tests.

For each required instance compare logical and observed status, prerequisites,
reported checks and artifacts. Check actual concurrency from overlapping execution
intervals. A provider may add queue delays. It cannot admit a dependent job early,
drop an obligation or open a gate incorrectly.

## Optimizer acceptance

Generate small acyclic graphs and enumerate feasible assignments independently.
Compare feasibility, objective, bounds and deterministic tie breaking. Include
heterogeneous slots, transfers, startup overhead, correlated failures and a
single expensive fixture. Mutate dependencies, costs and trust requirements.
Increasing an available capacity cannot worsen the optimal value if every
previous plan remains feasible. A heuristic may regress and must report that fact.

Keep benchmark history separate from evaluation traces. Include median and tail
latency, billable use, time to actionable findings, workload coverage and
regressions. Publish the exact profiles and compare like-for-like workloads.
