#!/usr/bin/env python3
"""Select the highest-frequency eligible human lemmas for the analysis.

python select_kws_stratified.py --max-total 575
"""

import os
import unicodedata
import argparse

INPUT_FILE = "../cl_st1_ph3_andressa/corpus/08_keylemmas/human.txt"
OUTPUT_DIR = "corpus/09_kw_selected"

# -----------------------------------------------------------
# Helpers
# -----------------------------------------------------------

def contains_punctuation(s):
    return any(unicodedata.category(ch).startswith("P") for ch in s)

def load_lemmas(filepath):
    """
    Load lemmas from a frequency table.
    Skips header, punctuation, digits, uppercase.
    Returns lemmas in file order.
    """
    lemmas = []
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()[1:]  # skip header

    for line in lines:
        parts = line.strip().split()
        if len(parts) < 2:
            continue
        lemma = parts[0]

        # filtering criteria
        if contains_punctuation(lemma):
            continue
        if any(ch.isdigit() for ch in lemma):
            continue
        if any(ch.isupper() for ch in lemma):
            continue

        lemmas.append(lemma)

    return lemmas

# -----------------------------------------------------------
# Main
# -----------------------------------------------------------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=INPUT_FILE, help="Human lemma frequency table")
    parser.add_argument("--output", default=OUTPUT_DIR, help="Output directory")
    parser.add_argument("--max-total", type=int, default=1000,
                        help="Maximum number of lemmas (default: 1000)")
    args = parser.parse_args()
    if args.max_total < 1:
        parser.error("--max-total must be positive")

    selected = list(dict.fromkeys(load_lemmas(args.input)))[:args.max_total]
    os.makedirs(args.output, exist_ok=True)
    with open(os.path.join(args.output, "human.txt"), "w", encoding="utf-8") as fout:
        for word in selected:
            fout.write(word + "\n")

    cons_path = os.path.join(args.output, "keywords.txt")
    with open(cons_path, "w", encoding="utf-8") as fout:
        for w in sorted(selected):
            fout.write(w + "\n")

    print(f"Final unique keywords written: {len(selected)}")


if __name__ == "__main__":
    main()