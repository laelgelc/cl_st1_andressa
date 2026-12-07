import subprocess
import sys
from pathlib import Path

import pandas as pd


SCRIPT = Path(__file__).resolve().parents[2] / 'cl_st1_ph4_andressa/examples.py'


def prepare(tmp_path, sources=('human', 'human', 'human')):
    (tmp_path / 'sas/output_cl_st1_ph4_andressa').mkdir(parents=True)
    (tmp_path / 'corpus/07_tagged/human').mkdir(parents=True)
    (tmp_path / 'factors').mkdir()
    (tmp_path / 'examples/f1_pos').mkdir(parents=True)
    (tmp_path / 'examples/top_header').write_text('header', encoding='utf-8')
    (tmp_path / 'examples/f1_pos/stale.tex').write_text('stale')
    (tmp_path / 'file_ids.txt').write_text(
        't1 human/a.txt\nt2 human/b.txt\nt3 human/c.txt\n', encoding='utf-8')
    for name in ('a', 'b', 'c'):
        (tmp_path / f'corpus/07_tagged/human/{name}.txt').write_text(
            'Happy JJ happy\n', encoding='utf-8')
    for pole in ('pos', 'neg'):
        (tmp_path / f'factors/f1_{pole}.txt').write_text('header\nhappy (0.5)\n')
    pd.DataFrame({'filename': ['t1', 't2', 't3'], 'source': sources,
                  'fac1': [3, -2, 0]}).to_csv(
        tmp_path / 'sas/output_cl_st1_ph4_andressa/cl_st1_ph4_andressa_scores_only.tsv',
        sep='\t', index=False)


def test_extremes_and_master_ignore_stale_files(tmp_path):
    prepare(tmp_path)
    subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, check=True)
    pos = (tmp_path / 'examples/f1_pos/f1_pos_001.tex').read_text()
    neg = (tmp_path / 'examples/f1_neg/f1_neg_001.tex').read_text()
    assert 'Score 3.00' in pos and r'\textbf{Happy}' in pos
    assert 'Score -2.00' in neg
    assert not (tmp_path / 'examples/f1_pos/f1_pos_003.tex').exists()
    assert 'stale.tex' not in (tmp_path / 'examples/examples.tex').read_text()


def test_rejects_nonhuman_scores(tmp_path):
    prepare(tmp_path, ('human', 'ai', 'human'))
    result = subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path,
                            capture_output=True, text=True)
    assert result.returncode != 0
    assert 'only human texts' in result.stderr