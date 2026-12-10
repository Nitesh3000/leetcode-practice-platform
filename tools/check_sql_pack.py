"""Validate one SQL pack without touching the real seed folder.

    python3 tools/check_sql_pack.py tools/seed_packSQL1.py

1. builds every problem of the pack into a temporary seed folder (this runs each reference SQL with Python's sqlite3
   against the Python oracle on every test dataset),
2. runs tools/sqlcheck.js on that folder (the same sql.js engine the browser uses: every solution passes every test,
   the starter does not, and the step-by-step debugger trace works on every test).
Prints OK lines or the first assertion failure with details."""
import importlib.util
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sqllib  # noqa: E402


def main(path):
    tmp = tempfile.mkdtemp(prefix="sqlpack_")
    sqllib.SEED_DIR = tmp
    spec = importlib.util.spec_from_file_location("pack", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    slugs = [p["slug"] for p in mod.PROBLEMS]
    assert len(slugs) == len(set(slugs)), "duplicate slugs in the pack"
    bad = 0
    for p in mod.PROBLEMS:
        try:
            n = sqllib.write_sql_problem(p)
            print("built  %-50s %2d tests" % (p["slug"], n))
        except AssertionError as e:
            bad += 1
            print("FAILED %-50s\n   %s" % (p["slug"], str(e)[:1500]))
        except Exception as e:  # noqa: BLE001
            bad += 1
            print("ERROR  %-50s %s: %s" % (p["slug"], type(e).__name__, str(e)[:800]))
    r = subprocess.run(["node", os.path.join(HERE, "sqlcheck.js"), tmp], capture_output=True, text=True)
    print(r.stdout.strip() or r.stderr.strip())
    sys.exit(1 if bad or r.returncode else 0)


if __name__ == "__main__":
    main(sys.argv[1])
