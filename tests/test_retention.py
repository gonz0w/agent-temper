"""Fictional runners use fresh, private temporary stores only."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / 'tools'
sys.path.insert(0, str(TOOLS))
import retention as rt
sys.path.pop(0)

POLICY = dict(keep=3, budget_bytes=16_000_000, reserve_bytes=1024, peak_bytes=1_000_000)
GROUP = dict(suite='parser', platform='fictionOS', arch='arm64')
SOURCE = dict(source='fixture-v1', command='fictional-check')


class Retention(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.root = self.base / 'cycles'
        rt.create(self.root, POLICY)

    def cycle(self, code=0, **options):
        def execute(log, scratch):
            log.write(b'x' * 8192)
            scratch.write(b'disposable')
            self.scratch = scratch
            if isinstance(code, BaseException):
                raise code
            return code
        return rt.run(self.root, execute, **(GROUP | SOURCE | options))

    def test_per_group_by_completion_with_protected_failure(self):
        ids = [self.cycle(code)['id'] for code in (9, 0, 0, 0, 0)]
        for group in (dict(suite='reader'), dict(platform='other'), dict(arch='amd64')):
            self.cycle(**group)
        view = rt.inspect(self.root)
        self.assertEqual(view['eligible'], [ids[1]])
        self.assertEqual(view['held'], [ids[0]])
        self.assertEqual(len(list(self.root.glob('*.log'))), 8)
        result = rt.retire(self.root, view['plan'])
        self.assertEqual(result['retired'], [ids[1]])
        self.assertEqual(len(list(self.root.glob('*.log'))), 7)
        self.assertEqual(len(rt.inspect(self.root)['reports']), 8)
        self.assertLess(result['after_bytes'], result['before_bytes'])
        self.assertGreater(result['free_bytes'], 0)
        self.assertEqual(rt.inspect(self.root)['eligible'], [])

    def test_count_failures_but_never_age_out_a_hold(self):
        first = self.cycle()['id']
        held = self.cycle(hold=True)['id']
        self.cycle()
        self.cycle(2)
        rt.retire(self.root, rt.inspect(self.root)['plan'])
        self.assertFalse((self.root / (first + '.log')).exists())
        self.cycle()
        rt.retire(self.root, rt.inspect(self.root)['plan'])
        self.assertTrue((self.root / (held + '.log')).exists())

    def test_exception_and_interrupt_preserve_evidence_and_status(self):
        for _ in range(3):
            self.cycle()
        for exc in (KeyboardInterrupt(), RuntimeError('failed')):
            with self.assertRaises(type(exc)):
                self.cycle(exc)
            self.assertTrue(self.scratch.closed)
        view = rt.inspect(self.root)
        self.assertEqual(len(view['held']), 2)
        self.assertEqual(view['eligible'], [])
        self.assertEqual(view['reports'][-1]['result'], 'interrupted')
        self.assertEqual(self.cycle(17)['exit_code'], 17)
        self.assertTrue(self.scratch.closed)

    def test_no_overlap_or_unowned_input(self):
        with self.assertRaises(BlockingIOError):
            rt.run(self.root, lambda *_: self.cycle(), **GROUP, **SOURCE)
        for name in ('active.qcow2', 'shared.iso', '.git', 'orphan.log'):
            path = self.root / name
            path.write_bytes(b'keep')
            with self.assertRaises(ValueError):
                rt.inspect(self.root)
            self.assertEqual(path.read_bytes(), b'keep')
            path.unlink()

    def test_budget_refusal_precedes_runner(self):
        other = self.base / 'small'
        rt.create(other, POLICY | dict(budget_bytes=1, peak_bytes=1))
        with self.assertRaisesRegex(ValueError, 'budget'):
            rt.run(other, lambda *_: self.fail('runner started'), **GROUP, **SOURCE)
        self.assertEqual(rt.inspect(other)['reports'], [])
        for bad in (0, -1, True, 3.0):
            with self.assertRaises(ValueError):
                rt.create(self.base / 'bad', POLICY | dict(keep=bad))

    def test_stale_plan_and_changed_payload_stop_before_first_unlink(self):
        ids = [self.cycle()['id'] for _ in range(4)]
        plan = rt.inspect(self.root)['plan']
        self.cycle()
        with self.assertRaises(ValueError):
            rt.retire(self.root, plan)
        view = rt.inspect(self.root)
        changed = self.root / (ids[1] + '.log')
        changed.write_bytes(b'y' * 8192)
        with self.assertRaises(ValueError):
            rt.retire(self.root, view['plan'])
        self.assertTrue((self.root / (ids[0] + '.log')).exists())
        self.assertEqual(changed.read_bytes(), b'y' * 8192)

    def test_new_hold_invalidates_plan_and_requires_recorded_release(self):
        first = self.cycle()['id']
        for _ in range(3):
            self.cycle()
        plan = rt.inspect(self.root)['plan']
        rt.set_hold(self.root, first, True, 'review requested')
        with self.assertRaises(ValueError):
            rt.retire(self.root, plan)
        self.assertEqual(rt.inspect(self.root)['eligible'], [])
        with self.assertRaises(ValueError):
            rt.set_hold(self.root, first, False, ' ')
        rt.set_hold(self.root, first, False, 'review complete')
        view = rt.inspect(self.root)
        self.assertEqual(view['eligible'], [first])
        self.assertNotEqual(view['plan'], plan)
        rt.retire(self.root, view['plan'])
        with self.assertRaises(ValueError):
            rt.set_hold(self.root, first, True, 'gone')

    def test_killed_process_does_not_displace_completed_cycles(self):
        first = self.cycle()['id']
        self.cycle()
        self.cycle()
        self.cycle(-15)
        rt.retire(self.root, rt.inspect(self.root)['plan'])
        view = rt.inspect(self.root)
        self.assertEqual(view['reports'][-1]['result'], 'interrupted')
        self.assertFalse(view['reports'][0]['retired'])
        self.assertTrue((self.root / (first + '.log')).exists())

    def test_damaged_ledger_and_crash_leftovers_block_retirement(self):
        for _ in range(4):
            self.cycle()
        plan = rt.inspect(self.root)['plan']
        pending = self.root / 'pending'
        pending.write_bytes(b'partial')
        with self.assertRaises(ValueError):
            rt.retire(self.root, plan)
        pending.unlink()
        ledger = self.root / 'cycles.json'
        ledger.write_bytes(ledger.read_bytes().replace(b'parser', b'edited'))
        with self.assertRaises(ValueError):
            rt.retire(self.root, plan)
        self.assertEqual(len(list(self.root.glob('*.log'))), 4)

    def test_partial_retirement_blocks_reuse_and_preserves_remaining_evidence(self):
        for _ in range(5):
            self.cycle()
        plan = rt.inspect(self.root)['plan']
        ledger = (self.root / 'cycles.json').read_bytes()
        with patch.object(rt, 'save', side_effect=OSError('interrupted write')):
            with self.assertRaisesRegex(OSError, 'interrupted write'):
                rt.retire(self.root, plan)
        with self.assertRaises(FileNotFoundError):
            self.cycle()
        with self.assertRaises(FileNotFoundError):
            rt.retire(self.root, plan)
        self.assertEqual((self.root / 'cycles.json').read_bytes(), ledger)
        self.assertEqual(len(list(self.root.glob('*.log'))), 3)

    def test_runner_cannot_replace_the_ledger_or_change_the_git_boundary(self):
        ledger = self.root / 'cycles.json'

        def replace(log, scratch):
            ledger.unlink()
            ledger.write_bytes(b'foreign')
            return 0

        with self.assertRaises(ValueError):
            rt.run(self.root, replace, **GROUP, **SOURCE)
        self.assertEqual(ledger.read_bytes(), b'foreign')
        other = self.base / 'other'
        rt.create(other, POLICY)
        original = (other / 'cycles.json').read_bytes()

        def git_boundary(log, scratch):
            (self.base / '.git').mkdir()
            return 0

        with self.assertRaises(ValueError):
            rt.run(other, git_boundary, **GROUP, **SOURCE)
        self.assertEqual((other / 'cycles.json').read_bytes(), original)

    def test_runner_rejects_a_stale_store_policy(self):
        with self.assertRaisesRegex(ValueError, 'policy'):
            self.cycle(policy=POLICY | dict(keep=4))
        self.assertEqual(rt.inspect(self.root)['reports'], [])

    def test_links_and_replaced_input_are_refused(self):
        log = self.root / (self.cycle()['id'] + '.log')
        saved = self.base / 'saved'
        log.rename(saved)
        for link in (log.symlink_to, log.hardlink_to):
            link(saved)
            with self.assertRaises(ValueError):
                rt.inspect(self.root)
            log.unlink()
        log.write_bytes(saved.read_bytes())
        with self.assertRaises(ValueError):
            rt.inspect(self.root)
        self.assertEqual(saved.read_bytes(), b'x' * 8192)

    def test_protect_git_and_refuse_store_alias(self):
        alias = self.base / 'alias'
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            rt.inspect(alias)
        (self.base / '.git').write_text('gitdir: elsewhere')
        with self.assertRaises(ValueError):
            rt.create(self.base / 'other', POLICY)
        with self.assertRaises(ValueError):
            rt.inspect(self.root)

    def test_inspect_and_retire_preview_are_inert(self):
        for _ in range(4):
            self.cycle()
        with self.assertRaises(TypeError):
            self.cycle(apply=True)
        before = {f.name: hashlib.sha256(f.read_bytes()).digest() for f in self.root.iterdir()}
        for cmd in ('inspect', 'preflight', 'retire'):
            result = subprocess.run([sys.executable, '-B', str(TOOLS / 'retention.py'),
                                     cmd, str(self.root)], capture_output=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(before, {f.name: hashlib.sha256(f.read_bytes()).digest()
                                  for f in self.root.iterdir()})
        preview = json.loads(result.stdout)
        command = [sys.executable, '-B', str(TOOLS / 'retention.py'), 'retire',
                   str(self.root), '--apply', preview['plan']]
        applied = subprocess.run(command, capture_output=True, timeout=10)
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertEqual(json.loads(applied.stdout)['retired'], preview['eligible'])
        stale = subprocess.run(command, capture_output=True, timeout=10)
        self.assertNotEqual(stale.returncode, 0)
        self.assertIn(b'stale', stale.stderr)

    def test_fictional_runner_end_to_end(self):
        result = subprocess.run(
            [sys.executable, '-B', str(TOOLS.parent / 'examples/retention_demo.py')],
            cwd=self.base, text=True, capture_output=True, timeout=15,
            env=dict(os.environ, TMPDIR=str(self.base)))
        self.assertEqual(result.returncode, 0, result.stderr)
        data = json.loads(result.stdout)
        self.assertEqual((data['reports'], data['held'], data['retired'], data['remaining']),
                         (10, 2, 4, 6))
        self.assertLess(data['after_bytes'], data['before_bytes'])
        self.assertEqual(list(self.base.iterdir()), [self.root])
