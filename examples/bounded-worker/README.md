# Fictional worker

The worker allows one to three attempts per job. The budget check reads the
configured limit. It cannot establish how a running worker handles retries.

The fictional team requires rule `limits` in its verification policy. It maps
the check ID `budget` to the local command below. From the Temper root, run
both commands with Python 3.11 or later.

```sh
(
  result=0
  python3 -B tools/check_policy.py --root examples/bounded-worker \
    --manifest policy.toml --as-of 2030-01-01 \
    --expect-rule verification/limits=blocking:budget || result=1
  python3 -B examples/bounded-worker/verify.py || result=1
  exit "$result"
)
```

The first command compares the declaration with an independent expectation.
The second reads `worker.toml`. The group fails if either command fails.

Try each change separately in a disposable copy. Restore the original files
between trials.

| Change | Declaration | Local check |
| --- | --- | --- |
| Keep the supplied files | Pass | Pass |
| Change `blocking` to `automated` in `policy.toml` | Fail with `changed_rule` | Pass |
| Set `attempts = 4` | Pass | Fail with exit 1 |
| Remove `worker.toml` | Pass | Unavailable with exit 2 |

This example installs no merge protection. To enforce the policy, the project
must require both results for the proposed revision. Keep the expected mapping
and command selection under independent review. Confirm that a bad change and
a missing result each prevent integration. Keep all other required checks.
