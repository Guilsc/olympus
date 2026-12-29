"""Isolated, model-free review and publication checks."""
import asyncio
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, AsyncMock

from olympus import internal_review as gate
from olympus.chat_router import display, finalize, save
from olympus.chat_intent import intent
from olympus.team_runtime import QuotaWait

LEAD='olympus-hephaestus'


def draft(lead=LEAD):
    brief=dict(delivery_mode='file_in_olympus',acceptance=['Show six valid cases'])
    dissent=dict(status='divergência pendente',positions={LEAD:dict(output='fix',checks='gap',limitations='gap')})
    return dict(initiative_id='oly-'+'1'*24,request='Produce cases.md',origin_profile='default',origin_sid='origin',
                admission_card='t_a',planning_card='t_b',lead=lead,specialist_cards={lead:'t_c'},
                delivery_mode='file_in_olympus',preview='private candidate',checks='checks',limitations='gap',
                review_context=gate.context(brief,dissent,{lead:dict(checks='static',limitations='gap')}),
                cycle='initial',status='internal_review')


class Stub:
    def __init__(self,root,sequence):
        self.root=root
        self.sequence=iter(sequence)
        self.calls=[]
        self.cards=[]
        self.closed=[]
        self.claims={}
    def review(self,r):
        gate.require_ready(r,self.root)
        self.cards.append(r)
        return 't_'+r['version']
    def decide(self,r,reason):
        self.closed.append(r['review_card'])
    def knowledge_note(self,*args):pass

    async def invoke(self,role,stage,prompt,**kw):
        self.calls.append(role)
        payload=json.loads(prompt.split('INPUT_JSON:')[1])
        kind=next(self.sequence)
        if kind=='quota':raise QuotaWait()
        response=dict(verdict=kind,reason='verify counts',summary='six cases',question='Which team?' if kind=='clarify' else '',
                 blockers=['fix counts'] if kind!='ready' else [],
                 evidence={k:'Checked row totals' for k in payload['required']})
        if kind=='missing':
            response.update(verdict='ready',blockers=[],evidence={})
        ev=dict(profile=role,session_id='session-'+role,admission_id='turn-'+stage,
                receipt=dict(status='terminal',result=dict(completed=True,api_calls=1,final_response=json.dumps(response))))
        p=self.root/'turns'/(hashlib.sha256(stage.encode()).hexdigest()+'.json')
        save(p,dict(stage=stage,profile=role,state='terminal',evidence=ev))
        return ev


