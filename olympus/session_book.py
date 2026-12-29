"""One durable native conversation per initiative and profile. Preserve raw API data."""
import asyncio
import fcntl
import json
import os
import re
import sqlite3
from contextlib import asynccontextmanager
from pathlib import Path

BASE = Path('/rescue/profiles')
ROOT = BASE / 'olympus-hermes/plugin-data/olympus-team-runtime/sessions'
MODES = {'new_project':'Novo projeto', 'existing_project':'Projeto existente',
         'file_in_olympus':'Arquivo no Olympus', 'file':'Arquivo', 'standalone_file':'Arquivo', 'single_file':'Arquivo'}


def name(p):
    return str(p).removeprefix('olympus-').capitalize()


def payload(text):
    try:
        d = json.JSONDecoder().raw_decode(text.partition('INPUT_JSON:')[2].strip())[0]
        if isinstance(d, dict):
            return d
    except ValueError:
        pass
    return {}


def objective(d):
    value = d.get('request') or (d.get('intake') or {}).get('request') or ''
    return value.get('request','') if isinstance(value,dict) else value


def title(p, ident, raw):
    subject = ' '.join(str(objective(payload(raw))).split()) or 'Iniciativa Olympus'
    from .existing import named_projects, PROJECT_NAMES
    names=named_projects(subject)
    prefix=PROJECT_NAMES[names[0]] if len(names)==1 else 'Olympus'
    if 'celsius' in subject.lower() and 'fahrenheit' in subject.lower():subject='Conversor de temperatura'
    detail=subject[:44].rstrip()+('…' if len(subject)>44 else '')
    return f'{prefix} · {ident[4:12]} · {detail} · {name(p)}'


def block(text):
    pieces = re.split(r'^@@FILE[ \t]+([^\r\n]+)\r?$', text, flags=re.M)
    if len(pieces)==1:
        return text
    files = list(zip(pieces[1::2], pieces[2::2]))
    lines = [pieces[0].strip(), '### Arquivos da prévia',
             '\n'.join(f'- `{path.strip()}`' for path,_ in files)]
    for path,body in files:
        ext = Path(path.strip()).suffix[1:].lower()
        lang = {'py':'python','js':'javascript','md':'markdown','ts':'typescript',
                'html':'html','css':'css','json':'json','sh':'bash','sql':'sql'}.get(ext,'text')
        fence = '`' * max([3]+[len(x)+1 for x in re.findall(r'`+',body)])
        lines.extend([f'### `{path.strip()}`',fence+lang+'\n'+body.removeprefix('\n').rstrip('\n')+'\n'+fence])
    return '\n\n'.join(lines).strip()


def human(x):
    if isinstance(x,dict):
        return '\n'.join(f'- **{str(k).replace("_"," ").capitalize()}** · {human(v)}' for k,v in x.items() if v)
    if isinstance(x,list):
        return '\n'.join('- '+human(v) for v in x)
    return str(x)


def sections(items):
    return '\n\n'.join('### '+k+'\n\n'+human(v) for k,v in items if v)


def plain_sections(items):
    return '\n\n'.join(k.upper()+'\n'+human(v) for k,v in items if v)


def ask(p, raw, turn):
    d = payload(raw)
    if not d:
        return raw
    action = 'Ajustes solicitados' if d.get('feedback') else (
        'Retomada' if turn>1 else {'olympus-hermes':'Planejamento','olympus-zeus':'Admissão'}.get(p,'Tarefa delegada'))
    if d.get('grill_round'):action='Grill · discussão '+str(d['grill_round'])
    cards = d.get('verified_cards') or {}
    peers = d.get('peers') or {}
    crew = ', '.join(name(x) for x in peers) if isinstance(peers,dict) else ''
    task = d.get('assignment') or {'olympus-zeus':'Avaliar o pedido e definir os critérios de aceite.',
           'olympus-hermes':'Avaliar os domínios, definir o responsável e distribuir o trabalho.'}.get(p)
    return f'{name(p)} · {action} · Rodada {turn}\n\n'+plain_sections([
        ('Pedido', objective(d)), ('Correção solicitada', d.get('feedback')),
        ('Responsabilidade', task), ('Wiki e skills temporárias', (d.get('knowledge_v4') or {}).get('summary')), ('Proposta em debate', d.get('proposal') if d.get('grill_round') else ''), ('Contribuições recebidas', crew),
        ('Kanban', cards.get('assignment') or cards.get('admission'))])


