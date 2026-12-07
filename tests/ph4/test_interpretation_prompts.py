import subprocess
import sys
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[2] / 'cl_st1_ph4_andressa/interpretation_prompts.py'


def prepare(tmp_path):
    for folder in ('factors', 'examples', 'examples_txt/f1_pos',
                   'sas/output_cl_st1_ph4_andressa'):
        (tmp_path / folder).mkdir(parents=True)
    (tmp_path / 'factors/f1_pos.txt').write_text('alone (.5)')
    (tmp_path / 'examples/score_details.txt').write_text(
        'text ID: t1\nf1 score: 3\nf1 pos words (N=1): alone\n'
        'f1 neg words (N=0): \n')
    (tmp_path / 'examples_txt/f1_pos/f1_pos_001.txt').write_text(
        'Text ID: t1\nScore: 3\nA human example\n')
    (tmp_path / 'sas/output_cl_st1_ph4_andressa/factor_summary.tsv').write_text(
        'Variable\tN\tMean\nfac1\t10\t2.5\nfac2\t10\t8\n')


def test_human_prompt_uses_matching_summary_and_examples(tmp_path):
    prepare(tmp_path)
    subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path, check=True)
    prompt = (tmp_path / 'interpretation/input/f1_pos.txt').read_text()
    assert 'fac1\t10\t2.5' in prompt
    assert 'fac2\t10\t8' not in prompt
    assert 'A human example' in prompt
    assert 'Loading words for this example (pos): alone' in prompt
    assert 'human-authored' in prompt
    assert 'Check the score sign' in prompt
    assert 'MEAN SOURCE SCORES' not in prompt
    assert 'which group' not in prompt


def test_missing_factor_summary_fails(tmp_path):
    prepare(tmp_path)
    (tmp_path / 'factors/f2_neg.txt').write_text('sad (-.5)')
    (tmp_path / 'sas/output_cl_st1_ph4_andressa/factor_summary.tsv').write_text(
        'Variable\tN\tMean\nfac1\t10\t2.5\n')
    result = subprocess.run([sys.executable, str(SCRIPT)], cwd=tmp_path,
                            capture_output=True, text=True)
    assert result.returncode != 0
    assert 'Missing factor summary for fac2' in result.stderr