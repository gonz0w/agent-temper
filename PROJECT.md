# Agent Temper project policy

This file records the decisions for **this repository**. It is not a mandatory
technology or permission policy for projects that adopt Agent Temper.

## Start here

This repository maintains the portable method and adoption kit. The owner,
`gonz0w`, decides milestone scope and policy changes. GitHub Issues own live work.
Start with the selected issue and its discussion. For tracker work use the
[GitHub profile](profiles/github.md). Use the
[method reading paths](docs/reference/workflow.md#find-the-guidance-for-your-next-step)
and these local rules before the affected action.

| Action | Local policy |
| --- | --- |
| Select, resume, investigate, or expand work | [Work selection](#work-selection) and [delegation and decision boundaries](#delegation-and-decision-boundaries) |
| Edit, run checks, review, or integrate | [Quality and support](#quality-and-support), [recorded decisions](#recorded-decisions), and [decision boundaries](#delegation-and-decision-boundaries) |
| Publish, deploy, change access, or spend | [Decision boundaries](#delegation-and-decision-boundaries) and [recorded decisions](#recorded-decisions) |
| Generate, retain, or remove artifacts | [Artifact retention](#artifact-retention) |
| Write public material or maintain repository policy | [Public information and maintenance](#public-information-and-maintenance) |
| Work on the advisory example or selected Codex routing | [Offline example](#optional-offline-examples) and [Codex advisory backend](#optional-codex-advisory-backend) |

Use only authority applicable to the selected issue and action. Check any active
exception in the governing local policy and its linked decision before relying
on it. Treat superseded decisions and consumed trial allowances as history.

## Purpose and scope

Provide a small portable method and adoption kit for agents developing software
that humans can use, understand, review, and maintain. The initial artifact is a
draft method, documentation, templates, and local validation. Consumer migration
and comparative pilots are later, separately scoped work. Do not claim measured
productivity improvements before those observations exist.

## Recorded decisions

Owner: `gonz0w`. On 2026-10-23 the owner confirmed public hosting, BSD-3-Clause,
integration after checks/review, owner approval for releases, and STE-informed
writing. The other choices below implement the authorized setup with a small
toolchain. These recorded choices persist until the authorized change process
replaces them; they are not all claimed as individual owner questionnaire answers.

| Area | Decision |
| --- | --- |
| Repository | Public `gonz0w/agent-temper`; separate from consumer repositories. |
| License | BSD-3-Clause for original code, prose, and templates; external sources retain their terms. |
| Work authority | GitHub Issues; one setup milestone and bounded executable issues. No local execution backlog or agent journal. |
| Source control | Git, default branch `main`, short-lived `codex/` branches, coherent descriptive commits; no mandatory Conventional Commits format. |
| Artifacts | Plain Markdown and optional consumer configuration templates; Python 3.11+ standard-library checks. No third-party packages or frontend/runtime stack. |
| Verification | `python3 tools/verify.py`; behavioral changes to checks use actual red/green regression tests; prose uses source/link/example/reader validation. |
| Review | A separate reviewer examines the final scope, evidence, and documents. An agent reviewer is permitted; review type and findings must be recorded. |
| Integration | Agents may merge an accepted issue after current required CI succeeds and review findings are resolved. Prefer squash merge for the bounded deliverable. |
| Release | Owner approval is required before publishing tags or releases. Initial setup does not authorize a release. |
| Deployment | No service or website deployment is in scope. Ask before introducing one. |
| Documentation | Reader-oriented structure with original STE-informed plain-English procedures. No formal ASD-STE100 compliance claim. |
| Standards adoption | This repository develops the method in METHOD.md. Consumers pin an immutable reviewed revision; upstream changes never silently change them. |

## Optional offline examples

On 2026-11-07 the owner selected the decision-assistance contract, deterministic
fake backend, tests and guidance as an optional Python standard-library example.
This bounded prototype may precede completion of external consumer migration
acceptance. It replaces the original after-migration sequencing only for that
offline increment. The live provider adapter and real-use evaluation remain
separately selected work under issue #15.

The example does not activate routing, inference, a service or a consumer profile.
It adds no dependency or core-method runtime. API calls, credential setup, local
model installation, spending, default changes and consumer rollout remain outside
this selection. Existing review, verification and integration authority applies.

## Optional Codex advisory backend

On 2026-11-07 the owner selected the existing Codex client for the live advisory
adapter and deferred local models. This replaces the earlier live-adapter deferral
for this bounded increment. Keep the core method and other projects tool-neutral.
No Platform API keys, direct paid API, local-model installation or persistent
client-default changes are selected.

The optional backend uses explicit per-invocation subscription opt-in, existing
ChatGPT sign-in and an owned context-only directory. Its isolated client invocation
ignores personal model/plugin configuration, disables command/image/web/app/plugin
and multi-agent tools, memory use/generation and automatic skill instructions, and
requests a read-only worker with no approvals. Existing
managed requirements, execpolicy rules and credentials remain with the client.
This exception applies to the advisory invocation only; repository checks, hooks
and contributor instructions remain required for development work.

Use the appropriate [Codex route defaults](profiles/codex.md) for bounded
assignments: workflow for routine inspection, implementer for code, reviewer for
separate examination, and analyst for difficult unresolved work. The advisory
backend defaults to Luna/medium. Select a stronger model explicitly when its
question warrants it, bind that choice in the request, and preserve the same gates.
Do not add a model call to a trivial lead decision or silently escalate/retry after
failure. This policy does not change the primary chat model or consumer roles.

The selected delivery includes at most three one-attempt fictional Luna functional
requests, each bounded to 60 seconds of work plus local cleanup, after separate
input/source review. This is ordinary confirmation of the owner-requested working
adapter, not a new comparative campaign or renewal of the stopped compaction trial.
Tests and the default demonstration remain offline. Report unavailable runtime
metadata and baseline costs; no savings claim follows from model choice alone.

## Work selection

The owner's 2026-11-07 direction selects generic economical delivery defaults:
related issue batches, coherent development checkpoints, required delivery gates,
milestone discipline and lower unnecessary coordination/context overhead. Keep
the method applicable to any future project. Consumer-specific integration and
infrastructure constraints remain local; promote only a portable lesson with a
meaningful benefit. This direction selects no new inference benchmark, mandatory
runtime, consumer rollout or release, and claims no measured savings.

For this repository, the owner selects milestone scope and priorities; the lead
may select ready issues and form a related delivery batch within that scope.
Each integration lead has one active batch by default, including its review or
blocked state. Record membership, exclusions and integration acceptance in an
owning issue or PR. Finish an accepted batch before adding optional work.
New discoveries remain proposed work until selected under this policy. Follow
the method's attempt limits; exhaustion never waives required verification.

Use the progress labels in the GitHub profile. `priority:p0` identifies an urgent
authorized blocker, `priority:p1` current milestone work, and `priority:p2` later
work. Prioritize existing active work and reviews, then unblocked ready issues in
the current owner-accepted milestone. If otherwise equivalent, choose the older
issue number. Ask about a material priority conflict rather than inventing urgency.

An agent may mark accepted scope ready when its outcome, acceptance, checks,
dependencies, and authority are explicit. A new feature proposal or deferred item
does not become authorized merely because an agent supplied those fields. The
owner selects new milestones and expands product scope. Agents reconcile existing
milestone completion against its recorded exit criteria.

The Markdown/Python implementation choices follow the owner's requested lightweight
setup and existing dependency-free checks. Adding a runtime, language, service,
mandatory dependency, or materially different license requires an owner decision.

## Delegation and decision boundaries

Agents may investigate, propose issues, implement accepted scope, improve wording,
add relevant tests, update affected docs, create review branches/PRs, and resolve
routine implementation choices. They may create marked disposable local fixtures
and remove only their own fixtures after use. Parallel agents must have explicit
ownership and one lead for integration.

Ask the owner before changing core product direction, publishing releases,
deploying services, spending money, modifying access/security settings after initial
setup, destructive data/history operations, or modifying other repositories.
Initial repository creation, CI/protection configuration, and setup integration
were explicitly authorized. Do not infer future authority from that bootstrap.

If a required policy is missing or conflicts with applicable instructions, record
the question in the issue and ask the owner. Continue only independent work until
answered. Save the answer here or in a linked scoped policy before dependent work.
An issue comment alone is not a silent permanent override. State the old decision,
replacement, reason, authority, and affected documents when changing policy.

## Quality and support

The local verifier is tested on available host Python and Linux CI. Other systems
can read the method without any runtime. We do not claim a complete Python/OS
compatibility matrix from those checks. CI runs with a read-only token and no
third-party action. Branch protection requires the `Verify` status and a PR.
The recorded separate review supplies content review; GitHub approval count is
zero because a single-owner agent workflow cannot provide a second account's
approval automatically. Never describe this as enforced independent human review.

Required verification failures cannot be waived by the implementing agent. Record
an unavailable check or known baseline defect and obtain an explicit decision if
it prevents acceptance. An exception cannot fabricate evidence or expose secrets.

## Artifact retention

Use the [artifact lifecycle](docs/reference/artifact-lifecycle.md). This repository
produces no native build images or release archives during ordinary verification.
Tests use owned temporary fixtures and remove them after use. Python bytecode
caches are rebuildable intermediates, not evidence. Do not create retained dated
copies or duplicate source archives for each check.

Keep compact source/command/result evidence in the owning issue or PR. Preserve
full diagnostics and inputs when review, reproduction or recovery needs them, in
an authorized location appropriate to their sensitivity. A substantial retained
artifact needs its owner, location, finite budget and cleanup/review trigger in
the work item before creation. Existing fixture-removal authority is unchanged;
preexisting artifacts, version-control maintenance and destructive cleanup keep
their existing approval boundaries. No automatic purge or consumer cleanup is
selected by these instructions.

## Public information and maintenance

Use synthetic examples and primary-source references. Do not copy private project
material into this repository. Keep credentials, personal paths, logs, and tool
transcripts out of commits. Preserve third-party attribution and do not redistribute
ASD-STE100 or its dictionary under this repository's license.

Maintain documentation with the behavior it explains. Update policy through the
normal issue/review process, with owner decisions where required. Use observed
confusion, defects, and review burden to decide which rules should change.

