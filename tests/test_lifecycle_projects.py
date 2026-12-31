"""Synthetic project evidence. Only these tests execute the trusted fixture runner."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

import test_audit_adoption as fixtures


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class LifecycleProjects(unittest.TestCase):
    def setUp(self):
        self.project = p = fixtures.AdoptionAudit()
        self.addCleanup(p.doCleanups)
        p.setUp()
        p.retention_fixture()
        self.inputs = ['profile.txt', 'closeout.py', 'storage_guard.py', 'retention.py', 'hygiene.py']
        self.check = 'exercise.py'
        self.args = ['--lifecycle-check', self.check]
        for name in self.inputs:
            self.args.extend(['--lifecycle-input', name])
        self.original = p.review.read_text()
        for name in self.inputs + [self.check]:
            (p.consumer/name).write_text('fictional')

    def evidence(self):
        p = self.project
        lines = [self.original, '[lifecycle]', 'runner = "fictional.py"',
                 'covered = ["registration", "stop", "recovery", "hygiene", "accounting"]',
                 '[lifecycle.checks]', f'"{self.check}" = "{digest(p.consumer/self.check)}"',
                 '[lifecycle.inputs]']
        lines.extend(f'"{name}" = "{digest(p.consumer/name)}"' for name in self.inputs)
        p.review.write_text('\n'.join(lines) + '\n')

    def audit(self, expected=0):
        p = self.project
        p.reviewed[-1] = digest(p.review)
        return p.run_audit(extra=p.reviewed + self.args, expected=expected)['lifecycle']

    def test_documentation_and_retention_alone_are_insufficient(self):
        p = self.project
        self.assertNotIn('lifecycle', p.run_audit(extra=p.reviewed))
        self.assertEqual(self.audit(1), 'unverified')
        self.assertEqual(p.run_audit(extra=p.selected+self.args)['lifecycle'], 'unverified')
        p.policy.unlink()
        p.runner.unlink()
        self.assertEqual(p.run_audit(extra=p.selected+self.args)['lifecycle'], 'unverified')

    def test_invalid_review_inputs(self):
        p = self.project
        self.evidence()
        self.assertEqual(p.run_audit(extra=p.reviewed+self.args, expected=1)['lifecycle'],
                         'unverified')  # The trusted digest still names the old review.
        for path in [p.runner, p.policy, *[p.consumer/n for n in self.inputs + [self.check]]]:
            initial = path.read_bytes()
            path.write_bytes(initial + b'changed')
            self.assertEqual(self.audit(1), 'unverified')
            path.write_bytes(initial)
        initial = p.review.read_text()
        for before, after in [('passed', 'failed'), ('"stop", ', ''), ('fictional.py', 'other.py'),
                              ('[lifecycle.inputs]', '[lifecycle.extra]')]:
            p.review.write_text(initial.replace(before, after))
            self.assertEqual(self.audit(1), 'unverified')
        p.review.write_text(initial)
        p.reviewed[-1] = digest(p.review)
        for args in [self.args[:2], self.args[2:], self.args[:-2],
                     self.args + ['--lifecycle-input', '../outside'],
                     self.args + ['--lifecycle-input', self.check]]:
            self.assertEqual(p.run_audit(extra=p.reviewed+args, expected=1)['lifecycle'],
                             'unverified')

    def test_projects(self):
        p = self.project
        root = Path(__file__).resolve().parents[1]
        old_runner, old_policy = digest(p.runner), digest(p.policy)
        for name in self.inputs[1:]:
            shutil.copyfile(root/'tools'/name, p.consumer/name)
        shutil.copyfile(root/'tests/fixtures/lifecycle/fictional.py', p.runner)
        shutil.copyfile(root/'tests/fixtures/lifecycle/exercise.py', p.consumer/self.check)
        p.policy.write_text('runner = "fictional.py"\nkeep = 2\nbudget_bytes = 1000000\n'
                            'peak_bytes = 100000\nreserve_bytes = 50\n')
        self.original = self.original.replace(old_runner, digest(p.runner))
        self.original = self.original.replace(old_policy, digest(p.policy))
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        env.update(HOME=str(p.root), GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)
        if shutil.which('git'):
            def git(*args):
                subprocess.run(['git', *args], cwd=p.consumer, env=env, check=True, timeout=10)
            git('init', '-q', '-b', 'trunk')
        for profile in ['library', 'service', 'image']:
            with self.subTest(profile=profile):
                (p.consumer/'profile.txt').write_text(profile)
                if shutil.which('git'):
                    git('add', '.')
                    git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid',
                        'commit', '-qm', profile)
                completed = subprocess.run([sys.executable, '-B', self.check], cwd=p.consumer, env=env,
                                           capture_output=True, text=True, timeout=20)
                self.assertEqual(completed.returncode, 0, completed.stderr)
                self.assertIn(profile + ' verified', completed.stdout)
                self.evidence()
                self.assertEqual(self.audit(), 'reviewed')
