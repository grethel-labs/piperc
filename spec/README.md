# piperc specification · draft 0.1

This draft defines how a pipeline declaration becomes a set of obligations, an
execution graph, a schedule and native provider files. **Status is design only.**
The example checker covers a documented subset of the contracts.

## Reading guide

| Chapter | Decision it defines |
| --- | --- |
| [01 · Language](01-language.md) | How source files parse, type-check and compose |
| [02 · Execution](02-execution.md) | Which jobs run, wait, fail or block a release |
| [03 · Compiler](03-compiler.md) | How detection, normalization, optimization and lowering preserve meaning |
| [04 · Scheduling](04-scheduling.md) | Which plan is preferable and what an optimality claim means |
| [05 · Adapters](05-adapters.md) | How to extend discovery, tools, services and backends |
| [06 · Trust and artifacts](06-trust.md) | Which data, results, approvals and releases may cross boundaries |
| [07 · Target profiles](07-targets.md) | What each platform must demonstrate and where extensions fit |
| [08 · Interfaces](08-interfaces.md) | How the CLI, API, MCP, editor and optional coordinator interact |
| [09 · Operational scenarios](09-scenarios.md) | How the model works for monorepos, incidents, migrations and releases |
| [10 · Conformance](10-conformance.md) | Which observable outcomes must be tested |
| [11 · Change selection](11-impact.md) | How breadth, dependency depth and policy determine the required work |
| [12 · Test compiler](12-test-compiler.md) | Which test patterns can be transformed and how to prove a legal partition |

## Scope and vocabulary

**MUST** and **MUST NOT** state requirements for the applicable profile.
**SHOULD** permits a documented exception with its impact. **MAY** denotes a choice.
Examples, performance numbers and implementation suggestions are informative.
The grammar governs syntax. Schemas govern the shape of the illustrative interchange
records. The chapters govern cross-record constraints and meaning. A conflict is a
draft defect. Implementations MUST report the conflict before relying on an ambiguous rule.

| Term | Meaning |
| --- | --- |
| Obligation | A required outcome with a stable logical ID and an acceptance rule |
| Scenario | Event-specific selection of work, budget, trust requirements and objective |
| Stage | Named group with explicit ordering semantics |
| Job | Independently observable unit of work in the source |
| Instance | One expansion of a job for a matrix cell and shard |
| Attempt | One physical execution of an instance |
| Slot | Capacity for one concurrently running instance within a pool |
| Profile | Versioned facts and limits for one provider installation or runner pool |
| Gate | Decision based on the complete required set and its evidence |
| Adapter | A versioned component that contributes facts, actions or translations |

### Profiles and versioning

Core includes explicit jobs, finite graphs, gates and deterministic planning.
Detection, remote services, elastic coordination, imports and release automation
are opt-in extensions. A compiler MUST reject an unsupported requested extension.
A local-only installation MUST be able to validate a fully locked core pipeline offline.

Source, graph, adapter protocol and target profiles carry independent versions.
For this draft a consumer MUST understand the exact requested version. Later minor
versions may add optional features. A change to default scheduling, trust,
gate semantics or the meaning of an existing declaration needs explicit migration.
An extension cannot redefine a core field. Unknown required features fail before emission.

### Review material

- [Executable syntax grammar](pipeline.lark) and [full example](examples/product.ci)
- [Adapter descriptor](schemas/adapter.schema.json) and [fixture](fixtures/adapter.json)
- [Schedule format](schemas/schedule.schema.json) and [two reference plans](fixtures/schedules.json)
- [Negative examples](fixtures/invalid.json) and [review checks](../tools/check_spec.py)

A suggested implementation is a Rust workspace with separate front end, graph,
planner, runtime and backend crates. The language and interchange contracts are
independent of the implementation language.
