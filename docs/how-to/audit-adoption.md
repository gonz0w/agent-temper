# Audit an adoption without changing it

Use the optional offline auditor to compare one retained Agent Temper bundle with
a trusted local source copy and inspect explicitly selected Codex roles. It uses
Python 3.11+ and the standard library. It does not install, update, execute roles,
invoke Git or subprocesses, access the network, or write to either input.

Matching bytes alone cannot establish enforcement. If the project selected
rule mappings, also [compare the expected rules](check-policy.md#compare-selected-rules-during-adoption).
Check the actual local results and integration requirements separately.
An upstream update changes none of these controls automatically.

Imagine a fictional project whose copy matches the reviewed source exactly.
Its agent entry point still links to last year's instructions. The bytes can
match while the agent follows the wrong page. Check the
[active entry point](adopt.md#3-add-local-entry-points) separately.

## Prepare explicit inputs

First follow the [adoption preflight](preflight-adoption.md) in the owning issue.
Honor the consumer's execution policy: a read-only helper is not permission to run
Python on a prohibited host or replace a mandatory gate. This helper is optional,
outside the portable bundle and its checksum manifest.

Obtain `tools/audit_adoption.py` from a reviewed Temper source through your approved
source process. You can run it there or copy that single script to an approved
tools directory; it has no sibling-module dependency. Select a trusted source
export or clean checkout at the consumer's recorded full reviewed revision.
Prepare that copy through your existing authorized process, before the audit.
The auditor does not fetch, authenticate, or verify that checkout against Git.
A current upstream checkout at another revision is not the correct comparison.

Supply these inputs explicitly:

- `--consumer`: the consumer root containing `.agent-temper/`.
- `--source`: the local upstream source root containing the selected bundle files
  and, when comparing standard roles, their `templates/codex/agents/` files.
- `--revision`: the expected full 40-character lowercase hexadecimal revision.
  This compares a declaration, not a verified commit identity.
- `--role NAME`: repeat for each selected local role. Omit it for zero roles.
  Read the selection from approved policy yourself; the auditor never parses
  `PROJECT.md` or infers selection from files being present.

## Run the comparison

This fictional shell example runs from a parent directory containing `temper-source`
and `example-project`. Use your approved locations. It inspects one role only:

```sh
python3 -B temper-source/tools/audit_adoption.py \
  --consumer example-project \
  --source temper-source \
  --revision aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa \
  --role temper_product
```

The revision is synthetic; replace it with the reviewed source identity. Absolute
CLI paths also work from an unrelated working directory. Use physical directory
paths: inspected roots, parent directories and files must not be symlinks.
Parent components are retained for physical checking, including those before
`..`; traversal through real directories remains supported.
Keep inputs unchanged during the audit. No client or model needs to run.

Expected result for matching current synthetic inputs: exit 0, `errors: []`,
`bundle_files_compared: 10`, the declared revision, and one role observation with
`template_comparison: "matches"`. Omitting `--role` produces `roles: []` without
inspecting `.codex/`. These are example expectations, not a real consumer audit.

## Interpret the JSON report

The command prints one deterministic JSON object to stdout, with no absolute
input paths or document/instruction excerpts. Diagnostics use fixed locations,
codes and messages; malformed manifest entries include their line number.
Unexpected entry names are withheld. Selected role names and model/effort
identifiers are intentionally reported; review the report before publishing it.

| Field | Meaning |
| --- | --- |
| `schema_version` | Report format version, currently 1. |
| `errors` | Audit failures, sorted by relative location, line and code. Repair or explain the input under local authority, then audit again. No repair is performed. |
| `bundle_files_compared` | Number of upstream files whose bytes could be compared, not the number that matched. Inspect `errors` too. |
| `declared_revision` | Supported SOURCE declaration matching the supplied revision, or null. It does not authenticate the supplied source. |
| `roles` | Observed name/model/effort for each valid selected local role, template comparison, changed required field names and whether additional fields differ. No field values from descriptions/instructions or additional fields are shown. |
| `limits` | Comparison boundaries that remain in force even with no errors. |
| `source_authenticity`, `policy_conformance`, `runtime_routing` | Always `unverified`. Model access, product behavior and actual selection are not exercised. |

Exit 0 means all supported inspections succeeded, including intentional valid local
customizations. Exit 1 means an input/comparison error was reported. Exit 2 means
CLI arguments could not be parsed; argparse writes usage diagnostics to stderr.
Usage errors can echo user-supplied arguments, so keep that output private too.
A successful report never grants merge authority or satisfies unspecified gates.

Role names must start with an ASCII letter and contain at most 64 ASCII letters,
digits, underscores or hyphens. Select each name once, with at most 32 roles.
Each TOML must have nonempty string `name`, `description`, `developer_instructions`,
`model` and `model_reasoning_effort`; `name` must match the selected filename.
Model/effort identifiers are limited to 128 ASCII letters, digits, `.`, `_`, `:`,
`/` or `-`, starting with a letter or digit. This checks identifier shape, not
provider support or valid effort choices for that model.

`matches` means parsed TOML values match the same-name source template; formatting
and comments are ignored. `customized` reports differences without rejecting
local choices. `unavailable` means no template comparison was possible; for a
renamed local role with no same-name template, this alone is not an error. Missing
standard `temper_` templates, malformed templates and unsafe inspected paths are
errors. Deliberate renames need human comparison with the intended upstream role.
Unselected roles, `.codex/config.toml` and role permissions at runtime are not checked.

## Check retention evidence

Add `--retention-runner checks.py` to the fictional comparison above to select
one project-relative entry point. Use a physical path of simple file names.
Without this option the usual comparison has no retention result. With a
matching lifecycle document, the optional `retention` field distinguishes
three levels.

| Level | Evidence |
| --- | --- |
| `documented` | The lifecycle matches the pin. There is no root `retention.toml`. Check what the selected revision actually says. |
| `configured` | The [limits and runner path](retain-test-output.md#connect-a-runner) match the expected format and the selected file exists and is nonempty. |
| `enforced` | An independently supplied review attests to passing checks for these runner and policy bytes at this Temper pin. |

Before claiming enforcement, have a separate reviewer exercise the actual
entry point in a disposable environment. Check capacity refusal before work,
the window across groups, late holds, failure evidence, interruption and
scratch cleanup. Confirm the usual checks still run and their status survives.
Record recovery behavior, commands, identities, results and limits in the work
item. Keep the reviewed TOML record outside the consumer. Use exactly these
fields, replacing the fictional references and digest placeholders.

```toml
revision = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
reviewer = "fictional peer"
record = "fixture-42"
outcome = "passed"
policy_sha256 = "<lowercase SHA-256 of retention.toml>"
runner_sha256 = "<lowercase SHA-256 of checks.py>"
checks = ["capacity", "cleanup", "failure", "holds", "interruption", "window"]
```

Add `--retention-review "$REVIEW" --review-sha256 "$TRUSTED_DIGEST"` to the
same command. Obtain the review digest from the trusted approval record
independently of the file under inspection. Invalid or stale inputs produce
`unverified` and an error. Require the intended level explicitly in local
automation. An exit code of zero alone also permits lower levels.

The auditor cannot authenticate a reviewer, execute the checks or detect a
changed dependency, alternate invocation or bypass outside the selected files.
Revoke stale approvals and repeat the review after any such change. Check
each entry point separately. Overall policy conformance remains unverified.

## Check lifecycle evidence

Use this optional step for a runner that owns temporary resources. Keep one
external review record. Have a separate reviewer trace the actual launch path
and check the [resource contract](../reference/artifact-lifecycle.md#register-and-close-resources).
Link the commands, environment, results, holds and limits from the same work
item. Test refusal before acquisition, success, failure, cancellation, producer
loss and recovery twice. Verify the original outcomes, protected dependencies,
repository inventory and measured storage changes.

For the fictional runner above, add
`--lifecycle-input adapter.py --lifecycle-check tests/exercise.py` to the
retention comparison. Repeat each option for all relevant inputs and checks.
Extend the reviewed TOML as shown, then obtain its new trusted digest.

```toml
[lifecycle]
runner = "checks.py"
covered = ["registration", "stop", "recovery", "hygiene", "accounting"]
[lifecycle.inputs]
"adapter.py" = "<lowercase SHA-256 of adapter.py>"
[lifecycle.checks]
"tests/exercise.py" = "<lowercase SHA-256 of tests/exercise.py>"
```

Keep the coverage order shown. Select at least one input and one check.
Use distinct, nonempty files under the consumer root, up to 32 including the
runner and policy. Use simple path components starting with an ASCII letter,
digit or underscore. Only letters, digits, underscores, dots and hyphens can
follow. The auditor opens only paths you select for this comparison.

Require no errors and `lifecycle` equal to `reviewed`. Without a matching
record the result stays `unverified`. If you omit both options, use the
original retention record and expect no lifecycle field. A reviewer must
verify wiring and inputs outside this comparison separately. Repeat the
affected checks and review when the runner, configuration, checks, provider
or invocation changes. The auditor cannot confirm execution or completeness.

In the [fictional projects](../../tests/test_lifecycle_projects.py), both
`238c13e` and the current auditor accepted the same retention-only evidence.
With lifecycle comparison selected, that evidence was insufficient in all
three projects. The expanded records matched after these exercises.

| Fictional project | Additional behavior exercised |
| --- | --- |
| Library | Run checks with real temporary logs and scratch. Retain failure diagnostics and retire one eligible log. |
| Service | Stop a simulated container before releasing its scratch. Preserve the shared input. |
| Image | Reconcile a simulated orphan VM. Preserve the backing input and unknown resource. |

The fixtures use a fake provider and synthetic reviews. They establish no
live shutdown, durable recovery, execution speed or disk savings.

## File contract and limits

This version expects these upstream files, plus local `SOURCE.md` and
`SHA256SUMS`, with no additional bundle entries:

```text
LICENSE
METHOD.md
docs/reference/documentation.md
docs/reference/extensions.md
docs/reference/verification.md
docs/reference/workflow.md
profiles/codex.md
profiles/github.md
profiles/strict-test-first.md
```

The current bundle also requires `docs/reference/artifact-lifecycle.md` when
that guide is present in the trusted source or linked from its `METHOD.md`.
Historical pins without the guide retain their nine-file inventory.

The manifest must list each expected file once. It may additionally list `SOURCE.md`
once, supporting both documented provenance layouts. Each line contains a
64-digit hexadecimal SHA-256 digest, one space, then a space or `*`, then an exact
listed relative filename. Uppercase digests are accepted. Blank/comment lines,
unknown paths, self-hashing, duplicates, absolute paths and traversal are rejected.
The checker never opens a path supplied by the manifest: it reads only fixed names.
A matching manifest alone cannot conceal a modified bundle from the source-byte
comparison. Neither comparison establishes source trust.

`SOURCE.md` must contain exactly one `Repository:` field with
`https://github.com/gonz0w/agent-temper`, and one `Revision:` field matching
`--revision`. A field may have a leading `- ` and its value may be backtick-wrapped.
Other prose, including source links, is not interpreted. Older/custom provenance
layouts need a deliberate reviewed adaptation or manual check; do not rewrite
historical records merely to obtain a successful report.

Each inspected file is limited to 1 MiB. Each bundle directory is limited to 32
entries, and only the fixed bundle directories are descended. Unexpected directory
contents are not traversed. Symlinks, special files, unreadable inputs, malformed
UTF-8 metadata and TOML are rejected. Bundle/source payload bytes need not be text.
Source files outside the allowed bundle names and selected templates are not inventoried.

This is a bounded comparison helper, not a hardened hostile-filesystem sandbox.
It checks path components and regular-file types and uses no-follow opens where
available. It does not defend against concurrent changes to parent directories.
Access-time metadata may change due to normal file reads. Reports are observations,
not policy interpretation, signature validation, proof of a clean checkout, or
[actual routing verification](configure-codex.md#4-check-configuration-and-actual-routing).
Use the [update procedure](update.md) for reviewed changes after investigating drift.
