"""Native Hermes room discussion and Kanban decomposition within existing turn budgets."""
import asyncio
import hashlib
import json
from pathlib import Path
from dataclasses import asdict
from contextlib import asynccontextmanager

@asynccontextmanager
async def connection():
    from hermes_cli.gateway_runtime import discover_gateway_endpoint
    from hermes_cli.gateway_client import connect_gateway
    from agent.runtime_scope import bind_profile_scope
    with bind_profile_scope(HOST,hydrate_secrets=False):
        endpoint=await asyncio.to_thread(discover_gateway_endpoint,HOST)
        if endpoint.state!='ready':raise RuntimeError('Native host unavailable')
        async with connect_gateway(endpoint=endpoint.endpoint) as client:
            yield client


HOST=Path('/rescue')
HOME=HOST/'profiles/olympus-hermes'


def grill():
    method=(HOME/'skills/grilling/SKILL.md').read_text().split('---',2)[-1].strip()
    if not method or len(method)>8000:raise ValueError('Grill unavailable')
    # Keep the installed method as the source, use its group adaptation once.
    import hashlib
    if hashlib.sha256((HOME/'skills/grilling/SKILL.md').read_bytes()).hexdigest()!='26d225ea8a36f4acacbe267e789cfb97d73964412f4243dd4b65b6cb806ddebc':
        import logging
        logging.warning('Grill source version changed. Using reviewed group adaptation.')
    return ('Grill: challenge assumptions, resolve prior objections with evidence, recommend an option and test. '
            'Owner decisions go in limitations. No tools, operator follow-up or external actions. ')


def template(task,brief,domains):
    from hermes_cli import kanban_decompose as kd
    body=kd._USER_TEMPLATE.format(task_id=task['id'],title=brief.get('purpose','Olympus'),
        body=brief.get('outcome',''),roster=', '.join(sorted(domains)),default_assignee='olympus-hephaestus')
    return (' Apply the native Decomposer contract below as the nested field decomposition in your JSON. '+
            kd._SYSTEM_PROMPT+'\n'+body+'\nReturn ONE object with lead, domains AND decomposition. '
            'For this project use fanout true with one child per assigned profile, all other tasks before the lead, '
            'no dependencies between contributors. Use exact IDs. Keep the original domains schema. ')


def children(plan,team,tid):
    from hermes_cli import kanban_decompose as kd
    proposal=plan.get('decomposition') or {}
    raw=proposal.get('tasks',[]) if proposal.get('fanout') else []
    if not isinstance(raw,list) or len(raw)!=len(team) or any(not isinstance(t,dict) or t.get('assignee') not in team for t in raw):
        raise ValueError('Decomposer and team disagree')
    routing=kd._Routing('olympus-hermes',team[-1],False,[],set(team))
    tasks,err=kd._clean_children(tid,raw,routing)
    if err or {t['assignee'] for t in tasks}!=set(team):raise ValueError(err or 'Missing participant')
    return {t['assignee']:dict(title=t['title'],body=t['body'][:1500],
        parents=team[:-1] if t['assignee']==team[-1] else []) for t in tasks}


SPECIALISTS = tuple('olympus-'+p for p in ('apollo','athena','aphrodite','hephaestus','hestia','prometheus'))


def members():
    return [dict(member_id=p,profile=p,handle=p[8:],display_name=p[8:].title()) for p in SPECIALISTS]


def select_turns(info,team):
    active=list(team)
    roster=[m['profile'] for m in info['members']]
    if len(roster)!=6 or set(roster)!=set(SPECIALISTS):raise ValueError('Unexpected Olympus room roster')
    if not active or len(active)!=len(set(active)) or not set(active)<=set(SPECIALISTS):
        raise ValueError('Invalid assignment')
    return dict(info,assigned_turns=active)


PLANNING_ROOM='olympus-specialists'
async def room(ident,team,card):
    import re
    if len(team)<2:return None
    if not re.fullmatch(r't_[a-zA-Z0-9_-]{1,64}',card):raise ValueError('Invalid planning card')
    select_turns(dict(members=members()),team)
    async with connection() as client:
        data=await client.rpc('groups.state',room_id=PLANNING_ROOM)
        current=data['room']
        if current['room_id']!=PLANNING_ROOM or current['name']!='Planning Room' or current.get('disbanded_at'):
            raise ValueError('Planning Room unavailable')
        return dict(select_turns(current,team),planning_card=card,initiative_id=ident)
