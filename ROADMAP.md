# Roadmap

A developer should spend less time waiting, rerunning builds and discovering
one failure per push. A team should know which change helped and what it cost.
An existing repository should be able to start with a read-only report.

## First milestones

1. **Locate the delay.** Separate time spent waiting for capacity, preparing
   environments, compiling, testing, transferring artifacts and reporting results.
   Start with the [local timing report](tools/ci_timing.py) and the
   [OpsTend sample](studies/opstend.md). Add dependency edges and attempt history
   before attributing causes across arbitrary workflows.
2. **Improve the slowest required path.** For the first sample, compare browser
   partitions on the same revisions. Include runner startup and duplicated setup.
   Keep the simplest plan that improves elapsed time within the runner budget.
3. **Reduce repeated work.** Measure setup repeated across jobs, cache misses,
   duplicated builds, obsolete runs and identical work across PR and merge.
   Require verified inputs, isolation and policy approval for any reuse.
4. **Reduce the number of feedback cycles.** Measure time to useful failures,
   independent findings in the first two minutes, flaky retries and wasted work.
   Preserve real failures and continue independent checks where useful.
5. **Make adoption incremental.** Offer an explained, reviewable change to an
   existing pipeline. Measure again, show regressions and keep rollback simple.
   Validate across repositories and providers before generalizing a rule.

## How to decide what to build

Rank problems by frequency and time developers actually wait. Track runner
consumption separately. A job that overlaps a longer job may be a cost target
without affecting merge time. Look at slow outliers as well as typical runs.
For each experiment record its hypothesis, affected checks, baseline, matched
candidate, uncertainty and rollback conditions. Account for cancelled and
failed runs. Reject a speedup that drops required evidence or masks a failure.

Try a native workflow adjustment before introducing a new runtime dependency.
Use the proposed test compiler, solver or a tool replacement when measurements
show a remaining bottleneck and an equivalence check is available. The language
and integration catalog are options for delivering improvements. No migration
to a new language is required to use the timing report.

## Engineering acceptance criteria

These are capabilities to draw on as experiments justify them.

| Milestone | Evidence needed |
| --- | --- |
| Language and graph | A Rust CLI parses the examples, reports spans for every negative case and emits stable normalized graphs from locked inputs. |
| Local execution | Isolated workspaces, declared artifacts and resource limits work on real machines. A deliberately broken build blocks all dependent tests and publication. |
| Change selection | Compare file and component closures against full runs. Exercise deletions, renames, generated inputs and missing graph evidence. |
| Test compiler | Normalize two real test frameworks. Prove a restricted table rewrite, keep stateful cases together and compare passing and failing traces in shadow runs. |
| Scheduling | Compare a deterministic baseline to an exact solver on small graphs. Publish bounds, measured latency, cost and early diagnoses including regressions. |
| Native targets | Run the same fixture suite on GitHub Actions, GitLab CI/CD, Jenkins, Forgejo Actions and Gitea Actions separately. Publish versioned capability records. |
| Adapter ecosystem | Two independent detectors, two interchangeable tools and one remote service pass the same contract tests and a denied-permission test. |
| Release and promotion | Demonstrate verification, explicit approval and replay protection using disposable artifacts and an isolated registry. |
| Portability | Accept additional backends against the same tests. Exercise migration of real pipelines with opaque regions preserved. |
| Operations | Validate offline mode, concurrent teams, fairness, remote execution, CLI/API parity, editor support and MCP authorization. |

A provider moves through proposed, rendered, validated and exercised independently for each capability.
A release decision requires compatible profiles for the selected target versions. No dates are implied.
