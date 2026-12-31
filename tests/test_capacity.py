"""Small allocated-block measurements and fictional capacity observations."""
import os
from pathlib import Path
import tempfile
import unittest

import storage_guard as guard


class Capacity(unittest.TestCase):
    def test_overlapping_peaks_and_independent_filesystems(self):
        limits = {'scratch': (100, 10), 'service': (120, 20), 'outside': (180, 15)}
        samples = {'scratch': (1, 50, 100), 'service': (1, 70, 99), 'outside': (2, 75, 150)}
        peaks = {'scratch': 40, 'service': 40, 'outside': 100}
        report = guard.assess(limits, samples, peaks)
        self.assertTrue(report['service'])
        self.assertTrue(report['scratch'])
        self.assertEqual(report['outside'], [])
        peaks['service'] = 0
        self.assertFalse(guard.assess(limits, samples, peaks)['scratch'])
        limits['scratch'] = (89, 10)
        self.assertIn('budget', guard.assess(limits, samples, peaks)['scratch'][0])

    def test_unknown_measurement_or_missing_limit(self):
        reports = guard.assess({'a': (10, 1), 'b': (10, 1)},
                               {'a': None, 'b': (2, 1, 9)}, {'a': 4, 'b': 4})
        self.assertIn('unavailable', reports['a'][0])
        self.assertFalse(reports['b'])
        with self.assertRaises(ValueError):
            guard.assess({}, {}, {'undeclared': 1})
        with self.assertRaises(ValueError):
            guard.assess({'a': (4, 1)}, {'a': (1, 1, 2)}, {'a': -1})

    @unittest.skipUnless(hasattr(os.stat_result, 'st_blocks'), 'allocated blocks not available')
    def test_real_roots_shared_input_and_sparse_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            a, b = root/'in', root/'outside'
            a.mkdir()
            b.mkdir()
            disk = a/'sparse'
            with disk.open('wb') as f:
                f.truncate(2**20)
            os.link(disk, b/'shared')
            before = guard.observe([a, b])
            self.assertEqual(before[1], sum(p.stat().st_blocks * 512 for p in [a, b, disk]))
            disk.unlink()
            after = guard.observe([a, b])
            result = guard.difference(before, after)
            self.assertEqual(result['free_change_bytes'], after[2] - before[2])
            self.assertEqual(result['allocation_change_bytes'], after[1] - before[1])
            self.assertTrue((b/'shared').exists())
            self.assertIsNone(guard.difference(None, after))
            self.assertIsNone(guard.difference((before[0]+1, 0, 1), after))
            self.assertIsNone(guard.observe([a/'missing']))
            (root/'alias').symlink_to(a)
            self.assertIsNone(guard.observe([root/'alias']))