class Round:
    def __init__(self,info,request,key,offset=0):
        self.original=(info,request,key)
        self.offset=offset
        self.answers=[]
        from gateway import hosted_room_discussion as native
        self.host_room=info
        # The native planner receives only the assigned participants in execution order.
        index={m['profile']:m for m in info['members']}
        if 'assigned_turns' in info:
            select_turns(info,info['assigned_turns'])
            info=dict(info,members=[index[p] for p in info['assigned_turns']])
        self.info=info
        self.native=native
        self.profiles=[m['profile'] for m in info['members']]
        self.events=[]
        card=info.get('planning_card')
        self.key=hashlib.sha256(json.dumps([card,info.get('initiative_id'),key]).encode()).hexdigest()[:24]
        thread=card or 'thread-'+self.key
        if card:
            team=', '.join(x[8:].title() for x in self.profiles)
            request=f'**Card {card}** · {team}\n\n'+request
        self.add(dict(kind='message.user',event_id='olympus-'+self.key,actor=dict(kind='user',id='olympus-intake'),
              payload=dict(text=request,thread_id=thread),authority_epoch=info['authority_epoch'],
              authority_gateway_id=info['authority_gateway_id']))

    def add(self,event):
        self.events.append(dict(event,room_id=self.info['room_id'],seq=self.offset+len(self.events)+1))

    def next(self):
        return self.native.plan_next_task(self.info,self.events,local_profiles=self.profiles,
            limits=self.native.DiscussionLimits(max_rounds=1)).task

    def submit(self,role,value):
        task=self.next()
        if task is None or task.member.profile!=role:raise ValueError('Inconsistent room turn')
        text='## '+role[8:].capitalize()+'\n\n### Análise e verificação\n\n'+value['checks']+'\n\n### Limitações\n\n'+value['limitations']
        if role!=self.profiles[-1] or 'Grill · Rodada' in self.original[1]:text+='\n\n### Contribuição\n\n'+value['output'][:2000]
        if self.info.get('planning_card'):
            text='**Card '+self.info['planning_card']+'**\n\n'+text
        self.answers.append((role,dict(value)))
        publication=self.native.plan_publication(self.info,self.events,task,status='settled',
                          result={'text':text},local_profiles=self.profiles)
        for effect in publication.events:self.add(asdict(effect))

    def publish(self):
        from persistence_assembly import open_persistence,profile_scope
        from gateway import hosted_rooms as hr
        from agent.runtime_scope import bind_profile_scope
        from contextlib import closing
        if self.next() is not None:raise ValueError('Incomplete group')
        with bind_profile_scope(HOST,hydrate_secrets=False), closing(open_persistence(profile_scope(home=HOST))) as store:
            self.publish_to(store)

    def publish_to(self,store):
        # Keep native validation and persistence, but publish the whole round atomically.
        from copy import copy
        from types import SimpleNamespace
        from gateway import hosted_rooms as hr
        card=self.info['planning_card']
        if self.info['room_id']!=PLANNING_ROOM or self.next() is not None:
            raise ValueError('Invalid Planning Room discussion')
        kw=dict(placement='profile',room_id=PLANNING_ROOM)
        repo=store.hosted_rooms
        def commit(conn):
            class Bound:
                def _hosted_read(self,placement,fn,**opts):
                    if placement!='profile':raise ValueError('Wrong store')
                    return fn(conn)
                _hosted_write=_hosted_read
            local=copy(repo)
            local._files=Bound()
            scope=SimpleNamespace(hosted_rooms=local)
            state=hr.room_state(scope,**kw)
            for field in ('name','authority_gateway_id','authority_epoch','members'):
                if state[field]!=self.host_room[field]:raise ValueError('Changed group')
            first=self.events[0]['event_id']
            prior=conn.execute('select seq from hosted_room_events where room_id=? and event_id=?',(PLANNING_ROOM,first)).fetchone()
            start=prior[0]-1 if prior else state['latest_seq']
            # Recompute native sequence references under the write lock, without another model call.
            replay=Round(*self.original,offset=start)
            for role,value in self.answers:replay.submit(role,value)
            if replay.next() is not None:raise ValueError('Unsettled round')
            decision=replay.native.plan_next_task(replay.info,replay.events,local_profiles=replay.profiles,
                limits=replay.native.DiscussionLimits(max_rounds=1))
            if decision.status not in ('bounded','settled') or decision.discussion_event_id!=first:
                raise ValueError('Unexpected room decision')
            gid=state['authority_gateway_id']
            replay.add(dict(kind='room.activity',actor=dict(kind='gateway',id=gid),
                event_id='dactivity:'+first+':assigned_turns_complete',
                payload=dict(status='settled',reason_code='assigned_turns_complete',
                             thread_id=card,discussion_event_id=first),
                authority_gateway_id=gid,authority_epoch=state['authority_epoch']))
            for event in replay.events:
                if event['payload'].get('thread_id',card)!=card:raise ValueError('Cross-card event')
                if prior:continue
                args={k:event[k] for k in ('event_id','kind','actor','payload','authority_gateway_id','authority_epoch')}
                hr.append_event(scope,**kw,**args,expected_latest_seq=event['seq']-1)
            actual=conn.execute('select seq,event_id,kind,payload_json from hosted_room_events where room_id=? and seq>? order by seq limit ?', (PLANNING_ROOM,start,len(replay.events))).fetchall()
            if [(r[0],r[1],r[2],json.loads(r[3])) for r in actual]!=[(e['seq'],e['event_id'],e['kind'],e['payload']) for e in replay.events]:
                raise RuntimeError('Conflicting round or invalid readback')
        repo._files._hosted_write('profile',commit,immediate=True)

def discussion(info,text,key):
    if not info:return None
    # Do not let quoted mentions change the roster selected by Hermes.
    return Round(info,text.replace('@','@\u200b'),key)
