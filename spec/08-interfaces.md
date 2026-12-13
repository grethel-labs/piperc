# 08 · CLI, service and editor contracts

These are proposed interfaces. There is no released executable or hosted API.
All front ends MUST use the same policy decisions, graph semantics and verifier.

## CLI

| Proposed operation | Result and permitted changes |
| --- | --- |
| `piperc init` | Preview proposed source and profile. Write only on explicit request |
| `piperc detect` | Component graph, evidence and uncertainties |
| `piperc check` | Parse, type, validate policy and resolve locked requirements offline |
| `piperc lock` | Show dependency changes. Explicit update writes a new lock |
| `piperc plan --scenario review --target jenkins` | Frozen candidate graph, estimate and diagnostics |
| `piperc explain <job>` | Input evidence, dependency path and reason for placement |
| `piperc simulate --slots 2,4,8` | Compare time, cost, failures and model confidence without dispatch |
| `piperc build --target gitlab --out generated` | Validate and stage native files under the requested directory |
| `piperc diff` | Compare obligations, permissions, generated files and estimated costs |
| `piperc import <path>` | Draft portable source with explicit opaque regions and conversion losses |
| `piperc run --plan <digest>` | Execute an authorized frozen plan |
| `piperc reproduce <attempt>` | Reconstruct an isolated attempt without privileged effects |
| `piperc profile` | Preview proposed changes to the historical snapshot |

For `plan` and `simulate`, accept `--scope`, `--depth` and `--granularity`
as [typed selection overrides](11-impact.md). The corresponding plan and
simulation requests accept the same keys in a `selection` object. CLI, API
and MCP responses include requested scope, effective obligations, selection
paths, unresolved frontier and gate eligibility. Reject selection overrides
on `run --plan`. A different scope requires a new plan digest.

A JSON result includes protocol version, request ID, status, diagnostics, input
digest and available output digests. Machine output goes to stdout. Progress
and human-readable errors go to stderr. Stable exit codes are 0 for success,
1 for failed checks or drift, 2 for invalid input, 3 for missing capability or
infeasible constraints, 4 for denied policy, 5 for infrastructure error and
6 for cancellation. At the run level infrastructure errors take precedence
over check failures. Retain all diagnostic causes.

Diagnostics include code, severity, relative path, one-based line and Unicode
scalar column, related locations and a suggested action. Provide a structured
chain for cycles and a missing-capability explanation per target.

| Code | Example |
| --- | --- |
| `P100` | Invalid token or incomplete block |
| `P110` | Duplicate field or definition |
| `P120` | Unknown field, wrong type or conflicting choices |
| `P200` | Reference to a missing producer |
| `P210` | Dependency cycle |
| `P300` | Capability or rule coverage gap |
| `P310` | Capacity or cost conflict |
| `P400` | Trust or approval violation |
| `P500` | Execution, evidence or adapter failure |

## Optional service

| Request | Contract |
| --- | --- |
| `POST /v1/plans` | Validate references to immutable inputs and return a plan ID, digest, uncertainty and required approvals |
| `GET /v1/plans/{id}` | Return a caller-authorized projection and source map |
| `POST /v1/simulations` | Compare bounded variants using a historical snapshot |
| `POST /v1/runs` | Submit approved plan digest, revision and idempotency key |
| `GET /v1/runs/{id}` | Return decisions, attempts and artifact references |
| `GET /v1/runs/{id}/events` | Resume ordered events from a cursor |
| `POST /v1/runs/{id}/cancel` | Record cancellation intent and outstanding work |
| `GET /v1/providers/{id}/capabilities` | Return versioned profile facts and freshness |

The service authenticates each caller and checks tenant, project and operation.
Treat references as scoped object IDs. For asynchronous commands return 202
with a stable operation ID. The same key and payload return the established
operation. Reusing the key with a different payload yields 409. Distinguish
bad input (400), denied access (403), unavailable constraints (422) and
temporary service failure (503). Revalidate policy on admission and dispatch.

Event records include run ID, monotonically increasing sequence, plan digest,
instance, attempt and state transition. Consumers tolerate duplicate delivery.
A gap requires a fresh snapshot. Persist the transition and outbound event
atomically. Resume from durable state after a coordinator restart.

## Coordination

Use renewable leases with fencing tokens. Ignore completions from expired owners.
Concurrent dispatchers acquire pool, stage, run and exclusive reservations in
a stable order or atomically. Release on terminal transition or confirmed lease
expiry. A lost worker executing a side effect requires reconciliation before
redispatch. Weighted fair queueing with aging can prevent large tenants from
starving smaller ones. Per-team quotas remain hard constraints.

## MCP, editors and registry

Expose detection, check, plan, explain, simulate and diff as read-only MCP tools
over authorized snapshots. Return references to sensitive artifacts. Treat model
output and repository text as untrusted. A generated suggestion cannot grant
itself permission to run, modify a repository, sign or deploy. Any write tool
needs the same explicit authority and audit record as the API.

A language server SHOULD offer schema-aware completion, graph navigation,
rename across references, provider diagnostics and an explanation of the
critical path. Opening a file MUST NOT execute repository commands. The
formatter preserves comments, command arguments, provider order and stage
order. A graphical editor must retain unknown extension data or refuse a lossy edit.

A registry resolves immutable package IDs to descriptors, dependency manifests,
digests and signatures. A mutable tag can guide discovery. The lock selects exact
bytes. An offline bundle includes the locked toolchain, profiles, packages and
verification material. A missing dependency yields a diagnostic before execution.

[Next · operational scenarios](09-scenarios.md)
