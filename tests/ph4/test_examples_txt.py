import subprocess
import sys
from pathlib import Path

import pandas as pd


SCRIPT = Path(__file__).resolve().parents[2] / 'cl_st1_ph4_andressa/examples_txt.py'


def prepare(tmp_path, sources=('human', 'human', 'human')):
    sas = tmp_path / 'sas/output_cl_st1_ph4_andressa'
    sas.mkdir(parents=True)
    tagged = tmp_path / 'corpus/07_tagged/human/nested'
    full = tmp_path / 'corpus/05_human/nested'
    tagged.mkdir(parents=True)
    full.mkdir(parents=True)
    (tmp_path / 'examples').mkdir()
    (tmp_path / 'file_ids.txt').write_text(
        't1 human/nested/a.txt\nt2 human/nested/b.txt\nt3 human/nested/c.txt\n')
    for name in ('a', 'b', 'c'):
        (tagged / f'{name}.txt').write_text('token NN token\n')
        (full / f'{name}.txt').write_text(f'Full text {name}')
    (tmp_path / 'examples/score_details.txt').write_text(
        '=============================================\ntext ID: t1\n'
        'f1 pos words (N=0): \nf1 neg words (N=1): sad\n'
        '=============================================\ntext ID: t2\n'
        'f1 pos words (N=1): happy\nf1 neg words (N=0): \n')
    pd.DataFrame({'filename': ['t2', 't1', 't3'], 'source': sources,
                  'fac1': [3, 3, -2]}).to_csv(
        sas / 'cl_st1_ph4_andressa_scores_only.tsv', sep='\t', index=False)


def test_human_extremes_nested_paths_and_loading_words(tmp_path):
    prepare(tmp_path)
    subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, check=True)
    pos = (tmp_path / 'examples_txt/f1_pos/f1_pos_001.txt').read_text()
    neg = (tmp_path / 'examples_txt/f1_neg/f1_neg_001.txt').read_text()
    assert 'Text ID: t1' in pos and 'Full text a' in pos
    assert 'Loading words (f1_pos), N=0: ' in pos
    assert 'Text ID: t3' in neg and 'Full text c' in neg
    assert 't3\tf1_neg' in (tmp_path / 'missing_loading_words.txt').read_text()


def test_rejects_nonhuman_scores(tmp_path):
    prepare(tmp_path, ('human', 'ai', 'human'))
    result = subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path,
                            capture_output=True, text=True)
    assert result.returncode != 0
    assert 'only human texts' in result.stderr


def test_missing_fulltext_is_reported(tmp_path):
    prepare(tmp_path)
    (tmp_path / 'corpus/05_human/nested/a.txt').unlink()
    subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, check=True)
    assert 'Text ID: t2' in (tmp_path / 'examples_txt/f1_pos/f1_pos_001.txt').read_text()
    assert 't1' in (tmp_path / 'missing_files.txt').read_text()