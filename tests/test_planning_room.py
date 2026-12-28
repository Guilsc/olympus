from importlib.util import find_spec
import unittest

if find_spec("gateway") is None and find_spec("hermes_cli") is None:
    raise unittest.SkipTest("Requires the Hermes gateway runtime")

import sys,os,asyncio,tempfile,json,sqlite3,unittest
from pathlib import Path
from contextlib import closing,asynccontextmanager
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from gateway import hosted_rooms as hr,hosted_room_discussion as hd
from persistence_assembly import open_persistence,profile_scope
from agent.runtime_scope import bind_profile_scope
from olympus import council as c

class PlanningRoom(unittest.TestCase):
 def test_cards(self):
  with tempfile.TemporaryDirectory() as tmp:
   home=Path(tmp);kw=dict(placement='profile',room_id=c.PLANNING_ROOM)
   def store():return closing(open_persistence(profile_scope(home=home)))
   with bind_profile_scope(home,hydrate_secrets=False),store() as s:
    hr.create_room(s,**kw,name='Olympus',members=c.members(),authority_gateway_id='test-gateway')
    hr.rename_room(s,**kw,event_id='renamed',name='Planning Room')
    class Fake:
     async def rpc(self,method,**opts):
      assert method=='groups.state' and opts==dict(room_id=c.PLANNING_ROOM)
      return {'room':hr.room_state(s,**kw)}
    @asynccontextmanager
    async def connection():yield Fake()
    def build(tag,team,version=1):
     card='t_'+tag*8
     with patch.object(c,'connection',connection):
      info=asyncio.run(c.room('oly-'+tag*24,team,card))
     if not info:return None
     r=c.discussion(info,'IDEA_'+tag+' @hestia',str(version))
     for p in team:
      task=r.next();assert task.member.profile==p and task.identity.thread_id==card
      assert 'IDEA_'+('b' if tag=='a' else 'a') not in str(task.payload)
      r.submit(p,dict(output='IDEA_'+tag,checks='CHECK_'+tag,limitations='none'))
     assert not r.next();return r
    ap,at,af,h,he,pr=c.SPECIALISTS
    a,b=build('a',[ap,h]),build('b',[at,af,pr]);assert build('c',[he]) is None
    def publish(r):
     with bind_profile_scope(home,hydrate_secrets=False),store() as writer:r.publish_to(writer)
    with ThreadPoolExecutor(2) as pool:list(pool.map(publish,[a,b]))
    def events():return hr.read_events(s,**kw)['events']
    before=events();a.publish_to(s);assert events()==before
    change=build('a',[ap,h],2);change.publish_to(s)
    entries=events()
    for tag,roster,num in [('a',[ap,h],2),('b',[at,af,pr],1)]:
     items=[x for x in entries if x['payload'].get('thread_id')=='t_'+tag*8]
     assert len([x for x in items if x['kind']=='message.user'])==num
     assert [x['payload']['member_id'] for x in items if x['kind']=='message.member']==roster*num
     assert ('IDEA_'+('b' if tag=='a' else 'a')) not in str(items)
    state=hr.room_state(s,**kw)
    assert hd.plan_next_task(state,entries,local_profiles=c.SPECIALISTS,limits=hd.DiscussionLimits(max_rounds=1)).task is None
    failure=build('b',[at,pr],3);original=hr.append_event
    def fault(*args,**kwargs):
     if kwargs['kind']=='message.member':raise RuntimeError('interrupted')
     return original(*args,**kwargs)
    with patch.object(hr,'append_event',fault),self.assertRaisesRegex(RuntimeError,'interrupted'):failure.publish_to(s)
    assert events()==entries
    print('OK concurrent cards, roster, retry, correction, isolation, atomic rollback',len(entries))
if __name__=='__main__':unittest.main()
