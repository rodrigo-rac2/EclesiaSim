"""Numeric fingerprint of the stored result files.

Usage: python tools/numeric_fingerprint.py <repository root> > fingerprint.json

For every text file under a results folder, three fingerprints are computed:
  tokens   every numeric token of the raw text, in file order (all file types);
  columns  CSV only: for each column position, the sorted numeric cells, as written;
  leaves   JSON only: the sorted numeric leaves, as written.
Numbers are compared as the exact text stored in the file, never as parsed floats.
Digits inside a name (T10, rmse_30_mean, run2) are not numeric tokens. A number that
closes a name after an underscore (infection_rate_0.05) is one, because it is a setting.
A number written right after a literal backslash-n, as in a stored pytest report, is one.
"""
import csv
import hashlib
import json
import os
import re
import sys

RESULT_DIRS = ("resultados", "results")
# A token starts where no letter, underscore, digit or decimal point comes before it,
# or right after a literal "\\n" written inside a stored pytest report, or after an
# underscore when the number closes the name (infection_rate_0.05). A dotted run such
# as 3.13.12 is one token, so every component of a version is compared.
TOKEN = re.compile(
    r"(?:(?<![A-Za-z0-9_.])|(?<=\\n)|(?<=_)(?=\d+(?:\.\d+)*(?![A-Za-z0-9_.])))"
    r"-?\d+(?:\.\d+)*(?:[eE][-+]?\d+)?"
)
NUMBER = re.compile(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def digest(items):
    return hashlib.sha256("\x1f".join(items).encode()).hexdigest()[:16]


def leaves(obj, out):
    if isinstance(obj, dict):
        for v in obj.values():
            leaves(v, out)
    elif isinstance(obj, list):
        for v in obj:
            leaves(v, out)
    elif isinstance(obj, tuple):  # a number, kept as its source text
        out.append(obj[0])


def fingerprint(path):
    text = open(path, encoding="utf-8").read()
    tokens = TOKEN.findall(text)
    fp = {"tokens": len(tokens), "tokens_digest": digest(tokens)}
    if path.endswith(".csv"):
        rows = list(csv.reader(text.splitlines()))
        width = max(len(r) for r in rows)
        cols = [sorted(r[i] for r in rows[1:] if i < len(r) and NUMBER.fullmatch(r[i])) for i in range(width)]
        fp["rows"] = len(rows) - 1
        fp["numeric_cells"] = sum(len(c) for c in cols)
        fp["columns_digest"] = digest([digest(c) for c in cols])
    if path.endswith(".json"):
        out = []
        leaves(json.loads(text, parse_float=lambda s: (s,), parse_int=lambda s: (s,)), out)
        fp["numeric_leaves"] = len(out)
        fp["leaves_digest"] = digest(sorted(out))
    return fp


def main(root):
    result = {}
    for folder, _dirs, names in os.walk(root):
        if ".git" in folder.split(os.sep) or os.path.basename(folder) not in RESULT_DIRS:
            continue
        for name in sorted(names):
            if name.endswith((".csv", ".json", ".txt")):
                full = os.path.join(folder, name)
                result[os.path.relpath(full, root).replace(os.sep, "/")] = fingerprint(full)
    json.dump(dict(sorted(result.items())), sys.stdout, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
