"""Trusted fictional project entry point. Runs only in disposable test copies."""

import closeout as life
import retention
import storage_guard as storage


def run(root, policy, profile, case, peak):
    provider = life.Fake()
    owner = life.Run('work-7', case, 'fictional', profile)
    items = [life.Resource('scratch', case, owner, 'file', 'temporary output')]
    if profile != 'library':
        base = life.Resource('input', 'verified', None, 'file', 'base', lifetime='shared')
        provider.live[base.key] = base
        kind = {'service': 'container', 'image': 'vm'}[profile]
        items.extend([base, life.Resource('worker', case, owner, kind, 'test',
                                         needs=('scratch', 'input'))])
    before = storage.observe([root])
    limit = policy['budget_bytes'], policy['reserve_bytes']
    if storage.assess({profile: limit}, {profile: before}, {profile: peak})[profile]:
        return 'refused'
    store = root / 'logs'

    def check():
        def work(log, scratch):
            scratch.write(b'temporary index')
            log.write(case.encode())
            if case == 'cancel':
                raise KeyboardInterrupt
            return 7 if case == 'failure' else 0
        return retention.run(store, work, suite=profile, platform='demo', arch='example',
                             source=case, command='exercise', policy=policy)['exit_code']

    if case == 'lost':
        provider.register(owner, tuple(items))
        provider.acquire(owner)
        provider.live['unknown'] = life.Resource('unknown', 'u', None, 'file', 'unrelated')
        provider.recovery = ('gone', 'demo-policy', 'interruption-record')
        plan = life.preview(provider, owner)
        receipt = life.recover(provider, plan, authorized=True)
        assert not life.preview(provider, owner).actions
        assert 'unknown' in provider.live
    else:
        receipt = life.execute(provider, owner, items, check)
    assert receipt.clean and 'scratch' not in provider.live
    if profile != 'library':
        assert provider.live['input'] is base and 'worker' not in provider.live
        assert receipt.actions[0] == 'stopped worker'
    after = storage.observe([root])
    return receipt, storage.difference(before, after)
