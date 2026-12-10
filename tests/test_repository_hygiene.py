import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_gitignore_has_required_local_artifact_rules():
    patterns = set((ROOT / ".gitignore").read_text(encoding="utf-8").splitlines())

    assert ".venv/" in patterns
    assert "**/__pycache__/" in patterns
    assert ".pytest_cache/" in patterns


def test_virtual_environments_and_python_caches_are_not_tracked():
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=ROOT,
        check=True,
        capture_output=True,
    )
    tracked = [
        path.decode()
        for path in result.stdout.split(b"\0")
        if path
    ]

    assert not [
        path for path in tracked
        if ".venv/" in path or "__pycache__/" in path
    ]
