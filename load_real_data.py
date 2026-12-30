#!/usr/bin/env python3
"""
Load dispatch seed data from a PRIVATE local JSON file.

Real driver/roster data used to be hardcoded in this script and in
committed SQLite databases. That data must never live in source
control. Instead, put it in the git-ignored seed file
(DISPATCH_SEED_FILE, default seed_data.local.json) on the server --
see seed_data.example.json for the shape -- and run:

    python load_real_data.py            # insert rows from the seed file
    python load_real_data.py --replace  # delete existing rows in the
                                        # seeded tables first (explicit)

With no seed file present this script exits without touching the DB.
Only allowlisted tables/columns (checked against the live schema) are
written; unknown keys such as "fleet_assignments"/"driver_parking"
(those are consumed by the web UI endpoints) are ignored here.
"""

import argparse
import json
import os
import sqlite3
import sys

import config

# Tables this loader may write, in insert order. --replace deletes in
# reverse order.
ALLOWED_TABLES = [
    'plants',
    'pickup_locations',
    'material_types',
    'drivers',
    'trucks',
    'trailers',
    'jobs',
    'assignments',
    'driver_truck_defaults',
]


def load_seed_file(path):
    if not os.path.exists(path):
        print(
            f"No seed file at {path}. Create it from "
            "seed_data.example.json with real data kept off-repo; "
            "nothing was changed.",
            file=sys.stderr,
        )
        return None
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    if not isinstance(data, dict):
        raise ValueError('Seed data file must contain a JSON object')
    return data


def table_columns(conn, table):
    rows = conn.execute(f'PRAGMA table_info({table})').fetchall()
    return {row[1] for row in rows}


def seed_database(conn, data, replace=False):
    seeded = {t: data[t] for t in ALLOWED_TABLES
              if isinstance(data.get(t), list) and data[t]}
    if not seeded:
        print('Seed file contains no rows for allowlisted tables; '
              'nothing was changed.')
        return {}
    counts = {}
    with conn:
        if replace:
            for table in reversed(ALLOWED_TABLES):
                if table in seeded:
                    conn.execute(f'DELETE FROM {table}')
        for table in ALLOWED_TABLES:
            rows = seeded.get(table)
            if not rows:
                continue
            columns = table_columns(conn, table)
            if not columns:
                print(f'Skipping {table}: table does not exist '
                      '(run init_db.py first).', file=sys.stderr)
                continue
            inserted = 0
            for row in rows:
                if not isinstance(row, dict):
                    continue
                usable = {k: v for k, v in row.items() if k in columns}
                if not usable:
                    continue
                names = ', '.join(usable)
                placeholders = ', '.join('?' for _ in usable)
                conn.execute(
                    f'INSERT INTO {table} ({names}) VALUES ({placeholders})',
                    tuple(usable.values()),
                )
                inserted += 1
            counts[table] = inserted
    return counts


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed-file', default=config.SEED_DATA_FILE,
                        help='Private JSON seed file (default: %(default)s)')
    parser.add_argument('--replace', action='store_true',
                        help='Delete existing rows in seeded tables first')
    args = parser.parse_args(argv)

    data = load_seed_file(args.seed_file)
    if data is None:
        return 2
    conn = sqlite3.connect(config.DATABASE_PATH)
    try:
        counts = seed_database(conn, data, replace=args.replace)
    finally:
        conn.close()
    for table, count in counts.items():
        print(f'{table}: inserted {count} row(s)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
