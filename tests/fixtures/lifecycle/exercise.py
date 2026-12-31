"""Fictional assertions run by test_lifecycle_projects in a temporary checkout."""
from pathlib import Path
import shutil
import tempfile
import tomllib

import fictional
import hygiene
import retention


def exercise():
    profile = Path('profile.txt').read_text()
    policy = tomllib.loads(Path('retention.toml').read_text())
    assert policy.pop('runner') == 'fictional.py'
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        logs = root / 'logs'
        retention.create(logs, policy)
        assert fictional.run(root, policy, profile, 'capacity', policy['budget_bytes']) == 'refused'
        assert retention.inspect(logs)['reports'] == []
        cases = [('failure', 'failed', 7), ('cancel', 'interrupted', None),
                 ('lost', 'unknown', None)]
        cases += [(str(i), 'passed', 0) for i in range(policy['keep'] + 1)]
        for case, outcome, code in cases:
            result, measured = fictional.run(root, policy, profile, case, policy['peak_bytes'])
            assert (result.outcome, result.exit_code) == (outcome, code)
            assert measured.keys() == {'free_change_bytes', 'allocation_change_bytes'}
        plan = retention.inspect(logs)
        assert len(retention.retire(logs, plan['plan'])['retired']) == 1
        final = retention.inspect(logs)
        assert len(final['reports']) == len(cases) - 1  # Lost producer never ran the check.
        assert len(final['held']) == 2
        assert {p.read_text() for p in logs.glob('*.log')} >= {'failure', 'cancel'}
        assert list(root.iterdir()) == [logs]


def inventory():
    if shutil.which('git'):
        return hygiene.inspect('.', 'trunk', protected=set())
    return {path: path.read_bytes() for path in Path('.').rglob('*') if path.is_file()}


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('checks need assertions')
    original = inventory()
    exercise()
    assert inventory() == original
    print(Path('profile.txt').read_text(), 'verified')
