# 05 · Adapters and package contracts

An adapter implements a capability with a versioned request and result.
Organizations can replace tools, detectors or execution platforms without
editing each job. The compiler retains authority over obligations, permissions,
verification and the final decision.

## Extension points

| Kind | Receives | Returns |
| --- | --- | --- |
| `detector` | Read-only inventory and allowed file content | Component roots, languages, relationships, confidence and evidence |
| `quality`, `security` | Selected components and policy | Required rule IDs, checks and structured findings |
| `tool`, `build` | Toolchain and typed parameters | Command vectors, environment requirements and outputs |
| `test` | Frozen test inventory, selectors and lifecycle rules | [Case records, decomposition evidence](12-test-compiler.md), partition manifests and normalized results |
| `optimizer` | Redacted graph and objective | Proposed rewrites with preconditions |
| `provider` | Verified graph and provider facts | Files, source map, external requirements and diagnostics |
| `runner` | Ready instance and short-lived lease | Attempt, usage and completion events |
| `cache`, `artifact` | Scoped content references | Digests, availability and integrity evidence |
| `policy` | Trusted organization inputs and proposed actions | Restrictions, required evidence and reasons |
| `release`, `deployment` | Approved revision and immutable artifact | Operation ID, observed state and recovery information |
| `reporter`, `notification`, `telemetry` | Allowed projection of outcomes | Delivery receipts or bounded observations |

Every descriptor follows the [adapter schema](schemas/adapter.schema.json).
See the [example descriptor](fixtures/adapter.json). Fixture digests are synthetic.
A package may publish multiple descriptors. Capability IDs and rule IDs are
case-sensitive. A rule denotes a versioned behavior including scope, options,
severity, exceptions and result format. A matching display name proves nothing.

## Resolve and lock

1. Intersect requested capabilities with installed, approved providers and the
   deployment profile. Verify identity, digest and compatible protocol.
2. Resolve each relevant rule against the policy-owned equivalence table.
   The adapter's own coverage claim needs independent conformance evidence.
3. For `first` choose the earliest provider covering the entire scope. For
   `cover` walk in declaration order, assigning remaining rules to each provider
   that can run that subset. For `shadow` use the first provider as authoritative
   and run later providers without changing the verdict. The primary must cover all.
4. Reject uncovered requirements. A crashed primary cannot become green through
   a successful shadow. Report missing rules and possible alternatives.
5. Freeze descriptor and binary digests, configuration, selected rules, runtime,
   dependencies, allowed operations and versioned test evidence in the lock.

For [the adapter example](examples/adapters.ci), suppose Oxlint has proven
equivalence for `imports` and `unused` while only ESLint implements `project_rules`.
The plan keeps an ESLint invocation for the remaining rule. Without a verified
equivalence mapping it keeps the original implementation for every affected rule.
A preference for Rust tools is a tie breaker after correctness and compatibility.
A trusted tool profile can similarly select uv, Ruff, cargo-nextest or a native
language toolchain. Python package resolution, type checks and test execution are
separate capabilities.

## Invocation protocol 0.1

The portable process transport uses one UTF-8 JSON object per line. A WASM
component, container or authenticated service can expose equivalent operations.
The host supplies a request ID, operation, protocol, input digest and a scoped
payload. A response echoes the ID and input digest and includes exactly one of
`result` or `error`. Use an opaque ID unique within the session. Example exchange
with abbreviated digests for readability follows.

```json
{"protocol":"0.1","id":"r7","op":"detect","input":"sha256:…","payload":{"paths":["web/package.json"]}}
```

```json
{"protocol":"0.1","id":"r7","input":"sha256:…","result":{"components":[{"root":"web","kind":"node","evidence":["web/package.json"]}]}}
```

Start with `describe` to confirm the pinned descriptor. Invoke `detect`,
`plan`, `execute`, `normalize` or `render` only when allowed for that adapter.
A cancellation message identifies the active request. A transport timeout,
unknown required field, mismatched digest, excess output or invalid result is
an adapter error. Diagnostics go to a separate bounded stream. The host sets
deadlines, byte limits and process isolation before invoking any method.

An execution result carries `status`, rule IDs actually evaluated, findings,
artifact references and usage. Each finding has a scoped rule ID, location if
available, severity, message and stable fingerprint. Results distinguish
`passed`, `failed` and `error`. A missing mandatory rule report yields `error`.
Deduplication only changes presentation. It never removes underlying evidence.

## Detector conflicts and service mode

A component can contain several languages. Evidence includes source path and
digest, detector ID and version. Preserve complementary detections. If two
detectors disagree on a root or toolchain, use an explicit trusted override
or widen the checks. Never discard work based only on confidence.

The same job may use a local executable, a pinned image or a service binding.
The remote contract binds the response to the revision, plan, rules and caller.
A fallback needs the same effective contract and policy approval. If data may
not leave the machine, exclude remote candidates before sending any input.

Possible Guard integrations include Quality Guard for component detection and
lint policy, Repo Guard for maintenance checks and Security Guard for security
requirements. A future orchestrator can compose them through this interface.
No Guard installation is required for core compilation.

[Next · trust](06-trust.md)
