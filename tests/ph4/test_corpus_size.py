import subprocess
import sys
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "cl_st1_ph4_andressa" / "corpus_size.py"


def test_counts_only_valid_human_token_lines(tmp_path):
    human = tmp_path / "corpus/07_tagged/human"
    (human / "nested").mkdir(parents=True)
    (human / "a.txt").write_text(
        "Hello\tUH\thello\n.\tSENT\t.\nmissing\tNN\n  Cat\tNN\tcat\n"
        "école\tNN\técole\n", encoding="utf-8"
    )
    (human / "nested/b.txt").write_text("Dog\tNN\tdog\n", encoding="utf-8")
    ai = tmp_path / "corpus/07_tagged/generic_gpt"
    ai.mkdir()
    (ai / "ai.txt").write_text("Ignore\tNN\tignore\n", encoding="utf-8")

    subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, check=True)
    assert (tmp_path / "corpus_size/corpus_size.tsv").read_text().splitlines() == [
        "Strata\tText Count\tWord Count", "human\t2\t3", "", "overall\t2\t3"
    ]


def test_rejects_missing_or_empty_human_corpus(tmp_path):
    for create in (False, True):
        if create:
            (tmp_path / "corpus/07_tagged/human").mkdir(parents=True)
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path,
                                capture_output=True, text=True)
        assert result.returncode != 0
        assert "human" in result.stderr
        assert not (tmp_path / "corpus_size/corpus_size.tsv").exists()