"""Tests for alert duplicate suppression (cooldown window + severity escalation)."""

import sqlite3
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from database import Alert, Database


def _alert(severity="medium", alert_type="volume_spike", ticker="AAPL"):
    return Alert(
        id=None,
        alert_type=alert_type,
        company_ticker=ticker,
        company_name="Apple",
        severity=severity,
        message="test",
        details="{}",
        created_at=datetime.now(),
    )


def _backdate_all(db: Database, hours: float):
    with sqlite3.connect(db.db_path) as conn:
        conn.execute(
            "UPDATE alerts SET created_at = datetime('now', ?)", (f"-{hours} hours",)
        )


def test_repeat_within_cooldown_is_suppressed(tmp_path):
    db = Database(str(tmp_path / "t.db"), alert_cooldown_hours=24)
    assert db.save_alert(_alert()) is not None
    _backdate_all(db, 20)  # old 1h window (or 7h in CST) would have let this through
    assert db.save_alert(_alert()) is None


def test_repeat_after_cooldown_is_saved(tmp_path):
    db = Database(str(tmp_path / "t.db"), alert_cooldown_hours=24)
    db.save_alert(_alert())
    _backdate_all(db, 25)
    assert db.save_alert(_alert()) is not None


def test_severity_escalation_is_not_suppressed(tmp_path):
    db = Database(str(tmp_path / "t.db"), alert_cooldown_hours=24)
    db.save_alert(_alert("medium"))
    assert db.save_alert(_alert("high")) is not None
    assert db.save_alert(_alert("medium")) is None  # downgrade after high: suppressed


def test_other_ticker_or_type_not_suppressed(tmp_path):
    db = Database(str(tmp_path / "t.db"), alert_cooldown_hours=24)
    db.save_alert(_alert())
    assert db.save_alert(_alert(ticker="MSFT")) is not None
    assert db.save_alert(_alert(alert_type="momentum")) is not None


def test_batch_save_respects_cooldown(tmp_path):
    db = Database(str(tmp_path / "t.db"), alert_cooldown_hours=24)
    db.save_alert(_alert())
    ids = db.save_alerts_batch([_alert(), _alert("high"), _alert(ticker="MSFT")])
    assert len(ids) == 2
