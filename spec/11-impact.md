# 11 · Selecting work for a change

[Source example](examples/impact.ci) · [Executable example](../tools/plan_example.py) · [Test compilation](12-test-compiler.md)

Selection answers **which checks are owed for this run**. Partitioning then
decides how to execute those checks. A short feedback pass can be useful even
when a later gate requires a broader run.

## Parameter contract

| Scenario fields | Proposed CLI equivalent | Selection before prerequisites and policy |
| --- | --- | --- |
| `scope = full` | `--scope full` | All work eligible for this event, including all test cases |
| `scope = changed` | `--scope changed` | Changed units and checks directly assigned to them |
| `scope = affected depth = 1` | `--scope affected --depth 1` | Changed units plus their direct consumers |
| `scope = affected depth = 2` | `--scope affected --depth 2` | Add consumers of those consumers |
| `scope = affected depth = transitive` | `--scope affected --depth transitive` | Continue until no additional consumer is reachable |

`full` is the default. `depth` accepts a positive integer or `transitive`
(default) only for `affected`. `changed` is the zero-hop equivalent.
`granularity` is `file` or `component` (default) for either selective mode.
`full` forbids explicit depth and granularity. These checks also apply to API,
MCP and manual provider inputs. Reject malformed or repeated overrides with
`P120`. A value of zero is invalid for `depth`.

At file granularity an edge means one file may influence another file.
At component granularity first contract files owned by the same component
into a node, project every cross-component edge onto those nodes and remove
self-edges. A unit represents all its files. A change to one file thus selects
its siblings too. An adapter with sound symbol-level information MAY use
that internally to refine evidence. The two public granularities retain their
declared meaning. Multiple owners include all owners. Missing reliable file
facts force a wider sound scope, up to full.

### Run inputs and policy

1. Read the selected scenario. Supplying an explicit scope replaces its entire
   selection tuple, with defaults for omitted companion fields. Without a scope
   override, apply supplied depth or granularity to the existing tuple.
2. Resolve against a trusted policy outside the checkout. The policy may require
   a minimum set, full execution, or a particular graph and baseline. Compute
   required sets separately and take their union. A caller cannot shrink the
   policy set. Compare sets of obligations, since two granularity/depth pairs
   can be incomparable.
3. Add unconditional checks, new or modified tests, and all execution prerequisites.
   A policy that demands a full release still gets a full release even when
   the request says `changed`. Preserve both requested and effective decisions.
4. Bind the decisions to the plan digest. A frozen run accepts no new selection
   flags. Replan on any revision, graph, policy or input change. A provider with
   no run-time inputs may use precompiled variants or a verified planning step.

A bounded request is for feedback. If it omits reachable mandatory checks it
MUST be labeled `partial` and use a separate status context. It cannot authorize
promotion or satisfy a broader merge gate. A protected run must widen to its
required set or refuse admission. A full request cannot be weakened by a
detector or optimizer. A complete affected run can satisfy an affected gate
only under its evidence rules. It cannot claim all tests actually ran.

## Baselines and inventory

| Event | Comparison |
| --- | --- |
| Pull request | Merge base with the target branch to the reviewed head, both pinned |
| Merge queue | Queue base to the exact candidate merge tree |
| Push | Verified previous tree to the pushed tree |
| Local or manual | Explicit base and candidate snapshot, including recorded local edits if requested |
| Release or schedule | Full by default. A selective policy must name a trusted immutable baseline |

Compare actual trees. Include additions, deletions, mode changes, both ends of a
rename, generated inputs, lockfiles, fixtures and configuration. Union base and
candidate dependency graphs using stable IDs. Retain tombstones for deleted
inputs so their old consumers remain discoverable. Run candidate obligations.
An unexplained disappearance of a mandatory case is a coverage error, even when
all remaining tests pass. Treat non-file dependencies such as environment,
compiler or service schema versions as inputs with the same invalidation rules.

If the base is unavailable, the inventory is stale, a path has unknown ownership
or the comparison is incomplete, widen to a proven conservative superset.
Without such a bound run full. If the suite itself cannot be enumerated, use
an approved whole-suite runner or fail with `P300`. An empty diff still runs
unconditional checks. An otherwise empty mandatory set follows the nonempty
gate rule in [execution](02-execution.md). Never synthesize a passing test.

## Selection algorithm

Orient an impact edge from input to consumer. The execution graph has different
edges. An input may be needed to run a consumer without its own entire test
suite being affected by that consumer.

Let D be the changed units, N(X) the immediate consumers of X and H the depth.

- R₀ = D.
- Rₖ₊₁ = Rₖ ∪ N(Rₖ).
- At finite depth take Rᴴ. At transitive depth take the first fixed point.
  Use multi-source breadth-first search with visited distances. Each reachable
  vertex and edge is visited at most once. A cycle consumes hops normally.
- Include a check when any of its owned units is reached. Mapping a unit to a
  check costs zero hops. Include opaque checks unless disjointness is proven.
- Close the resulting obligation set over inseparable test groups, `needs`,
  `consumes`, `after`, required ordering and setup until stable. This closure
  ignores the impact depth. A stage excluded by event selection cannot be
  reactivated implicitly. Diagnose an invalid reference across that boundary.

**Why this works.** By induction, Rₖ contains exactly the vertices with a path
from D of length at most k. The base case consists of the seeds. Appending one
edge gives all new paths at the next step. A finite graph therefore reaches
the least consumer-closed superset of D. Increasing depth cannot remove work
on a fixed graph with the same monotone policy and ownership.

**Limit of the claim.** To infer that an omitted test's observable outcome
cannot change, every relevant influence must be represented by an edge or
unconditional inclusion, test identity and context must be stable, and the
test must be deterministic under unchanged inputs. Under these assumptions
a changed outcome would imply a path from D, contradicting non-reachability.
A finite cutoff does not establish that property beyond the cutoff. The
argument concerns changes in outcomes. It cannot establish that an unchanged
test passed previously. A gate needing that evidence must obtain it through
[verified reuse](06-trust.md) or execution.

Recorded coverage, historical failures and naming similarity may rank tasks.
They do not establish completeness. For research context see Rothermel and
Harrold on [safe regression test selection](https://www.cs.purdue.edu/homes/xyzhang/spring07/Papers/p173-rothermel.pdf)
and Gligoric et al. on [dynamic file dependencies](https://users.ece.utexas.edu/~gligoric/papers/GligoricETAL15Ekstazi.pdf).
The graph argument above applies to this draft's explicit assumptions.

## Trace and example

The [small inventory](fixtures/test-plan.json) changes `schema/order`. It feeds
`sdk/client` which feeds `web/cart`. The sibling `schema/address` shares the
schema component. `docs/page` is unrelated. The policy check always runs.

| Request | Included groups in addition to policy |
| --- | --- |
| Changed files | Order table |
| Changed components | Order table and address |
| Affected files, depth 1 | Order table and SDK sequence |
| Affected files, transitive | Order table, SDK sequence and cart |
| Affected components, transitive | All of the above plus address |
| Full | All of the above plus documentation |

The plan records requested and effective tuples, base and candidate digests,
graph and policy identities, shortest witness paths, forced additions,
unresolved risks, omitted IDs with reasons, and the gate scope. A bounded run
records the frontier where traversal stopped. Include a human-readable
explanation such as `web/cart selected via schema/order → sdk/client → web/cart`.

[Next · test compiler](12-test-compiler.md)
