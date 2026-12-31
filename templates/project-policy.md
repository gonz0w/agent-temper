# Project policy

This file records settled project decisions. Replace every placeholder during
onboarding. An unanswered required decision blocks dependent work. Do not infer
permission from a blank field.

## Start here

| Decision | Recorded answer |
| --- | --- |
| Project purpose and boundaries | {{PURPOSE_AND_NON_GOALS}} |
| Policy owner and authorized decision makers | {{POLICY_OWNER}} |
| Agent Temper source and immutable revision | {{SOURCE_URL_AND_COMMIT}} |
| Local framework bundle and adoption record | {{FRAMEWORK_PATH}}/SOURCE.md |
| Selected tool and practice profiles | {{PROFILE_PATHS_AND_APPLICABILITY_OR_NONE}} |
| Local extensions and label/default mappings | {{CANONICAL_PATHS_AND_MAPPINGS_OR_NONE}} |
| Product and architecture references | {{CONTRACT_DOCUMENT_PATHS}} |
| Policy change procedure | {{WHO_APPROVES_AND_HOW_DECISIONS_ARE_RECORDED}} |
| Sole live work tracker | {{TRACKER_AND_LOCATION}} |
| Current exceptions | [Exceptions and changes](#exceptions-and-changes) |

Start with the current work item and discussion. Use the
[method reading paths]({{FRAMEWORK_PATH}}/docs/reference/workflow.md#find-the-guidance-for-your-next-step)
and the local routes below. Replace each route with the exact path and section
if this project keeps the rule in a selected module.

| Before this action | Local route |
| --- | --- |
| Select, resume, or change work | [Work and verification](#work-and-verification), the selected tracker rules, and [tracker action authority](#agent-authority) |
| Investigate, design, edit, or write documentation | [Technical constraints](#technical-constraints), applicable contracts, [work and verification](#work-and-verification), and [agent authority](#agent-authority) |
| Run checks, review, or integrate | [Work and verification](#work-and-verification) and [agent authority](#agent-authority) |
| Release, operate, or clean up | [Agent authority](#agent-authority), applicable procedures and [technical constraints](#technical-constraints) |

Apply the pinned method and explicitly selected profiles together with this policy.
A copied profile is not selected merely because its file exists. Record extension
source identities, compatibility, verification, and change authority here or in a
linked local record. Project choices fill decisions delegated by the method.
Resolve contradictions with the owner before dependent work. Record a deliberate scoped exception when
departing from an adopted requirement; never invent an undocumented override.

## Compose the policy deliberately

Keep small rules inline. For larger concerns, link selected modules from the
answer tables above; do not maintain a second selection list here. Each module
owns its rule text and records scope, source identity, owner, dependencies,
compatibility and change authority. Record its action trigger and required
prerequisite sections. Keep required local module references usable offline.

State requirements, defaults and delegated choices explicitly. Give referenced
rules stable IDs. Record approved supersession by ID/source and scope; file order
or a newer module never silently overrides a requirement. Label historical
exceptions and list only currently active allowances below. A tool can report
structure; a reviewer still checks meaning, authority and conflicts.

Use the
[composition reference]({{FRAMEWORK_PATH}}/docs/reference/extensions.md#route-selected-rules-by-action)
for selected modules and reading applicability. Adopt any additional policy
templates through the recorded change process.

## Technical constraints

| Decision | Recorded answer |
| --- | --- |
| Implementation languages, toolchains and coding conventions | {{LANGUAGES_VERSIONS_AND_VERSION_SOURCE}} |
| Supported platforms and compatibility | {{PLATFORMS_AND_SUPPORT_BOUNDARIES}} |
| Dependency and new-language approval | {{DEPENDENCY_AND_STACK_POLICY}} |
| Architecture, security, privacy, and resource limits | {{LIMITS_AND_CANONICAL_REFERENCES}} |
| Generated output, evidence, downloads and caches | {{LOCATIONS_STORAGE_BOUNDS_RETENTION_TRIGGERS_HOLDS_AND_OWNERS_OR_JUSTIFIED_NOT_APPLICABLE}} |
| Public contribution and licensing rules | {{LICENSE_AND_CONTRIBUTION_RULES}} |

## Work and verification

| Decision | Recorded answer |
| --- | --- |
| Priority, readiness, ownership, and dependency rules | {{RULES_OR_PROFILE_REFERENCE}} |
| Milestone prioritization and discovery disposition authority | {{AUTHORIZED_DECISION_MAKER_AND_REPLANNING_OR_EMERGENCY_RULES}} |
| Delivery batches and work-in-progress control | {{BATCH_BOUNDARIES_LEAD_AND_WIP_LIMIT_OR_JUSTIFIED_WORKFLOW_DEFAULT}} |
| Milestone completion conditions | {{CAPABILITY_GATES_OR_WHEN_MILESTONES_APPLY}} |
| Behavior specification and test-first requirements | {{VERIFICATION_POLICY_AND_EXCEPTION_PROCESS}} |
| Required checks by change type | {{CHECK_COMMAND_MAP_OR_PATH}} |
| Development checkpoints and delivery-gate cadence | {{COHERENT_SLICES_FOCUSED_CHECKS_DELIVERY_GATES_AND_INVALIDATION_RULES}} |
| Real-system or manual validation triggers | {{TRIGGERS_AND_REQUIRED_EVIDENCE}} |
| Investigation, verification and retry limits | {{STANDING_ATTEMPT_LIMITS_OR_WORK_ITEM_DECISION_RULE_AND_REPLAN_AUTHORITY}} |
| Documentation structure and writing style | {{DOCUMENTATION_POLICY}} |
| Definition of completion | {{ACCEPTANCE_REVIEW_AND_DELIVERY_CONDITIONS}} |

Link the project's existing formatter, lint rules and a representative
implementation with its tests. Record only conventions that need explanation,
such as error handling, resource ownership or permitted dependencies between
components. For a new project, state the initial convention until an example exists.

Document executable local commands for setup, focused verification, formatting,
linting, static analysis, tests, build, and documentation validation where they
apply. State why a category does not apply. Record required environment and
external dependencies. Identify which commands CI runs and what cannot run
locally; do not promise local and CI equivalence without checking it.

Where relevant, link a short repository map from the architecture references.
Record maintenance triggers and delegated actions, and link release, recovery,
support, and incident procedures for shipped software. Keep each current pass or
release's scope and evidence in its work item. Product investigations and later
outcome evaluations identify their owner, decision criteria, and trigger there;
this policy records the durable research and data-access authority.

When selecting model routing, record the role configuration paths, model/effort
mapping, unavailable-model fallbacks, resource limits, and change authority here
or in a linked local rule. Keep model configuration outside the pinned framework
bundle. Record runtime verification and evaluation evidence in the adoption work
item; a model choice never changes the authority table below. Omit this guidance
when the project does not use model routing.

Use the [artifact lifecycle]({{FRAMEWORK_PATH}}/docs/reference/artifact-lifecycle.md#register-and-close-resources)
before substantial allocation and at handoff, including after interruption.
Set finite limits and cleanup or review triggers by resource class. Then
identify canonical retained copies and any active, release, evidence or recovery
holds. Reuse existing work records for actual candidates and results. Limits do
not authorize deletion or sharing; record cleanup and recovery authority below.
For test output, record the cycle window, any exception to the default of three
per suite, platform and architecture, and which runners enforce it. Identify
untested paths and where to verify cleanup and hold handling.

## Agent authority

Specify **allowed**, **ask first**, or **prohibited**, with conditions. A tool's
technical access does not itself authorize an action.

Where useful, authorize a complete bounded outcome once, including routine
corrections, check cadence, effort limits and recovery. Reuse that recorded
authority within its scope; ask again for a new boundary, conflict or exhausted
limit, rather than each already-covered step. Existing permissions and required
gates still apply. Do not turn a consumer's local restriction into a universal
permission rule for unrelated projects.

| Action | Decision and conditions |
| --- | --- |
| Routine design, code, tests, and documentation within accepted scope | {{IMPLEMENTATION_AUTHORITY}} |
| Create or change work items and milestones | {{TRACKER_AUTHORITY}} |
| Commit, push, and open reviews | {{SOURCE_AND_REVIEW_AUTHORITY}} |
| Required reviewers and independent review triggers | {{REVIEW_REQUIREMENTS}} |
| Integrate or merge accepted changes | {{INTEGRATION_AUTHORITY}} |
| Publish releases and packages | {{RELEASE_AUTHORITY}} |
| Deploy or operate production and external services | {{OPERATIONS_AUTHORITY}} |
| Cleanup, cache eviction, worktree and version-control maintenance | {{PERMITTED_SCOPE_RECOVERY_CHECKS_AND_APPROVAL_BOUNDARIES}} |
| Destructive actions, secrets, spending, and external communication | {{SENSITIVE_ACTION_AUTHORITY}} |

## Exceptions and changes

{{ACTIVE_EXCEPTIONS_OR_NONE}}

Each exception identifies the requirement, narrow scope, reason, approver,
alternative safeguard, and review or expiry condition. Record policy changes in
version control with their rationale and authorizing decision. Keep live work
status in the tracker; this policy is not an execution log.
