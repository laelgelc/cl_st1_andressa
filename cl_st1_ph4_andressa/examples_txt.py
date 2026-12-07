#!/usr/bin/env python3
"""
Generate plaintext example files for each factor pole.

Aligned with `examples.py` selection logic:
    - reads the same scores table (scores_only)
    - selects up to 20 human texts per factor pole by nonzero score extremes
    - uses tagged corpus existence checks as in `examples.py`
    - skips texts whose full transcript is unavailable

Additionally, this script makes the `examples/score_details.txt` dependency explicit:
    - fails fast if the file is missing
    - reports any missing (tid, pole) loading-word coverage to missing_loading_words.txt

Outputs:
    examples_txt/f<n>_<pole>/f<n>_<pole>_001.txt
"""

from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

# ============================================================
# PATHS
# ============================================================
SCORES_FILE = Path("sas/output_cl_st1_ph4_andressa/cl_st1_ph4_andressa_scores_only.tsv")

FILE_IDS_PATH = Path("file_ids.txt")           # tid -> relative path (often includes subfolder)
SCORE_DETAILS = Path("examples/score_details.txt")

TAGGED_BASE = Path("corpus/07_tagged")         # align selection behavior with examples.py
FULLTEXT_ROOT = Path("corpus")                 # full transcripts under corpus/05_*
OUT_ROOT = Path("examples_txt")


# ============================================================
# LOAD FILE-ID → RELATIVE PATH MAP (as in examples.py)
# ============================================================
def load_id_map(path: Path) -> dict[str, str]:
    if not path.exists():
        raise SystemExit(f"ERROR: required file missing: {path}")

    out: dict[str, str] = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            file_id, rel = line.strip().split(maxsplit=1)
            out[file_id] = rel
    return out


id_map = load_id_map(FILE_IDS_PATH)


# ============================================================
# LOAD SCORES (same source + semantics as examples.py)
# ============================================================
if not SCORES_FILE.exists():
    raise SystemExit(f"ERROR: required file missing: {SCORES_FILE}")

scores_df = pd.read_csv(SCORES_FILE, sep="\t")

if scores_df.empty or "source" not in scores_df or not scores_df["source"].astype(str).str.strip().str.lower().eq("human").all():
    raise ValueError("Scores must contain only human texts")

# ============================================================
# FACTOR COUNT
# ============================================================
factor_nums = sorted(int(m.group(1)) for c in scores_df.columns
                     if (m := re.fullmatch(r"fac([1-9]\d*)", c)))
print(f"Detected {len(factor_nums)} factors.\n")
if not factor_nums:
    raise SystemExit(f"ERROR: no factor columns 'fac*' found in {SCORES_FILE}")
for fac_num in factor_nums:
    scores_df[f"fac{fac_num}"] = pd.to_numeric(scores_df[f"fac{fac_num}"], errors="raise")


# ============================================================
# LOAD loading words from examples/score_details.txt
#   Make dependency explicit + report missing coverage
# ============================================================
def parse_score_details(path: Path, *, factor_nums: list[int]) -> dict[str, dict[str, list[str]]]:
    """
    Returns:
        loading_words[tid]["f<n>_pos" or "f<n>_neg"] -> list[str]
    """
    out: dict[str, dict[str, list[str]]] = {}
    txt = path.read_text(encoding="utf-8")
    blocks = txt.split("=============================================")

    for b in blocks:
        m = re.search(r"text ID:\s*(t\d+)", b)
        if not m:
            continue

        tid = m.group(1)
        out[tid] = {}

        for f in factor_nums:
            mp = re.search(rf"f{f} pos words \(N=\d+\):[ \t]*(.*)", b)
            mn = re.search(rf"f{f} neg words \(N=\d+\):[ \t]*(.*)", b)

            if mp:
                out[tid][f"f{f}_pos"] = [w.strip() for w in mp.group(1).split(",") if w.strip()]
            if mn:
                out[tid][f"f{f}_neg"] = [w.strip() for w in mn.group(1).split(",") if w.strip()]

    return out


if not SCORE_DETAILS.exists():
    raise SystemExit(
        f"ERROR: required file missing: {SCORE_DETAILS}\n"
        "Run `python score_details.py` to generate it (expected output: examples/score_details.txt)."
    )

