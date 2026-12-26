"""Fictional suite. No external commands, inputs, retained stores or VM images."""
import json
from pathlib import Path
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import retention


def main():
    policy = dict(keep=3, budget_bytes=8_000_000, peak_bytes=500_000, reserve_bytes=1_000_000)
    with tempfile.TemporaryDirectory() as temp:
        store = Path(temp).resolve() / 'demo'
        retention.create(store, policy)
        for number in range(10):
            def check(log, scratch):
                scratch.write(b'temporary fixture')
                log.write(bytes([number]) * 131072)
                if number == 8:
                    raise KeyboardInterrupt
                return 1 if number == 0 else 0

            try:
                retention.run(store, check, suite='parser', platform='fictionOS',
                              arch='arm64' if number < 9 else 'amd64', policy=policy,
                              source=f'fixture-{number}', command='synthetic parser check')
            except KeyboardInterrupt:
                if number != 8:
                    raise

        preview = retention.inspect(store)
        # Only this disposable demonstration owns all ten generated logs.
        result = retention.retire(store, preview['plan'])
        final = retention.inspect(store)
        print(json.dumps(dict(reports=len(final['reports']), held=len(final['held']),
                              retired=len(result['retired']), remaining=len(list(store.glob('*.log'))),
                              before_bytes=result['before_bytes'], after_bytes=result['after_bytes'],
                              free_bytes=result['free_bytes'])))


if __name__ == '__main__':
    main()
