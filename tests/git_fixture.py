"""Git commands for temporary repositories created by the alignment tests."""

import os
import subprocess


def run_fixture_git(repo, *args):
    # Preserve empty values after a Windows test restores os.environ.
    result = subprocess.run(
        ['git', '-C', str(repo), *args],
        env=os.environ.copy(),
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()
