import importlib.util
from pathlib import Path

import pytest


SCRIPT = Path(__file__).resolve().parents[2] / 'cl_st1_ph4_andressa/latex_factor_summary_table.py'
spec = importlib.util.spec_from_file_location('latex_factor_summary_table', SCRIPT)
summary = importlib.util.module_from_spec(spec)
spec.loader.exec_module(summary)


def test_actual_summary(tmp_path, monkeypatch):
    monkeypatch.chdir(SCRIPT.parent)
    monkeypatch.setattr(summary, 'OUTPUT_FILE', tmp_path / 'factor_summary.tex')
    summary.main()
    table = summary.OUTPUT_FILE.read_text()
    assert '1 & 2851 & 0 & 17.89 & 12.53 & 0.00 & 8.00 & 15.00 & 26.00 & 68.00' in table
    assert '4 & 2851 & 0 & 0.34' in table
    assert 'ANOVA' not in table
    assert all(line.endswith('\\\\') for line in table.splitlines() if ' & ' in line)


def test_missing_values_and_numeric_order(tmp_path, monkeypatch):
    source = tmp_path / 'summary.tsv'
    source.write_text('Variable\tN\tNMiss\tMean\tStdDev\tMin\tP25\tMedian\tP75\tMax\n'
                      'fac10\t1\t0\t2\t.\t2\t2\t2\t2\t2\n'
                      'fac2\t1\t0\t-1\t.\t-1\t-1\t-1\t-1\t-1\n')
    monkeypatch.setattr(summary, 'INPUT_FILE', source)
    monkeypatch.setattr(summary, 'OUTPUT_FILE', tmp_path / 'out.tex')
    summary.main()
    table = summary.OUTPUT_FILE.read_text()
    assert '2 & 1 & 0 & -1.00 & --' in table
    assert table.index('2 & 1') < table.index('10 & 1')


def test_rejects_bad_schema_without_writing(tmp_path, monkeypatch):
    source = tmp_path / 'summary.tsv'
    source.write_text('Variable\tMean\nfac1\t1\n')
    monkeypatch.setattr(summary, 'INPUT_FILE', source)
    monkeypatch.setattr(summary, 'OUTPUT_FILE', tmp_path / 'out.tex')
    with pytest.raises(ValueError, match='Missing factor summary columns'):
        summary.main()
    assert not summary.OUTPUT_FILE.exists()