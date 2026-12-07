#!/usr/bin/env python3
"""
Generate TikZ boxplots of human factor-score distributions in LaTeX.

Reads:
    ../sas/output_cl_st1_ph4_andressa/cl_st1_ph4_andressa_scores_only.tsv

Writes:
    slides/boxplot_f<dim>_human.tex
    slides/mosaic_human.tex
"""
import re
from pathlib import Path

import pandas as pd
from tqdm import tqdm

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "../sas/output_cl_st1_ph4_andressa/cl_st1_ph4_andressa_scores_only.tsv"
OUTPUT_DIR = BASE_DIR / "slides"


def latex_escape(text: str) -> str:
    reps = {
        "\\": r"\textbackslash{}",
        "_": r"\_",
        "%": r"\%",
        "&": r"\&",
        "#": r"\#",
        "{": r"\{",
        "}": r"\}",
        "^": r"\textasciicircum{}",
        "~": r"\textasciitilde{}",
    }
    for o, e in reps.items():
        text = text.replace(o, e)
    return text


def compute_boxplot_stats(s: pd.Series):
    q1, med, q3 = s.quantile([0.25, 0.5, 0.75])
    iqr = q3 - q1
    return (
        s[s >= q1 - 1.5 * iqr].min(),
        q1,
        med,
        q3,
        s[s <= q3 + 1.5 * iqr].max(),
    )


def detect_dims(df: pd.DataFrame) -> list[int]:
    """
    Detect available factor dimensions from columns fac1, fac2, ...
    """
    fac_cols = [c for c in df.columns if re.fullmatch(r"fac\d+", str(c))]
    dims = sorted({int(str(c)[3:]) for c in fac_cols})
    if not dims:
        raise RuntimeError(f"No fac<n> columns found in {INPUT_FILE}")
    return dims


def generate_boxplot(
        df: pd.DataFrame,
        dim: int,
        group_var: str,
        suffix: str,
        caption: str,
):
    col = f"fac{dim}"
    means = df.groupby(group_var)[col].mean().sort_values(ascending=False)
    groups = means.index.tolist()
    labels = [latex_escape(str(g)) for g in groups]
    total = len(groups)

    tex = [
        r"\begin{figure}[H]",
        r"\centering",
        r"\hspace*{-.25in}",
        r"\begin{tikzpicture}",
        r"\begin{axis}[",
        r"  boxplot/draw direction=y,",
        r"  enlarge x limits=0.01,",
        r"  every boxplot/.style={draw=black, fill=blue!25},",
        f"  ylabel={{Dim. {dim} Score}},",
        r"  ylabel style={font=\scriptsize},",
        r"  height=0.45\textheight, width=\textwidth,",
        r"  yticklabel style={font=\footnotesize},",
        r"  x tick label style={rotate=60, anchor=east, font=\scriptsize},",
        r"  x=7.5,",
        f"  xtick={{1,...,{total}}},",
        r"  xticklabels={",
        ",\n  ".join(labels),
        r"},",
        r"]",
        f"\\addplot[red, densely dashed] coordinates {{(0.5,0) ({total + 0.5},0)}};",
    ]

    for i, grp in enumerate(groups, start=1):
        vals = df[df[group_var] == grp][col]
        lw, q1, med, q3, uw = compute_boxplot_stats(vals)

        # outliers
        iqr = q3 - q1
        out = vals[(vals < q1 - 1.5 * iqr) | (vals > q3 + 1.5 * iqr)]
        if not out.empty:
            coords = " ".join(f"({i},{v})" for v in sorted(out))
            tex.append(
                rf"\addplot+[only marks, mark=*, mark options={{fill=black, mark size=.8pt}}] coordinates {{{coords}}};"
            )

        # box
        tex += [
            r"\addplot+[solid, draw=black, fill=blue!25, boxplot prepared={",
            f"  lower whisker={lw},",
            f"  lower quartile={q1},",
            f"  median={med},",
            f"  upper quartile={q3},",
            f"  upper whisker={uw}",
            r"}] coordinates {};",
        ]

        # mean point
        tex.append(
            f"\\addplot[only marks, mark=*, draw=red, fill=red, mark size=1.2pt] coordinates {{({i},{vals.mean()})}};"
        )

    tex += [
        r"\end{axis}",
        r"\end{tikzpicture}",
        f"\\caption{{{caption}}}",
        f"\\label{{fig:means_f{dim}_{suffix}}}",
        r"\end{figure}",
    ]

    (OUTPUT_DIR / f"boxplot_f{dim}_{suffix}.tex").write_text("\n".join(tex), encoding="utf-8")


def generate_mosaic(suffix: str, caption: str, dims: list[int]):
    """
    Build a mosaic by reusing the already-written boxplot tex files.
    """
    blocks = []
    for dim in dims:
        fn = OUTPUT_DIR / f"boxplot_f{dim}_{suffix}.tex"
        lines = fn.read_text(encoding="utf-8").splitlines()
        start = next(i for i, l in enumerate(lines) if l.strip().startswith(r"\hspace*"))
        end = next(i for i, l in enumerate(lines) if l.strip() == r"\end{tikzpicture}")
        blocks.append("\n".join(lines[start : end + 1]))

    mos = [r"\begin{figure}[ht]", r"\centering"]

    for i, block in enumerate(blocks):
        mos += [
            r"\begin{minipage}[t]{0.24\textwidth}",
            r"\centering",
            block,
            r"\end{minipage}\hfill",
        ]
        if (i + 1) % 4 == 0 and i + 1 < len(blocks):
            mos.append(r"\par\medskip")

    mos += [
        f"\\caption{{{caption}}}",
        rf"\label{{fig:mosaic_{suffix}}}",
        r"\end{figure}",
    ]

    out_path = OUTPUT_DIR / f"mosaic_{suffix}.tex"
    out_path.write_text("\n".join(mos), encoding="utf-8")


def main():
    df = pd.read_csv(INPUT_FILE, sep="\t")
    if "source" not in df or df.empty:
        raise ValueError("Scores must contain human texts and a source column")
    df["source"] = df["source"].astype(str).str.strip().str.lower()
    if not df["source"].eq("human").all():
        raise ValueError("Scores contain non-human or missing sources")
    dims = detect_dims(df)
    for dim in dims:
        col = f"fac{dim}"
        df[col] = pd.to_numeric(df[col], errors="raise")
        if df[col].notna().sum() == 0:
            raise ValueError(f"No scores available for {col}")
    OUTPUT_DIR.mkdir(exist_ok=True, parents=True)
    for dim in tqdm(dims, desc="Human distributions"):
        cap = f"Human factor-score distribution for Dimension {dim}"
        generate_boxplot(df, dim, "source", "human", cap)

    generate_mosaic("human", "Human factor-score distributions", dims)

    print(f"All boxplots & mosaics saved to {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()