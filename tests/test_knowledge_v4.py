from importlib.util import find_spec
import asyncio,json,tempfile,unittest
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace as NS
from contextlib import closing
from olympus import council as c,knowledge as k,deliberation as g

class Coverage(unittest.TestCase):
 def test_no_preload(self):
    with patch.object(k,'lookup',side_effect=AssertionError) as reader:
        for role in ['core',*k.BASE]:
            self.assertEqual(asyncio.run(k.prepare(role,'x','Grill: critique uma interface Python','teste',True)),{})
        self.assertEqual(asyncio.run(k.prepare('hephaestus','x','implemente offline em python',lead=True)),{})
        reader.assert_not_called()
 def test_all_pertinent(self):
    selection,q,_=k.choose('olympus-hephaestus','Implemente interface Python, corrija o bug, refatore e crie testes [skill:quality-guide]',lead=True)
    self.assertEqual(set(selection),{'quality-guide','impeccable','diagnosing-bugs','codebase-design','tdd'})
    self.assertEqual(q,'python')
    self.assertNotIn('tdd',k.choose('olympus-apollo','Defina UAT','implemente testes',False)[0])
 def test_explicit_skills_respect_known_domains(self):
    with tempfile.TemporaryDirectory() as folder:
        for role in k.BASE:
            for skill,category in k.INDEX.items():
                names,_,_=k.choose('olympus-'+role,'[skill:'+skill+']',root=Path(folder))
                if category not in k.ALLOWED[role]:
                    self.assertNotIn(skill,names)
        self.assertIn('code-review',k.choose('olympus-hephaestus','[skill:code-review]',root=Path(folder))[0])
        self.assertFalse(k.choose('olympus-hephaestus','[skill:code-review]','sem wiki',root=Path(folder))[0])
 def test_memory(self):
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder);skill={'skills':[dict(id='skill:tdd',revision='abc')]}
        def apply(n,check='[skill:tdd] Escrevi testes dos casos extremos'):
            k.record_use('oly-'+str(n)*24,'olympus-hephaestus',skill,dict(checks=check),root)
        for i in (1,2,1,2,3,3):apply(i)
        apply(4,'apenas consultei')
        self.assertEqual(k.eligible(root,'hephaestus'),set());apply(4)
        self.assertEqual(k.eligible(root,'hephaestus'),{'tdd'})
        self.assertFalse(k.eligible(root,'apollo'))
        self.assertFalse(k.choose('olympus-hephaestus','Grill','',True,root)[0])
        self.assertFalse(list(root.rglob('SKILL.md')))
 def test_direct(self):
    with patch.object(k,'lookup',return_value={'skills':[],'missing':['tdd']}) as reader:
        event=NS(text='Implemente em python dados de CLIENTE_TESTE',channel_context='inicio')
        asyncio.run(k.direct(NS(profile_id='/rescue',session_id='sid'),event))
        self.assertTrue(event.channel_context.startswith('inicio'));self.assertIn('indisponível',event.channel_context)
        self.assertNotIn('CLIENTE_TESTE',str(reader.call_args));self.assertEqual(reader.call_count,1)
 def test_replay_and_isolation(self):
    with tempfile.TemporaryDirectory() as folder,patch.object(k,'lookup',return_value={'skills':[],'missing':[]}) as reader:
        r='olympus-hephaestus'
        for t in ('a','a','b'):
            asyncio.run(k.plan_for([r],r,t,'python',{r:'Implemente testes'},folder,'plan'))
        self.assertEqual(reader.call_count,2)
 def test_one_speaker(self):
    self.assertEqual(asyncio.run(g.agree(None,None,['x'],'',{},{},'x')), {})
 @unittest.skipUnless(find_spec("gateway"), "Requires the Hermes runtime")
 def test_rounds(self):self.rounds(False)
 @unittest.skipUnless(find_spec("gateway"), "Requires the Hermes runtime")
 def test_disagreement(self):self.rounds(True)
 def rounds(self,stuck):
    from gateway import hosted_rooms as hr
    from persistence_assembly import open_persistence,profile_scope
    from agent.runtime_scope import bind_profile_scope
    team=['olympus-apollo','olympus-hephaestus'];seen=[];stages=[]
    def feed():
        with bind_profile_scope(home,hydrate_secrets=False),closing(open_persistence(profile_scope(home=home))) as reader:
            events=hr.read_events(reader,**kw)['events']
            return [e['payload'] for e in events if e['kind']=='message.member']
    class Worker:
        async def invoke(self,r,stage,prompt,**kw):
            rows=feed()
            assert [x['member_id'] for x in rows]==[p for _,p in seen]
            assert all(x['thread_id']=='t_deadbeef' for x in rows)
            if rows and r==team[-1]:assert 'Próximo · Hephaestus' in rows[-1]['text']
            assert 'EXCERPT_PRIVATE' not in prompt
            data=json.loads(prompt.split('INPUT_JSON:\n')[1]);n=data['grill_round'];seen.append((n,r));stages.append(stage)
            if r==team[-1]:assert team[0] in data['peers']
            if n==2:assert team[-1] in data['prior'] and data['proposal']=='Melhor alternativa'
            output=('ACORDO' if n==2 else ('Plano' if stuck else 'Melhor alternativa'))
            v=dict(output=output,checks='Risco de regressão [skill:tdd]',limitations='none')
            return dict(profile=r,receipt=dict(status='terminal',result=dict(completed=True,api_calls=1,final_response=json.dumps(v))))
    with tempfile.TemporaryDirectory() as tmp:
        home=Path(tmp);kw=dict(placement='profile',room_id=c.PLANNING_ROOM)
        with bind_profile_scope(home,hydrate_secrets=False),closing(open_persistence(profile_scope(home=home))) as store:
            hr.create_room(store,**kw,name='Planning Room',members=c.members(),authority_gateway_id='test-gateway')
            info=dict(c.select_turns(hr.room_state(store,**kw),team),planning_card='t_deadbeef',initiative_id='oly-'+'a'*24)
        with patch.object(c,'HOST',home),patch.object(c,'grill',return_value='Test Grill'):
            summary=asyncio.run(g.agree(Worker(),info,team,'Pedido',{r:'Plano' for r in team},{team[0]:dict(skills=[dict(id='skill:tdd',excerpt='EXCERPT_PRIVATE')])},'initial'))
        self.assertEqual(len(feed()),len(seen))
        self.assertIn('Sem consenso nesta rodada' if stuck else 'Consenso',feed()[-1]['text'])
        self.assertNotIn('EXCERPT_PRIVATE',str(feed()))
        self.assertEqual(summary['status'],'divergência pendente' if stuck else 'consenso')
        self.assertEqual(seen,[(i,r) for i in range(1,2 if stuck else 3) for r in team]);self.assertEqual(len(set(stages)),len(stages))
        self.assertEqual(summary['needs'][team[-1]],['tdd'])
        self.assertTrue(all(s.startswith(info['initiative_id']+':') for s in stages))
        self.assertEqual('Sem consenso' in g.disclose(summary,dict(checks='QA',limitations='none'))['limitations'],stuck)
