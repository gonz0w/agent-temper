<p align="center">
  <img src="docs/assets/temper.png" width="148" alt="A bright-eyed robot with an anvil for a chin and a flame on its helmet">
</p>

# Agent Temper

**Give your coding agent a clear job. Get back a change you can review.**

Agent Temper is a Markdown playbook for working with coding agents. You record
project decisions once, agree on what each change should do, and ask the agent
to show how it checked the result. The next session can pick up where the last
one stopped.

[**Try the walkthrough**](docs/tutorials/first-issue.md) · [Read the method](METHOD.md) · [Adopt Temper](docs/how-to/adopt.md) · [Browse the docs](docs/README.md)

## One typo, one small fix

You type `parcel inspect reciepts.csv`. The file is called `receipts.csv`.
Parcel gives you a stack trace. You already know how to spell *most* of the word.

In this fictional example, you ask an agent to “improve errors.” What would
you accept? A friendlier message? A spelling suggestion? A search of your disk?

With Temper, you settle that question in the issue before the agent starts.

| What goes in the issue | What the reviewer can check |
| --- | --- |
| Tell me which file is missing. | One line on standard error names `reciepts.csv`. No stack trace. |
| Keep scripts working. | A missing file returns exit code `2` with empty standard output. Valid files still work as before. |
| Leave the filename to me. | The change adds no file search or automatic recovery. |

```mermaid
flowchart LR
    A["Agree on the fix"] --> B["Reproduce the bug"]
    B --> C["Change the diagnostic"]
    C --> D["Check both paths"]
    D --> E["Review the evidence"]
```

Now imagine the session ends just after the test catches the bug. The next
agent finds the failing command, revision and next step in the issue. It can
fix the message, check both missing and valid files, and show the reviewer
what changed. Nobody needs to excavate Tuesday’s chat.

[Follow Parcel from the bug report to review →](docs/tutorials/first-issue.md)

## Bring Temper to your project

The core works with your language, tracker and agent. There’s nothing to install.
Your project keeps control of permissions, merges and releases.

- **Starting fresh?** Use the [onboarding questions](templates/onboarding.md) to
  decide what an agent can do alone, then [adopt the method](docs/how-to/adopt.md).
- **Already have a workflow?** [Map your existing rules](docs/how-to/retrofit.md)
  before adding anything. Pick only the [templates](templates/README.md) you need.
- **Want to see the moving parts?** Compare a [project policy](examples/project-policy.md)
  with a [work item](examples/work-item.md). One survives the next hundred fixes.
  The other ends with this one.

**Draft for evaluation.** Cross-project effectiveness remains unproven.
Until a release is published, pin an exact reviewed commit. Adoption grants
no new permissions. See [issues](https://github.com/gonz0w/agent-temper/issues)
and [milestones](https://github.com/gonz0w/agent-temper/milestones) for current work.

## Validate a checkout

From the repository root, use Python 3.11 or later to run the offline checks.

```sh
python3 tools/verify.py
```

Exit code `0` means the checker tests and document checks passed. No packages,
network or Git metadata are required. See [coverage and limits](tools/README.md).

[Contributing](CONTRIBUTING.md) · [Project policy](PROJECT.md) · [Security](SECURITY.md) · [Sources](docs/explanation/sources.md) · [BSD-3-Clause](LICENSE)
