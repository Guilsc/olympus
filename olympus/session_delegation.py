"""Authenticated gateway adapter. Call only at a claimed new human initiative.

Never register a command, attachment, specialist turn, approval or follow-up here.
The caller must use its own admission row and consume the response exclusively.
"""
import hashlib
import json
from pathlib import Path
from .team_runtime import QuotaWait, admit_and_plan
from .team_workflow import PROFILES, _text, prepare_intake


def intake_for_viewer(ref, row, *, viewer, internal, owner):
    if not viewer or internal or not owner:
        return None
    payload = row['payload']
    if (payload.get('unattended') or payload.get('finite') or 'kanban_card_v1' in payload
            or 'local_automation_v1' in payload or 'native_text_v1' in payload
            or str(row['request_id']).startswith('hosted:')):
        return None
    home = Path(ref.profile_id)
    if home == Path('/rescue'):
        profile = 'default'
    elif home.parent == Path('/rescue/profiles') and home.name in PROFILES:
        profile = home.name
    else:
        return None
    if row.get('session_id',row.get('target_session_id')) != ref.session_id or row['principal_id'] != owner:
        raise PermissionError('Origin mismatch')
    if payload.get('attachments_v1'):
        raise ValueError('Attachment transfer requires verified references')
    text = _text(payload['text'])
    origin = json.dumps([_text(owner), profile, _text(ref.session_id)], separators=(',', ':'))
    return dict(destination='olympus', event_id=_text(row['request_id'], 256),
                origin='viewer:' + hashlib.sha256(origin.encode()).hexdigest(),
                selected_profile=profile, request=text, context=[], references=[])


async def route_initiative(ref, row, *, owner, viewer, internal, journal, run=admit_and_plan):
    event = intake_for_viewer(ref, row, owner=owner, viewer=viewer, internal=internal)
    if event is None:
        return None
    ident = prepare_intake(event)['body']['initiative_id']
    try:
        if run is admit_and_plan:
            from .live_team import LiveTeam
            import asyncio
            board=LiveTeam()
            board.viewer_verified=True
            try:
                result=await run(event,journal,delegate=True,native=board)
            finally:
                if board.claims: await asyncio.to_thread(board.fail,'Sem recibo final válido. Verifique a admissão ou a cota do perfil.')
        else:
            result = await run(event, journal, delegate=True)
    except QuotaWait as exc:
        return dict(status='waiting_provider_quota', initiative_id=ident,
                    finalized=False, retry_after_seconds=exc.seconds)
    except PermissionError:
        return dict(status='route_or_permission_denied', initiative_id=ident, finalized=False)
    except Exception:
        return dict(status='reconciliation_required', initiative_id=ident, finalized=False)
    if result.get('initiative_id',ident) != ident:
        raise ValueError('Wrong destination')
    return dict(result, initiative_id=ident, finalized=False)
