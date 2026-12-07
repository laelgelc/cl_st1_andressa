import importlib.util
from pathlib import Path

import pandas as pd
import pytest


SCRIPT = Path(__file__).resolve().parents[2] / "cl_st1_ph4_andressa/latex_boxplots/latex_boxplots.py"
spec = importlib.util.spec_from_file_location("latex_boxplots_ph4", SCRIPT)
boxplots = importlib.util.module_from_spec(spec)
spec.loader.exec_module(boxplots)


def test_human_distributions_and_mosaic(tmp_path, monkeypatch):
    scores = tmp_path / "scores.tsv"
    pd.DataFrame({"source": ["Human"] * 5, "fac1": [0, 1, 2, 3, 100],
                  "fac2": [1, 1, 1, 1, 1]}).to_csv(scores, sep="\t", index=False)
    monkeypatch.setattr(boxplots, "INPUT_FILE", scores)
    monkeypatch.setattr(boxplots, "OUTPUT_DIR", tmp_path / "slides")
    boxplots.main()
    plot = (boxplots.OUTPUT_DIR / "boxplot_f1_human.tex").read_text()
    assert "upper whisker=3" in plot
    assert "(1,100)" in plot
    assert "R²" not in plot and "human" in plot
    mosaic = (boxplots.OUTPUT_DIR / "mosaic_human.tex").read_text()
    assert "Dim. 1 Score" in mosaic and "Dim. 2 Score" in mosaic


def test_rejects_nonhuman_and_empty_scores(tmp_path, monkeypatch):
    scores = tmp_path / "scores.tsv"
    monkeypatch.setattr(boxplots, "INPUT_FILE", scores)
    monkeypatch.setattr(boxplots, "OUTPUT_DIR", tmp_path / "slides")
    for sources in (["human", "ai"], []):
        pd.DataFrame({"source": sources, "fac1": [1] * len(sources)}).to_csv(
            scores, sep="\t", index=False
        )
        with pytest.raises(ValueError):
            boxplots.main()
    assert not boxplots.OUTPUT_DIR.exists()


def test_actual_phase4_scores(tmp_path, monkeypatch):
    monkeypatch.setattr(boxplots, "OUTPUT_DIR", tmp_path / "slides")
    boxplots.main()
    for dim in range(1, 5):
        assert (boxplots.OUTPUT_DIR / f"boxplot_f{dim}_human.tex").is_file()
    assert (boxplots.OUTPUT_DIR / "mosaic_human.tex").is_file()