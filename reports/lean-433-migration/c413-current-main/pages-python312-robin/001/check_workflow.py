"""Check this bounded CI successor against its actual historical predecessor.

Usage at the repository root: python path/to/check_workflow.py (requires PyYAML).
This checks the workflow structure, not Linux execution or publication.
"""
import hashlib
import subprocess
from pathlib import Path

import yaml

BASE = '293df073e9562c2f82d33f100fc7ac20cb704cb8'
WORKFLOW = '.github/workflows/pages.yml'


def check():
    old = yaml.safe_load(subprocess.check_output(['git', 'show', BASE + ':' + WORKFLOW]))
    raw = Path(WORKFLOW).read_bytes().replace(b'\r\n', b'\n')
    new = yaml.safe_load(raw)
    old_jobs, new_jobs = old.pop('jobs'), new.pop('jobs')
    assert new == old, 'trigger, permissions or concurrency changed'
    robin = new_jobs.pop('robin-export')
    setup = {'uses': 'actions/setup-python@v5', 'with': {'python-version': '3.12'}}
    assert robin == {
        'runs-on': 'ubuntu-latest', 'permissions': {'contents': 'read'}, 'steps': [
            {'uses': 'actions/checkout@v5', 'with': {'fetch-depth': 0}}, setup,
            {'run': 'python3 -m pip install --only-binary=numpy -r requirements-executable.txt'},
            {'run': 'python3 -X faulthandler tools/export_robin_evolution.py --task QBE-ROBIN-BE-WARM-001 --arm warm'},
        ]}, 'Robin gate, authority or execution policy changed'
    verify = new_jobs['verify']
    assert verify['needs'] == ['qcb-contracts', 'robin-export']
    verify['needs'] = 'qcb-contracts'
    assert verify['steps'].pop(1) == setup
    install = next(s for s in verify['steps'] if s.get('name') == 'Install executable-verification dependencies')
    assert install['run'].count(' --only-binary=numpy') == 1
    install['run'] = install['run'].replace(' --only-binary=numpy', '')
    assert new_jobs == old_jobs, 'original verification or deployment gates changed'
    return hashlib.sha256(raw).hexdigest()


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('assertions must be enabled')
    print('Workflow structure verified; LF SHA256:', check())
