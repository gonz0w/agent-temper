"""Offline ownership and teardown contracts."""
from dataclasses import replace
import unittest

from closeout import Fake, Resource, Run, execute


class CloseoutTest(unittest.TestCase):
    def setUp(self):
        self.run = Run('work-7', 'run-1', 'agent', 'host')
        self.disk = Resource('scratch', 'generation-1', self.run, 'file', 'index')
        self.vm = Resource('guest', 'generation-1', self.run, 'vm', 'compile',
                           needs=('scratch',))
        self.items = (self.disk, self.vm)
        self.runtime = Fake()

    def finish(self, code=0):
        return execute(self.runtime, self.run, self.items, lambda: code)

    def test_results_and_dependency_order(self):
        for code in (0, 17):
            with self.subTest(code=code):
                self.setUp()
                result = self.finish(code)
                self.assertEqual(result.exit_code, code)
                self.assertTrue(result.clean)
                self.assertEqual(self.runtime.events, ['register', 'acquire', 'record',
                                                       'stop guest', 'retire guest', 'retire scratch'])
                self.assertEqual(self.runtime.measure(), 0)

    def test_interruption(self):
        def cancel():
            raise KeyboardInterrupt
        result = execute(self.runtime, self.run, self.items, cancel)
        self.assertEqual(result.outcome, 'interrupted')
        self.assertIsNone(result.exit_code)
        self.assertTrue(result.clean)
        self.assertEqual(self.runtime.results[self.run], ('interrupted', None))

    def test_stop_failure_retains_dependencies(self):
        self.runtime.fail.add('stop guest')
        result = self.finish(8)
        self.assertEqual(result.exit_code, 8)
        self.assertFalse(result.clean)
        self.assertIn('stop', result.holds['guest'])
        self.assertIn('guest', result.holds['scratch'])
        self.assertEqual(len(self.runtime.live), 2)

    def test_stopped_but_retained(self):
        self.runtime.fail.add('retire guest')
        result = self.finish()
        self.assertFalse(result.clean)
        self.assertEqual(result.exit_code, 0)
        self.assertFalse(self.runtime.live['guest'].running)
        self.assertFalse(self.runtime.close(self.run).clean)
        self.runtime.fail.clear()
        self.assertTrue(self.runtime.close(self.run).clean)
        self.assertEqual(self.runtime.close(self.run).actions, [])
        self.assertEqual(self.runtime.events.count('stop guest'), 1)

    def test_shared_holds_and_identity(self):
        for change in (dict(generation='other'), dict(hold='incident'),
                       dict(lifetime='shared'), dict(locked=True), dict(known=False)):
            with self.subTest(change=change):
                self.setUp()
                def altered():
                    self.runtime.live['guest'] = replace(self.vm, running=True, **change)
                    return 0
                result = execute(self.runtime, self.run, self.items, altered)
                self.assertFalse(result.clean)
                self.assertEqual(len(self.runtime.live), 2)
                self.assertEqual(result.actions, [])

    def test_unconfirmed_stop_cannot_release_disk(self):
        self.runtime.stop = lambda expected: None
        result = self.finish()
        self.assertEqual(result.holds['guest'], 'stop unconfirmed')
        self.assertEqual(set(self.runtime.live), {'guest', 'scratch'})

    def test_surviving_external_consumer_pins_scratch(self):
        self.runtime.live['other'] = replace(self.vm, key='other', owner=None)
        result = self.finish()
        self.assertIn('other', result.holds['scratch'])
        self.assertEqual(set(self.runtime.live), {'other', 'scratch'})

    def test_registered_shared_input_and_unowned_consumer(self):
        shared = replace(self.disk, lifetime='shared', owner=None)
        self.runtime.live['scratch'] = shared
        self.items = (shared, self.vm)
        self.assertTrue(self.finish().clean)
        self.assertIs(self.runtime.live['scratch'], shared)
        self.assertEqual(set(self.runtime.live), {'scratch'})
        self.assertIn('scratch', self.runtime.close(self.run).retained)

    def test_shared_input_must_already_exist(self):
        self.items = (replace(self.disk, lifetime='shared'), self.vm)
        with self.assertRaises(ValueError):
            self.finish()
        self.assertEqual(self.runtime.live, {})

    def test_replaced_guest_cannot_orphan_original_inputs(self):
        base = replace(self.disk, key='base')
        self.items = (base, replace(self.disk, needs=('base',)), self.vm)
        def replace_guest():
            self.runtime.live['guest'] = replace(self.vm, generation='new', needs=())
            return 0
        result = execute(self.runtime, self.run, self.items, replace_guest)
        self.assertEqual(set(result.holds), {'guest', 'scratch', 'base'})
        self.assertEqual(result.actions, [])

    def test_failed_evidence_capture_preserves_everything(self):
        self.runtime.fail.add('record')
        result = self.finish(4)
        self.assertEqual(result.exit_code, 4)
        self.assertFalse(result.clean)
        self.assertEqual(len(self.runtime.live), 2)

    def test_categories_and_failed_inspection(self):
        for kind in ('process', 'container', 'vm'):
            self.setUp()
            self.items = (replace(self.vm, kind=kind, needs=()),)
            self.runtime.fail.add('inspect guest')
            with self.assertRaises(OSError):
                self.finish()
            self.assertFalse(self.runtime.live)
            self.runtime.fail.clear()
            def lose_visibility():
                self.runtime.fail.add('inspect guest')
                return 0
            self.assertFalse(execute(self.runtime, self.run, self.items, lose_visibility).clean)
            self.assertTrue(self.runtime.live['guest'].running)

    def test_wrong_owner_and_duplicate_registration(self):
        for items in [(self.disk, self.disk), (replace(self.disk, owner=None),)]:
            with self.assertRaises(ValueError):
                execute(self.runtime, self.run, items, self.fail)
        self.assertFalse(self.runtime.live)
