"""Convert the stored result files from the Portuguese names to the English names.

Usage: python tools/convert_results.py <tree before the translation> <tree after the translation>

The first folder is a checkout of the commit before the translation (the parent
of "Rename folders and files to English"). Every CSV, JSON and text file under a
`resultados` folder is read there and written to its new path in the second folder.

No simulation is run and no file is parsed and written back: the tool replaces
names inside the raw text, so every number keeps the exact characters it had.
The names and sentences replaced are the tables of renames.py. Images are not
handled here (see the README of the experiments folder).
tools/numeric_fingerprint.py checks the result.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import renames as R  # noqa: E402

NAMES = R.name_pattern(R.RESULT_NAMES)
PYTEST_NAMES = sorted(R.PYTEST_NAMES.items(), key=lambda kv: len(kv[0]), reverse=True)
HEADER = re.compile(r"^_+ (test_\S+) _+$", re.M)


def centre(match):
    """Title line of a pytest failure report, 80 columns wide as pytest writes it."""
    title = f" {match.group(1)} "
    side = max((80 - len(title)) // 2, 1)
    line = "_" * side + title + "_" * side
    return line + "_" if len(line) < 80 else line


def convert(text, pytest_output=False):
    for pt, en in R.RESULT_TEXT:
        text = text.replace(pt, en)
    for pattern, replacement in R.RESULT_PATTERNS:
        text = re.sub(pattern, replacement, text)
    text = NAMES.sub(lambda m: R.RESULT_NAMES[m.group(0)], text)
    if pytest_output:
        for pt, en in R.PYTEST_TEXT:
            text = text.replace(pt, en)
        for pt, en in PYTEST_NAMES:
            text = text.replace(pt, en)
        text = HEADER.sub(centre, text)
    return text


def main(before, after):
    done = 0
    for folder, _dirs, names in os.walk(before):
        if ".git" in folder.split(os.sep) or os.path.basename(folder) != "resultados":
            continue
        for name in sorted(names):
            if not name.endswith((".csv", ".json", ".txt")):
                continue
            old = os.path.relpath(os.path.join(folder, name), before).replace(os.sep, "/")
            new = os.path.join(after, R.new_path(old))
            with open(os.path.join(before, old), encoding="utf-8", newline="") as f:
                text = f.read()
            os.makedirs(os.path.dirname(new), exist_ok=True)
            with open(new, "w", encoding="utf-8", newline="") as f:
                f.write(convert(text, pytest_output=name.startswith("testes_")))
            done += 1
    print(f"{done} files converted")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
