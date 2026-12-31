# Retain test output

Start with the [artifact lifecycle](../reference/artifact-lifecycle.md#keep-recent-test-cycles).
Use the project's existing runner when it can enforce the selected policy.
The optional [Python helper](../../tools/retention.py) handles one private store
of flat test logs. It never searches for old output, deduplicates media or
manages caches, virtual machines or Git.

## Try the fictional runner

Run `python3 -B examples/retention_demo.py` from the Temper root. The
[demo](../../examples/retention_demo.py) uses a disposable directory. Expect
10 reports, two holds, four retired logs and six remaining logs before teardown.
The first architecture keeps three recent passes, an older failure and an
interruption. The second keeps its only pass. Compare allocated bytes before
and after retirement. Available disk space can change for unrelated reasons.

**Why are six logs still there?** Count by architecture. The first keeps
three recent results plus two protected logs. The second keeps one. The
[worked retention table](../reference/artifact-lifecycle.md#keep-recent-test-cycles)
shows how an older failure can outlive a newer pass.

## Connect a runner

1. Confirm local authority for storage, cleanup, holds and recovery. Use Python
   3.11+ with `retention.py` beside `storage_guard.py` in an approved tools
   location. Use a local POSIX filesystem with directory locks and stable file
   identities. Only trusted, cooperating processes may access the store.
2. Select limits. The optional [adoption audit](audit-adoption.md#check-retention-evidence)
   reads `retention.toml` at the project root. This fictional example reserves
   capacity for scratch, logs and rewriting the compact report file.

   ```toml
   runner = "checks.py"
   keep = 3
   budget_bytes = 8000000
   peak_bytes = 500000
   reserve_bytes = 1000000
   ```

3. Load the table with `tomllib`. Check the runner path and remove that key
   from the table to obtain `limits`. Provision once with `retention.create(store,
   limits)`. Choose a new physical path under a private parent outside any
   checkout. Keep the store separate from shared or irreplaceable data.
4. Wrap one final suite result per group. Pass the same limits on every run.
   This fictional fragment assumes the approved tools are on the import path
   and the project supplies `store`, `limits`, `revision` and `check_parser`.

   ```python
   import retention

   result = retention.run(store, check_parser, policy=limits,
                          suite="parser", platform="fictionOS", arch="arm64",
                          source=revision, command="parser check")
   ```

The synchronous callback `check_parser(log, scratch)` writes to binary streams.
Finish all writers before returning. Write diagnostic evidence to `log` and
only disposable bytes to `scratch`. Keep secrets out of metadata and reports.
Return zero for pass, a positive status for failure or a negative signal status
for interruption. Translate shell cancellations explicitly. Exceptions propagate.
The helper closes scratch on exit and holds failed and interrupted logs.
Set `hold=True` for other protected runs. Preserve the original check result
and report any cleanup error as a separate blocking failure.

The helper checks the budget and free-space reserve before invoking the callback.
This estimate cannot cap an unbounded writer. Account separately for concurrent
jobs and external outputs. Monitor report growth and revise estimates before
the next run. Store access is serialized. Stop on lock contention.

## Preview and retire

Use the approved physical path in `STORE`. These commands leave the store intact.

```sh
python3 -B tools/retention.py inspect "$STORE"
python3 -B tools/retention.py preflight "$STORE"
python3 -B tools/retention.py retire "$STORE"
```

Compare `eligible` with the reports and project holds. Use
`retention.set_hold(store, cycle_id, True, reason)` to protect a retained log.
Only the authorized owner can decide to release it with `False` and a reason.
Preview again after any change. A plan digest identifies the reviewed state.
It grants no authority.

Only when local policy permits that exact removal, use the preview's `plan`
as `PLAN` in `python3 -B tools/retention.py retire "$STORE" --apply "$PLAN"`.
The helper checks the plan, file identities and eligible log digests before
removal. Record retired IDs, remaining holds and measured allocation. Keep
`cycles.json` for compact reports and decisions.

A crash can leave a partial write or interrupt a batch of removals. On drift,
unexpected files or missing data, isolate the store and preserve all remaining
evidence. Reconcile against the work record under local recovery authority.
Do not edit the ledger to bypass a refusal. If a fresh store is needed, account
for both stores and preserve the old window and holds during recovery.

## Close owned resources

Run `python3 -B tools/closeout.py` from the Temper root for a fictional index
build. The [optional example](../../tools/closeout.py) uses an in-memory adapter.
Expect a passing check, one retirement and a count falling from one resource to
zero. No host resource is selected.

Use the [resource contract](../reference/artifact-lifecycle.md#register-and-close-resources)
before the run. Map each registered key and generation to one stable provider
identity. Include the work item, run, owner and executor. Record limits, review
trigger, permitted operations and diagnostic destination in the same work record.
Use the [capacity check](check-storage.md#measure-an-owned-run) before acquisition.

1. Supply a trusted adapter for a bounded scope under exclusive custody. Its
   registration must survive interruption before acquisition. Record prior
   shared, persistent or external dependencies without creating or claiming them.
   Acquire only authorized resources. Never reuse an existing run identity.
2. Call `execute(adapter, run, items, check)`. The callback returns an integer
   exit status. It can call `retention.run` and return its exit code. Keep that
   log store outside scratch. Capture diagnostics even on failure. The adapter
   must durably record the outcome and verify evidence before allowing cleanup.
3. Inspect both the original result and `receipt.clean`. A failed check stays
   failed even after cleanup. A caught keyboard interruption has no invented
   exit code. Other exceptions propagate after finalization. Inspect the
   durable record, retained resources and unresolved holds before continuing.

The adapter must provide complete, current inventory including outside users.
Use authoritative absence only for a confirmed missing resource. Report an
unavailable observation or denied operation with `OSError` or `ValueError`.
Measure in a documented unit. Enforce permissions, locks, holds, ownership and
generation at the operation itself. Stop gracefully, then confirm the stopped
state before retiring disposable output. Hold uncertain results and dependencies.
If the provider cannot guarantee these conditions, use inspection only.
The fake models these boundaries in one process. It cannot prove real shutdown,
host locking or durable storage. Keep the project's existing log retention rules.

## Extend an existing runner

Start with one entry point. Keep the current policy and required checks.
Test the adapter in an isolated store before enabling any cleanup. Obtain
[lifecycle review](audit-adoption.md#check-lifecycle-evidence) for the exact
inputs and checks. Leave unsupported resources under manual review.

If the log window changes, use a separately approved migration that the
runner supports. A policy edit alone cannot migrate a bound store. Verify
compact reports, diagnostics, holds and rollback before switching. Keep the
old store intact if migration is unavailable. Repeat the review for the new
policy and runner together.
