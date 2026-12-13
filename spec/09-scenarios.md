# 09 · Operational scenarios

These design cases illustrate how to combine the core rules. A host may expose
additional event profiles only when their semantics are defined. A draft review,
hotfix or dependency update can use a separate entry point or an explicit
extension that maps verified event facts to a core scenario.

## Pull request to release

Use [product.ci](examples/product.ci) with a locked profile that supplies the
commands and capabilities. The checkout contains the build script. The browser
adapter discovers a frozen test manifest and can partition it deterministically.

| Event | Policy choice | Required outcome |
| --- | --- | --- |
| Review | Early feedback, four slots, collect failures | Preserve lint, types, unit, build and browser evidence |
| Merge queue | Shortest verified run on the proposed merge tree | Recompute affected inputs and invalidate incompatible review evidence |
| Release | Trusted context, minimize modeled cost | Full checks, verified build, approval, signature, publication and receipt |

A missing web artifact blocks the browser tests and signing. Unit tests continue.
A failed type check leaves the browser tests eligible. A report failure on an
advisory summary remains visible without changing the prior mandatory verdict.
If the platform cannot express the queue event, report a target gap before export.

## Monorepo with a shared library

Assume `web` and `api` both depend on `shared` while `docs` has no runtime
dependency. The example uses a detector capable of identifying generated sources.

| Change | Selected work under affected scope |
| --- | --- |
| Web-only stylesheet | Web checks and unconditional policy checks |
| Shared schema | Shared checks, regenerated outputs and both downstream test sets |
| Deleted generator with unknown users | Full project scope |
| Dependency lockfile | All consumers of that lock and unconditional checks |
| Rename between components | Both previous and new owners and their consumers |

A per-component decision must explain its dependency path. A path filter alone
does not justify skipping integration tests that depend on the moved component.

## Matrix with limited capacity

[adapters.ci](examples/adapters.ci) requests four test cells and a lint job.
Assume the target has two available slots, the source requests six and one
database fixture is exclusive. The effective cap is two. Serialize access to
the exclusive fixture, or provide verified independent instances. A matrix
failure under `collect` still permits the other cells. A missing cell fails
the gate even if the provider reports the parent job as successful.

## Shadow migration

Keep the existing tool authoritative. Run a candidate over the same files,
normalize rule IDs and match findings by location and rule. Track lost findings,
extra findings, setup time, median and tail latency. Review deliberate behavior
changes separately. Promote by updating the policy and lock together after the
approved coverage suite passes. Retain a previous lock for rollback.

## Import an existing Jenkins pipeline

Read the text without executing Groovy. Recognize declarative stages, agents,
environment references, parallel branches and post actions with known semantics.
Mark dynamic shared-library calls opaque. Keep their source location, input and
effect boundaries. Preserve their original backend when safe. If an opaque block
may affect credentials or publishing, block automatic cross-provider migration.
The conversion report must separate translated, preserved, unsupported and
operator-supplied behavior.

## Unavailable services and incident response

A quality service times out. If a local provider is locked and approved for the
same rule set, execute it and record why. Otherwise report an infrastructure
error and keep publication blocked. A hotfix may use a reserved runner pool,
an approved shorter matrix or a higher queue priority. It cannot change a
mandatory release rule by setting its own source field.

## Performance review

Compare baseline and candidate on identical revisions and equivalent runner
profiles. Separate warm and cold cache runs, queue delays, setup, compute,
transfer and provider startup. Report p50 and p95 elapsed time, cost, coverage,
flake rate, time to first actionable issue and unique diagnoses by the horizon.
Keep failed and cancelled runs visible. State sample size and uncertainty.
A faster run that loses a required check is a conformance failure.

[Next · conformance](10-conformance.md)
