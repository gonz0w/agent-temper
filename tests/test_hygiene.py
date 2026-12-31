"""Only disposable Git fixtures. No network or user repository operations."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

import hygiene


@unittest.skipUnless(shutil.which('git'), 'optional Git profile')
class Hygiene(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name).resolve()
        self.repo = self.base/'project'
        self.repo.mkdir()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        self.env.update(HOME=str(self.base), GIT_CONFIG_NOSYSTEM='1',
                        GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT='0')
        self.git('init', '-q', '-b', 'trunk')
        self.git('config', 'user.name', 'Fictional')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.commit('initial')

    def git(self, *args, repo=None):
        return subprocess.check_output(['git', '-C', repo or self.repo,
                                        '-c', 'user.useConfigOnly=true', *args],
                                       env=self.env, timeout=10, text=True).strip()

    def commit(self, name, repo=None):
        ((repo or self.repo)/name).write_text('sample')
        self.git('add', name, repo=repo)
        self.git('commit', '-qm', name, repo=repo)

    def report(self, **kwargs):
        return hygiene.inspect(self.repo, 'trunk', protected={'keep'}, **kwargs)

    def test_branch_inventory_and_fixture_reconciliation(self):
        self.git('branch', 'done')
        self.git('branch', 'keep')
        self.git('branch', 'assigned')
        self.git('switch', '-qc', 'unique')
        self.commit('work')
        self.git('switch', '-q', 'trunk')
        linked = self.base/'linked'
        self.git('worktree', 'add', '-q', '-b', 'busy', str(linked))
        (linked/'notes').write_text('untracked')
        self.git('update-ref', 'refs/remotes/origin/old', 'HEAD')
        before = self.git('show-ref'), self.git('worktree', 'list', '--porcelain')
        index = self.repo/'.git/index'
        stamp = index.stat().st_mtime_ns
        plan = self.report(active={'assigned'}, remote_refs=set())
        self.assertEqual(before, (self.git('show-ref'), self.git('worktree', 'list', '--porcelain')))
        self.assertEqual(stamp, index.stat().st_mtime_ns)
        self.assertIn('integrated', plan['done'][1])
        self.assertIn('protected', plan['keep'][1])
        self.assertIn('active', plan['assigned'][1])
        self.assertIn('local', plan['unique'][1])
        self.assertIn('worktree', plan['busy'][1])
        self.assertIn('stale', plan['refs/remotes/origin/old'][1])
        self.assertIn('unknown', self.report()['refs/remotes/origin/old'][1])
        self.assertEqual(self.git('status', '--porcelain', repo=linked), '?? notes')
        (self.repo/'new').write_text('work')
        self.assertNotEqual(plan, self.report(active={'assigned'}, remote_refs=set()))
        (self.repo/'new').unlink()
        self.assertEqual(plan, self.report(active={'assigned'}, remote_refs=set()))
        # Local fixture policy authorizes only this exact integrated tip.
        self.git('update-ref', '-d', 'refs/heads/done', plan['done'][0])
        self.assertNotIn('done', self.report())
        self.assertTrue((linked/'notes').is_file())
        self.assertEqual(self.git('rev-parse', 'unique'), plan['unique'][0])

    def test_missing_worktree_retains_branch(self):
        linked = self.base/'linked'
        self.git('worktree', 'add', '-q', '-b', 'lost', str(linked))
        linked.rename(self.base/'moved')
        self.assertIn('missing', self.report()['lost'][1])

    def test_squash_stash_dirty_and_duplicate(self):
        self.git('switch', '-qc', 'topic')
        self.commit('one')
        self.commit('two')
        self.git('switch', '-q', 'trunk')
        self.git('merge', '--squash', 'topic')
        self.git('commit', '-qm', 'squashed')
        self.assertIn('squash', self.report()['topic'][1])
        (self.repo/'one').write_text('edit')
        self.git('stash', 'push', '-q')
        (self.repo/'other').write_text('new')
        report = self.report()
        self.assertIn('stash', report['@checkout'][1])
        self.assertIn('untracked', report['@checkout'][1])
        clone = self.base/'copy'
        self.git('clone', '-q', '--no-local', str(self.repo), str(clone))
        self.git('config', 'user.name', 'Fictional', repo=clone)
        self.git('config', 'user.email', 'fixture@example.invalid', repo=clone)
        self.commit('unique', clone)
        copy = hygiene.inspect(clone, 'trunk', protected=set())
        self.assertNotEqual(copy['trunk'][0], report['trunk'][0])
        self.assertIn('protected', copy['trunk'][1])
        self.assertIn('unpushed', copy['trunk'][1])
