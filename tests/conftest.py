import json, shutil, sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


@pytest.fixture
def repo(tmp_path):
    """A disposable copy of the repository (without .git or the evidence cache) for mutation tests."""
    dst = tmp_path / "repo"
    shutil.copytree(ROOT, dst, ignore=shutil.ignore_patterns(".git", "evidence-cache", "__pycache__", ".pytest_cache", ".venv"))
    return dst


def load(p):
    return json.loads(Path(p).read_text())


def dump(p, obj):
    Path(p).write_text(json.dumps(obj, indent=2) + "\n")
