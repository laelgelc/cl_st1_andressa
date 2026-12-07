#!/usr/bin/env python3
"""Generate a LaTeX table of human factor-score descriptive statistics."""

import csv
import math
import re
from pathlib import Path

INPUT_FILE = Path('sas/output_cl_st1_ph4_andressa/factor_summary.tsv')
OUTPUT_FILE = Path('latex_tables/factor_summary.tex')
FIELDS = ('N', 'NMiss', 'Mean', 'StdDev', 'Min', 'P25', 'Median', 'P75', 'Max')


def format_value(value, field):
    if value in ('', '.'):
        return '--'
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f'Invalid {field}: {value}')
    if field in ('N', 'NMiss'):
        if number < 0 or not number.is_integer():
            raise ValueError(f'Invalid {field}: {value}')
        return str(int(number))
    return f'{number:.2f}'


def main():
    with INPUT_FILE.open(newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f, delimiter='\t')
        if not reader.fieldnames or not set(('Variable', *FIELDS)).issubset(reader.fieldnames):
            raise ValueError(f'Missing factor summary columns in {INPUT_FILE}')
        rows = []
        seen = set()
        for row in reader:
            match = re.fullmatch(r'fac([1-9]\d*)', row['Variable'].strip(), re.IGNORECASE)
            if not match:
                raise ValueError(f"Invalid factor variable: {row['Variable']}")
            dim = int(match.group(1))
            if dim in seen:
                raise ValueError(f'Duplicate factor dimension: {dim}')
            seen.add(dim)
            rows.append((dim, [format_value(row[field].strip(), field) for field in FIELDS]))
    if not rows:
        raise ValueError(f'No factor summaries in {INPUT_FILE}')

    OUTPUT_FILE.parent.mkdir(exist_ok=True, parents=True)
    with OUTPUT_FILE.open('w', encoding='utf-8') as f:
        f.write('\\begin{table}[H]\n  \\centering\n')
        f.write('  \\caption{Human factor-score descriptive statistics}\n')
        f.write('  \\label{tab:factor_summary}\n')
        f.write('  \\begin{tabular}{l r r r r r r r r r}\n')
        f.write('    Dim. & N & Missing & Mean & SD & Min & P25 & Median & P75 & Max \\\\\n')
        f.write('    \\hline\n')
        for dim, values in sorted(rows):
            f.write(f"    {dim} & {' & '.join(values)} \\\\\n")
        f.write('  \\end{tabular}\n\\end{table}\n')
    print(f'Factor summary table saved to {OUTPUT_FILE}')


if __name__ == '__main__':
    main()