loading_words = parse_score_details(SCORE_DETAILS, factor_nums=factor_nums)

# Report when score_details exists but lacks coverage for selected (tid, label)
missing_loading_words: set[tuple[str, str]] = set()


# ============================================================
# PATH RESOLUTION
# ============================================================
def locate_tagged_text(row: pd.Series) -> Path | None:
    """
    Mirrors examples.py's locate_text behavior:
      - use file_ids mapping tid -> rel
      - check TAGGED_BASE / rel first
      - fallback: TAGGED_BASE / human / rel
    """
    tid = row["filename"]
    rel = id_map.get(tid)
    if not rel:
        return None

    p = TAGGED_BASE / rel
    if p.exists():
        return p

    return TAGGED_BASE / "human" / rel


def locate_fulltext(row: pd.Series) -> Path | None:
    """
    Locate the corresponding human transcript, preserving nested paths.
    """
    tid = row["filename"]
    rel = id_map.get(tid)
    if not rel:
        return None

    rel_path = Path(rel)
    if rel_path.parts[0] == "human":
        rel_path = Path(*rel_path.parts[1:])
    return FULLTEXT_ROOT / "05_human" / rel_path


# ============================================================
# OUTPUT WRITER
# ============================================================
def write_plaintext_example(
        *,
        outfile: Path,
        tid: str,
        group: str,
        model: str,
        fulltext_path: Path,
        label: str,
        score_value,
        lw: list[str],
) -> None:
    header: list[str] = [
        f"Text ID: {tid}",
        f"Group: {group}",
        f"Model: {model}",
        f"File:   {fulltext_path}",
        "",
        f"Score ({label}): {score_value}",
        f"Loading words ({label}), N={len(lw)}: {', '.join(lw)}",
        "",
    ]

    body = fulltext_path.read_text(encoding="utf-8", errors="ignore")
    outfile.write_text("\n".join(header) + body, encoding="utf-8")


# ============================================================
# MAIN (selection logic mirrors examples.py)
# ============================================================
missing_files: set[str] = set()

for fac_num in factor_nums:
    col = f"fac{fac_num}"

    for pole, ascending in (("pos", False), ("neg", True)):
        label = f"f{fac_num}_{pole}"
        print(f"→ {label}: selecting human score extremes")

        sorted_df = scores_df.dropna(subset=[col]).sort_values(
            by=[col, "filename"], ascending=[ascending, True])

        out_dir = OUT_ROOT / label
        out_dir.mkdir(parents=True, exist_ok=True)

        ex_id = 1

        # ---------------------------------------
        # TOP GROUP — 20 EXAMPLES
        # ---------------------------------------
        for _, row in sorted_df.iterrows():
            if row[col] == 0:
                continue
            if ex_id > 20:
                break

            tagged_path = locate_tagged_text(row)
            if not tagged_path or not tagged_path.exists():
                missing_files.add(row["filename"])
                continue

            fulltext_path = locate_fulltext(row)
            if not fulltext_path or not fulltext_path.exists():
                missing_files.add(row["filename"])
                continue

            tid = row["filename"]
            lw = loading_words.get(tid, {}).get(label)
            if lw is None:
                missing_loading_words.add((tid, label))
                lw = []

            outfile = out_dir / f"{label}_{ex_id:03d}.txt"
            write_plaintext_example(
                outfile=outfile,
                tid=tid,
                group="human",
                model=str(row.get("model", "human")).strip(),
                fulltext_path=fulltext_path,
                label=label,
                score_value=row[col],
                lw=lw,
            )
            ex_id += 1

        print(f"  ✓ Wrote {ex_id - 1} examples for {label}\n")


# ============================================================
# REPORTS
# ============================================================
if missing_files:
    Path("missing_files.txt").write_text("\n".join(sorted(missing_files)), encoding="utf-8")
    print("⚠ Missing files written to missing_files.txt")

if missing_loading_words:
    report_path = Path("missing_loading_words.txt")
    report_path.write_text(
        "\n".join(f"{tid}\t{label}" for tid, label in sorted(missing_loading_words)),
        encoding="utf-8",
    )
    print(f"⚠ Missing loading words written to {report_path}")

print("\n✓ Done! All plaintext examples written to examples_txt/")