class Acceptance(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.folder=self.root/'origin'
        self.folder.mkdir()
        (self.root/'turns').mkdir()
    def drive(self,seq,r=None,revise=None):
        self.stub=Stub(self.root,seq)
        return asyncio.run(gate.drive(r or draft(),self.folder,self.root,self.stub,worker=self.stub,revise=revise))

    def test_return_to_room_and_recheck_both(self):
        async def revise(candidate,feedback,journal,key):
            self.assertFalse(self.stub.cards)
            self.assertIn('fix counts',feedback)
            self.assertEqual(candidate['planning_card'],'t_b')
            return dict(candidate,preview='corrected')
        r=self.drive(['revise','ready','ready','ready'],revise=revise)
        self.assertEqual(self.stub.calls,[gate.APOLLO,gate.HERMES]*2)
        self.assertEqual([c['preview'] for c in self.stub.cards],['corrected'])
        self.assertEqual(r['status'],gate.READY)
        self.assertFalse((self.root/'approved').exists())
        self.assertEqual(len(list((self.folder/'review-history').glob('*.json'))),2)
        self.assertIn('cases.md',finalize(r,self.root))

    def test_verified_internal_return(self):
        r=draft()
        stage=r['initiative_id']+':edit:initial:'+LEAD
        ev=dict(profile=LEAD,session_id='sid',admission_id='receipt',
                receipt=dict(status='terminal',result=dict(completed=True,api_calls=1,
                final_response=json.dumps(dict(output='revision')))))
        entry=dict(profile=LEAD,stage=stage,state='terminal',evidence=ev,
                   fingerprint=hashlib.sha256((LEAD+chr(0)+'turn').encode()).hexdigest())
        journal=self.root/'turns'
        save(journal/(hashlib.sha256(stage.encode()).hexdigest()+'.json'),entry)
        proof=gate.return_evidence(r,'fix',LEAD,stage,ev,'turn',journal)
        self.assertEqual(proof['response_digest'],gate.digest('revision'))
        self.assertNotIn('sid',json.dumps(proof))
        for role,request in [(gate.HERMES,'turn'),(LEAD,'stale')]:
            with self.assertRaises(ValueError):
                gate.return_evidence(r,'fix',role,stage,ev,request,journal)
        r['review_context']['internal_return']=proof
        ready=self.drive(['ready','ready'],r)
        proof['feedback']='changed'
        with self.assertRaises(ValueError):gate.require_ready(ready,self.root)

    def test_no_self_approval(self):
        r=self.drive(['ready','ready'],draft(gate.APOLLO))
        self.assertEqual(self.stub.calls,[gate.ATHENA,gate.HERMES])
        self.assertIn('Resumo executivo',gate.summary(r))

    def test_owner_question_is_not_a_preview(self):
        r=self.drive(['revise','clarify'])
        self.assertNotIn('private candidate',display(r))
        self.assertIn('Which team?',display(r))
        self.assertFalse(self.stub.cards)
        self.assertNotIn('review_card',r)
        with self.assertRaises(ValueError):finalize(r,self.root)

    def test_stalled_work_goes_to_zeus_without_publication(self):
        async def same(r,*args):return r
        r=self.drive(['revise','revise']*2+['escalate'],revise=same)
        self.assertEqual(r['status'],'review_escalated')
        self.assertEqual(self.stub.calls[-1],gate.ZEUS)
        self.assertFalse(self.stub.cards)
        self.assertNotIn('private candidate',display(r))

    def test_no_fake_acceptance_or_execution(self):
        for seq in [['missing'],['quota'],['ready','quota'],['escalate','ready','ready']]:
            r=self.drive(seq)
            self.assertNotEqual(r['status'],gate.READY)
            self.assertFalse(self.stub.cards)
            self.assertNotIn('private candidate',display(r))

    def test_stale_content_and_missing_receipt(self):
        r=self.drive(['ready','ready'])
        for key in ('request','preview','origin_sid','cycle','lead'):
            with self.assertRaises(ValueError):finalize(dict(r,**{key:'different'}),self.root)
        next((self.root/'turns').glob('*.json')).unlink()
        with self.assertRaises(FileNotFoundError):finalize(r,self.root)
        self.assertFalse((self.root/'approved').exists())

    def test_decisions(self):
        items=[dict(id='one',phase='review',version='a')]
        for text,action in [('approve','approve'),('request changes: blue','adjust'),('rejeito','reject'),
                            ('reject and restart','reject'),('reject?','ambiguous'),('aprovo se funcionar','ambiguous')]:
            self.assertEqual(intent(text,items)[0],action)

    def action(self,r,kind):
        with patch('olympus.approval_bridge.session_path'),patch('olympus.approval_bridge.validate_card'):
            return gate.prepare_action(r,self.folder,self.root,self.stub,kind,'event-2','adjust color','test')

    def test_request_edits_preserves_origin_and_invalidates_previous_version(self):
        r=self.drive(['ready','ready'])
        work=self.action(r,'adjust')
        self.assertNotIn('acceptance',work)
        self.assertNotIn('review_card',work)
        self.assertEqual(work['initiative_id'],r['initiative_id'])
        self.assertEqual(work['feedback_log'],['adjust color'])
        self.assertEqual(self.stub.closed,[r['review_card']])
        async def same(r,*args):return r
        revised=self.drive(['ready','ready'],work,revise=same)
        self.assertNotEqual(revised['version'],r['version'])

    def test_reject_archives_and_readmits_original(self):
        r=self.drive(['ready','ready'])
        work=self.action(r,'reject')
        self.assertEqual(work['status'],'restart_pending')
        with patch('olympus.team_runtime.admit_and_plan',new=AsyncMock(return_value=dict(status='deferred'))) as run:
            result=asyncio.run(gate.continue_work(work,self.folder,self.root,self.stub))
        self.assertEqual(run.await_args.args[0]['request'],r['request'])
        self.assertNotEqual(result['initiative_id'],r['initiative_id'])
        self.assertEqual(result['restart_from'],r['initiative_id'])
        self.assertNotIn('preview',result)
        self.assertFalse((self.root/'approved').exists())

    def test_automatic_confirmation_cannot_answer_clarification(self):
        r=self.drive(['ready','clarify'])
        text=asyncio.run(gate.chat_action(r,self.folder,self.root,self.stub,'approve','key','approve'))
        self.assertIn('Which team?',text)
        self.assertFalse(self.stub.cards)

    def test_resolved_owner_question_returns_to_review(self):
        r=self.drive(['revise','clarify'])
        with patch.object(gate,'continue_work',new=AsyncMock(return_value=r)) as run:
            asyncio.run(gate.chat_action(r,self.folder,self.root,self.stub,'answer','key','Team A'))
        record=run.await_args.args[0]
        self.assertEqual(record['status'],'internal_review')
        self.assertIn('Team A',record['rework'])
        self.assertNotIn('review_card',record)

    def test_invalid_ready_vote_blocked(self):
        for change in [dict(blockers=['pending']),dict(question='scope?'),dict(evidence={'A1':'pending'})]:
            base=dict(verdict='ready',summary='valid',reason='checked',evidence={'A1':'example'},question='',blockers=[])
            with self.assertRaises(ValueError):gate.validate_vote(dict(base,**change),{'A1':'required'})

    def test_reviewer_cannot_reuse_another_session(self):
        r=self.drive(['ready','ready'])
        r['acceptance']['votes'][gate.HERMES]['session']='session-'+gate.APOLLO
        r['version']=gate.version(r)
        with self.assertRaises(ValueError):gate.require_ready(r,self.root)

    def test_new_version_rejects_old_approval(self):
        r=self.drive(['ready','ready'])
        changed=dict(r,feedback_log=['new owner input'])
        changed['version']=gate.version(changed)
        with self.assertRaises(ValueError):gate.require_ready(changed,self.root)

class NativeReviewIntegration(unittest.TestCase):
    def setUp(self):
        from importlib.util import find_spec
        if find_spec('hermes_cli') is None:self.skipTest('Requires the Hermes runtime')
        from test_approval_bridge import Reviews
        from olympus import chat_router as router, approval_bridge as bridge
        self.router=router
        self.bridge=bridge
        f=self.fx=Reviews('test_project')
        self.addCleanup(f.doCleanups)
        f.setUp()
        (f.root/'turns').mkdir()
        self.board=f.board
        self.worker=Stub(f.root,['ready','ready'])
        self.origin=dict(draft(),origin_sid=f.sid,specialist_cards={LEAD:f.tid})
        self.enterContext(patch.object(self.board,'knowledge_note'))
        self.enterContext(patch('olympus.live_team.LiveTeam',return_value=self.board))
        self.enterContext(patch.object(gate,'ReviewInvoker',return_value=self.worker))
        self.route=AsyncMock(return_value=dict(self.origin,status=gate.READY))

    def send(self,text,n):
        from gateway.owner_identity import host_owner_subject
        from types import SimpleNamespace
        f=self.fx
        ref=SimpleNamespace(profile_id='/rescue',session_id=f.sid)
        owner=host_owner_subject()
        row=dict(principal_id=owner,request_id=str(n),session_id=f.sid,payload=dict(text=text))
        return asyncio.run(self.router.handle(ref,row,owner=owner,viewer=True,internal=False,root=f.root,route=self.route))

    def test_card_uses_exact_reviewed_chat_version(self):
        f=self.fx
        reply=self.send('Iniciativa Olympus: Produce cases.md',1)
        self.assertIn('Solução pronta',reply)
        saved=json.loads(f.path.read_text())
        self.assertEqual(self.worker.calls,[gate.APOLLO,gate.HERMES])
        self.assertFalse((f.root/'approved').exists())
        f.card=saved['review_card']
        self.assertEqual(f.act(version=saved['version']),'done')
        self.assertIn('done',self.send('status',2))
        self.assertEqual(next((f.root/'approved').rglob('cases.md')).read_text(),saved['preview'])

    def test_owner_clarification_does_not_create_actionable_card(self):
        self.worker.sequence=iter(['revise','clarify'])
        response=self.send('Iniciativa Olympus: Produce cases.md',1)
        self.assertIn('Which team?',response)
        self.assertNotIn('private candidate',response)
        self.assertNotIn('review_card',json.loads(self.fx.path.read_text()))
        self.assertNotIn('private candidate',self.send('aprovo',2))
        self.assertFalse((self.fx.root/'approved').exists())

    def test_adjustment_invalidates_previous_card(self):
        self.send('Iniciativa Olympus: Produce cases.md',1)
        f=self.fx
        old=json.loads(f.path.read_text())
        f.card=old['review_card']
        self.worker.sequence=iter(['ready','ready'])
        async def edit(r,feedback,*_):return dict(r,preview='updated cases')
        with patch.object(self.router,'revision',edit):
            self.assertIn('updated cases',self.send('ajuste detalhes',2))
        with self.assertRaises(ValueError):f.act()
        self.assertIn('Aprovado',self.send('aprovo',3))
        self.assertEqual(next((f.root/'approved').rglob('cases.md')).read_text(),'updated cases')