def results(d):
    return sections([('Verificações relatadas',d.get('checks')),('Limitações',d.get('limitations'))])


def answer(raw):
    if raw.startswith('Your request was not processed.'):
        return '## Execução interrompida\n\nEsta rodada terminou sem entregar uma prévia.'
    try:
        d = json.loads(raw)
    except ValueError:
        return raw
    if not isinstance(d,dict):
        return raw
    if isinstance(d.get('output'),str):
        return '## Contribuição\n\n'+results(d)+'\n\n'+block(d['output'])
    if d.get('verdict') in ('ready','revise','escalate','clarify'):
        labels={'ready':'Validada','revise':'Devolver para correção','escalate':'Escalar','clarify':'Esclarecer'}
        return '## Revisão interna · '+labels[d['verdict']]+'\n\n'+sections([
            ('Conclusão',d.get('summary')),('Fundamento',d.get('reason')),('Evidências',d.get('evidence')),
            ('Pendências',d.get('blockers')),('Pergunta',d.get('question'))])
    if 'lead' in d and isinstance(d.get('domains'),dict):
        rows = ['## Plano de Hermes', '**Responsável pela entrega** · '+name(d['lead']),
                '| Especialista | Participação |\n| --- | --- |']
        detail = []
        for role,v in d['domains'].items():
            job = v.get('assignment')
            label = 'Lidera' if role==d['lead'] else ('Contribui' if job else 'Fora do escopo')
            rows[-1] += f'\n| {name(role)} | {label} |'
            detail.append((name(role), '\n\n'.join(filter(None,[job,v.get('reason')]))))
        proposal=d.get('decomposition') or {}
        tasks=proposal.get('tasks') or []
        if tasks:
            rows.append('### Divisão do trabalho\n\n'+'\n'.join('- **'+name(t.get('assignee'))+'** · '+str(t.get('title')) for t in tasks if isinstance(t,dict)))
        return '\n\n'.join(rows+[sections(detail)])
    if 'status' in d:
        status = {'admitted':'Iniciativa admitida','rejected':'Iniciativa recusada',
                  'needs_clarification':'Aguardando esclarecimento'}.get(d['status'],d['status'])
        mode = d.get('delivery_mode')
        fields = [('Objetivo','purpose'),('Resultado esperado','outcome'),('Entrega','deliverable'),
                  ('Escopo','scope'),('Fora do escopo','out_of_scope'),('Critérios de aceite','acceptance'),
                  ('Restrições','constraints'),('Decisões do responsável','authority'),('Perguntas','questions'),
                  ('Premissas','assumptions'),('Fatos','facts'),('Justificativa','reasons'),
                  ('Motivo do projeto','project_creation_reason'),('Destino','destination'),('Continuidade','continuity')]
        return '## Zeus · '+status+'\n\n'+sections([('Tipo de entrega',MODES.get(mode,mode))]+[(k,d.get(v)) for k,v in fields])
    return raw


