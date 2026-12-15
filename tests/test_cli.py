import json
from verdict.cli import main

def test_pass_bundle(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    code = main(["run", "--task", "demo", "--check", "python3 -c \"print('ok')\"",
                 "--cost-usd", "0.42", "--model", "test-model"])
    assert code == 0
    data = json.loads((tmp_path / "verdict.json").read_text())
    assert data["verdict"] == "PASS"
    assert data["evidence_hash"].startswith("sha256:")

def test_block_on_failure(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    code = main(["run", "--task", "demo", "--check", "python3 -c \"raise SystemExit(1)\""])
    assert code == 1
    data = json.loads((tmp_path / "verdict.json").read_text())
    assert data["verdict"] == "BLOCK"
