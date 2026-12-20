import csv
import sqlite3

from pipeline.config import Config
from pipeline.runner import run
from pipeline.transform import transform_chunk

REQ = ["id", "name", "amount", "date"]


def test_transform_cleans_and_rejects():
    rows = [
        {"id": "1", "name": " alice ", "amount": "10.456", "date": "2026-01-05"},
        {"id": "2", "name": "", "amount": "5", "date": "2026-01-05"},
        {"id": "x", "name": "bob", "amount": "5", "date": "2026-01-05"},
        {"id": "4", "name": "dan", "amount": "5", "date": "05/01/2026"},
    ]
    clean, rejected = transform_chunk(rows, REQ)
    assert clean == [(1, "Alice", 10.46, "2026-01-05")]
    assert rejected == 3


def test_end_to_end_and_idempotent(tmp_path):
    inp = tmp_path / "in"
    inp.mkdir()
    with open(inp / "a.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(REQ)
        for i in range(1, 26):
            w.writerow([i, "zed", 1.5, "2026-02-01"])
        w.writerow([99, "", 1, "2026-02-01"])
    cfg = Config(input_dir=str(inp), db_path=str(tmp_path / "w.db"),
                 chunk_size=10, workers=2)
    s1 = run(cfg)
    s2 = run(cfg)  # re-run must not duplicate
    assert (s1.loaded, s1.rejected) == (25, 1)
    assert s2.loaded == 25
    n = sqlite3.connect(cfg.db_path).execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
    assert n == 25
