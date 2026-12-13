# 07 · Provider profiles and portability

The [target catalog](targets.json) lists 94 proposed integrations, including
runner, build, deployment and migration adapters. The entries describe review
scope. No entry currently asserts working provider support.

## Capability negotiation

A target is a provider family plus an installation profile. Record provider
and runner versions, enabled features, plugin inventory, labels, job and
matrix limits, workflow byte limits, isolation, trust, billing, quotas and
external settings. Record the evidence source, observation time and expiry.
A static configuration can supply offline facts subject to the same validity policy.

For each required semantic operation classify the mapping as follows.

| Mapping | Permitted action |
| --- | --- |
| Native | Emit the provider feature covered by the profile |
| Emulated | Emit an equivalent graph or helper and include its cost and identity |
| External | Require a documented, independently verified installation setting |
| Unsupported | Produce a diagnostic naming the operation and affected source |
| Unknown | Request evidence or reject the target when the feature is required |

Use independent records for event selection, cancellation, result aggregation,
output transfer, cross-run locks, identity, approvals, retries and cleanup.
Report an exact count or verified upper bound for expanded jobs and file sizes.
A workaround is valid only if observable semantics and trust are preserved.
A disabled unsupported optional optimization may revert to the unoptimized plan.

## Initial backends

### GitHub Actions

Emit workflows in `.github/workflows/`. Lower job predicates and dependencies
explicitly. Under `collect` disable automatic cancellation on generated matrix
groups. [Matrix concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations)
bounds that group. A run-wide cap spanning multiple matrices needs a separate
proof, such as a graph divided into bounded waves. Include any extra waits in
the estimate. A stable final check must inspect required results even when a
predecessor failed or was skipped. Exercise the merge queue event independently
from review events. Pin reusable workflow implementations by immutable revision.
Verify the actual signer identity before moving a signing step into shared code.

### GitLab CI/CD

Emit `.gitlab-ci.yml` and optional project-owned includes. Use [needs](https://docs.gitlab.com/ci/yaml/needs/)
to start independent chains early. Represent strict barriers explicitly when
such edges bypass stage defaults. Ensure the correct producing instances supply
the expected artifacts. A [resource group](https://docs.gitlab.com/ci/resource_groups/)
is a candidate for an exclusive deployment lock. Test lock scope, concurrent
pipelines and child-pipeline interactions before claiming equivalence.

### Jenkins

Generate a Declarative `Jenkinsfile` where representable. Model the controller,
agent labels, physical nodes and [executor slots](https://www.jenkins.io/doc/book/managing/nodes/)
separately. A machine with four executors can still be limited by its memory.
Avoid holding a parent executor while waiting for child allocations. Check plugin
versions and multibranch event settings during preflight.

The [Declarative grammar](https://www.jenkins.io/doc/book/pipeline/syntax/)
restricts nested parallel and matrix structures. Flatten a bounded product into
branches, split it into waves, or require a separately approved implementation.
Under `collect` preserve each branch result even if the pipeline must continue.
If using [catchError](https://www.jenkins.io/doc/pipeline/steps/workflow-basic-steps/),
test interruption handling and the final build result. Never interpret a caught
failure as successful completion of the obligation.

### Forgejo Actions

Emit `.forgejo/workflows/` files. Check runner images, action origins, expression
support, event payloads, token grants and identity handling against the exact
installation. Follow the [Forgejo differences guide](https://forgejo.org/docs/latest/user/actions/github-actions/).
Test a local-only action mirror and an external contribution with restricted grants.

### Gitea Actions

Emit `.gitea/workflows/` files. Resolve action locations and supported keys
using the instance and runner profile. Validate external and built-in action
references separately. Use the [Gitea comparison](https://docs.gitea.com/usage/actions/comparison/)
as an investigation checklist. An accepted but ignored key cannot enforce a limit.
Test that the limit holds under load or require another mechanism.

### Local execution

Run only explicitly admitted jobs. Supply an isolated working tree per instance,
a local pool, verified inputs and an artifact store. Shell, Docker and Podman
profiles declare their isolation separately. Local simulation may show a
publication step. Actual privileged effects require the same approval, identity
and destination checks as remote execution.

## Broader coverage

| Category | Examples | First compatibility question |
| --- | --- | --- |
| CI platforms | Azure Pipelines, Bitbucket Pipelines, CircleCI, Buildkite, TeamCity, Bamboo, Harness | Which graph, retry and condition semantics survive rendering? |
| Self-hosted | Woodpecker, Drone, Concourse, GoCD, Zuul, SourceHut | How are agents, environments and repository events configured? |
| Cloud and Kubernetes | Tekton, Argo Workflows, CodeBuild, CodePipeline, Google Cloud Build | Which controller enforces concurrency and identity? |
| Mobile and specialized | Bitrise, Codemagic, Xcode Cloud, Nix systems | Which devices, signing keys and immutable environments are required? |
| Additional approaches | [Depot CI](https://depot.dev/products/ci), [Dagger Cloud Checks](https://devel.docs.dagger.io/cloud-checks/), [TeamCity YAML](https://www.jetbrains.com/help/teamcity/cloud/teamcity-cli-managing-pipelines.html) | Is the output a workflow, a module or an API request? |
| Runners | Blacksmith, Namespace, WarpBuild, RunsOn, hosted agents | Which jobs can be placed here and at what cost? |
| Builds and delivery | Bazel, Nx, BuildKit, Flux, Argo CD, deployment services | Which part of the graph is delegated and how is completion verified? |

### Renvoy bridge

A renderer MAY generate a pinned Renvoy input after planning, negotiate
[provider capabilities](https://github.com/amitpatole/renvoy/blob/v0.1.0/docs/providers.md)
and validate each generated target. Record the renderer digest and generated
intermediate file. Compare the native graph to the frozen plan before accepting
the result. Fall back to a dedicated backend or report a gap where Renvoy cannot
preserve semantics. A successful render alone provides no execution evidence.

## Adding a backend

Declare the profile and versions, provide a minimal sample, expected generated
files, negative fixtures and a sandbox project. Run the [conformance suite](10-conformance.md)
against the real provider. Mark each capability separately as proposed,
rendered, validated or exercised. Re-evaluate the evidence after relevant
provider, plugin or runner changes. An import-only adapter cannot claim export support.

[Next · interfaces](08-interfaces.md)
