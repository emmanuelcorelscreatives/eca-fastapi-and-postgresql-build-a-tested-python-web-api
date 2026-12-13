from datetime import datetime, timezone
from pathlib import Path
import json
import subprocess
import sys

root = Path('evidence/review')
root.mkdir(parents=True, exist_ok=True)
run = root / datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
run.mkdir()

command = [
    sys.executable, '-m', 'pytest', '-ra', '-q',
    f'--junit-xml={run / "tests.xml"}',
]
revision_check = subprocess.run(
    ['git', 'rev-parse', '--verify', 'HEAD'],
    capture_output=True, text=True, check=False,
)
revision = revision_check.stdout.strip() if revision_check.returncode == 0 else 'unrecorded'

with (run / 'pytest.txt').open('w', encoding='utf-8') as output:
    result = subprocess.run(
        command, stdout=output, stderr=subprocess.STDOUT, check=False,
    )

(run / 'run.json').write_text(
    json.dumps({
        'utc_run_folder': run.name,
        'revision': revision,
        'command': command,
        'exit_code': result.returncode,
    }, indent=2) + '\n',
    encoding='utf-8',
)
print(f'Evidence folder: {run}')
print(f'pytest exit code: {result.returncode}')
sys.exit(result.returncode)

