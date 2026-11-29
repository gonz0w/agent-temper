# Example: Test an inventory report from source to release

This fictional walkthrough uses the [Quay policy](project-policy.md) and its
[inventory report issue](work-item.md). The commands and results below describe
planned checks for Quay. This walkthrough records no execution.

The operator runs `quay report inventory.json`. Items appear in name order, an
empty list prints `No items.`, and invalid input exits with status 2, a diagnostic
on standard error, and no partial report. The issue owns that acceptance. The
table shows where to gather evidence for it.

| Stage | Check and expected result | Why run it here? |
| --- | --- | --- |
| Before implementation | Add focused CLI regressions for reversed item order, empty input, and invalid records. Run the report tests from the checkout with `.venv/bin/python -m unittest tests.test_report`. On the old source, the valid report case should fail because the command is missing. Inspect that failure. A broken fixture or interpreter does not establish the missing behavior. | A quick run establishes that a meaningful assertion detects the missing command. A rejection case that already passes because the old CLI rejects unknown commands does not count as a failing reproduction. |
| At the development checkpoint | Run the same focused tests after implementing the report. Expect sorted `name: quantity` lines and a final newline, the exact empty message, and the specified exit status and streams for invalid input. For a record validation case, put a valid item before the invalid one to check for partial output. | This gives fast feedback on the whole command contract. Keep malformed-input variants together in these tests, where failures are easy to diagnose. |
| In required CI | Run Quay's full behavior suite, source checks, and documentation checks on the assembled candidate on Linux and macOS. Expect the report tests and existing help and invalid-command tests to pass. During review, use the issue's synthetic example to check that the documented invocation and output agree. | CI runs the existing report tests on the assembled candidate under both supported environments and checks neighboring behavior such as command dispatch. Reuse the same assertions without maintaining a second set of tests. |
| Before release | In a clean directory, unpack the exact source archive proposed for distribution and follow its documented setup. Save `[{"name":"Wrench","quantity":2},{"name":"Bolt","quantity":1}]` as `inventory.json`. Run `quay report inventory.json` with the entry point from the unpacked archive. Expect exit 0 and `Bolt: 1` followed by `Wrench: 2`, each on its own line. Record the archive identity, environment, and result in the release work item. | The smoke check exercises what the operator will receive. It can catch a missing entry point or source file even when every test passed in the checkout. It repeats one representative assertion at a different boundary. |

Run the focused report tests during development and let the required CI suite
cover the broader source result. The release smoke check can use one successful
report because the archive adds no separate input validation path. Keep the
invalid-input matrix in the report suite. If a packaging change introduces a
wrapper that can alter error output or exit status, add a representative rejected
input to the release check to exercise that wrapper.

Record actual results against the checked revision or archive. If a required CI
environment is unavailable, the focused run cannot satisfy that gate. If the
archive smoke check fails, hold publication and recheck the corrected candidate.
Separate review and publication authority follow the project's existing policy.

Use the [verification reference](../docs/reference/verification.md) to choose
checks for other changes and the [release guide](../docs/how-to/release-software.md)
to plan checks for other distribution paths.
