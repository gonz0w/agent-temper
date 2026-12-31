"""Optional read-only Git facts for one explicit trusted checkout. No remote access."""
import hashlib
import os
from pathlib import Path
import subprocess


def inspect(root, default, *, protected, active=(), remote_refs=None):
    """Return tip or snapshot digest, reason and next action. Never authorize deletion."""
    root = Path(root).resolve(strict=True)
    if not (root / '.git').exists():
        raise ValueError('select a worktree root')
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0',
               LC_ALL='C')

    def git(*args):
        data = subprocess.check_output(
            ['git', '-C', root, '-c', 'core.fsmonitor=false', *args],
            env=env, timeout=30, stderr=subprocess.PIPE)
        return os.fsdecode(data)

    ref = 'refs/heads/' + default
    git('check-ref-format', ref)
    merged = set(git('for-each-ref', '--merged=' + ref, '--format=%(refname)',
                     'refs/heads/').splitlines())
    worktrees = git('worktree', 'list', '--porcelain', '-z')
    busy = {}
    for group in worktrees.split('\0\0'):
        fields = dict(line.partition(' ')[::2] for line in group.split('\0') if line)
        if 'branch' in fields:
            busy[fields['branch']] = ('missing worktree record target; verify location'
                                      if 'prunable' in fields else 'linked worktree; consult owner')
    status = git('status', '--porcelain=v1', '-z', '--untracked-files=normal',
                 '--ignore-submodules=none')
    stash = git('stash', 'list', '--format=%H')
    reasons = ['dirty or untracked; preserve files' if status else 'clean; verify owner']
    if stash:
        reasons.append('stash present; retain recovery history')
    rows = git('for-each-ref', '--format=%(refname) %(objectname) %(upstream:track,nobracket)',
               'refs/heads/', 'refs/remotes/')
    token = hashlib.sha256(os.fsencode(repr((status, stash, worktrees, rows)))).hexdigest()
    result = {'@checkout': (token, ', '.join(reasons))}
    for line in rows.split('\n'):
        if not line:
            continue
        name, oid, tracking = line.split(' ', 2)
        if name.startswith('refs/remotes/'):
            if name in result:
                raise ValueError('ambiguous report key')
            if remote_refs is None:
                action = 'remote unknown; obtain authorized inventory'
            elif name in remote_refs:
                action = 'remote listed; retain'
            else:
                action = 'possibly stale; verify refspec and upstream'
            result[name] = oid, action
            continue
        branch = name.removeprefix('refs/heads/')
        if branch in result:
            raise ValueError('ambiguous report key')
        reasons = []
        if branch == default or branch in protected:
            reasons.append('protected; retain')
        if branch in active:
            reasons.append('active; consult owner')
        if name in busy:
            reasons.append(busy[name])
        if 'ahead' in tracking or 'gone' in tracking:
            reasons.append('possibly unpushed; verify upstream')
        if name not in merged:
            reasons.append('local history or possible squash; verify integration')
        result[branch] = oid, ', '.join(reasons) or 'integrated by ancestry; review holds'
    return result
