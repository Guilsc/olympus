"""One versioned human decision, shared by the authenticated Kanban UI and chat."""
from pathlib import Path
from contextlib import closing
import fcntl, hashlib, json, os, re, sqlite3
from .session_book import review
from .review_bundle import parse

HOST=Path('/opt/shared/artifacts/olympus/approved')
CATALOG=Path('/rescue/projects.db')
BOARD=Path('/rescue/kanban/boards/olympus/kanban.db')


def md_name(r):
    names=re.findall(r'(?<![a-zA-Z0-9_./-])([a-zA-Z0-9][a-zA-Z0-9_-]{0,76}\.md)\b',r['request'])
    return names[0] if len(names)==1 else 'entrega.md'


def project_label(r):
    readme=parse(r['preview'])['README.md']
    for line in readme.splitlines()[:8]:
        line=re.sub(r'[^\w À-ÿ→+.-]',' ',line.strip().lstrip('#')).strip(' .-')
        if len(line)>=3 and line.casefold() not in ('readme','projeto','instalação','instalação e uso'):
            return ' '.join(line.split())[:58]+' · '+r['initiative_id'][4:12]
    return 'Projeto Olympus · '+r['initiative_id'][4:12]


def destination(r,root):
    ident=r['initiative_id']; mode=r['delivery_mode']
    if not re.fullmatch(r'oly-[a-f0-9]{24}',ident):raise ValueError('Identificador inválido')
    if mode=='direct_response':return 'Resposta na conversa de origem. Nenhum arquivo será criado.'
    if mode=='existing_project':
        from .existing import validate
        base,changes=validate(r)
        return 'Projeto existente · '+base.name+'\n\n'+'\n'.join('- '+('Criar' if old is None else 'Atualizar')+' `'+str(base/rel)+'`' for rel,(old,_) in changes.items())
    target=root/'approved'/ident
    if mode=='new_project':
        files=parse(r['preview']);dest=target/'project'
        return ('**Hermes Core** · '+project_label(r)+'\n\nPasta na VPS · `'+str(HOST/ident/'project')+'\u0060\n\nPasta no Hermes · `'+str(dest)+'`\n\n'+'\n'.join('- `'+str(HOST/ident/'project'/p)+'`' for p in files))
    if mode!='file_in_olympus':raise ValueError('Tipo de entrega desconhecido')
    name=md_name(r)
    return 'Arquivo na VPS · `'+str(HOST/ident/name)+'`\n\nArquivo no Hermes · `'+str(target/name)+'`'


def register(r,root,catalog=CATALOG):
    from hermes_cli import projects_db as projects
    target=root/'approved'/r['initiative_id']/'project'
    if not target.is_dir() or target.resolve()!=target:raise ValueError('Pasta inválida')
    if catalog==CATALOG and not catalog.is_file():raise RuntimeError('Catálogo indisponível')
    with closing(projects.connect(catalog,profile='default',migrate=False)) as db:
        def find():return db.execute('select id,name,archived from projects where primary_path=?',(str(target),)).fetchall()
        if not find():
            projects.create_project(db,name=project_label(r),primary_path=str(target),agents=['default'],profile='default',
                description='Criado pelo Olympus · '+r['initiative_id']+' · '+r['version'])
        matches=find()
        if len(matches)!=1 or matches[0][2]:raise ValueError('Conflito no catálogo')
        pid,name,_=matches[0]
        if [x[0] for x in db.execute('select profile from project_agents where project_id=?',(pid,))]!=['default']:
            raise ValueError('Vínculo de projeto divergente')
        if not db.execute('select 1 from project_folders where project_id=? and path=? and is_primary=1',(pid,str(target))).fetchone():raise ValueError('Pasta principal divergente')
        return name,pid


def render(r,root):
    from .internal_review import require_ready
    if 'review_context' in r or 'acceptance' in r:require_ready(r,root)
    return review(dict(r,destination=destination(r,root)))


