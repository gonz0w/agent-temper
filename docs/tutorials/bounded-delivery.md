# Finish a bounded delivery batch

This fictional reader exercise shows how small issues can share one integration
without absorbing every discovery. No implementation, test or platform campaign
described here has run. You need only a text viewer; do not open live issues from
the sample identities.

## 1. Select a capability and a batch

Imagine **Lantern**, a report tool. Its milestone is "Operators can export a
report and understand failures." The milestone also requires a later native
installation demonstration. Project policy permits source integration after
source checks and separate review; native qualification and release remain
separate gates. The owner selects milestone priorities and delegates selection
of ready member issues and ordinary verification repairs to the integration lead.

The lead selects these fictional issues:

| Issue | Bounded acceptance |
| --- | --- |
| L-11: Write a report file | A valid input produces the specified report; an invalid input produces no output file. |
| L-12: Explain write failures | An unwritable destination produces the documented error and preserves existing data. |
| L-13: Document export use | Instructions explain the implemented command and its failure behavior. |

The owning work item records the batch: "Export a report with useful errors,"
L-11 through L-13, one integration lead, source checks and separate review.
Exclusions are caching, alternate formats, native qualification and release.
Member issues link to that record. The lead has one active batch, including
review; this limit does not prohibit other leads working on disjoint outcomes.

**Check:** Each issue has assessable acceptance. The batch is a coherent source
outcome rather than the whole milestone. Tests for each issue stay with that issue.

## 2. Decide what discoveries mean

During implementation, the lead records these fictional findings:

| Finding | Disposition |
| --- | --- |
| The new writer truncates an existing file on failure | Repair L-12: preservation is current acceptance. |
| The required serializer cannot represent the specified output value | Link prerequisite L-14 and mark dependent work blocked. The priority owner must select a separate prerequisite or authorize a bounded batch change. |
| Caching could make repeated exports faster | Search existing findings, then record L-15 in backlog for later milestone prioritization. Do not implement or benchmark it now. |

