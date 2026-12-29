"""Gateway-owned lifecycle on the existing Olympus Kanban only."""
from contextlib import closing
from pathlib import Path
from dataclasses import asdict
import json
from .team_workflow import prepare_handoff, PROFILES
from .team_runtime import _profile_json
from hermes_cli import kanban_db as db
from hermes_cli.kanban_db_connect import connect

class LiveTeam:
    def __init__(self,path=Path('/rescue/kanban/boards/olympus/kanban.db')):
        if path.resolve(strict=True)!=path: raise ValueError('Invalid board')
        self.path=path
        self.claims={}

    def open(self):
        return closing(connect(self.path))

    def post(self,spec):
        role=spec['assignee']
        if role not in PROFILES or spec['body']['schema']!='olympus-team/1':
            raise ValueError('Invalid assignment')
        with self.open() as c:
            key=spec['idempotency_key']
            tid=db.create_task(c,title=spec['title'],body=json.dumps(spec['body'],ensure_ascii=False),
                parents=spec.get('parents',[]),assignee=role,workspace_kind='scratch',
                idempotency_key=key,board='olympus',created_by='olympus-gateway',max_retries=0)
            t=db.get_task(c,tid)
            if t.assignee!=role or json.loads(t.body)!=spec['body'] or t.idempotency_key!=key:
                raise ValueError('Card identity mismatch')
            if t.status=='done': return asdict(t)
            if t.status!='ready': raise ValueError('Already owned or unavailable')
            task=db.claim_task(c,tid,claimer='olympus-gateway',expect_assignee=role,ttl_seconds=900)
            if not task or not task.current_run_id: raise ValueError('No run')
            self.claims[tid]=task.current_run_id
            return asdict(task)

    def handoff(self,tid):
        with self.open() as c: spec=prepare_handoff(asdict(db.get_task(c,tid)))
        return self.post(spec)

    def complete_from_receipt(self,tid,evidence):
        with self.open() as c:
            t=db.get_task(c,tid)
            value=_profile_json(evidence,t.assignee)
            if t.status!='done':
                run=self.claims[tid]
                if t.current_run_id!=run or not db.complete_task(c,tid,
                    result=json.dumps(value,ensure_ascii=False),summary='Execução verificada · '+t.assignee,
                    expected_run_id=run,metadata={'admission':evidence.get('admission_id')}):
                    raise ValueError('Run no longer owned')
                del self.claims[tid]
            result=asdict(db.get_task(c,tid))
            if result['status']!='done' or json.loads(result['result'])!=value:
                raise ValueError('Invalid readback')
            return result

    def fail(self,reason):
        with self.open() as c:
            for tid,run in self.claims.items():
                db.block_task(c,tid,reason=reason,expected_run_id=run)

    def review(self,r):
        from .chat_router import ROOT
        from .approval_bridge import render,card_title
        from .internal_review import require_ready
        require_ready(r,ROOT)
        with self.open() as c:
            key='oly-review:'+r['initiative_id']+':'+r['version']
            row=c.execute('select id from tasks where idempotency_key=?',(key,)).fetchone()
            tid=row[0] if row else db.create_task(c,title=card_title(r),body=render(r,ROOT),
                parents=list(r['specialist_cards'].values()),board='olympus',
                created_by='olympus-gateway',idempotency_key=key,max_retries=0)
            t=db.get_task(c,tid)
            if t.created_by!='olympus-gateway' or t.idempotency_key!=key:raise ValueError('Invalid review')
            body=render(dict(r,review_card=tid),ROOT)
            if t.status=='ready':
                if t.body!=body and not db.edit_task(c,tid,body=body,board='olympus'):raise ValueError('Missing preview')
                if not db.request_review(c,tid,summary='Aguardando decisão no card ou na conversa · '+r['version']):
                    raise ValueError('Cannot request review')
            t=db.get_task(c,tid)
            if t.status!='review' or t.body!=body:raise ValueError('Review not active or altered')
            return tid
    def decide(self,r,outcome):
        with self.open() as c:
            tid=r['review_card']
            t=db.get_task(c,tid)
            if t.idempotency_key!='oly-review:'+r['initiative_id']+':'+r['version']:
                raise ValueError('Wrong preview')
            if t.status=='done' and t.result==outcome:return
            if t.status!='review' or not db.complete_task(c,tid,result=outcome,summary=outcome):
                raise ValueError('Stale review')

    def knowledge_note(self,planning,selected,key,verdict):
        import hashlib
        mark='[V4 '+hashlib.sha256(key.encode()).hexdigest()[:12]+'] '
        lines=[r[8:].title()+' · '+(d.get('summary') or 'somente base') for r,d in selected.items()]
        note=mark+(verdict or 'Skills temporárias por atribuição\n'+'\n'.join(lines))
        with self.open() as c:
            t=db.get_task(c,planning)
            if not t or t.assignee!='olympus-hermes':raise ValueError('Wrong planning card')
            if not c.execute('select 1 from task_comments where task_id=? and author=? and substr(body,1,?)=?',
                    (planning,t.assignee,len(mark),mark)).fetchone():db.add_comment(c,planning,t.assignee,note)

    def discuss(self,planning,role,tid,value):
        with self.open() as c:
            t=db.get_task(c,tid)
            if not t or t.assignee!=role or t.status!='done' or json.loads(t.body)['planning_card']!=planning:
                raise ValueError('Invalid group contribution')
            if c.execute('select 1 from task_comments where task_id=? and author=? and body like ?',
                         (planning,role,'['+tid+']%')).fetchone():return
            db.add_comment(c,planning,role,'['+tid+'] '+value['checks'][:640]+' | '+value['limitations'][:280])
