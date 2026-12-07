import subprocess
import sys
from pathlib import Path

import pandas as pd


SCRIPT = Path(__file__).resolve().parents[2] / 'cl_st1_ph4_andressa/score_details.py'


def prepare(tmp_path, source='human'):
    sas = tmp_path / 'sas/output_cl_st1_ph4_andressa'
    sas.mkdir(parents=True)
    (tmp_path / 'factors/var_id').mkdir(parents=True)
    pd.DataFrame([{'filename': 't1', 'source': source, 'fac1': 1,
                   'v000001': 1, 'v000002': 1, 'v000003': 0}]).to_csv(
        sas / 'cl_st1_ph4_andressa_scores.tsv', sep='\t', index=False)
    (sas / 'word_labels_format.sas').write_text(
        '"v000001" = "alone"\n"v000002" = "friend"\n"v000003" = "sad"\n')
    (tmp_path / 'factors/var_id/f1_pos_var_id.txt').write_text(
        'v000001 (.5), (v000002 (.4)), v000003 (.3)')
    (tmp_path / 'factors/var_id/f1_neg_var_id.txt').write_text('v000002 (-.5)')
    (tmp_path / 'file_ids.txt').write_text('t1 human/a.txt\n')


def test_human_score_details(tmp_path):
    prepare(tmp_path)
    subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, check=True)
    report = (tmp_path / 'examples/score_details.txt').read_text()
    assert 'filename: human/a.txt' in report
    assert 'f1 score: 1' in report
    assert 'f1 pos words (N=1): alone' in report
    assert 'f1 neg words (N=1): friend' in report


def test_rejects_nonhuman_scores(tmp_path):
    prepare(tmp_path, 'ai')
    result = subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path,
                            capture_output=True, text=True)
    assert result.returncode != 0
    assert 'only human texts' in result.stderr
    assert not (tmp_path / 'examples/score_details.txt').exists()