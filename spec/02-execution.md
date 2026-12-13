# 02 · Execution semantics

## Selection and expansion

1. Normalize the provider event into a scenario and immutable revision. Check the
   trust requirement before resolving privileged bindings.
2. Select event-eligible stages and jobs. An explicit dependency on an event-excluded
   producer is an error. Apply [change selection](11-impact.md) within that set,
   keeping prerequisites and policy checks. Preserve required ordering.
3. Form the Cartesian product of axes in identifier order and values in source
   order. With no axes there is one cell. Apply the [test compiler](12-test-compiler.md)
   where requested. Split each cell into shards numbered
   from zero. Record the chosen count and test manifest before dispatch.
4. Assign stable instance keys using the digest of the canonical tuple of
   logical ID, sorted axis pairs, shard index and shard count. An attempt number is
   separate. Reject duplicate keys and expansion above the profile limit before
   materializing the full graph.
5. Lift each job dependency to all producer instances. Validate output names and
   add artifact edges. Reject cycles after all implicit edges are present.

A mandatory job with zero instances is invalid. If two declarations create both
a completion and a success edge between the same endpoints, success wins.

## Ordering

| Construct | Required behavior |
| --- | --- |
| `dependency` | An instance may run as soon as its own prerequisites hold |
| `strict` | Add completion edges from all earlier selected ordinary stages and require all their mandatory jobs to pass |
| `sequential` | Within the stage, add success edges from each job to its next sibling. Cells within one job may overlap |
| `finally` | Wait for terminal ordinary jobs including blocked instances. Run cleanup even after failure or cancellation if the runtime survives |
| `needs` | Every predecessor must pass |
| `after` | Every predecessor must reach a terminal state, whatever its result |
| `consumes` | The producer must pass and the expected artifact digest must verify |

Cleanup stages must form a suffix. They can depend on earlier cleanup work.
Ordinary jobs cannot depend on cleanup. Cleanup is advisory, cannot publish,
cannot be required and cannot change an already computed gate. A required
report belongs before the gate. If the provider cannot run cleanup after a hard
termination the run record MUST mark cleanup incomplete. A separate reconciler
SHOULD expire resources by lease.

## State machine

An instance begins `pending`. It becomes `ready` after all applicable prerequisites
hold. Dispatch acquires resources and moves it to `running`. Terminal results are
`passed`, `failed`, `error`, `timed_out`, `cancelled` and `blocked`.

- A failing assertion or policy finding yields `failed`. An adapter crash, missing
  report, invalid artifact or unavailable required service yields `error`.
- A missed execution deadline yields `timed_out`. An interrupted attempt must
  release or expire its leases before a replacement begins.
- An impossible success edge yields `blocked`. Propagate it transitively. A
  completion edge still permits a diagnostic consumer.
- Retry only a classified transient infrastructure failure on an idempotent job.
  The attempt ledger keeps each outcome. The last authorized attempt determines
  the terminal result. Never transform a failed assertion into an infrastructure retry.
- A positive verified reuse decision records `passed` with an evidence reference
  and zero new attempts. Policy may require fresh execution.

An instance excluded by selection has no record in the required set. A blocked,
missing, cancelled or incomplete required instance can never count as a pass.

## Failure policies

| Policy | On a terminal required failure |
| --- | --- |
| `collect` | Continue independent work. Suppress only blocked descendants |
| `stop` | Stop admitting ordinary work. Let running attempts finish |
| `cancel` | Stop admissions and request cancellation of running ordinary work |

Record undispatched work stopped by policy as `cancelled` unless a failed
dependency already made it `blocked`. Advisory failures do not activate the
run-wide policy. A failure on one matrix cell under `collect` leaves sibling
cells eligible. A provider with implicit sibling cancellation must disable it,
isolate cells or reject that mapping.

## Decisions and effects

At plan freeze, enumerate the required ordinary `work` instances. The set MUST
be nonempty. The pre-release gate opens only if every member passed, mandatory
evidence is present, the revision is still current for the authorized operation,
and no cancellation or policy violation is pending. A provider success code alone
is insufficient. The final verdict also includes each selected required effect.

A `sign`, `publish` or `deploy` job is required, unsharded, outside any matrix,
limited to a trusted scenario and downstream of the pre-release gate. Add these
edges before cycle detection. An effect cannot unblock a required work job.
Effects need explicit ordering between each other. Incomparable effects are a
compile error. An effect failure blocks subsequent effects. Check the appropriate
approval again immediately before dispatch. [Promotion rules](06-trust.md) apply.

## Example trace

For [the product pipeline](examples/product.ci) assume a trusted release and
one failing type check. The web build succeeds. Browser shards and unit tests
continue under `collect`. The strict delivery stage blocks both effects.
The summary still receives all terminal results. The overall run fails and
retains separate records for the type failure and blocked delivery.

[Next · compiler](03-compiler.md)
