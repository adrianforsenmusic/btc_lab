import csv
import json

import pandas as pd

from lab import jev_news, paper


def test_main_creates_logs_on_a_clean_checkout(tmp_path, monkeypatch):
    log = tmp_path / "online" / "logs" / "paper_log.csv"
    monkeypatch.setattr(paper, "LOG", log)
    monkeypatch.setattr(paper, "fetch", lambda **_: pd.DataFrame({
        "time": pd.to_datetime(["2026-12-17T12:00:00Z"]),
        "close": [100.0],
        "high": [101.0],
        "low": [99.0],
    }))
    monkeypatch.setattr(
        paper, "compute_lenses", lambda _: pd.DataFrame({"example": [0]})
    )
    monkeypatch.setattr(paper, "run_news_lens", lambda: None)
    monkeypatch.setattr("sys.argv", ["paper"])
    assert not log.parent.parent.exists()

    paper.main()

    with log.open(newline="") as file:
        rows = list(csv.DictReader(file))
    votes = json.loads(log.with_name("latest_votes.json").read_text())
    assert len(rows) == 1
    assert votes == {"tid_utc": rows[0]["tid_utc"], "votes": {"example": 0}}


def test_append_can_create_a_nested_log_directory(tmp_path, monkeypatch):
    log = tmp_path / "online" / "logs" / "paper_log.csv"
    monkeypatch.setattr(paper, "LOG", log)
    assert not log.parent.parent.exists()

    paper.append({"tid_utc": "2026-12-17T12:00:00+00:00"})

    with log.open(newline="") as file:
        assert next(csv.DictReader(file))["tid_utc"] == "2026-12-17T12:00:00+00:00"


def test_news_log_can_create_a_nested_log_directory(tmp_path, monkeypatch):
    logs = tmp_path / "online" / "logs"
    monkeypatch.setattr(jev_news, "LOG_DIR", logs)
    assert not logs.parent.exists()

    jev_news.log_judgments([], 0, 0.0)

    record = json.loads((logs / "news_judgments.jsonl").read_text())
    assert record["vote"] == 0
    assert record["judgments"] == []
