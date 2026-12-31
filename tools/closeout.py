"""Optional owned-run closeout. No host discovery or live runtime adapter."""
from dataclasses import dataclass, field, replace
from typing import Protocol


@dataclass(frozen=True)
class Run:
    work: str
    run: str
    owner: str
    executor: str


@dataclass(frozen=True)
class Resource:
    key: str
    generation: str
    owner: Run | None
    kind: str
    purpose: str
    needs: tuple[str, ...] = ()
    lifetime: str = 'ephemeral'
    running: bool = False
    locked: bool = False
    known: bool = True
    hold: str = ''


@dataclass
class Receipt:
    outcome: str
    exit_code: int | None
    actions: list[str] = field(default_factory=list)
    holds: dict[str, str] = field(default_factory=dict)
    retained: list[str] = field(default_factory=list)
    before: int | None = None
    after: int | None = None

    @property
    def clean(self):
        return not self.holds


class Adapter(Protocol):
    """Implement within exclusive scope. Operations must compare the whole expected object."""
    def register(self, run, resources): ...
    def acquire(self, run): ...
    def record(self, run, outcome, code): ...
    def registered(self, run) -> tuple[Resource, ...]: ...
    def result(self, run) -> tuple[str, int | None]: ...
    def inventory(self) -> tuple[Resource, ...]: ...
    def inspect(self, key) -> Resource | None: ...
    def stop(self, expected): ...
    def retire(self, expected): ...
    def measure(self) -> int: ...


def validate(run, items):
    keys = {r.key for r in items}
    if not isinstance(run, Run) or not all(vars(run).values()) or len(keys) != len(items):
        raise ValueError('missing run identity or duplicate registration')
    for r in items:
        if (not r.key or not r.generation or not r.purpose
                or (r.lifetime == 'ephemeral' and r.owner != run)
                or not set(r.needs) <= keys or r.key in r.needs
                or r.lifetime not in ('ephemeral', 'shared', 'persistent', 'external')
                or r.kind not in ('file', 'process', 'container', 'vm')):
            raise ValueError('incomplete resource registration')


def release(adapter, expected, receipt):
    """Caller holds exclusive custody of the complete dependency graph."""
    key = expected.key
    current = adapter.inspect(key)
    if current is None:
        return
    if (current != replace(expected, running=current.running) or current.hold
            or current.locked or not current.known or current.lifetime != 'ephemeral'):
        raise ValueError('recheck identity, ownership, state and holds')
    users = [r.key for r in adapter.inventory() if key in r.needs]
    if users:
        raise ValueError('still required by ' + ', '.join(users))
    if current.running:
        adapter.stop(current)
        current = replace(current, running=False)
        if adapter.inspect(key) != current:
            raise ValueError('stop unconfirmed')
        receipt.actions.append('stopped ' + key)
    adapter.retire(current)
    if adapter.inspect(key) is not None:
        raise ValueError('retirement unconfirmed')
    receipt.actions.append('retired ' + key)


def close(adapter: Adapter, run: Run):
    """Close under the original grant. A missing result blocks disposal."""
    result = Receipt(*adapter.result(run))
    items = adapter.registered(run)
    validate(run, items)
    pending = {r.key: r for r in items if r.lifetime == 'ephemeral'}
    result.retained = [r.key for r in items if r.key not in pending]
    blocked = {}
    for item in items:
        if item.key in result.retained:
            blocked.update(dict.fromkeys(item.needs, item.key))
    try:
        result.before = adapter.measure()
        while pending:
            inputs = {key for item in pending.values() for key in item.needs}
            leaves = pending.keys() - inputs
            if not leaves:
                result.holds.update(dict.fromkeys(pending, 'resolve dependency cycle'))
                break
            for key in sorted(leaves):
                item = pending.pop(key)
                try:
                    if key in blocked:
                        raise ValueError('still required by ' + blocked[key])
                    release(adapter, item, result)
                except (OSError, ValueError) as error:
                    result.holds[key] = str(error)
                    blocked.update(dict.fromkeys(item.needs, key))
        result.after = adapter.measure()
    except (OSError, ValueError) as error:
        result.holds['measurement'] = str(error)
    return result


def execute(adapter: Adapter, run: Run, items, check):
    """The callback persists required diagnostics outside the retirement scope."""
    items = tuple(items)
    validate(run, items)
    adapter.register(run, items)
    outcome, code = 'interrupted', None
    try:
        adapter.acquire(run)
        code = check()
        if type(code) is not int:
            raise ValueError('check must return an integer exit status')
        outcome = 'passed' if code == 0 else 'failed' if code > 0 else 'interrupted'
    except KeyboardInterrupt:
        pass
    finally:
        try:
            adapter.record(run, outcome, code)
            receipt = close(adapter, run)
        except (OSError, ValueError) as error:
            receipt = Receipt(outcome, code, holds={'run': str(error)})
    return receipt


class Fake:
    """Exclusive in-memory provider. No process, disk or network operations."""
    def __init__(self):
        self.live = {}
        self.entries = {}
        self.results = {}
        self.events = []
        self.fail = set()

    def event(self, name):
        if name in self.fail:
            raise OSError(name + ' failed')
        self.events.append(name)

    def register(self, run, resources):
        validate(run, resources)
        if run in self.entries:
            raise ValueError('run already registered')
        for r in resources:
            if self.inspect(r.key) != (None if r.lifetime == 'ephemeral' else r):
                raise ValueError('unexpected resource at registration')
        self.event('register')
        self.entries[run] = resources

    def acquire(self, run):
        self.event('acquire')
        for r in self.entries[run]:
            if r.lifetime == 'ephemeral':
                self.live[r.key] = replace(r, running=r.kind != 'file')

    def record(self, run, outcome, code):
        self.event('record')
        self.results[run] = (outcome, code)

    def registered(self, run):
        return self.entries[run]

    def result(self, run):
        if run not in self.results:
            raise ValueError('missing outcome and diagnostic receipt')
        return self.results[run]

    def inventory(self):
        return tuple(self.live.values())

    def inspect(self, key):
        if 'inspect ' + key in self.fail:
            raise OSError('inspection unavailable')
        return self.live.get(key)

    def change(self, expected, operation):
        if self.inspect(expected.key) != expected:
            raise ValueError('resource changed')
        self.event(operation + ' ' + expected.key)

    def stop(self, expected):
        self.change(expected, 'stop')
        self.live[expected.key] = replace(expected, running=False)

    def retire(self, expected):
        self.change(expected, 'retire')
        del self.live[expected.key]

    def measure(self):
        return len(self.live)

    def close(self, run):
        return close(self, run)


if __name__ == '__main__':
    run = Run('fictional-7', 'first', 'builder', 'demo')
    scratch = Resource('index', '1', run, 'file', 'temporary index')
    print(execute(Fake(), run, [scratch], lambda: 0))
