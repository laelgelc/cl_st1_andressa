#!/usr/bin/env python3
import re
from pathlib import Path

# --- CONFIGURATION ---
CORPUS_ROOT = Path('corpus/07_tagged/human')
VALID_TOKEN_PATTERN = re.compile(r'^[A-Za-z]')
OUTPUT_FILE = Path('corpus_size/corpus_size.tsv')


def count_tokens_in_tagged_file(path: Path) -> int:
    """Count tagged lines beginning with an ASCII letter, as in corpus_size_andrea.py."""
    words = 0
    with path.open(encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if VALID_TOKEN_PATTERN.match(line) and len(line.split()) >= 3:
                words += 1
    return words


def main():
    if not CORPUS_ROOT.is_dir():
        raise FileNotFoundError(f"Human tagged corpus directory not found: {CORPUS_ROOT}")

    text_files = sorted(CORPUS_ROOT.rglob('*.txt'))
    if not text_files:
        raise ValueError(f"Human tagged corpus contains no .txt files: {CORPUS_ROOT}")

    total_files = len(text_files)
    total_words = sum(count_tokens_in_tagged_file(path) for path in text_files)

    OUTPUT_FILE.parent.mkdir(exist_ok=True)
    with OUTPUT_FILE.open('w', encoding='utf-8') as f:
        f.write('Strata\tText Count\tWord Count\n')
        f.write(f'human\t{total_files}\t{total_words}\n\n')
        f.write(f'overall\t{total_files}\t{total_words}\n')

    print(f'Corpus sizes saved to {OUTPUT_FILE}')
    print(f'Total texts: {total_files}')
    print(f'Total words: {total_words}')


if __name__ == '__main__':
    main()