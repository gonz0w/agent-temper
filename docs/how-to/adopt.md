# Adopt Agent Temper

Use this guide to establish the method for one project. The result is a local,
offline-readable copy of a reviewed upstream revision, an approved project
policy, and a short agent entry point.

Adoption changes how the project defines and delivers work. It does not choose
the project's language, replace its product contracts, or grant new integration
or release authority.

Think of the next agent arriving with an empty chat. Can it find the rules,
the project’s decisions and the job it should pick up?

```mermaid
flowchart TD
    A["Agent entry point"] --> B["Pinned method"]
    A --> C["Project policy"]
    A --> D["Work tracker"]
    C --> E["Selected profiles and local rules"]
    D --> F["Current issue and discussion"]
```

The entry point directs the agent to the reviewed method, local policy and
tracker. Policy identifies which extra rules apply. The issue and its
discussion tell the agent where to resume.

## Before you start

Before editing, record the scope, applicable gates, and authority using the
[adoption preflight](preflight-adoption.md). Keep that record in the owning issue.

Obtain authorization to adopt the method. Create a bounded adoption work item in
the project's current tracker. For an existing project, first follow the
inventory and policy steps in [Retrofit an existing project](retrofit.md).

Select a reviewed Agent Temper source revision. Until a release is published,
use an exact reviewed commit; do not assume a version tag exists. A branch name,
moving tag, or “latest” is not an immutable pin. If a release is selected later,
record its underlying immutable source identity as well as its release name.

The core is independent of version control. The example below retrieves a
revision from this Git-hosted repository. A project that uses another version
control system can import the same files and record the same source identity
and checksums in its own system.

## 1. Resolve project decisions

### Choose how much to write

Start with existing decisions. Link each one from the action it governs.
The following arrangements are examples. All require a reviewed pin, clear
authority, applicable checks and a usable route through the local rules.

