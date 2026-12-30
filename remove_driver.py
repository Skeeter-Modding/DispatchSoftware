#!/usr/bin/env python3
"""Remove one driver by exact name from the local dispatch database.

Usage: python remove_driver.py "Driver Name" --yes
The name is supplied at runtime; no driver names are stored in source.
"""

import argparse
import sqlite3
import sys

import config


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', help='Exact driver name to remove')
    parser.add_argument('--yes', action='store_true',
                        help='Confirm the deletion')
    args = parser.parse_args(argv)
    if not args.yes:
        print('Refusing to delete without --yes.', file=sys.stderr)
        return 2
    conn = sqlite3.connect(config.DATABASE_PATH)
    try:
        with conn:
            cursor = conn.execute(
                'DELETE FROM drivers WHERE name = ?', (args.name,)
            )
        print(f'Removed {cursor.rowcount} driver record(s).')
    finally:
        conn.close()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
