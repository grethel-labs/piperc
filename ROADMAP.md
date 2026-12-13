# Roadmap

The repository starts with a draft specification. The milestones below are acceptance criteria for future work.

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
