"""Regenerate every seed/<slug>/problem.json (deterministic: tests come from independent oracles, RNG seeded by slug).

    python3 tools/build_seed.py
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import glob  # noqa: E402
import importlib  # noqa: E402

import seed_algos  # noqa: E402
import seed_arrays  # noqa: E402
import seed_other  # noqa: E402
import seed_structs  # noqa: E402
from seedlib import write_problem  # noqa: E402
from sqllib import write_sql_problem  # noqa: E402

def main():
    specs = seed_arrays.PROBLEMS + seed_algos.PROBLEMS + seed_structs.PROBLEMS + seed_other.PROBLEMS
    for path in sorted(glob.glob(os.path.join(HERE, "seed_pack*.py"))):  # extra author packs auto-discovered
        specs = specs + importlib.import_module(os.path.splitext(os.path.basename(path))[0]).PROBLEMS
    slugs = [s["slug"] for s in specs]
    assert len(slugs) == len(set(slugs)), "duplicate slugs"
    for spec in specs:
        n = write_sql_problem(spec) if "schema" in spec else write_problem(spec)
        print("%-52s %3d tests" % (spec["slug"], n))
    print("wrote %d problems" % len(specs))


if __name__ == "__main__":
    main()
