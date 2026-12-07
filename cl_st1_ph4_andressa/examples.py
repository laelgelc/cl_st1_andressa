#!/usr/bin/env python3
"""
Generate human example text extracts from the nonzero score extremes.
For each factor and pole, select up to 20 available texts.

Requires SAS output:
    sas/output_cl_st1_ph4_andressa/cl_st1_ph4_andressa_scores_only.tsv

Requires:
    factors/f<n>_pos.txt
    factors/f<n>_neg.txt

Requires:
    file_ids.txt mapping t000001 → t001_human.txt
    or
    file_ids.txt mapping t00001 → human/t001_human.txt
"""

import pandas as pd
import re
from pathlib import Path
import unicodedata

# =============================================================================
# PATHS
# =============================================================================
BASE             = Path("corpus/07_tagged")
FACTOR_FOLDER    = Path("factors")
EXAMPLES_DIR     = Path("examples")
SCORES_FILE      = Path("sas/output_cl_st1_ph4_andressa/cl_st1_ph4_andressa_scores_only.tsv")

FILE_IDS_PATH    = Path("file_ids.txt")

# =============================================================================
# LOAD FILE-ID → FILENAME MAP
# =============================================================================

# =============================================================================
# STOP WORDS THAT MUST NOT BE BOLD
# =============================================================================
STOPLIST = {"edith", "doorbell", "michael", "recorded", "attempt", "request"}

# =============================================================================
# LOAD SCORES
# =============================================================================

# =============================================================================
# PARSE PRIMARY LEMMAS
# =============================================================================
def load_primary_lemmas(pole_file: Path):
    lines = pole_file.read_text(encoding='utf-8').splitlines()[1:]
    items = ' '.join(lines).split(',')
    lemmas = set()

    for item in items:
        item = item.strip()
        m = re.match(r'\(?(?P<lem>[A-Za-z0-9_-]+)\s*\(', item)
        if m:
            lemmas.add(m.group('lem'))
    return lemmas

# =============================================================================
# ANNOTATE TEXT
# =============================================================================
def _wrap_emoji_for_latex(s: str) -> str:
    """
    Wrap emoji/symbol-other characters so LuaLaTeX renders them with \\EmojiFont
    (defined in examples/top_header).
    """
    out = []
    for ch in s:
        if unicodedata.category(ch) == "So":
            out.append(r"{\EmojiFont " + ch + "}")
        else:
            out.append(ch)
    return "".join(out)

def annotate_text(text_path: Path, primary_lemmas: set):

    raw = text_path.read_text(encoding="utf-8")

    # ============================================================
    # NEW STEP: REMOVE ALL { and } BEFORE ANY OTHER PROCESSING
    # ============================================================
    raw = raw.replace("{", "").replace("}", "").replace("\\", "")

    tokens = []
    matched = set()

    for line in raw.splitlines():
        parts = line.split()
        if len(parts) < 3:
            continue

        wordform, tag, lemma = parts[0], parts[1], parts[2]

        if lemma in primary_lemmas and lemma not in STOPLIST:
            wordform = r"\textbf{" + wordform + "}"
            matched.add(lemma)

        tokens.append(wordform)

    # Join into a single string
    text = " ".join(tokens)

    # Fix spacing issues
    text = re.sub(r"\b([A-Za-z]+)\s+n['’]t\b", r"\1n't", text)
    text = re.sub(r"\s+([,.!?])", r"\1", text)
    text = re.sub(r'\s+"', '"', text)
    text = re.sub(r'"\s+', '"', text)

    # Escape LaTeX specials
    for ch, rep in {"$": r"\$", "#": r"\#", "&": r"\&", "_": r"\_"}.items():
        text = text.replace(ch, rep)

    # Break sentences into paragraphs
    paras = re.split(r"([.!?])\s+(?=[A-Z])", text)
    paras = ["".join(paras[i:i+2]).strip() for i in range(0, len(paras), 2)]
    paras = [p for p in paras if p]

    # Ensure emoji survive LaTeX
    paras = [_wrap_emoji_for_latex(p) for p in paras]

    return paras, matched

# =============================================================================
# LOCATE TEXT FILE BASED ON GROUP
# =============================================================================
def locate_text(row, id_map):
    rel = id_map.get(row["filename"])
    if not rel:
        return None

    p = BASE / rel
    if p.exists():
        # file_ids.txt already includes the subfolder, e.g. "generic_gpt/t001_gpt.txt"
        return p

    # fallback: old behavior if mapping is only a filename
    return BASE / "human" / rel

