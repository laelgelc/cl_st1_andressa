import importlib.util
import sys
import types
from pathlib import Path
from unittest.mock import Mock


SCRIPT = Path(__file__).resolve().parents[2] / 'cl_st1_ph4_andressa/generate_interpretation_gpt.py'


def load_script(monkeypatch):
    monkeypatch.setitem(sys.modules, 'dotenv', types.SimpleNamespace(load_dotenv=lambda **kwargs: None))
    monkeypatch.setitem(sys.modules, 'openai', types.SimpleNamespace(OpenAI=object))
    spec = importlib.util.spec_from_file_location('generate_interpretation_gpt', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_default_model_and_request_without_temperature(monkeypatch):
    module = load_script(monkeypatch)
    monkeypatch.setattr(sys, 'argv', ['script', '--input', 'input', '--output', 'output'])
    args = module.parse_args()
    assert args.model == 'gpt-6.2-sol'

    client = Mock()
    client.responses.create.return_value.output_text = 'Interpretation'
    assert module.call_api(client=client, model=args.model, full_prompt='Human prompt',
                           max_output_tokens=9000) == 'Interpretation'
    client.responses.create.assert_called_once_with(
        model='gpt-6.2-sol', input=[{'role': 'user', 'content': 'Human prompt'}],
        max_output_tokens=9000)


def test_pipeline_specifies_model():
    pipeline = SCRIPT.with_name('cl_st2_ph4_andressa.sh').read_text()
    assert '--model gpt-6.2-sol' in pipeline