def review(d):
    from .existing import summary
    mode = d.get('delivery_mode','')
    if d.get('acceptance'):
        from .internal_review import summary as evaluation
        return '\n\n'.join(x for x in [
            '## Solução pronta para decisão',MODES.get(mode,mode)+' · '+name(d['lead'])+' · '+d['version'],
            ' · '.join(filter(None,[d['initiative_id'],d.get('review_card')])),
            evaluation(d),'### Entrega após aprovação',d.get('destination'),
            summary(d) if mode=='existing_project' else '',block(d['preview']),
            '### Sua decisão',
            'Na conversa ou no card, use **aprovo** para finalizar, **ajuste** seguido das mudanças para revisar ou **rejeito** para arquivar esta tentativa e reiniciar do pedido original.'] if x)
    return '\n\n'.join(['## Prévia para aprovação',
            '**'+MODES.get(mode,mode)+'** · '+name(d['lead'])+' · '+str(d['version']),
            ' · '.join(filter(None,[d['initiative_id'], d.get('review_card')])),
            ('### Destino após aprovação\n\n'+d['destination'] if d.get('destination') else ''),
            (summary(d) if mode=='existing_project' else ''),
            ('**Chat Group** · Olympus · '+d['group_id'][4:16] if d.get('group_id') else ''),
            results(d),block(d['preview']), '### Sua decisão',
            'Na conversa, responda **aprovo**, **rejeito** ou **ajuste** com as alterações desejadas. No card, envie um comentário com **aprovo** ou **rejeito**. A decisão vale para esta versão nos dois canais.'])


def format_rows(db, p, sid, prior=''):
    rows = db.execute('select id,role,content,api_content from messages where session_id=? order by id',(sid,)).fetchall()
    turn = 0
    owned = False
    for mid,role,raw,side in rows:
        if role=='user':
            owned = bool(payload(side or raw or ''))
            if owned:
                turn += 1
        if not owned or side is not None or not raw or role not in ('assistant','user'):
            continue
        if role=='user':
            visible = ask(p,raw,turn)
            if prior and turn==1:
                visible = prior+'\n\n---\n\n'+visible.replace('Rodada 1','Retomada',1)
        else:
            visible = answer(raw)
            owned = False
        if visible!=raw:
            db.execute('update messages set api_content=content,content=? where id=? and session_id=? and api_content is null',
                       (visible,mid,sid))


def present(p,sid,expected):
    path = BASE/p/'state.db'
    with sqlite3.connect('file:'+str(path)+'?mode=rw',uri=True,timeout=5) as db:
        db.execute('begin immediate')
        if not db.execute("select 1 from sessions where id=? and source='tool' and title=?",(sid,expected)).fetchone():
            raise ValueError('Unexpected session ownership')
        format_rows(db,p,sid)


@asynccontextmanager
async def locked(root,key):
    root.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (root/(key+'.lock')).open('a') as lock:
        while True:
            try:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                break
            except BlockingIOError:
                await asyncio.sleep(.1)
        yield root/(key+'.json')


@asynccontextmanager
async def conversation(worker,client,p,stage,text,request,native):
    ident = stage.partition(':')[0]
    if not re.fullmatch('oly-[0-9a-f]{24}',ident):
        yield await client.rpc('session.create',**request)
        return
    root = ROOT if native else worker.journal_dir/'sessions'
    key = ident+'.'+p
    async with locked(root,key) as path:
        if path.exists():
            saved = json.loads(path.read_text())
            if (saved['initiative_id'],saved['profile'])!=(ident,p) or not saved.get('session_id'):
                raise RuntimeError('Unconfirmed Olympus session, reconcile before dispatch')
            sid = saved['session_id']
            snap = await client.rpc('session.resume',session_id=sid)
            if snap.get('stored_session_id')!=sid:
                raise RuntimeError('Resume did not resolve to the bound session')
        else:
            saved = dict(initiative_id=ident,profile=p,title=title(p,ident,text))
            worker._save(path,saved)
            snap = await client.rpc('session.create',**dict(request,title=saved['title'],request_id=key))
            sid = snap['stored_session_id']
            saved['session_id'] = sid
            worker._save(path,saved)
        try:
            yield snap
        finally:
            if native:
                try:
                    await asyncio.to_thread(present,p,sid,saved['title'])
                except Exception as exc:
                    import logging
                    logging.getLogger(__name__).warning('Olympus display deferred %s %s',key,type(exc).__name__)
