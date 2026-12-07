#!/usr/bin/env python3
"""Count the most frequent filtered lemmas in a tagged human corpus."""

import os
import argparse
from collections import Counter

# Case 1 (Issues: "NP" tag is for proper nouns; "VV" and "AJ" tags do not exist)
# POS tags to keep: nouns, main verbs, adjectives (NO ADVERBS)
#VALID_TAG_PREFIXES = ("NN", "NP", "VV", "AJ")

# Case 2 (Included proper nouns; Corrected the errors)
# POS tags to keep: nouns, main verbs, adjectives (NO ADVERBS)
VALID_TAG_PREFIXES = ("NN", "NP", "VB", "JJ")

# stopwords (lowercase)
#STOPWORDS = {
#    "glenn", "miller", "lasalle", "no", "no.", "as", "herbert", "hoover", "n’t", "while", "arch", "bunker", "mr.", "mrs.", "archie",
#    "there", "where", "in", "instead", "ai", "gloria", "henderson", "*that*", "’re", "’ll", "irene", "i—i", "’ve", "*archie",
#    "gruff", "*the", "ed", "martha", "chloe", "*so", "*you", "*so*", "*you*", "*not*", "edith", "doorbell", "michael", "recorded", "attempt", "request"
#}

STOPWORDS = {
    "be",
    "have",
    "do",
    "bc",
    "cant",
    "dont",
    "im",
    "ive",
}

def load_lemma_frequencies(base_dir):
    frequencies = Counter()
    text_count = 0

    for root, dirs, files in os.walk(base_dir):
        for filename in files:
            if not filename.endswith(".txt"):
                continue

            text_count += 1

            with open(os.path.join(root, filename), "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.rstrip("\r\n").split("\t")
                    if len(parts) != 3:
                        continue

                    word, tag, lemma = parts

                    # keep only nouns, main verbs, adjectives
                    if not tag.startswith(VALID_TAG_PREFIXES):
                        continue

                    # If lemma is <unknown>, use the wordform
                    lemma = lemma.strip()
                    if lemma == "<unknown>" or not lemma:
                        lemma = word.strip()

                    lemma_lc = lemma.lower()

                    # NEW RULE: lemma must contain at least TWO letters
                    if sum(1 for ch in lemma_lc if ch.isalpha()) < 2:
                        continue

                    # stopwords
                    if lemma_lc in STOPWORDS:
                        continue

                    frequencies[lemma_lc] += 1

    return frequencies, text_count


def save_keywords(path, rows):
    header = "lemma frequency"
    with open(path, "w", encoding="utf-8") as f:
        f.write(header + "\n")
        for r in rows:
            f.write(" ".join(map(str, r)) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Count human corpus lemma frequencies.")
    parser.add_argument("--input", default="corpus/07_tagged/human",
                        help="Directory containing tagged human texts")
    parser.add_argument("--output", default="../cl_st1_ph3_andressa/corpus/08_keylemmas",
                        help="Output directory for human.txt")
    args = parser.parse_args()

    if not os.path.isdir(args.input):
        parser.error(f"input directory does not exist or is not a directory: {args.input}")
    frequencies, text_count = load_lemma_frequencies(args.input)
    if not text_count:
        parser.error(f"input directory contains no .txt files: {args.input}")

    os.makedirs(args.output, exist_ok=True)
    outpath = os.path.join(args.output, "human.txt")
    rows = sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))[:1000]
    save_keywords(outpath, rows)
    print(f"Saved {outpath} ({len(rows)} lemmas from {text_count} texts)")


if __name__ == "__main__":
    main()