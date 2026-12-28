"""Olympus mission/governance persistence, never a native task lifecycle store.

The trusted host supplies identities and event IDs; this module cannot authenticate
an author, an approver, or the origin of an event. See docs/v1.2/PLANNING_ROOM.md.
"""

from contextlib import contextmanager
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from uuid import uuid4

from .contracts import DOMAIN_OWNERS, ROLES


class PlanningRoom:
    """A local, file-backed ledger. Use only a dedicated Olympus database path."""

    def __init__(self, path):
        try:
            path = Path(path).resolve()
        except (OSError, ValueError, TypeError, RuntimeError):
            raise ValueError('invalid mission ledger path') from None
        if path.name.casefold() == 'kanban.db':
            raise ValueError('native task database is not a mission ledger')
        self._db = None
        try:
            self._db = sqlite3.connect(path, isolation_level=None)
            self._db.row_factory = sqlite3.Row
            self._db.execute('PRAGMA foreign_keys = ON')
            # Refuse unrelated databases before creating any ledger tables.
            tables = {row[0] for row in self._db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'")}
            if tables and tables != {'olympus_missions', 'olympus_events'}:
                raise ValueError('database is not a dedicated mission ledger')
            self._db.executescript('''
                BEGIN IMMEDIATE;
                CREATE TABLE IF NOT EXISTS olympus_missions (
                    mission_id TEXT PRIMARY KEY,
                    source_event_id TEXT NOT NULL UNIQUE,
                    original_intent TEXT NOT NULL,
                    lead_owner TEXT NOT NULL,
                    participants TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS olympus_events (
                    sequence INTEGER PRIMARY KEY,
                    event_id TEXT NOT NULL UNIQUE,
                    mission_id TEXT NOT NULL REFERENCES olympus_missions(mission_id),
                    kind TEXT NOT NULL,
                    payload TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );
                COMMIT;
            ''')
        except (sqlite3.Error, ValueError):
            self.close()
            raise ValueError('cannot open dedicated mission ledger') from None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()

    def close(self):
        if self._db is not None:
            self._db.close()
            self._db = None

    @staticmethod
    def _text(value, field, limit=256):
        if not isinstance(value, str) or not value.strip() or len(value) > limit or '\x00' in value:
            raise ValueError(f'invalid {field}')
        try:
            value.encode('utf-8')
        except UnicodeEncodeError:
            raise ValueError(f'invalid {field}') from None
        return value

    @staticmethod
    def _json(value):
        return json.dumps(value, sort_keys=True, separators=(',', ':'))

    @contextmanager
    def _transaction(self):
        if self._db is None:
            raise ValueError('mission ledger is closed')
        try:
            self._db.execute('BEGIN IMMEDIATE')
            yield self._db
            self._db.execute('COMMIT')
        except Exception as exc:
            if self._db.in_transaction:
                self._db.rollback()
            if isinstance(exc, sqlite3.Error):
                raise ValueError('mission ledger operation failed') from None
            raise

    def intake(self, source_event_id, original_intent, lead_owner, participants):
        self._text(source_event_id, 'source event id')
        self._text(original_intent, 'original intent', 16000)
        self._text(lead_owner, 'lead owner')
        if lead_owner not in DOMAIN_OWNERS:
            raise ValueError('lead must be a canonical domain owner')
        if not isinstance(participants, (list, tuple)) or not 1 <= len(participants) <= 32:
            raise ValueError('invalid participants')
        for participant in participants:
            self._text(participant, 'participant')
            if participant not in ROLES:
                raise ValueError('unknown canonical council participant')
        if len(set(participants)) != len(participants) or lead_owner not in participants:
            raise ValueError('invalid participants or lead owner')
        payload = dict(original_intent=original_intent, lead_owner=lead_owner,
                       participants=sorted(participants))
        with self._transaction() as db:
            existing = db.execute(
                'SELECT * FROM olympus_events WHERE event_id = ?', (source_event_id,)).fetchone()
            if existing:
                if existing['kind'] != 'intake' or existing['payload'] != self._json(payload):
                    raise ValueError('conflicting event replay')
                mission_id = existing['mission_id']
            else:
                mission_id = str(uuid4())
                now = datetime.now(timezone.utc).isoformat()
                db.execute('INSERT INTO olympus_missions VALUES (?, ?, ?, ?, ?, ?)',
                                 (mission_id, source_event_id, original_intent, lead_owner,
                                  self._json(payload['participants']), now))
                db.execute('''INSERT INTO olympus_events
                    (event_id, mission_id, kind, payload, created_at) VALUES (?, ?, ?, ?, ?)''',
                                 (source_event_id, mission_id, 'intake', self._json(payload), now))
        return self.get(mission_id)

    def get(self, mission_id):
        self._text(mission_id, 'mission id')
        if self._db is None:
            raise ValueError('mission ledger is closed')
        row = self._db.execute('SELECT * FROM olympus_missions WHERE mission_id = ?',
                               (mission_id,)).fetchone()
        if row is None:
            raise ValueError('unknown mission')
        result = dict(row)
        result['participants'] = json.loads(result['participants'])
        plan = self._db.execute('''SELECT payload FROM olympus_events
            WHERE mission_id = ? AND kind = 'plan' ORDER BY sequence DESC LIMIT 1''',
                                (mission_id,)).fetchone()
        result['plan'] = ({key: value for key, value in json.loads(plan['payload']).items()
                           if key in ('version', 'text')} if plan else None)
        links = self._db.execute('''SELECT payload FROM olympus_events
            WHERE mission_id = ? AND kind = 'task_link' ORDER BY sequence''',
                                 (mission_id,)).fetchall()
        result['task_ids'] = list(dict.fromkeys(json.loads(row['payload'])['task_id'] for row in links))
        return result

    def contribute(self, mission_id, author, text, event_id):
        self._text(author, 'author')
        self._text(text, 'contribution text', 16000)
        return self._append(mission_id, 'contribution', dict(author=author, text=text), event_id, author)

    def record_decision(self, mission_id, actor, text, event_id):
        self._text(actor, 'actor')
        self._text(text, 'decision text', 16000)
        return self._append(mission_id, 'decision', dict(actor=actor, text=text), event_id, actor)

    def update_plan(self, mission_id, actor, text, event_id):
        """Append a participant-authored snapshot; never change original intent."""
        self._text(actor, 'actor')
        self._text(text, 'plan text', 16000)
        return self._append(mission_id, 'plan', dict(actor=actor, text=text), event_id, actor)

    def approve(self, mission_id, approver, scope, event_id, *, authenticated=False):
        """Record the trusted host's authentication attestation, not proof of auth."""
        if authenticated is not True:
            raise ValueError('authenticated approver required from trusted host')
        self._text(approver, 'approver')
        self._text(scope, 'approval scope', 4000)
        return self._append(mission_id, 'approval', dict(approver=approver, scope=scope), event_id)

    def record_handoff(self, mission_id, source, target, task_id, event_id):
        """Record a host-attested handoff through the canonical Orchestrator."""
        self._text(task_id, 'task id')
        mission = self.get(mission_id)
        routed = (source == 'orchestrator' and target in DOMAIN_OWNERS) or (target == 'orchestrator' and source in DOMAIN_OWNERS)
        if not routed or source not in mission['participants'] or target not in mission['participants']:
            raise ValueError('handoff must use selected owners and orchestrator')
        return self._append(mission_id, 'handoff', dict(source=source, target=target, task_id=task_id), event_id, source)

    def capture_access(self, event):
        """Persist sanitized dispatch metadata; not task lifecycle or authorization."""
        fields = {'status', 'principal', 'mission_id', 'task_id', 'capability'}
        if not isinstance(event, dict) or set(event) != fields:
            raise ValueError('invalid access audit event')
        if event['status'] not in ('denied', 'granted', 'cancelled', 'started', 'failed', 'completed'):
            raise ValueError('unknown access audit status')
        if event['principal'] is not None and event['principal'] not in ROLES:
            raise ValueError('unknown audit principal')
        if event['mission_id'] is None:
            return None  # Unknown/forged tokens have no authenticated mission association.
        self._text(event['task_id'], 'task id')
        self._text(event['capability'], 'capability')
        payload = {key: value for key, value in event.items() if key != 'mission_id'}
        return self._append(event['mission_id'], 'access', payload, 'access:' + str(uuid4()))

    def link_task(self, mission_id, task_id, event_id):
        self._text(task_id, 'task id')
        return self._append(mission_id, 'task_link', dict(task_id=task_id), event_id)

    def _append(self, mission_id, kind, payload, event_id, participant=None):
        self._text(mission_id, 'mission id')
        self._text(event_id, 'event id')
        with self._transaction() as db:
            mission = self.get(mission_id)
            if participant is not None and participant not in mission['participants']:
                raise ValueError('author is not a mission participant')
            existing = db.execute('SELECT * FROM olympus_events WHERE event_id = ?',
                                        (event_id,)).fetchone()
            if existing:
                previous = json.loads(existing['payload'])
                if kind == 'plan':
                    previous.pop('version', None)
                if (existing['mission_id'] != mission_id or existing['kind'] != kind
                        or previous != payload):
                    raise ValueError('conflicting event replay')
                result = dict(existing, payload=json.loads(existing['payload']))
            else:
                if kind == 'plan':
                    payload['version'] = (mission['plan']['version'] + 1) if mission['plan'] else 1
                now = datetime.now(timezone.utc).isoformat()
                cursor = db.execute('''INSERT INTO olympus_events
                    (event_id, mission_id, kind, payload, created_at) VALUES (?, ?, ?, ?, ?)''',
                                         (event_id, mission_id, kind, self._json(payload), now))
                result = dict(sequence=cursor.lastrowid, event_id=event_id, mission_id=mission_id,
                              kind=kind, payload=payload, created_at=now)
        return result

    def events(self, mission_id):
        self.get(mission_id)
        if self._db is None:
            raise ValueError('mission ledger is closed')
        rows = self._db.execute('SELECT * FROM olympus_events WHERE mission_id = ? ORDER BY sequence',
                                (mission_id,)).fetchall()
        return [dict(row, payload=json.loads(row['payload'])) for row in rows]