# =============================================================================
# SELECT EXAMPLES
# =============================================================================
id_map = {}
with open(FILE_IDS_PATH, encoding="utf-8") as f:
    for line in f:
        file_id, fname = line.strip().split(maxsplit=1)
        id_map[file_id] = fname

scores_df = pd.read_csv(SCORES_FILE, sep="\t")
if scores_df.empty or "source" not in scores_df or not scores_df["source"].astype(str).str.strip().str.lower().eq("human").all():
    raise ValueError("Scores must contain only human texts")
factor_nums = sorted(int(m.group(1)) for c in scores_df.columns
                     if (m := re.fullmatch(r"fac([1-9]\d*)", c)))
if not factor_nums:
    raise ValueError("No factor scores found")
for fac_num in factor_nums:
    scores_df[f"fac{fac_num}"] = pd.to_numeric(scores_df[f"fac{fac_num}"], errors="raise")
EXAMPLES_DIR.mkdir(exist_ok=True, parents=True)
generated = {}
missing_files = set()

for fac_num in factor_nums:
    col = f"fac{fac_num}"

    # =========================================================================
    # TWO POLES: POSITIVE (descending) AND NEGATIVE (ascending)
    # =========================================================================
    for pole, ascending in (("pos", False), ("neg", True)):

        label = f"f{fac_num}_{pole}"
        print(f"→ {label}: selecting human score extremes")
        top_group = "human"

        # Load primary lemmas for this pole
        primary_lemmas = load_primary_lemmas(FACTOR_FOLDER / f"{label}.txt")

        # Sort entire DF by factor polarity
        sorted_df = scores_df.dropna(subset=[col]).sort_values(
            by=[col, "filename"], ascending=[ascending, True])

        out_dir = EXAMPLES_DIR / label
        out_dir.mkdir(parents=True, exist_ok=True)
        generated[label] = []

        ex_id = 1

        # ---------------------------------------
        # TOP GROUP — 20 EXAMPLES
        # ---------------------------------------
        for _, row in sorted_df.iterrows():
            if row[col] == 0:
                continue
            if ex_id > 20:
                break

            tpath = locate_text(row, id_map)
            if not tpath or not tpath.exists():
                missing_files.add(row["filename"])
                continue

            paras, matched = annotate_text(tpath, primary_lemmas)

            raw_fname = id_map.get(row["filename"], row["filename"])
            latex_fname = raw_fname.replace("_", r"\_")

            # LaTeX-escaped group name
            group_latex = top_group.replace("_", r"\_")

            env_title = (
                f"{pole.upper()} Dim {fac_num} – {group_latex} – "
                f"Score {row[col]:.2f} – {latex_fname}"
            )
            env_label = f"ex:{label}_{ex_id:03d}"

            out_file = out_dir / f"{label}_{ex_id:03d}.tex"
            generated[label].append(out_file)

            with open(out_file, "w", encoding="utf-8") as f:
                f.write(r"\begin{textsample}{" + env_title + r"}  \label{" + env_label + "}\n")
                f.write("\n".join(paras))
                f.write("\n" * 2)
                f.write("% matched lemmas: " + ", ".join(sorted(matched)) + "\n")
                f.write(r"\end{textsample}" + "\n")

            ex_id += 1


        print(f"  ✓ Wrote {ex_id-1} examples for {label}\n")

# =============================================================================
# MISSING FILE REPORT
# =============================================================================
if missing_files:
    Path("missing_files.txt").write_text("\n".join(sorted(missing_files)))
    print(f"⚠ Missing files written to missing_files.txt")

# =============================================================================
# BUILD MASTER LATEX FILE
# =============================================================================
top_header_path = EXAMPLES_DIR / "top_header"
if not top_header_path.exists():
    print("\n⚠ top_header missing. Create examples/top_header before compiling LaTeX.\n")

master = EXAMPLES_DIR / "examples.tex"

with open(top_header_path, "r", encoding="utf-8") as f:
    preamble = f.read()

with open(master, "w", encoding="utf-8") as out:
    out.write(preamble + "\n\n")
    out.write(r"\begin{document}" + "\n\n")
    out.write(r"\maketitle" + "\n\n")
    out.write(r"\tableofcontents" + "\n\n")

    for fac_num in factor_nums:
        for pole in ("pos", "neg"):
            label = f"f{fac_num}_{pole}"
            out.write(r"\section{" + f"{pole.upper()} Dim {fac_num}" + "}\n\n")

            for tex in generated[label]:
                out.write(r"\input{" + str(tex.resolve()) + "}\n")

    out.write("\n" + r"\end{document}" + "\n")

print("✓ Created examples/examples.tex")