def card_title(r):
    mode={'file_in_olympus':'Arquivo','new_project':'Novo projeto','existing_project':'Alteração','direct_response':'Resposta'}[r['delivery_mode']]
    item=project_label(r) if r['delivery_mode']=='new_project' else md_name(r) if r['delivery_mode']=='file_in_olympus' else Path(r.get('project_context',{}).get('path','')).name
    return 'Aprovação · '+mode+' · '+(item or r['initiative_id'][4:12])+' · '+r['version']


def origin_key(profile,sid):
    from gateway.owner_identity import host_owner_subject
    return hashlib.sha256(json.dumps([host_owner_subject(),profile,sid],separators=(',',':')).encode()).hexdigest()


def session_path(r,folder):
    from .team_workflow import PROFILES
    p,sid=r['origin_profile'],r['origin_sid']
    if p!='default' and p not in PROFILES:raise ValueError('Perfil inválido')
    if origin_key(p,sid)!=folder.name:raise ValueError('Origem divergente')
    return (Path('/rescue') if p=='default' else Path('/rescue/profiles')/p)/'state.db'


def notify(r,folder,text,kind):
    from persistence_assembly import open_persistence,profile_scope
    from persistence.conversation.messages import NewMessage
    path=session_path(r,folder);sid=r['origin_sid']
    uid='oly-'+hashlib.sha256((sid+'|'+r['review_card']+'|'+kind).encode()).hexdigest()[:32]
    with closing(sqlite3.connect('file:'+str(path)+'?mode=ro',uri=True)) as db:
        if not db.execute('select 1 from sessions where id=?',(sid,)).fetchone():raise ValueError('Sessão ausente')
        if db.execute('select 1 from messages where session_id=? and message_uid=?',(sid,uid)).fetchone():return
    with closing(open_persistence(profile_scope(home=path.parent))) as store:
        store.messages.append(sid,NewMessage.from_live(dict(role='assistant',content=text,message_uid=uid)))


def managed(conn,tid):
    path=Path(conn.execute('pragma database_list').fetchone()[2])
    if path!=BOARD:return False
    row=conn.execute('select created_by,idempotency_key from tasks where id=?',(tid,)).fetchone()
    return bool(row and row[0]=='olympus-gateway' and (row[1] or '').startswith('oly-review:'))


def validate_card(r,root,board,allow_done=False):
    from .live_team import db
    from .delegation import DOMAINS
    if r['lead'] not in DOMAINS or r['lead'] not in r['specialist_cards']:raise ValueError('Autoria inválida')
    from .internal_review import version,require_ready
    require_ready(r,root)
    if version(r)!=r['version']:raise ValueError('Versão divergente')
    with board.open() as c:
        t=db.get_task(c,r['review_card'])
        if not t or not managed(c,t.id) or t.idempotency_key!='oly-review:'+r['initiative_id']+':'+r['version']:
            raise ValueError('Card divergente')
        if t.status not in (('review','done') if allow_done else ('review',)) or t.body!=render(r,root):raise ValueError('Prévia desatualizada ou alterada')
        if any(db.get_task(c,x).status!='done' for x in r['specialist_cards'].values()):raise ValueError('Dependência reaberta')


def settle(r,folder,root,board,action,via,catalog=CATALOG):
    from .chat_router import save,finalize
    if action not in ('approve','reject'):raise ValueError('Decisão inválida')
    path=folder/'active.json';old=json.loads(path.read_text())
    if old!=r or r['status']!='awaiting_user_approval':raise ValueError('Decisão obsoleta')
    journal=folder/('decision-'+r['review_card']+'.json')
    saved=json.loads(journal.read_text()) if journal.exists() else None
    validate_card(r,root,board,allow_done=bool(saved))
    if saved:
        if saved['action']!=action or saved['version']!=r['version']:raise ValueError('Já existe uma decisão para esta versão')
        via=saved['via']
    else:
        save(journal,dict(action=action,via=via,version=r['version']))
    result=dict(r,decision=action,decision_channel=via)
    if action=='approve':
        receipt=finalize(r,root)
        if r['delivery_mode']=='new_project':
            name,pid=register(r,root,catalog);result.update(core_project_id=pid,core_project_name=name)
            receipt+='\n\nCadastrado no Hermes Core · '+name+' · '+pid
        result.update(status='done',receipt=receipt,finalized=True)
    else:result.update(status='cancelled',receipt='Rejeitada sem publicação.',finalized=False)
    outcome=('Aprovada' if action=='approve' else 'Rejeitada')+' via '+via+' · '+r['version']+'\n\n'+result['receipt'][:720]
    board.decide(r,outcome)
    with board.open() as c:
        from .live_team import db
        if not c.execute('select 1 from task_comments where task_id=? and author=? and body=?',(r['review_card'],'olympus-gateway',outcome)).fetchone():
            db.add_comment(c,r['review_card'],'olympus-gateway',outcome)
    save(path,result)
    return result


