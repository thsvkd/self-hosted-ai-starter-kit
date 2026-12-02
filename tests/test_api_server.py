import sys
from pathlib import Path

from fastapi.testclient import TestClient

SCRIPTS = Path(__file__).resolve().parent.parent / "python_scripts"
sys.path.insert(0, str(SCRIPTS))
from api_server import app  # noqa: E402

client = TestClient(app)


def run(path):
    return client.post("/run-script", json={"script_path": str(path)})


def test_runs_script_in_scripts_dir():
    r = run(SCRIPTS / "test.py")
    assert r.status_code == 200 and r.json()["output"].strip() == "hello world"


def test_rejects_paths_outside_or_missing_with_same_response():
    bad = [
        Path(__file__),  # outside
        SCRIPTS / ".." / "tests" / "test_api_server.py",  # traversal
        SCRIPTS / "missing.py",  # missing
        SCRIPTS / "api_server.py",  # the server itself
        "/etc/passwd",
    ]
    for p in bad:
        r = run(p)
        assert r.status_code == 400 and r.json() == {"detail": "Invalid script_path"}, p
