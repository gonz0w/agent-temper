"""Check the fictional worker's own configuration. Never run the worker."""

from pathlib import Path
import tomllib


def main():
    try:
        with Path(__file__).with_name('worker.toml').open('rb') as stream:
            attempts = tomllib.load(stream).get('attempts')
    except (OSError, ValueError, RecursionError):
        print('UNAVAILABLE budget (cannot read worker configuration)')
        return 2
    if type(attempts) is not int or not 1 <= attempts <= 3:
        print('FAIL budget (expected an integer from 1 to 3)')
        return 1
    print('PASS budget')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