def on_card(tid,action,version=None,*,root=None,board=None,catalog=CATALOG,feedback=None):
    from .chat_router import ROOT,display
    from .live_team import LiveTeam
    root=ROOT if root is None else root
    board=board or LiveTeam()
    if not re.fullmatch('t_[a-f0-9]+',tid):raise ValueError('Card inválido')
    found=[]
    for p in (root/'conversations').glob('*/active.json'):
        if p.resolve()!=p:raise ValueError('Origem inválida')
        if json.loads(p.read_text()).get('review_card')==tid:found.append(p)
    if len(found)!=1:raise ValueError('Versão substituída ou conversa indisponível')
    path=found[0];folder=path.parent
    with (folder/'executor-choice.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        r=json.loads(path.read_text())
        if r.get('review_card')!=tid or (version and r.get('version')!=version):raise ValueError('Versão expirada')
        session_path(r,folder)
        if r.get('acceptance') and r['status']=='awaiting_user_approval' and action in ('adjust','reject'):
            from .internal_review import card_action
            return card_action(r,folder,root,board,action,feedback,lock)
        if r['status']=='awaiting_user_approval':r=settle(r,folder,root,board,action,'Kanban',catalog)
        elif r.get('decision')!=action:raise ValueError('Decisão já registrada')
        if r.get('decision_channel')=='Kanban':
            notify(r,folder,'## Decisão no Kanban\n\n'+tid+' · '+r['version']+'\n\n'+display(r),'result')
        return r['status']


def upgrade(root,board,apply=False):
    from .chat_router import save
    from .team_workflow import PROFILES
    from .live_team import db
    import shutil
    for path in (root/'conversations').glob('*/active.json'):
        folder=path.parent
        with (folder/'executor-choice.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            r=json.loads(path.read_text())
            if r.get('status')!='awaiting_user_approval' or not r.get('review_card'):continue
            if 'origin_sid' not in r:
                hits=[]
                for profile in ('default',*sorted(PROFILES)):
                    home=Path('/rescue') if profile=='default' else Path('/rescue/profiles')/profile
                    with closing(sqlite3.connect('file:'+str(home/'state.db')+'?mode=ro',uri=True)) as d:
                        for sid, in d.execute('select id from sessions'):
                            if origin_key(profile,sid)==folder.name:hits.append((profile,sid))
                if len(hits)!=1:raise ValueError('Sem origem única')
                r['origin_profile'],r['origin_sid']=hits[0]
            session_path(r,folder)
            body=render(r,root);tid=r['review_card']
            with board.open() as c:
                t=db.get_task(c,tid);assert t.status=='review' and managed(c,tid) and t.idempotency_key=='oly-review:'+r['initiative_id']+':'+r['version']
                if t.body!=body:
                    assert json.loads(t.body)==dict(initiative=r['initiative_id'],version=r['version'],author=r['lead'],mode=r['delivery_mode'])
                    if apply:
                        shutil.copy2(path,folder/('before-'+tid+'.json'))
                        save(path,r)
                        if not db.edit_task(c,tid,title=card_title(r),body=body,board='olympus'):raise ValueError('Card não alterado')
                print(tid,r['origin_profile'],len(body),card_title(r),destination(r,root).splitlines()[0])
            if apply:
                validate_card(r,root,board)
                notify(r,folder,body,'preview')
