# 01 · Language reference

A project declares one pipeline per `Pipeline.ci`. A workspace MAY select another
entry point explicitly. Source is UTF-8. Line endings may be LF or CRLF.
Paths are relative to the repository root and use forward slashes.

## Lexical contract

The [Lark grammar](pipeline.lark) defines the token stream and syntax. Whitespace
separates adjacent words. A `#` outside a string starts a comment through end of line.
Identifiers match `[a-z][a-z0-9_]*`. Strings use JSON escapes and MUST decode to
Unicode scalar values without NUL. Integers range from 0 to 9007199254740991.
Floats, negative values, implicit interpolation and evaluation of host code are excluded.
Arrays are ordered, homogeneous and allow one trailing comma.

A document consists of `pipeline "name" { ... }` with nonempty name. Blocks take
a kind and identifier. Fields use `key = value`. A value is a quoted string,
integer, symbol or array. Symbols denote enumerators or a declared identifier
where specified. Boolean values are `true` and `false`. No implicit conversions
are allowed. A repeated field, repeated sibling of the same kind and name,
unknown key or unknown enumerator is a diagnostic. Job names are scoped to a
stage. Forward references are allowed after symbol collection.

## Root declarations

All fields below are optional unless marked required. Unspecified lists are empty.
Block order matters for stages, sequential jobs and declared priority lists.

| Block or field | Cardinality | Meaning |
| --- | --- | --- |
| `version` | 1 | String `"0.1"` |
| `pool id` | 1 or more | Named execution capacity |
| `scenario id` | 1 or more | One distinct event per scenario in core |
| `detector id` | 0 or more | Required `use` string naming a locked detector |
| `binding id` | 0 or more | Choice of implementation for a capability |
| `stage id` | 1 or more | Ordered group containing at least one job |

`pool` requires positive integer `slots`. Optional positive `cpu_millis` and
`memory_mib` are aggregate limits across the pool. A profile may provide tighter
limits. Optional `labels` is a list of strings that each eligible worker must satisfy
in full. A missing resource dimension is unverified. If a job requests it,
the selected profile MUST supply an enforceable bound.

### Scenarios

| Key | Type and allowed values | Default |
| --- | --- | --- |
| `event` | `pull_request`, `merge_queue`, `push`, `release`, `schedule`, `manual`, `local` | required |
| `goal` | `fastest`, `cheapest`, `feedback`, `balanced` | `fastest` |
| `horizon_s` | positive feedback horizon in seconds | 120 |
| `failure` | `collect`, `stop` or `cancel` | `collect` |
| `scope` | `full`, `changed` or `affected` | `full` |
| `granularity` | `file` or `component` for selective scopes only | `component` when selective |
| `depth` | Positive integer or `transitive` for `affected` only | `transitive` when affected |
| `trusted` | requires verified protected context | `false` |
| `max_parallel` | positive run-wide concurrency limit | sum of pool slots |
| `deadline_s` | positive modeled completion limit | unbounded |
| `budget_micros` | positive cost limit in profile currency millionths | unbounded |

See [change selection](11-impact.md) for override precedence and protected gates.
Trust is supplied by the host. A source declaration can require trust but cannot grant it.
Each event selects exactly one scenario. An unmatched event is out of scope.
A missing event mapping on a selected backend is an error.

A `binding` requires a unique capability string `use`, an ordered, nonempty string
list `providers`, a nonempty string list `rules` and `strategy` from `first`,
`cover` or `shadow`. See [adapter resolution](05-adapters.md).
A capability without a source binding MUST resolve to one pinned implementation
in the lock. A detector cannot introduce bindings.

### Stages and jobs

Stage `mode` is `dependency` by default. Alternatives are `strict`, `sequential`
and `finally`. Optional `scenarios` is a nonempty array of scenario identifiers
that restricts applicability. Omission selects all scenarios. An optional positive
`max_parallel` caps concurrent instances within the stage.

| Job field | Type and behavior |
| --- | --- |
| `run` or `use` | Exactly one. Nonempty string array of process arguments with nonempty executable, or nonempty capability string |
| `pool` | Pool identifier. Required if more than one exists |
| `needs` | Unique strings of the form `stage.job` referencing success dependencies |
| `after` | Unique `stage.job` references that require terminal completion |
| `inputs` | String patterns identifying file reads. Default is the entire checkout |
| `produces` | Unique single-component output directory names |
| `consumes` | Unique `stage.job/output` strings. Each adds a success edge |
| `required` | Boolean, default true for ordinary jobs and false for cleanup |
| `scenarios` | Nonempty subset of the enclosing stage selection. Default inherits |
| `effect` | `work`, `sign`, `publish` or `deploy`. Default `work` |
| `approval` | Nonempty name of a protected approval policy |
| `lock` | Nonempty exclusive resource name in the project namespace |
| `cpu_millis`, `memory_mib` | Positive per-instance reservations, otherwise profile defaults |
| `timeout_s` | Positive per-attempt limit. Otherwise a finite profile default is required |
| `retries` | Additional infrastructure attempts from 0 through 5. Default 0 |
| `test_plan` | `native`, `partition` or `verified` for a [test adapter](12-test-compiler.md). Omit to keep the adapter default |
| `shards` | Positive count or `auto`. Default 1 |
| `max_shards` | Positive upper bound required with `auto` and forbidden otherwise |
| `matrix id` | Child block with a nonempty list of distinct nonempty strings in `values` |

The scheduler MUST reject sharding unless the selected adapter supplies a
partition contract. Raw commands receive matrix values as `PIPERC_AXIS_<UPPERCASE_ID>`
environment variables. There is no shell expansion. Artifact directories are
relative to the producing workspace. Consumers receive a read-only tree under
`.piperc/inputs/<stage>/<job>/<instance-key>/<output>`. Host-reserved names and
path collisions after target normalization are errors.

## Composition and isolation

A lock snapshot maps capability names to exact versions, content digests,
configuration digests and approved grants. It also pins the runner profile and
toolchain. The root and lock together are the compilation input. The examples
are source fixtures and require environment-specific locks for real execution.

Reusable modules, named parameter schemas, conditional expressions and custom
event types are extension proposals. A module implementation must resolve a
finite, acyclic import graph and qualify exported IDs before expansion.
Parameters carry explicit types and defaults. Untrusted event text remains data.
Any extension that cannot be represented in core MUST require a named profile.
A conforming core parser rejects unsupported syntax with its source location.

[Next · execution](02-execution.md)
