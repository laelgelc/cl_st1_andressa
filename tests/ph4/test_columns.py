import subprocess
import sys
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / "cl_st1_ph4_andressa" / "columns.py"


def test_columns_use_only_human_texts(tmp_path):
    selected = tmp_path / "corpus/09_kw_selected"
    selected.mkdir(parents=True)
    (selected / "keywords.txt").write_text("dog\ncat\n", encoding="utf-8")
    human = tmp_path / "corpus/07_tagged/human"
    (human / "nested").mkdir(parents=True)
    (human / "nested/b.txt").write_text("Dog\tNN\tdog\n", encoding="utf-8")
    (human / "a.txt").write_text("Cat\tNN\tcat\nCat\tNN\tcat\n", encoding="utf-8")
    ai = tmp_path / "corpus/07_tagged/generic_gpt"
    ai.mkdir()
    (ai / "ai.txt").write_text("Cat\tNN\tcat\n", encoding="utf-8")

    subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, check=True)
    assert (tmp_path / "file_ids.txt").read_text().splitlines() == [
        "t000001 human/a.txt", "t000002 human/nested/b.txt"
    ]
    assert (tmp_path / "index_keywords.txt").read_text().splitlines() == [
        "000001 cat", "000002 dog"
    ]
    assert (tmp_path / "columns/000001.txt").read_text().splitlines() == [
        "t000001 human human human 1", "t000002 human human human 0"
    ]
    assert (tmp_path / "columns_clean/000002.txt").read_text().splitlines() == [
        "000002", "0", "1"
    ]


def test_columns_reject_empty_human_corpus(tmp_path):
    selected = tmp_path / "corpus/09_kw_selected"
    selected.mkdir(parents=True)
    (selected / "keywords.txt").write_text("cat\n", encoding="utf-8")
    (tmp_path / "corpus/07_tagged/human").mkdir(parents=True)
    result = subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path,
                            capture_output=True, text=True)
    assert result.returncode != 0
    assert "human" in result.stderr
    assert not (tmp_path / "file_ids.txt").exists()