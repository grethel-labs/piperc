# 06 · Trust, artifacts and promotion

## Trust inputs

Trusted organization policy, externally verified event facts and runner identity
place upper bounds on source requests. Source code, detector output, imported
workflows, reports, pull request metadata and caches may be untrusted. A branch
name alone never grants publish access.

| Context | Maximum default authority |
| --- | --- |
| External contribution | Read allowed project inputs, produce isolated reports |
| Internal review | Approved project checks in the review trust domain |
| Protected revision | Policy-authorized builds and verified artifact production |
| Approved promotion | Only the named operation on the approved digest and destination |

Take the intersection of requested, approved, provider-supported and event-allowed
grants. A missing required grant fails planning. An adapter, generated job or
repository configuration cannot relax a trusted rule. Load policy and protected
approval definitions from an authority outside the untrusted checkout.

## Execution

Run each attempt in a clean workspace with a declared toolchain and resource
limits. Process arguments stay separate through lowering. If a target supports
only shell strings, use a fixed audited launcher and a data file, or reject the
target. Never interpolate pull request text into executable syntax. Validate
paths after normalization and reject traversal, symlink escapes, duplicate
archive targets and writes beyond the designated output tree.

Default-deny host devices, credentials, shared writable state and outbound
destinations. An extension may request specific grants. The lock only records
their approved subset. Run untrusted extension code in a restricted environment.
A native process alone provides no isolation guarantee. An unavailable required
isolation capability is a compilation or admission failure.

Secrets enter by opaque reference, at point of use, with the shortest practical
lifetime. No secret values in source, plans, generated artifacts, command line
arguments, cache keys, model prompts or telemetry. Redact and bound logs at
collection. Bind privileged workload identity to the expected repository,
workflow, protected ref, issuer and audience according to target policy.

## Three different kinds of reuse

| Kind | Identity and conditions | Failure handling |
| --- | --- | --- |
| Dependency cache | OS, architecture, toolchain, lockfiles, trust and cache format | Validate contents or rebuild |
| Build artifact | Producer, revision, full input closure, recipe and content digest | Reject a corrupt or unexpected result |
| Check evidence | Obligation, implementation, rule version, policy, environment, scope, validity interval and approved producer | Re-execute when any required fact differs |

Partition cache writes by trust and tenant. An untrusted producer cannot seed
a privileged consumer's mutable state. A cache miss is a performance event.
A verification gap on a required artifact is an execution error. Maintain a
content manifest for files, sizes, digests and permitted modes. Apply retention,
deletion and export controls per tenant.

For PR-to-merge reuse compare the actual merge tree, base, generated inputs,
policy, toolchain and relevant environment. Cross-revision reuse requires a
policy permitting content-based equivalence and proof of the complete input
closure. An identity-bound check, external freshness requirement or incomplete
dependency model requires fresh execution.

## Release transaction

1. Establish the protected revision and complete required set. Check the
   [pre-release gate](02-execution.md). Verify the release version and destination.
2. Build once where policy permits. Record digests of inputs, outputs, dependency
   inventory, build provenance and the source-to-native mapping.
3. Bind approval to revision, plan digest, artifact digest, action, actor,
   destination and expiration. Recompute the binding immediately before use.
   Reject an expired approval or changed artifact.
4. Execute signing with the required workload identity. A backend MUST retain
   a repository-local signing entry point when that identity depends on it.
   Verify the signature and its expected identity before promotion.
5. Acquire the destination lock. Use an idempotency key derived from project,
   version, destination and digest. Read existing state before retrying an
   interrupted operation. The same version with different content is a conflict.
6. Read back the published digest, record the receipt and release the lock.
   An uncertain result requires reconciliation. Never retry a non-idempotent
   operation blindly.

Approval for signing does not grant deployment. Each privileged operation
requires independent policy authorization. A production rollout may add canary
waves, health thresholds, pause and rollback. Rollback uses an explicitly
approved prior artifact or a documented compensating operation. Immutable
releases cannot be silently overwritten.

[Next · target profiles](07-targets.md)
