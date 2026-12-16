"""Rewrite the model source of a Portuguese-named version with the English names.

Usage: python tools/translate_model_source.py <folder with agentes.py, modelo.py, calibracao_ga.py> <output folder>
       python tools/translate_model_source.py <file.diff> <output file>

The original version of the code (tags `versao-original` and `original-version`,
commit 1d8fb91) keeps its Portuguese names. The experiment scripts of this
repository call the model by its English names, so the original code is passed
through this tool before they run on it. Only names, messages and comments
change (tables MODEL_NAMES and MODEL_TEXT of renames.py). Statements, their
order and every number stay the same. The same tool, applied to the corrected
version before the translation, gives eclesiasim/ as it is in this repository.
The second form rewrites a correction patch written against the Portuguese names,
and gives the files of experiments/verification/corrections/.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from renames import MODEL_NAMES, MODEL_TEXT, SOURCE_FILES, replace_names  # noqa: E402

FILES = ["agentes.py", "modelo.py", "calibracao_ga.py"]


def translate(text):
    for pt, en in MODEL_TEXT:
        text = text.replace(pt, en)
    return replace_names(text, MODEL_NAMES)


def main(source, destination):
    if os.path.isfile(source):
        with open(source, encoding="utf-8", newline="") as f:
            text = f.read()
        with open(destination, "w", encoding="utf-8", newline="") as f:
            f.write(translate(text))
        return
    os.makedirs(destination, exist_ok=True)
    for name in FILES:
        with open(os.path.join(source, name), encoding="utf-8", newline="") as f:
            text = f.read()
        with open(os.path.join(destination, SOURCE_FILES[name]), "w", encoding="utf-8", newline="") as f:
            f.write(translate(text))
        print(f"{name} -> {SOURCE_FILES[name]}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
