"""Run every regression suite in tests/ and say which passed.

    python tests/run_all.py              # all suites
    python tests/run_all.py micro mining # only the suites whose names contain these words

Works from a plain shell: when `cl` isn't on PATH, the Visual Studio C++ build tools are found
with vswhere and loaded (vcvars32.bat) for the suites. Exits non-zero if any suite fails or
times out.
"""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
TESTS = ROOT / 'tests'
TIMEOUT_SECONDS = 600
VSWHERE = Path(os.environ.get('ProgramFiles(x86)', r'C:\Program Files (x86)')) / 'Microsoft Visual Studio/Installer/vswhere.exe'


def find_vcvars():
    """Path to vcvars32.bat of the newest Visual Studio with the C++ tools, or None."""
    if not VSWHERE.exists():
        return None
    result = subprocess.run([str(VSWHERE), '-latest', '-products', '*',
                             '-requires', 'Microsoft.VisualStudio.Component.VC.Tools.x86.x64',
                             '-property', 'installationPath'],
                            capture_output=True, text=True, errors='replace')
    for line in result.stdout.splitlines():
        candidate = Path(line.strip()) / 'VC/Auxiliary/Build/vcvars32.bat'
        if line.strip() and candidate.exists():
            return candidate
    return None


def build_environment():
    """The environment the suites run in: this one, plus the Visual Studio tools when needed."""
    if shutil.which('cl'):
        return dict(os.environ), 'cl already on PATH'
    vcvars = find_vcvars()
    if vcvars is None:
        return dict(os.environ), 'no cl and no Visual Studio C++ tools found; suites fall back to what is on PATH'
    # Load vcvars in a cmd shell and read back the environment it leaves.
    result = subprocess.run(f'"{vcvars}" >nul && set', shell=True, capture_output=True, text=True, errors='replace')
    if result.returncode != 0:
        return dict(os.environ), f'loading {vcvars} failed: {result.stderr.strip()}'
    environment = {}
    for line in result.stdout.splitlines():
        name, separator, value = line.partition('=')
        if separator and name:
            environment[name] = value
    return environment, f'loaded {vcvars}'


def main(filters):
    suites = sorted(TESTS.glob('*_regression.py'))
    if filters:
        suites = [suite for suite in suites if any(word in suite.stem for word in filters)]
    if not suites:
        print('No suites match.')
        return 1
    environment, how = build_environment()
    print(f'Build tools: {how}')
    results = []
    for suite in suites:
        started = time.monotonic()
        try:
            run = subprocess.run([sys.executable, str(suite)], cwd=ROOT, env=environment,
                                 capture_output=True, text=True, errors='replace', timeout=TIMEOUT_SECONDS)
            status = 'passed' if run.returncode == 0 else f'FAILED (exit {run.returncode})'
            output = run.stdout + run.stderr
        except subprocess.TimeoutExpired as timeout:
            status = f'FAILED (timed out after {TIMEOUT_SECONDS} s)'
            output = (timeout.stdout or b'').decode(errors='replace') + (timeout.stderr or b'').decode(errors='replace')
        seconds = time.monotonic() - started
        results.append((suite.name, status))
        print(f'{suite.name:32} {status} ({seconds:.1f} s)', flush=True)
        if status != 'passed':
            print('    ' + '\n    '.join(output.strip().splitlines()[-40:]))
    passed = sum(status == 'passed' for _, status in results)
    print(f'{passed} of {len(results)} suites passed.')
    return 0 if passed == len(results) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