| Project | Where the answers can live |
| --- | --- |
| Small | Keep the tracker, constraints, check commands and permissions in a short project policy. See the [fictional CLI](../../examples/project-policy.md). |
| Standard | Link existing contribution, design and delivery rules. Add a [short map](../../templates/repository-map.md) only where the route from a feature to its checks is hard to find. |
| Complex | Link separate rules where components have different owners, executors or risks. Show which prerequisites apply to each action, as in the [fictional game](../../examples/windows-game/PROJECT.md#start-here). |

Try one ready item. Can a new agent find the owning code, a working example,
its focused check and the required delivery gates? If the project already
answers a question, keep its answer in one place. If merge authority is missing,
resolve it before merging. Continue any independently authorized work.

### Fill the gaps

Work through the [onboarding questions](../../templates/onboarding.md) with the
authorized decision maker. Existing clear, approved policy can supply answers.
Ask about missing or contradictory decisions before work depends on them.

Record the answers in `PROJECT.md`, using the
[project-policy template](../../templates/project-policy.md). Include the work
tracker, languages, supported platforms, checks, review requirements, and agent
authority for integration and release. Before substantial generated output, resolve
[artifact locations, storage bounds, retention and cleanup authority](../reference/artifact-lifecycle.md).
For test runners, select the [cycle window](../reference/artifact-lifecycle.md#keep-recent-test-cycles)
or justify a different limit. Identify each entry point that enforces the rule
and where to find its failure and recovery tests.
Record who may change each policy and
how a change becomes effective.

Select only the profiles and local extensions the project needs. Follow the
[composition rules](../reference/extensions.md): record their applicability,
source identity, dependencies/conflicts, verification, and change authority. Keep
short rules in project policy; use the [extension template](../../templates/extension.md)
only when a separate record helps. Record a complete equivalent state mapping if
the project uses different labels from a selected tracker profile.

For optional Codex model routing, use [Configure Codex](configure-codex.md) alongside
this procedure. It adds local role configuration and runtime checks after the
bundle and entry points below; copying the profile alone does not activate routing.

For optional interface guidance, use the [UI and UX profile](../../extensions/ui-ux.md).
It is distributed separately from the core bundle. Existing adopters can add it
through the same selection and review process.

1. Select a reviewed Temper revision containing the profile. Retain the profile
   and its license outside `.agent-temper/` at a path approved by the project.
   Record the upstream revision, source path, and SHA-256 for the retained files
   in the project's existing extension record.
2. Link the retained profile from the applicable action in project policy. State
   which surfaces it covers and how it applies alongside the design system and
   existing review and verification rules.
3. Compare the retained files with the reviewed immutable source. Walk one
   affected issue through the policy link to its acceptance, rendered evidence,
   and separate review. Use the existing adoption work item to record the result.

Keep the distinction between an unresolved decision and a decision that
delegates routine choices to agents. Once accepted, these answers persist
across agents and sessions. An upstream update does not change them.

For a larger policy, use [Compose project policy](compose-policy.md) to keep a
short entry point and selected modules. A small project can keep answers inline.
Review a concrete check/delivery map; framework adoption alone does not create or
qualify a CI/CD pipeline.

## 2. Copy and identify the upstream bundle

Keep upstream files under `.agent-temper/` with their original paths:

```text
.agent-temper/
  LICENSE
  METHOD.md
  SOURCE.md
  SHA256SUMS
  docs/reference/
  profiles/
```

`METHOD.md`, `docs/reference/`, `profiles/`, and `LICENSE` are the upstream
bundle. `SOURCE.md` and `SHA256SUMS` are local provenance records. The bundle's
internal relative links remain usable offline. Only profiles explicitly selected
in project policy apply; importing the whole directory does not activate them all.
Links to external sources still need network access.

For this optional shell example, you need Git, `tar`, and either `shasum` or
`sha256sum`. No new runtime package is required. Start in the consumer project's
root. Set and export `AGENT_TEMPER_SOURCE` to the source checkout directory and
`AGENT_TEMPER_REVISION` to the full reviewed commit ID. The destination
`.agent-temper` must not already exist.

```sh
sh <<'SH'
set -eu
: "${AGENT_TEMPER_SOURCE:?Set the Agent Temper source checkout directory}"
: "${AGENT_TEMPER_REVISION:?Set the full reviewed commit ID}"
test ! -e .agent-temper
revision=$(git -C "$AGENT_TEMPER_SOURCE" rev-parse --verify \
  "$AGENT_TEMPER_REVISION^{commit}")
test "$revision" = "$AGENT_TEMPER_REVISION"
if command -v shasum >/dev/null 2>&1; then
  hash_file() { shasum -a 256 "$1"; }
elif command -v sha256sum >/dev/null 2>&1; then
  hash_file() { sha256sum "$1"; }
else
  printf '%s\n' 'Install or use an approved SHA-256 tool first.' >&2
  exit 1
fi
archive=$(mktemp)
trap 'rm -f "$archive"' 0
git -C "$AGENT_TEMPER_SOURCE" archive --format=tar --output="$archive" \
  "$revision" METHOD.md docs/reference profiles LICENSE
mkdir .agent-temper
tar -xf "$archive" -C .agent-temper
(
  cd .agent-temper
  find METHOD.md docs/reference profiles LICENSE -type f -print |
    LC_ALL=C sort |
    while IFS= read -r path; do hash_file "$path"; done > SHA256SUMS
  printf '# Agent Temper source\n\nRepository: https://github.com/gonz0w/agent-temper\n\nRevision: `%s`\n\nSource: https://github.com/gonz0w/agent-temper/tree/%s\n\nManifest: `SHA256SUMS` (SHA-256 per upstream file).\n' \
    "$revision" "$revision" > SOURCE.md
)
SH
```

Expected result: `.agent-temper/SOURCE.md` identifies the reviewed source, and
`SHA256SUMS` lists every copied upstream file. The copy comes from the committed
revision, so uncommitted changes in the source checkout are excluded. Review
the diff and manifest before accepting them. Checksums detect byte changes;
they do not by themselves establish that a source is trustworthy.

If the command fails after creating `.agent-temper`, inspect the partial copy
before retrying. Do not overwrite an existing adoption with this procedure;
use [Update Agent Temper](update.md).

## 3. Add local entry points

Use the templates from the same selected revision as prompts. A short policy
can combine related answers under the applicable action headings. Keep the
startup section and verify all links after combining sections. Copy
`templates/project-policy.md` to `PROJECT.md` and `templates/AGENTS.md` to
`AGENTS.md` only when those destination files do not exist. For existing files,
edit their content through the approved transition instead of overwriting them.

For a new project, this command extracts the two templates from the pinned
source rather than the source checkout's working files:

```sh
sh <<'SH'
set -eu
: "${AGENT_TEMPER_SOURCE:?Set the Agent Temper source checkout directory}"
: "${AGENT_TEMPER_REVISION:?Set the full reviewed commit ID}"
test ! -e PROJECT.md
test ! -e AGENTS.md
git -C "$AGENT_TEMPER_SOURCE" show \
  "$AGENT_TEMPER_REVISION:templates/project-policy.md" > PROJECT.md
git -C "$AGENT_TEMPER_SOURCE" show \
  "$AGENT_TEMPER_REVISION:templates/AGENTS.md" > AGENTS.md
SH
```

Replace all template placeholders. Link the method entry section, project
startup section, selected tracker rules, and adoption record from the agent
entry point. Point the tracker rules link at the local procedure when the project
has no selected tracker profile. In project policy, route each work step to the
exact local rule
and applicable exceptions. Record selected dependencies without requiring
unrelated policy modules at startup. Add a short README link to project policy.
Retain only the templates the project actually uses.

Keep project extensions outside `.agent-temper/`. An exception must name the
upstream rule, the replacement, its scope, reason, approving authority, and any
expiry or review condition. A conflict is not resolved by whichever document
the agent happens to read first. Use the precedence and decision rules in
[the method](../../METHOD.md).

## 4. Verify and accept adoption

From `.agent-temper`, run `shasum -a 256 -c SHA256SUMS`, or
`sha256sum -c SHA256SUMS` when using that tool. Each listed upstream file should
report `OK`. Review the file list too: a checksum check alone does not detect an
extra file. Confirm that no unexpected policy was added inside the bundle.

Follow the local agent entry point with network access unavailable. Check the
startup and action links, including local selected prerequisites and active
exceptions. Use a locally available sample work item to walk from acceptance
through checks, review, and integration authority. Include a fresh handoff or
resumption and a case with missing or conflicting guidance. Confirm that state
mappings preserve their meanings and every required rule is reachable before
the governed action. Check live tracker access separately when needed.

Record the revision, manifest review, checks, resolved decisions, and any
limitations in the adoption work item. Integrate using the project's approved
process. The resulting source revision is the project's adopted authority;
future upstream changes require an explicit update. Record useful findings in the
adoption item and use the [feedback route](../reference/extensions.md#feed-useful-findings-back)
for a justified upstream proposal.
