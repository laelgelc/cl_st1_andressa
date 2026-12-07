import subprocess
import sys
from pathlib import Path


PHASE = Path(__file__).resolve().parents[2] / "cl_st1_ph4_andressa"


def run(script, *args):
    return subprocess.run(
        [sys.executable, str(PHASE / script), *map(str, args)],
        check=True, capture_output=True, text=True,
    )


def test_frequency_and_selection(tmp_path):
    human = tmp_path / "human"
    human.mkdir()
    (human / "one.txt").write_text(
        "Cats\tNNS\tcat\nCats\tNNS\tcat\nBe\tVB\tbe\n"
        "Hello\tNN\t<unknown>\nquickly\tRB\tquickly\n"
        "x\tNN\tx\na-b\tNN\ta-b\n", encoding="utf-8"
    )
    (human / "two.txt").write_text("Cats\tNNS\tcat\nDog\tNN\tdog\n", encoding="utf-8")
    frequency = tmp_path / "frequency"
    run("keylemmas.py", "--input", human, "--output", frequency)
    rows = (frequency / "human.txt").read_text(encoding="utf-8").splitlines()
    assert rows[0].split() == ["lemma", "frequency"]
    assert rows[1].split() == ["cat", "3"]
    assert {tuple(row.split()) for row in rows[2:]} == {
        ("hello", "1"), ("dog", "1"), ("a-b", "1")
    }

    selected = tmp_path / "selected"
    run("select_kws_stratified.py", "--input", frequency / "human.txt",
        "--output", selected, "--max-total", "2")
    assert (selected / "human.txt").read_text().splitlines() == ["cat", "dog"]
    assert (selected / "keywords.txt").read_text().splitlines() == ["cat", "dog"]


def test_limits_and_filtering(tmp_path):
    table = tmp_path / "human.txt"
    table.write_text("lemma frequency\ninvalid-word 5000\n" + "".join(
        f"word{chr(97 + i // 676)}{chr(97 + i // 26 % 26)}{chr(97 + i % 26)} 1\n"
        for i in range(1100)
    ), encoding="utf-8")
    output = tmp_path / "output"
    run("select_kws_stratified.py", "--input", table, "--output", output)
    assert len((output / "keywords.txt").read_text().splitlines()) == 1000
    run("select_kws_stratified.py", "--input", table, "--output", output,
        "--max-total", 575)
    assert len((output / "keywords.txt").read_text().splitlines()) == 575
    assert "invalid-word" not in (output / "keywords.txt").read_text()