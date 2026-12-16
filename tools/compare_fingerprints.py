"""Compare two outputs of numeric_fingerprint.py, before and after the translation.

Usage: python tools/compare_fingerprints.py <fingerprint before> <fingerprint after>

A file of the first fingerprint is matched to its renamed path (renames.new_path).
The comparison passes only when every file exists on both sides with the same
numeric tokens in the same order, the same numeric cells in every CSV column and
the same numeric leaves in every JSON file.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from renames import new_path  # noqa: E402

before = json.load(open(sys.argv[1]))
after = json.load(open(sys.argv[2]))
if not before or not after:
    print("NOT IDENTICAL: an empty fingerprint (wrong root folder, or no result files found)")
    sys.exit(2)
different = [old for old, fp in before.items() if after.get(new_path(old)) != fp]
extra = sorted(set(after) - {new_path(old) for old in before})
tokens = sum(fp["tokens"] for fp in before.values())
cells = sum(fp.get("numeric_cells", 0) for fp in before.values())
leaves = sum(fp.get("numeric_leaves", 0) for fp in before.values())
print(f"files before: {len(before)} | files after: {len(after)}")
print(f"numeric tokens: {tokens} | numeric CSV cells: {cells} | numeric JSON leaves: {leaves}")
print(f"files with a different fingerprint: {len(different)} | files without a match: {len(extra)}")
for name in different + extra:
    print("  DIFFERENT:", name)
print("IDENTICAL" if not different and not extra else "NOT IDENTICAL")
sys.exit(1 if different or extra else 0)
