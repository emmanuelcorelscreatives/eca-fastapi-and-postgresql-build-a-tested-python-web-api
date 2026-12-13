"""Exercise exact saved L47 capture script, mocking subprocesses, never running pytest/git children."""
import json
from pathlib import Path
import runpy
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT, = (ROOT/'modules/09/lessons').glob('47-*/practice/review_run.py')


@pytest.mark.parametrize('pytest_exit,git_exit', [(0,0),(1,0),(5,128)])
def test_exact_review_script_records_child_exit_without_claiming_acceptance(
        pytest_exit, git_exit, tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    calls = []
    revision = 'a'*40

    def fake_run(command, **kwargs):
        calls.append(command)
        if command == ['git','rev-parse','--verify','HEAD']:
            assert kwargs == {'capture_output':True, 'text':True, 'check':False}
            return subprocess.CompletedProcess(command, git_exit, revision+'\n' if not git_exit else '', '')
        assert command[:5] == [sys.executable,'-m','pytest','-ra','-q']
        assert len(command) == 6 and command[5].startswith('--junit-xml=')
        assert kwargs['check'] is False and kwargs['stderr'] is subprocess.STDOUT
        kwargs['stdout'].write('SYNTHETIC child output; no real suite executed\n')
        # A launcher error may leave no XML, which the script does not validate.
        if pytest_exit != 5:
            xml = Path(command[5].split('=',1)[1])
            xml.write_text('<testsuites><testsuite tests="1" failures="0" skipped="1"/></testsuites>')
        return subprocess.CompletedProcess(command, pytest_exit)

    monkeypatch.setattr(subprocess,'run',fake_run)
    with pytest.raises(SystemExit) as stopped:
        runpy.run_path(str(SCRIPT),run_name='__main__')
    assert stopped.value.code == pytest_exit
    run, = (tmp_path/'evidence/review').iterdir()
    metadata = json.loads((run/'run.json').read_text())
    assert metadata['exit_code'] == pytest_exit and metadata['utc_run_folder'] == run.name
    assert metadata['revision'] == (revision if not git_exit else 'unrecorded')
    assert metadata['command'] == calls[1]
    assert len(calls) == 2
    assert 'SYNTHETIC' in (run/'pytest.txt').read_text()
    assert (run/'tests.xml').exists() == (pytest_exit != 5)
    assert f'pytest exit code: {pytest_exit}' in capsys.readouterr().out


def test_exact_script_does_not_overwrite_an_existing_timestamp_folder(tmp_path, monkeypatch):
    # The real source uses mkdir(exist_ok=False) for each run directory.
    import ast
    tree = ast.parse(SCRIPT.read_text())
    call, = [n for n in ast.walk(tree) if isinstance(n,ast.Call)
             and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name)
             and n.func.value.id=='run' and n.func.attr=='mkdir']
    assert call.args == [] and call.keywords == []