Try sorting those findings before you read the owner's decision. Caching
has a compelling argument (“while we're in here…”). Can Lantern meet the
export promise without it?

```mermaid
flowchart TD
    A{"Can Lantern meet acceptance without this work?"}
    A -->|Yes| B["L-15 · Record caching for later"]
    A -->|No| C{"Already in scope?"}
    C -->|Yes| D["L-12 · Fix the truncated file"]
    C -->|No| E["L-14 · Block dependent work"]
    E --> F["Ask the priority owner to decide"]
```

The priority owner selects L-14 into the batch, records why it is necessary and
updates membership, effort and affected checks before work proceeds. L-15 remains
unselected. If L-14 were a large independent capability, the owner could instead
sequence it separately while preserving the blocked batch and its current work.
Because blocked work still counts against WIP, that separate batch needs another
integration lead or an authorized, recorded adjustment to the original lead's
WIP limit. A dependency decision alone does not create extra capacity.

**Check:** Creating L-15 did not authorize it. A real blocker received a visible
decision rather than becoming an unrecorded expansion. Ordinary acceptance repairs
did not need a new issue or repeated owner permission.

## 3. Bound verification and handle failure

Suppose L-12 points to an old error formatter. Its test shows the right message,
but the existing file is empty. Follow the export call to the writer that opens
the destination. Leave that finding and the failing preservation case in L-12.
The next worker can confirm the call path and check who else uses the writer.

The work item references the project's check map. The planned attempt uses the
focused export/preservation regressions, documentation checks, required assembled
source checks and a separate reviewer. A routine check runs once, then the lead
inspects any failure. A costly native campaign is outside this source batch.

The fictional checkpoint is the complete export flow: writer, error handling and
instructions. Establish required RED expectations first, then implement related
parts across L-11 through L-13 before the focused regression/documentation checks.
Do not run an assembled suite or request a review after each file or issue. At the
completed source batch, run the applicable delivery gates and final review. A new
data-loss risk or a stricter project rule can require an earlier check.

Suppose the repair preserves the destination but also changes the documented
error text. Correct that unintended change and rerun the affected checks within
delegated authority. Once preservation and the original message are verified,
continue to the remaining batch gates without another formatter search.
If the required executor is unavailable, the lead records that block and continues
only independent authorized work. Repeated unexplained failure ends the attempt
with a checkpoint. It does not authorize retries, a new harness or weaker assertions.

A newly identified data-loss path can require broader relevant checks. The lead
records the coverage gap and revised effort under project authority before relying
on those checks. A limit is a reason to replan, never permission to skip a gate.

**Check:** Check selection can respond to evidence. Neither the initial plan nor
an exhausted budget allows the agent to ignore a relevant unmet requirement.

## 4. Refresh evidence after review or interruption

Lantern's check map identifies the inputs to each check. The batch record can
hold a few lines like these fictional examples.

| Event | Record in the batch |
| --- | --- |
| The reader corrects a typo in an explanation that tests and examples do not consume | Refresh the affected reader and documentation checks. Link the export regression result and explain that its inputs are unchanged. Obtain each required gate for the corrected candidate. |
| The serializer contract changes | Refresh writer and error-handling checks that depend on it. Return the changed contract and results to the reviewer. |
| Export assertions pass before the required job loses its connection | Keep the assertion result and the failed job conclusion. Confirm the prior work stopped and reconcile its effects. Rerun only that job on the same candidate if project policy permits, the allowance remains, and the integration system supports the rerun and accepts the other current gates. Confirm the new conclusion. |

Use the [evidence reuse procedure](../reference/verification.md#reuse-evidence-after-a-change)
to decide what to retain. Record an interrupted gate as unmet until the integration
system accepts a current result.

## 5. Review and finish

One fictional PR contains L-11 through L-14. Its description names the batch,
maps each issue's acceptance to actual evidence in a real implementation, links
L-15 as unselected later work, and states the native/release limits. The reviewer
checks the combined behavior, required evidence and boundary. Passing a focused
test alone is insufficient; satisfied integration acceptance is the stopping point.

Suppose a separate reviewer examined the export, error behavior and guide on
fictional candidate A. The lead uses the same review record to present B.

> Candidate B corrects the guide's explanation of an unwritable destination.
> The command and its test inputs match candidate A. See the correction and the
> fresh documentation check. The export regression result is carried from A.

The reviewer checks the new explanation against the command's behavior and
records which coverage still applies to B. If B instead changes the error
contract, include affected callers and refresh their checks and review. If the
only earlier review says “looks good” without a candidate or coverage, inspect
the full scope required by policy. Each path needs a review decision and the
required gates for the final candidate. [Review a correction](../reference/workflow.md#review-a-correction)

After required source checks and review pass, the lead integrates under policy
and closes only fully completed member issues. The milestone remains open for
its native demonstration. The lead does not add caching while waiting for review
or claim a healthy installed release from source evidence.

**Check:** Completion follows the previously recorded boundary. If native execution
were an integration requirement, the same source-only result would remain blocked.

### Check what the next issue costs

For a fictional [workflow comparison](../reference/verification.md#compare-agent-workflows),
give each approach its own completed export and the same follow-up issue.
The issue replaces the generic destination error with a message that names
the destination. Update that expectation. Keep the check that an existing
file survives a failed export. A writer that truncates the file and then
names it in the error passes the new message check but fails the earlier promise.
Include the repair in the cost of the sequence.

At milestone review, use existing findings and corrections to identify repeated
work. Changing the message twice to meet two different requirements needs no
cleanup. If each change required repairing a second copy of the same error rule,
link those repairs in a finding for prioritization. Do not expand the delivered
batch. A defect that breaks current acceptance still needs a disposition under
the [workflow](../reference/workflow.md#coordinate-work-and-findings).

## 6. Apply the same method with another work system

A native factory can use objective and change IDs, immutable candidate compositions,
durable checkpoints and policy-authorized promotion instead of GitHub issues and
PRs. A local tracker can use its own work and review records. Each maps the same
batch, disposition, evidence and authority rules; no agent vendor or forge is required.

The same cadence works for a fictional onboarding guide: related issues cover
setup, recovery and examples in one usable document change. Develop those sections
together, check their shared links and procedure at a coherent checkpoint, then
obtain the required final reader review. Unit tests apply only if the deliverable
includes behavior that needs them; the tracker and agreed acceptance remain.

During adoption, inspect existing ownership, branches, batches and mandatory gates.
Record how unfinished work transitions without discarding it or silently renewing
attempts. Follow [Update an adopted method](../how-to/update.md). The
[workflow](../reference/workflow.md) and [verification reference](../reference/verification.md)
own the rules; this exercise adds no permissions or runtime qualification.
