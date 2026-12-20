"""Small, deterministic teaching models for CH20–22."""
from fractions import Fraction as F
from collections import Counter
from dataclasses import asdict
import hashlib
import json
import sqlite3
from contracts import gate
from monitoring import robust_signal

def seasonal_signal(history, period, candidate, **policy):
    """history consists only of reference observations, prior to candidate."""
    return robust_signal([v for p,v in history if p == period],
                         candidate, **policy)

def alert_metrics(pairs):
    """Pairs are (signal, adjudicated defect: True, False or None)."""
    c = Counter(tp=0, fp=0, tn=0, fn=0, unknown=0)
    for signal, defect in pairs:
        if signal not in ('ALERT','NORMAL','UNKNOWN') or (
            defect is not None and type(defect) is not bool):
            raise ValueError("invalid adjudication")
        if signal == 'UNKNOWN' or defect is None:
            c['unknown'] += 1
        elif signal == 'ALERT':
            c['tp' if defect else 'fp'] += 1
        else:
            c['fn' if defect else 'tn'] += 1
    def ratio(a,b):
        return F(a,b) if b else None
    return dict(c, precision=ratio(c['tp'],c['tp']+c['fp']),
                recall=ratio(c['tp'],c['tp']+c['fn']),
                coverage=ratio(sum(c.values())-c['unknown'],sum(c.values())))

def evidence_digest(report):
    """Hash a deterministic serialization of the teaching Evidence record."""
    raw = json.dumps(asdict(report), sort_keys=True, separators=(',',':'),
                     ensure_ascii=False, allow_nan=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()

def create_registry(path=":memory:"):
    db = sqlite3.connect(path, isolation_level=None)
    db.execute("CREATE TABLE IF NOT EXISTS current (slot INTEGER PRIMARY KEY"
               " CHECK(slot=1), snapshot TEXT NOT NULL)")
    db.execute("INSERT OR IGNORE INTO current VALUES (1,'initial')")
    return db

def promote(db, expected, candidate, required, reports):
    """Single registry; caller supplies trusted immutable snapshot identities."""
    if not candidate or candidate == expected:
        raise ValueError("distinct nonempty candidate required")
    verdict, issues = gate(candidate, required, reports)
    if verdict != 'RELEASE':
        return 'HOLD', issues
    db.execute("BEGIN IMMEDIATE")
    try:
        result = db.execute(
            "UPDATE current SET snapshot=? WHERE slot=1 AND snapshot=?",
            (candidate, expected))
        if result.rowcount != 1:
            db.execute("ROLLBACK")
            return 'CONFLICT', ['current-changed']
        db.execute("COMMIT")
        return 'RELEASE', []
    except Exception:
        if db.in_transaction:
            db.execute("ROLLBACK")
        raise
