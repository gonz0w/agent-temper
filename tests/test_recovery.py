"""A later operator sees only registered facts and a bounded provider inventory."""
from dataclasses import replace
import unittest

import closeout as life


class Recovery(unittest.TestCase):
    def setUp(self):
        self.owner = life.Run('work-8', 'run-2', 'operator', 'guest-lab')
        self.disk = life.Resource('disk', 'a', self.owner, 'file', 'overlay')
        self.vm = life.Resource('vm', 'b', self.owner, 'vm', 'test', needs=('disk',))
        self.tmp = life.Resource('other', 'c', self.owner, 'file', 'index')
        self.a = life.Fake()
        self.a.register(self.owner, (self.disk, self.vm, self.tmp))
        self.a.acquire(self.owner)  # Producer disappears before recording a result.
        self.a.recovery = ('gone', 'policy-2', 'diagnostic-7')

    def plan(self):
        return life.preview(self.a, self.owner)

    def apply(self, plan):
        return life.recover(self.a, plan, authorized=True)

    def test_read_only_and_exact_recovery(self):
        before = self.a.live.copy()
        plan = self.plan()
        self.assertEqual(self.a.live, before)
        self.assertEqual(self.a.events, ['register', 'acquire'])
        self.assertIn('stopped vm', plan.actions)
        with self.assertRaises(PermissionError):
            life.recover(self.a, plan)
        receipt = self.apply(plan)
        self.assertEqual(receipt.actions, list(plan.actions))
        self.assertTrue(receipt.clean)
        self.assertEqual(receipt.outcome, 'unknown')
        self.assertIsNone(receipt.exit_code)
        self.assertFalse(self.a.live)
        self.assertFalse(self.apply(self.plan()).actions)

    def test_no_authority_from_expiry_or_missing_evidence(self):
        for state in [('active', 'p', 'proof'), ('expired', 'p', 'proof'),
                      ('unknown', 'p', 'proof'), ('gone', '', 'proof'), ('gone', 'p', '')]:
            self.a.recovery = state
            plan = self.plan()
            self.assertFalse(plan.actions)
            self.assertFalse(self.apply(plan).clean)
            self.assertEqual(len(self.a.live), 3)

    def test_identity_missing_owner_lock_and_unavailable(self):
        for change in (dict(owner=None), dict(locked=True), dict(known=False),
                       dict(generation='reused', needs=()), dict(hold='investigation')):
            self.setUp()
            self.a.live['vm'] = replace(self.vm, running=True, **change)
            result = self.apply(self.plan())
            self.assertEqual(result.actions, ['retired other'])
            self.assertEqual(set(result.holds), {'vm', 'disk'})

    def test_partial_failure_and_repeat_follow_actual_state(self):
        self.a.record(self.owner, 'failed', 3)
        plan = self.plan()
        self.a.fail.add('retire vm')
        partial = self.apply(plan)
        self.assertIn('retire vm', partial.holds['vm'])
        self.assertEqual(partial.exit_code, 3)
        self.assertEqual(set(self.a.live), {'disk', 'vm'})
        self.a.fail.clear()
        with self.assertRaises(ValueError):
            self.apply(plan)
        self.assertEqual(self.apply(self.plan()).actions, ['retired vm', 'retired disk'])
        self.assertEqual(self.a.results[self.owner], ('failed', 3))

    def test_new_consumer_or_changed_policy_invalidates_plan(self):
        for change in ('graph', 'hold', 'policy', 'evidence', 'owner'):
            self.setUp()
            plan = self.plan()
            if change == 'graph':
                self.a.live['second'] = replace(self.vm, key='second', owner=None)
            elif change == 'hold':
                self.a.live['other'] = replace(self.tmp, hold='keep')
            else:
                self.a.recovery = {'policy': ('gone', 'p3', 'diagnostic-7'),
                                   'owner': ('active', 'policy-2', 'diagnostic-7'),
                                   'evidence': ('gone', 'policy-2', 'other')}[change]
            with self.assertRaises(ValueError):
                self.apply(plan)
            self.assertEqual(self.a.events, ['register', 'acquire'])
        self.setUp()
        self.a.live['second'] = replace(self.vm, key='second', owner=None)
        self.assertIn('second', self.apply(self.plan()).holds['disk'])
        self.assertEqual(set(self.a.live), {'disk', 'second'})

    def test_conflicting_and_unavailable_inventory_are_scoped(self):
        listing = self.a.inventory
        self.a.inventory = lambda: listing() + (replace(self.vm, generation='x'),)
        self.assertEqual(self.apply(self.plan()).actions, ['retired other'])
        self.setUp()
        self.a.fail.add('inspect vm')
        self.assertEqual(self.apply(self.plan()).actions, ['retired other'])

    def test_unreadable_result_is_not_a_missing_result(self):
        def corrupt(run):
            raise ValueError('invalid evidence')
        self.a.result = corrupt
        self.assertFalse(self.plan().actions)

    def test_late_start_never_adds_an_unapproved_stop(self):
        self.a.live['vm'] = self.vm
        plan = self.plan()
        self.assertNotIn('stopped vm', plan.actions)

        def changed_after_review():
            self.a.live['vm'] = replace(self.vm, running=True)
            return len(self.a.live)
        self.a.measure = changed_after_review
        self.assertIn('vm', self.apply(plan).holds)
        self.assertTrue(self.a.live['vm'].running)
        self.assertIn('disk', self.a.live)

    def test_conflicting_edges_hold_both_possible_dependencies(self):
        free = replace(self.tmp, key='free')
        self.a.entries[self.owner] += (free,)
        self.a.live['free'] = free
        stale = self.a.live['vm']
        self.a.live['vm'] = replace(stale, needs=('other',))
        self.a.inventory = lambda: tuple(stale if r.key == 'vm' else r
                                         for r in self.a.live.values())
        result = self.apply(self.plan())
        self.assertEqual(result.actions, ['retired free'])
        self.assertEqual(set(self.a.live), {'disk', 'vm', 'other'})
