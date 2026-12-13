# 03 · Compiler and intermediate representation

## Compilation boundary

A compilation receives source bytes, a frozen workspace inventory, an immutable
event, organization policy, a dependency lock, target profiles and an optional
historical snapshot. There is no ambient network lookup, current time, random
seed or host environment in a reproducible build. Refreshing inventory, packages
or performance observations is a separate explicit operation.

| Pass | Output | Mandatory check |
| --- | --- | --- |
| Parse and bind | Typed syntax tree with source spans | Names, fields, cardinalities and references |
| Detect | Evidence-backed component graph | Provenance, disagreements and ownership |
| Resolve | Pinned actions and rules | Version, complete rule coverage, permissions |
| Select | Scenario and obligation set | Event identity and trusted policy |
| Expand | Typed dependency graph | Cycle, output and expansion checks |
| Transform | Candidate graphs with rewrite log | Preservation of checks and effects |
| Plan per profile | Timings, placements and bounds | Resource feasibility and backend limits |
| Lower | Native jobs, support files and source map | Behavior of triggers, gates and contexts |
| Verify | Delivery manifest and diagnostics | Reverse mapping, verdict equivalence and deterministic output |

Candidate shard counts are finite alternatives during expansion. Freeze the
chosen graph before issuing jobs. An unsupported lowering can cause replanning
with new explicit constraints. Exhaustion produces an error for that target.

## Logical graph

The following records are required in the internal model. Storage layout is an
implementation choice. Individual scheduling examples use the smaller
[schedule projection](schemas/schedule.schema.json).

| Record | Minimum information |
| --- | --- |
| Project | Source digest, component roots, dependency edges and their evidence |
| Run | Scenario, event, source revision, policy digest, profile, lock and history identities |
| Obligation | Stable ID, scope, required flag, rules, acceptance test and source span |
| Instance | Parent obligation, cell, shard, command or adapter, inputs, outputs, effect, trust and resource requests |
| Edge | Producer, consumer, predicate, optional artifact and declaration or rewrite origin |
| Placement | Instance, pool, planned interval, reservations, exclusive locks |
| Mapping | Logical instances to provider jobs, native context names and report paths |
| Evidence | Attempt, inputs, tool digest, result, findings and artifact digests |
| Decision | Candidate, transformation, satisfied conditions, rejected alternatives and reason |

Canonical digest inputs use UTF-8 JSON with sorted ASCII object keys, no insignificant
whitespace, integer numbers and minimal JSON escaping. Sort sets by canonical bytes.
Keep array order for ordered semantics. Hash the resulting bytes with SHA-256.
Represent binary inputs by digest. Exclude timestamps and execution IDs from
reproducible output. Select a deterministic tie break and search budget for
reproducible mode. A wall-clock-limited solver must lock its chosen plan or
declare its output non-reproducible.

## Change impact

[Change selection](11-impact.md) defines depth, granularity and policy widening.
A detector supplies components, files read, generated files, build dependencies
and uncertain edges. For `affected` start from all modified, added, deleted
and both sides of renamed paths against the scenario base. Map changes to
owners and traverse reverse dependency edges to a fixed point. Include shared
lockfiles, generators, configuration and policy in the input model. Keep the
obligations required for every change by policy.

An unavailable merge base, unknown ownership, uncertain global input or stale
detector result widens scope to all potentially affected components. Without a
sound upper bound use the whole project. Report every exclusion with a provenance
path. Detector confidence alone cannot justify dropping a required check.

## Optimization rules

A rewrite MUST preserve required coverage, observable verdicts, trust domains,
artifact identity, failure isolation and effect ordering. Compare both success
and failure traces. Each applied rule records its evidence and source mapping.

| Candidate | Proof obligation |
| --- | --- |
| Remove an edge | Remaining paths imply the same predicate on every outcome |
| Share a build | Inputs, toolchain, trust, platform, isolation and output semantics are equivalent |
| Fuse jobs | Preserve per-job verdicts, cleanup, timeout, cancellation and authorization boundaries |
| [Split tests](12-test-compiler.md) | Partitions cover the manifest exactly once and respect fixtures and resource locks |
| Reorder | No data, side effect, capacity or required reporting order is violated |
| Substitute a tool | Every required rule and output contract remains covered |
| Reuse results | An authorized producer and unexpired matching evidence exist |
| Reduce a matrix | A policy-defined equivalence proves the removed cells redundant |

A path through completion edges cannot replace a success edge. A cached directory
does not by itself prove a test passed. Treat arbitrary commands as opaque and
effectful for optimization unless a trusted contract narrows their behavior.

## Emission and drift

Stage files in a temporary directory, validate them and publish the target set
atomically. Refuse paths outside the output root and collisions with unmanaged
files. Include generated file digests, source mappings, backend versions,
assumptions and required external settings in the manifest. A drift check
compares regenerated bytes against this manifest without rewriting the checkout.

A multi-target request is atomic by default. An explicit partial export MUST
return a nonzero result if any requested target failed and identify incomplete
targets. It cannot mark the entire deployment ready.

[Next · scheduling](04-scheduling.md)
