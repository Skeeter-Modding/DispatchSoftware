#!/usr/bin/env python3
"""
Load fleet seed data from the PRIVATE local JSON seed file.

This used to hardcode the real driver/truck roster in source. That
data now lives only in the git-ignored seed file (DISPATCH_SEED_FILE,
default seed_data.local.json; see seed_data.example.json). This entry
point is kept for compatibility and delegates to load_real_data.py:

    python load_fleet_data.py [--replace]
"""

from load_real_data import main

if __name__ == '__main__':
    raise SystemExit(main())
