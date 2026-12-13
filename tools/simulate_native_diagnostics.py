"""Read-only offline journal diagnostics; never authorizes or sends writes."""
from contextlib import closing
from dataclasses import dataclass
import sqlite3
from simulate_native_journal import Journal, JournalBlocked


@dataclass(frozen=True)
class WriteDiagnostics:
    journal_health: str
    reconciliation_required: bool | None
    write_authorized: bool = False
    state: str | None = None
    last_outcome: str | None = None
    last_parameter: int | None = None
    last_confirmed_parameter: int | None = None
    last_confirmed_at: str | None = None
    confirmed: int | None = None
    unchanged: int | None = None
    rejected: int | None = None
    uncertain: int | None = None
    mismatch: int | None = None
    reconciled: int | None = None
    reserved: int | None = None


def snapshot(journal: Journal) -> WriteDiagnostics:
    """One consistent read-only snapshot. Busy/unavailable storage is unknown, not zero."""
    if type(journal) is not Journal:
        raise TypeError('Expected offline Journal')
    try:
        with closing(sqlite3.connect(journal.path.as_uri() + '?mode=ro', uri=True, timeout=1)) as db:
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            state = journal._state(db)
            triggers = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='trigger' AND tbl_name='audit'")}
            if not {'audit_no_update','audit_no_delete'} <= triggers:
                raise JournalBlocked('Missing audit protection')
            counts = dict(db.execute('SELECT outcome, COUNT(*) FROM audit WHERE event=\'completed\' GROUP BY outcome'))
            outcomes = ('confirmed','unchanged','rejected','uncertain','mismatch')
            if not counts.keys() <= set(outcomes):
                raise JournalBlocked('Unknown completion outcome')
            last = db.execute("SELECT outcome,number FROM audit WHERE event='completed' ORDER BY sequence DESC LIMIT 1").fetchone()
            confirmed = db.execute("SELECT number,timestamp FROM audit WHERE event='completed' AND outcome='confirmed' ORDER BY sequence DESC LIMIT 1").fetchone()
            reserved = db.execute("SELECT COUNT(*) FROM audit WHERE event='reserved'").fetchone()[0]
            reconciled = db.execute("SELECT COUNT(*) FROM audit WHERE event='reconciled'").fetchone()[0]
            return WriteDiagnostics('available', state[3] != 'clear', state=state[3],
                last_outcome=last[0] if last else None, last_parameter=last[1] if last else None,
                last_confirmed_parameter=confirmed[0] if confirmed else None,
                last_confirmed_at=confirmed[1] if confirmed else None,
                reserved=reserved, reconciled=reconciled,
                **{key: counts.get(key,0) for key in outcomes})
    except (sqlite3.Error, JournalBlocked, OSError):
        # Do not expose paths, raw responses, tokens or exception messages.
        return WriteDiagnostics('unavailable', None)
