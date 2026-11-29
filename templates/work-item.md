# {{DELIVERABLE_TITLE}}

For a small change, keep only outcome, scope, acceptance/check references and the
batch boundary. Remove unused sections; link standing policy instead of copying
it. This template is a starting point, not a required form for every issue.

## Outcome

{{WHO_NEEDS_WHAT_AND_OBSERVABLE_BENEFIT}}

## Discovery when needed

{{CURRENT_TASK_WORKAROUND_AND_EVIDENCE_OR_LINKED_DISCOVERY}}

{{ASSUMPTIONS_ALTERNATIVES_AND_BOUNDED_QUESTION}}

{{INVESTIGATION_LIMIT_DECISION_CRITERION_AND_AUTHORITY}}

Use this section when the need, solution, or benefit is uncertain. Set the
decision criterion before observing results; record contrary evidence and limits.
Remove this section for a clear fix or understood change. Research findings do
not themselves authorize implementation.

## Scope

{{INCLUDED_BEHAVIOR_AND_CONSTRAINTS}}

**Non-goals:** {{EXCLUDED_BEHAVIOR}}

## Acceptance and verification

| Acceptance condition | Verification and expected result |
| --- | --- |
| {{OBSERVABLE_CONDITION}} | {{TEST_OR_OTHER_CHECK_AND_EXPECTATION}} |

Include failure cases and compatibility requirements where relevant. Keep related
test cases in this work item; a checklist is not a reason to create many issues.
For a product increment, cover one complete user task from its starting situation
to a usable result, including necessary failure handling.

## Context and dependencies

- Start here: {{RELEVANT_SOURCE_PATHS_SYMBOLS_AND_CHECK_COMMAND_REFERENCES}}
- Governing contracts and step-specific policy: {{CURRENT_RULE_PATHS_SECTIONS_AND_DECISIONS}}
- Context to recheck on resumption or reassignment: {{RELEVANT_SOURCE_POLICY_AND_EVIDENCE_IDENTITIES}}
- Prerequisites: {{ACTUAL_BLOCKING_WORK_ITEMS_OR_NONE}}
- Capability milestone: {{MILESTONE_OR_NOT_APPLICABLE}}
- Ownership and priority: {{TRACKER_FIELDS_OR_RECORDED_VALUES}}
- Consequential permissions: {{POLICY_REFERENCE_OR_REQUIRED_DECISION}}

Keep this context scoped to the deliverable. Link canonical facts instead of
copying whole documents. Required project instructions and applicable policies
still govern; expand context when the changed contract or evidence needs it.

## Evidence to provide

{{REQUIRED_CHECKS_DELIVERABLES_AND_ANY_OPERATIONAL_ACCEPTANCE}}

## Delivery boundary and attempts

{{OWNING_BATCH_OR_REVIEW_REFERENCE_INCLUDED_ISSUES_OUTCOME_EXCLUSIONS_AND_LEAD}}

{{APPLICABLE_WIP_POLICY_CHECKS_EXECUTOR_ATTEMPT_LIMIT_AND_STOP_OR_REPLAN_RULE}}

For the owning batch, add a compact cadence when standing policy is insufficient:
next coherent implementation checkpoint and focused checks; assembled delivery
gates and review; inputs that invalidate reuse. Member issues link to this one
record. Several related issues may be implemented before that focused checkpoint;
required test-first reproduction and earlier risk checks still apply.

Keep the batch record in one owning work item or review; member issues link to
it. One issue can be the whole batch. Reference project policy for standing
limits. A routine focused check can use one run followed by failure inspection;
costly campaigns need a finite limit. An exhausted limit does not waive acceptance.
Link unrelated findings for later prioritization rather than adding them to this
assignment. Record the authority for any changed batch membership or acceptance.

Record the implementation approach, discoveries, actual verification, and
continuation in the discussion. Identify the checked source revision, exact
commands or manual procedure, outcomes, and limitations. Never claim an expected
result as observed. Keep secrets and private artifacts out of public evidence.

## Outcome evaluation when needed

{{BENEFIT_SIGNAL_PROCEDURE_BASELINE_AND_LIMITS}}

{{ACCOUNTABLE_OWNER_AND_DATE_OR_EVENT_TRIGGER}}

{{DECISION_TO_INFORM_AND_LINKED_FOLLOW_UP_IF_SEPARATE}}

Remove this section when later evaluation is unnecessary. Distinguish supported,
contradicted, inconclusive, and unavailable findings. State whether this evaluation
is part of current acceptance or separate work. If separate, link its owner and
trigger before closing completed implementation; do not silently move an unmet
acceptance condition into follow-up work.
